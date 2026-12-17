"""
Build Microsoft Store MSIX package for Nyzro Studio & CLI (Windows x64).

Generates required Store PNG logo assets from assets/nyzro-app.ico, renders
packaging/msix/AppxManifest.template.xml with your Partner Center Identity
(Package Name + Publisher CN=...), validates XML syntax, stages all binaries,
and packs an unsigned Microsoft-Store-ready .msix via Windows SDK makeappx.exe.

Note: Microsoft Store automatically signs uploaded MSIX packages with its own
trusted root certificate (zero SmartScreen warnings, zero certificate fees).
"""

from __future__ import annotations

import argparse
import glob
import os
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional
from xml.sax.saxutils import escape


def read_version(repo_root: Path, explicit: Optional[str]) -> str:
    if explicit:
        return explicit.strip().lstrip("vV")
    cargo = repo_root / "Cargo.toml"
    if cargo.is_file():
        m = re.search(r'(?ms)^\[workspace\.package\].*?^version\s*=\s*"([^"]+)"', cargo.read_text(encoding="utf-8"))
        if m:
            return m.group(1).strip()
    upd = repo_root / "update.json"
    if upd.is_file():
        import json
        v = json.loads(upd.read_text(encoding="utf-8")).get("version")
        if isinstance(v, str) and v.strip():
            return v.strip()
    raise RuntimeError("Could not determine Nyzro version; pass --version X.Y.Z")


def to_four_part_version(ver: str) -> str:
    parts = [p for p in ver.split("-")[0].split(".") if p.isdigit()]
    while len(parts) < 4:
        parts.append("0")
    return ".".join(parts[:4])


def find_makeappx() -> Optional[Path]:
    found = shutil.which("makeappx.exe") or shutil.which("makeappx")
    if found:
        return Path(found)
    candidates = sorted(
        glob.glob(r"C:\Program Files (x86)\Windows Kits\10\bin\*\x64\makeappx.exe"),
        reverse=True,
    )
    if candidates:
        return Path(candidates[0])
    return None


