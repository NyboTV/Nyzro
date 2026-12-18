"""
Stages multi-engine release channel archives for automated itch.io `butler push`
(`xnybo/nyzro:<channel>`).

Channels produced:
  - windows-portable   (from GitHub Release Nyzro-X.Y.Z-Windows-x64-Portable.zip)
  - linux-x64          (from GitHub Release Nyzro-X.Y.Z-Linux-x64.tar.gz)
  - sdk-bundle         (from GitHub Release Nyzro-SDK-vX.Y.Z.zip)
  - unity-upm          (nyzro-ffi/unity/** + Runtime/Plugins native libs)
  - godot4-addon       (addons/nyzro_vfs/** + bin/{win-x64,linux-x64}/ native libs)
  - renpy-plugin       (nyzro_renpy.rpy + nyzro_sdk.py + native libs)
  - rpgmaker-mz-plugin (NyzroRpgMakerPlugin.js + nodejs bindings + win-x64 dll)
  - gamemaker-ext      (nyzro_gml.gml + nyzro_gm_bridge.c + native libs)

Usage:
  python scripts/stage_itchio_channels.py --version 0.3.0 --win-dll target/release/nyzro_sdk.dll --out dist-itch/
  python scripts/stage_itchio_channels.py --version 0.3.0 --from-release --out dist-itch/
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Optional

DEFAULT_REPO = "NyboTV/Nyzro"


def download_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "nyzro-itchio-stager/1.0"})
    with urllib.request.urlopen(req, timeout=180) as resp:
        if resp.status != 200:
            raise RuntimeError(f"HTTP {resp.status} downloading {url}")
        return resp.read()


def parse_sha256sums(text: str) -> dict[str, str]:
    sums: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+)$", line)
        if m:
            sums[m.group(2).strip()] = m.group(1).lower()
    return sums


def extract_named_file(archive_path: Path, filename: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if archive_path.suffix == ".zip":
        with zipfile.ZipFile(archive_path, "r") as zf:
            matches = [n for n in zf.namelist() if Path(n).name == filename and not n.endswith("/")]
            if not matches:
                raise FileNotFoundError(f"{filename} not found in {archive_path.name}")
            matches.sort(key=lambda n: (0 if "bin/" in n else 1, len(n)))
            with zf.open(matches[0], "r") as src, dest.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            return

    with tarfile.open(archive_path, "r:gz") as tf:
        members = [m for m in tf.getmembers() if m.isfile() and Path(m.name).name == filename]
        if not members:
            raise FileNotFoundError(f"{filename} not found in {archive_path.name}")
        members.sort(key=lambda m: len(m.name))
        extracted = tf.extractfile(members[0])
        if extracted is None:
            raise RuntimeError(f"Could not extract {members[0].name} from {archive_path.name}")
        with extracted, dest.open("wb") as dst:
            shutil.copyfileobj(extracted, dst)


def write_zip_from_entries(zip_path: Path, entries: list[tuple[str, Path]]) -> None:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for arcname, src in entries:
            if not src.is_file():
                raise FileNotFoundError(f"Missing file for itch.io bundle {zip_path.name}: {src}")
            zf.write(src, arcname=arcname)


def collect_tree(root: Path, prefix: str, exclude_dirs: set[str] = frozenset({"__pycache__"})) -> list[tuple[str, Path]]:
    out: list[tuple[str, Path]] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        if any(part in exclude_dirs for part in p.relative_to(root).parts):
            continue
        if p.suffix in {".pyc", ".pyo"}:
            continue
        rel = p.relative_to(root).as_posix()
        arc = f"{prefix}/{rel}" if prefix else rel
        out.append((arc, p))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Stage multi-engine itch.io release channels.")
    parser.add_argument("--version", required=True, help="Release version without leading v (e.g. 0.3.0)")
    parser.add_argument("--out", required=True, help="Output directory for staged channels")
    parser.add_argument("--from-release", action="store_true", help="Download & verify GitHub Release assets")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="GitHub repository owner/name")
    parser.add_argument("--win-dll", type=Path, help="Local path to nyzro_sdk.dll")
    parser.add_argument("--linux-so", type=Path, help="Local path to libnyzro_sdk.so")
    args = parser.parse_args()

    version = args.version.strip().lstrip("vV")
    repo_root = Path(__file__).resolve().parents[1]
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    license_md = repo_root / "LICENSE_SDK_COMMERCIAL.md"
    notices_md = repo_root / "THIRD_PARTY_NOTICES.md"

    channels: dict[str, str] = {}

    with tempfile.TemporaryDirectory(prefix="nyzro_itch_stage_") as tmp:
        work_dir = Path(tmp)
        win_dll: Optional[Path] = args.win_dll.resolve() if args.win_dll else None
        linux_so: Optional[Path] = args.linux_so.resolve() if args.linux_so else None

        if args.from_release:
            base_url = f"https://github.com/{args.repo}/releases/download/v{version}"
            sums = parse_sha256sums(download_bytes(f"{base_url}/SHA256SUMS.txt").decode("utf-8"))

            direct_downloads = (
                ("windows-portable", f"Nyzro-{version}-Windows-x64-Portable.zip", True),
                ("linux-x64", f"Nyzro-{version}-Linux-x64.tar.gz", True),
                ("sdk-bundle", f"Nyzro-SDK-v{version}.zip", True),
            )
            for chan_name, filename, required in direct_downloads:
                expected = sums.get(filename)
                if not expected:
                    if required:
                        raise RuntimeError(f"Required release file {filename} missing in SHA256SUMS.txt")
                    continue
                data = download_bytes(f"{base_url}/{filename}")
                actual = hashlib.sha256(data).hexdigest().lower()
                if actual != expected:
                    raise RuntimeError(f"SHA-256 mismatch for {filename}: expected {expected}, got {actual}")
                dest = out_dir / chan_name / filename
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
                channels[chan_name] = dest.relative_to(out_dir).as_posix()
                print(f"Verified release channel {chan_name}: {filename} ({len(data):,} bytes)")

            if win_dll is None:
                sdk_zip = out_dir / "sdk-bundle" / f"Nyzro-SDK-v{version}.zip"
                win_dll = work_dir / "nyzro_sdk.dll"
                extract_named_file(sdk_zip, "nyzro_sdk.dll", win_dll)
            if linux_so is None:
                linux_tgz = out_dir / "linux-x64" / f"Nyzro-{version}-Linux-x64.tar.gz"
                linux_so = work_dir / "libnyzro_sdk.so"
                extract_named_file(linux_tgz, "libnyzro_sdk.so", linux_so)

        if win_dll is None and linux_so is None:
            raise SystemExit("No native SDK binary available. Pass --from-release or --win-dll/--linux-so.")

        # 1. Unity UPM channel
        unity_entries = collect_tree(repo_root / "nyzro-ffi" / "unity", f"Nyzro-Unity-UPM-v{version}")
        if win_dll:
            unity_entries.append((f"Nyzro-Unity-UPM-v{version}/Runtime/Plugins/x86_64/nyzro_sdk.dll", win_dll))
        if linux_so:
            unity_entries.append((f"Nyzro-Unity-UPM-v{version}/Runtime/Plugins/Linux/x86_64/libnyzro_sdk.so", linux_so))
        unity_zip = out_dir / "unity-upm" / f"Nyzro-Unity-UPM-v{version}.zip"
        write_zip_from_entries(unity_zip, unity_entries)
        channels["unity-upm"] = unity_zip.relative_to(out_dir).as_posix()

        # 2. Godot 4 Addon channel
        godot_entries = collect_tree(repo_root / "nyzro-ffi" / "godot", "addons/nyzro_vfs")
        godot_entries.append(("addons/nyzro_vfs/LICENSE_SDK_COMMERCIAL.md", license_md))
        godot_entries.append(("addons/nyzro_vfs/THIRD_PARTY_NOTICES.md", notices_md))
        if win_dll:
            godot_entries.append(("addons/nyzro_vfs/bin/win-x64/nyzro_sdk.dll", win_dll))
        if linux_so:
            godot_entries.append(("addons/nyzro_vfs/bin/linux-x64/libnyzro_sdk.so", linux_so))
        godot_zip = out_dir / "godot4-addon" / f"Nyzro-Godot4-v{version}.zip"
        write_zip_from_entries(godot_zip, godot_entries)
        channels["godot4-addon"] = godot_zip.relative_to(out_dir).as_posix()

        # 3. Ren'Py Plugin channel
        renpy_entries = [
            (f"Nyzro-RenPy-v{version}/nyzro_renpy.rpy", repo_root / "nyzro-ffi" / "renpy" / "nyzro_renpy.rpy"),
            (f"Nyzro-RenPy-v{version}/nyzro_sdk.py", repo_root / "nyzro-ffi" / "python" / "nyzro_sdk.py"),
            (f"Nyzro-RenPy-v{version}/README.md", repo_root / "nyzro-ffi" / "renpy" / "README.md"),
            (f"Nyzro-RenPy-v{version}/LICENSE_SDK_COMMERCIAL.md", license_md),
            (f"Nyzro-RenPy-v{version}/THIRD_PARTY_NOTICES.md", notices_md),
        ]
        if win_dll:
            renpy_entries.append((f"Nyzro-RenPy-v{version}/bin/win-x64/nyzro_sdk.dll", win_dll))
        if linux_so:
            renpy_entries.append((f"Nyzro-RenPy-v{version}/bin/linux-x64/libnyzro_sdk.so", linux_so))
        renpy_zip = out_dir / "renpy-plugin" / f"Nyzro-RenPy-v{version}.zip"
        write_zip_from_entries(renpy_zip, renpy_entries)
        channels["renpy-plugin"] = renpy_zip.relative_to(out_dir).as_posix()

        # 4. RPG Maker MZ Plugin channel
        rpg_entries = [
            (f"Nyzro-RPGMakerMZ-v{version}/NyzroRpgMakerPlugin.js", repo_root / "nyzro-ffi" / "nodejs" / "NyzroRpgMakerPlugin.js"),
            (f"Nyzro-RPGMakerMZ-v{version}/nyzro_sdk.cjs", repo_root / "nyzro-ffi" / "nodejs" / "nyzro_sdk.cjs"),
            (f"Nyzro-RPGMakerMZ-v{version}/nyzro_sdk.mjs", repo_root / "nyzro-ffi" / "nodejs" / "nyzro_sdk.mjs"),
            (f"Nyzro-RPGMakerMZ-v{version}/index.d.ts", repo_root / "nyzro-ffi" / "nodejs" / "index.d.ts"),
            (f"Nyzro-RPGMakerMZ-v{version}/README.md", repo_root / "nyzro-ffi" / "nodejs" / "README.md"),
            (f"Nyzro-RPGMakerMZ-v{version}/LICENSE_SDK_COMMERCIAL.md", license_md),
            (f"Nyzro-RPGMakerMZ-v{version}/THIRD_PARTY_NOTICES.md", notices_md),
        ]
        if win_dll:
            rpg_entries.append((f"Nyzro-RPGMakerMZ-v{version}/bin/win-x64/nyzro_sdk.dll", win_dll))
        rpg_zip = out_dir / "rpgmaker-mz-plugin" / f"Nyzro-RPGMakerMZ-v{version}.zip"
        write_zip_from_entries(rpg_zip, rpg_entries)
        channels["rpgmaker-mz-plugin"] = rpg_zip.relative_to(out_dir).as_posix()

        # 5. GameMaker Extension channel
        gm_entries = [
            (f"Nyzro-GameMaker-v{version}/nyzro_gml.gml", repo_root / "nyzro-ffi" / "gamemaker" / "nyzro_gml.gml"),
            (f"Nyzro-GameMaker-v{version}/nyzro_gm_bridge.c", repo_root / "nyzro-ffi" / "gamemaker" / "nyzro_gm_bridge.c"),
            (f"Nyzro-GameMaker-v{version}/README.md", repo_root / "nyzro-ffi" / "gamemaker" / "README.md"),
            (f"Nyzro-GameMaker-v{version}/LICENSE_SDK_COMMERCIAL.md", license_md),
            (f"Nyzro-GameMaker-v{version}/THIRD_PARTY_NOTICES.md", notices_md),
        ]
        if win_dll:
            gm_entries.append((f"Nyzro-GameMaker-v{version}/bin/win-x64/nyzro_sdk.dll", win_dll))
        if linux_so:
            gm_entries.append((f"Nyzro-GameMaker-v{version}/bin/linux-x64/libnyzro_sdk.so", linux_so))
        gm_zip = out_dir / "gamemaker-ext" / f"Nyzro-GameMaker-v{version}.zip"
        write_zip_from_entries(gm_zip, gm_entries)
        channels["gamemaker-ext"] = gm_zip.relative_to(out_dir).as_posix()

    manifest_path = out_dir / "channels_manifest.json"
    manifest_path.write_text(
        json.dumps({"version": version, "project": "xnybo/nyzro", "channels": channels}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Staged {len(channels)} itch.io channel(s) -> {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