def generate_store_logos(ico_path: Path, assets_dir: Path) -> None:
    from PIL import Image

    assets_dir.mkdir(parents=True, exist_ok=True)
    with Image.open(ico_path) as raw:
        # Pick largest embedded frame (e.g. 256x256) BEFORE converting to RGBA for crisp downscaling
        best = None
        if hasattr(raw, "info") and isinstance(raw.info.get("sizes"), set) and raw.info["sizes"]:
            largest = max(raw.info["sizes"], key=lambda s: s[0] * s[1])
            ico_reader = getattr(raw, "ico", None)
            if ico_reader is not None:
                try:
                    best = ico_reader.getimage(largest).convert("RGBA")
                except Exception:
                    best = None
            if best is None:
                try:
                    raw.size = largest
                    best = raw.convert("RGBA")
                except Exception:
                    best = None
        if best is None:
            best = raw.convert("RGBA")

        def render_square(size: int, dest: Path) -> None:
            resized = best.resize((size, size), Image.Resampling.LANCZOS)
            resized.save(dest, format="PNG")

        def render_wide(w: int, h: int, dest: Path) -> None:
            canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            icon_sz = int(h * 0.72)
            resized = best.resize((icon_sz, icon_sz), Image.Resampling.LANCZOS)
            canvas.alpha_composite(resized, ((w - icon_sz) // 2, (h - icon_sz) // 2))
            canvas.save(dest, format="PNG")

        render_square(50, assets_dir / "StoreLogo.png")
        render_square(44, assets_dir / "Square44x44Logo.png")
        render_square(44, assets_dir / "Square44x44Logo.targetsize-44_altform-unplated.png")
        render_square(150, assets_dir / "Square150x150Logo.png")
        render_square(310, assets_dir / "Square310x310Logo.png")
        render_wide(310, 150, assets_dir / "Wide310x150Logo.png")


def build_msix(
    *,
    repo_root: Path,
    bin_dir: Path,
    out_msix: Path,
    version: str,
    package_name: str,
    publisher: str,
    publisher_display_name: str,
    display_name: str,
    stage_only_dir: Optional[Path] = None,
) -> Path:
    ver4 = to_four_part_version(version)
    template_path = repo_root / "packaging" / "msix" / "AppxManifest.template.xml"
    ico_path = repo_root / "assets" / "nyzro-app.ico"
    archive_ico_path = repo_root / "assets" / "nyzro-archive.ico"

    required_bins = ("NyzroStudio.exe", "nyzro.exe", "nyzro_shell_ext.dll")
    for b in required_bins:
        if not (bin_dir / b).is_file():
            raise FileNotFoundError(f"Required Windows binary missing in {bin_dir}: {b}")
    if not template_path.is_file():
        raise FileNotFoundError(f"Missing MSIX manifest template: {template_path}")
    if not ico_path.is_file():
        raise FileNotFoundError(f"Missing app icon: {ico_path}")

    cleanup_stage = stage_only_dir is None
    stage_dir = stage_only_dir or Path(tempfile.mkdtemp(prefix="nyzro_msix_stage_"))
    if stage_dir.exists() and stage_only_dir is not None:
        shutil.rmtree(stage_dir)
    stage_dir.mkdir(parents=True, exist_ok=True)

    try:
        # Copy binaries & legal docs
        for b in required_bins:
            shutil.copy2(bin_dir / b, stage_dir / b)
        for doc in ("LICENSE.md", "THIRD_PARTY_NOTICES.md"):
            src = repo_root / doc
            if src.is_file():
                shutil.copy2(src, stage_dir / doc)

        # Icons & Store PNG assets
        assets_dir = stage_dir / "Assets"
        generate_store_logos(ico_path, assets_dir)
        shutil.copy2(ico_path, assets_dir / "nyzro-app.ico")
        if archive_ico_path.is_file():
            shutil.copy2(archive_ico_path, assets_dir / "nyzro-archive.ico")

        # Render & validate AppxManifest.xml
        raw_xml = template_path.read_text(encoding="utf-8")
        rendered = (
            raw_xml.replace("{{PACKAGE_NAME}}", escape(package_name))
            .replace("{{PUBLISHER}}", escape(publisher))
            .replace("{{PUBLISHER_DISPLAY_NAME}}", escape(publisher_display_name))
            .replace("{{DISPLAY_NAME}}", escape(display_name))
            .replace("{{VERSION_4}}", escape(ver4))
        )
        ET.fromstring(rendered)  # strict XML syntax validation
        (stage_dir / "AppxManifest.xml").write_text(rendered, encoding="utf-8")

        makeappx = find_makeappx()
        if makeappx is None:
            if stage_only_dir is not None:
                print(f"[STAGE-ONLY] makeappx.exe not installed locally. Validated MSIX stage ready at: {stage_dir}")
                return stage_dir
            raise RuntimeError(
                "Windows SDK makeappx.exe not found locally. Install Windows 10/11 SDK or run GitHub workflow build-msix.yml (free on windows-latest)."
            )

        out_msix.parent.mkdir(parents=True, exist_ok=True)
        cmd = [str(makeappx), "pack", "/d", str(stage_dir), "/p", str(out_msix), "/o"]
        print("Running:", " ".join(cmd), flush=True)
        subprocess.run(cmd, check=True)
        print(f"Built Microsoft Store MSIX: {out_msix} ({out_msix.stat().st_size:,} bytes)", flush=True)
        return out_msix
    finally:
        if cleanup_stage:
            shutil.rmtree(stage_dir, ignore_errors=True)


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Build Microsoft Store MSIX package for Nyzro Studio & CLI.")
    parser.add_argument("--bin-dir", type=Path, default=repo_root / "target" / "release", help="Directory with NyzroStudio.exe, nyzro.exe, nyzro_shell_ext.dll")
    parser.add_argument("--out", type=Path, default=None, help="Output .msix path")
    parser.add_argument("--version", default=None, help="Override version (e.g. 0.2.4)")
    parser.add_argument("--package-name", default=os.environ.get("MSIX_PACKAGE_NAME", "Nyeo.Nyzro"), help="Microsoft Partner Center Package/Identity/Name")
    parser.add_argument("--publisher", default=os.environ.get("MSIX_PUBLISHER", "CN=90D8B42F-9EEC-4B42-AF17-6C6BD063CAF3"), help="Microsoft Partner Center Publisher CN=...")
    parser.add_argument("--publisher-display-name", default=os.environ.get("MSIX_PUBLISHER_DISPLAY_NAME", "Nyeo"), help="Store Publisher Display Name")
    parser.add_argument("--display-name", default=os.environ.get("MSIX_DISPLAY_NAME", "Nyzro"), help="App Display Name (must match Microsoft Partner Center reserved name)")
    parser.add_argument("--stage-only", type=Path, default=None, help="Write validated MSIX staging folder without requiring local makeappx.exe")
    args = parser.parse_args()

    version = read_version(repo_root, args.version)
    out_msix = args.out or (repo_root / "dist" / f"Nyzro-{version}-Windows-x64.msix")
    build_msix(
        repo_root=repo_root,
        bin_dir=args.bin_dir.resolve(),
        out_msix=out_msix.resolve(),
        version=version,
        package_name=args.package_name,
        publisher=args.publisher,
        publisher_display_name=args.publisher_display_name,
        display_name=args.display_name,
        stage_only_dir=args.stage_only.resolve() if args.stage_only else None,
    )


if __name__ == "__main__":
    main()
