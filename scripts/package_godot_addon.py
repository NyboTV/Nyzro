"""
Packages a Godot Asset Library compliant `Nyzro-Godot4-Addon-vX.Y.Z.zip` under `addons/nyzro_vfs/`.

Moderator-safety rule:
  Godot Asset Library moderators test `.gdextension` files and reject submissions if any
  shared library referenced in `nyzro.gdextension` is missing from the ZIP.
  This packager therefore dynamically writes `nyzro.gdextension` ONLY for the platforms whose
  compiled `nyzro_godot_vfs` + `nyzro_sdk` binaries are actually bundled (or writes
  `nyzro.gdextension.template` if packaged without compiled GDExtension binaries).

Usage:
  python scripts/package_godot_addon.py --version 0.3.0 --win-dll target/release/nyzro_sdk.dll --out dist/addon.zip
  python scripts/package_godot_addon.py --version 0.3.0 --from-release --win-gdext ... --linux-gdext ... --out dist/addon.zip
"""

from __future__ import annotations

import argparse
import hashlib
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
    req = urllib.request.Request(url, headers={"User-Agent": "nyzro-godot-packager/1.0"})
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


def render_gdextension(has_win: bool, has_linux: bool) -> str:
    lines = [
        "[configuration]",
        'entry_symbol = "nyzro_gdextension_init"',
        'compatibility_minimum = "4.2"',
        "",
        "[libraries]",
    ]
    if has_win:
        lines.append('windows.debug.x86_64 = "res://addons/nyzro_vfs/bin/win-x64/nyzro_godot_vfs.dll"')
        lines.append('windows.release.x86_64 = "res://addons/nyzro_vfs/bin/win-x64/nyzro_godot_vfs.dll"')
    if has_linux:
        lines.append('linux.debug.x86_64 = "res://addons/nyzro_vfs/bin/linux-x64/libnyzro_godot_vfs.so"')
        lines.append('linux.release.x86_64 = "res://addons/nyzro_vfs/bin/linux-x64/libnyzro_godot_vfs.so"')
    lines.extend(["", "[dependencies]"])
    if has_win:
        lines.append('windows.debug.x86_64 = {"res://addons/nyzro_vfs/bin/win-x64/nyzro_sdk.dll": ""}')
        lines.append('windows.release.x86_64 = {"res://addons/nyzro_vfs/bin/win-x64/nyzro_sdk.dll": ""}')
    if has_linux:
        lines.append('linux.debug.x86_64 = {"res://addons/nyzro_vfs/bin/linux-x64/libnyzro_sdk.so": ""}')
        lines.append('linux.release.x86_64 = {"res://addons/nyzro_vfs/bin/linux-x64/libnyzro_sdk.so": ""}')
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Package Godot 4 Asset Library ZIP for Nyzro.")
    parser.add_argument("--version", required=True, help="Release version without leading v")
    parser.add_argument("--out", required=True, type=Path, help="Output ZIP file path")
    parser.add_argument("--from-release", action="store_true", help="Download & SHA-256 verify SDK binaries from release")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="GitHub repository owner/name")
    parser.add_argument("--win-dll", type=Path, help="Local path to nyzro_sdk.dll")
    parser.add_argument("--linux-so", type=Path, help="Local path to libnyzro_sdk.so")
    parser.add_argument("--win-gdext", type=Path, help="Compiled Windows nyzro_godot_vfs.dll")
    parser.add_argument("--linux-gdext", type=Path, help="Compiled Linux libnyzro_godot_vfs.so")
    args = parser.parse_args()

    version = args.version.strip().lstrip("vV")
    repo_root = Path(__file__).resolve().parents[1]
    godot_dir = repo_root / "nyzro-ffi" / "godot"
    out_zip = args.out.resolve()
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="nyzro_godot_pkg_") as tmp:
        work = Path(tmp)
        win_dll: Optional[Path] = args.win_dll.resolve() if args.win_dll else None
        linux_so: Optional[Path] = args.linux_so.resolve() if args.linux_so else None
        win_gdext: Optional[Path] = args.win_gdext.resolve() if args.win_gdext else None
        linux_gdext: Optional[Path] = args.linux_gdext.resolve() if args.linux_gdext else None

        if args.from_release:
            base_url = f"https://github.com/{args.repo}/releases/download/v{version}"
            sums = parse_sha256sums(download_bytes(f"{base_url}/SHA256SUMS.txt").decode("utf-8"))
            for key, archive_name, lib_name in (
                ("win", f"Nyzro-SDK-v{version}.zip", "nyzro_sdk.dll"),
                ("linux", f"Nyzro-{version}-Linux-x64.tar.gz", "libnyzro_sdk.so"),
            ):
                if (key == "win" and win_dll is not None) or (key == "linux" and linux_so is not None):
                    continue
                expected = sums.get(archive_name)
                if not expected:
                    continue
                data = download_bytes(f"{base_url}/{archive_name}")
                actual = hashlib.sha256(data).hexdigest().lower()
                if actual != expected:
                    raise RuntimeError(f"SHA-256 mismatch for {archive_name}: expected {expected}, got {actual}")
                arc = work / archive_name
                arc.write_bytes(data)
                extracted = work / lib_name
                extract_named_file(arc, lib_name, extracted)
                if key == "win":
                    win_dll = extracted
                else:
                    linux_so = extracted

        has_win_gdext = bool(win_dll and win_gdext and win_gdext.is_file())
        has_linux_gdext = bool(linux_so and linux_gdext and linux_gdext.is_file())

        plugin_cfg_text = (godot_dir / "plugin.cfg").read_text(encoding="utf-8")
        plugin_cfg_text = re.sub(r'(?m)^version="[^"]+"', f'version="{version}"', plugin_cfg_text)

        entries: list[tuple[str, Path]] = [
            ("addons/nyzro_vfs/plugin.gd", godot_dir / "plugin.gd"),
            ("addons/nyzro_vfs/icon.svg", godot_dir / "icon.svg"),
            ("addons/nyzro_vfs/LICENSE.md", repo_root / "LICENSE_SDK_COMMERCIAL.md"),
            ("addons/nyzro_vfs/THIRD_PARTY_NOTICES.md", repo_root / "THIRD_PARTY_NOTICES.md"),
            ("addons/nyzro_vfs/README.md", godot_dir / "README.md"),
            ("addons/nyzro_vfs/NyzroUpdaterUi.gd", godot_dir / "NyzroUpdaterUi.gd"),
            ("addons/nyzro_vfs/NyzroGodotVfs.cs", godot_dir / "NyzroGodotVfs.cs"),
            ("addons/nyzro_vfs/NyzroSdk.cs", repo_root / "nyzro-ffi" / "csharp" / "NyzroSdk.cs"),
            ("addons/nyzro_vfs/NyzroGodotExtension.hpp", godot_dir / "NyzroGodotExtension.hpp"),
            ("addons/nyzro_vfs/module_registration.cpp", godot_dir / "module_registration.cpp"),
            ("addons/nyzro_vfs/CMakeLists.txt", godot_dir / "CMakeLists.txt"),
            ("addons/nyzro_vfs/build_gdextension.ps1", godot_dir / "build_gdextension.ps1"),
            ("addons/nyzro_vfs/build_gdextension.sh", godot_dir / "build_gdextension.sh"),
        ]

        if win_dll and win_dll.is_file():
            entries.append(("addons/nyzro_vfs/bin/win-x64/nyzro_sdk.dll", win_dll))
        if linux_so and linux_so.is_file():
            entries.append(("addons/nyzro_vfs/bin/linux-x64/libnyzro_sdk.so", linux_so))
        if has_win_gdext and win_gdext:
            entries.append(("addons/nyzro_vfs/bin/win-x64/nyzro_godot_vfs.dll", win_gdext))
        if has_linux_gdext and linux_gdext:
            entries.append(("addons/nyzro_vfs/bin/linux-x64/libnyzro_godot_vfs.so", linux_gdext))

        with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            zf.writestr("addons/nyzro_vfs/plugin.cfg", plugin_cfg_text.encode("utf-8"))
            if has_win_gdext or has_linux_gdext:
                zf.writestr(
                    "addons/nyzro_vfs/nyzro.gdextension",
                    render_gdextension(has_win_gdext, has_linux_gdext).encode("utf-8"),
                )
            else:
                zf.write(godot_dir / "nyzro.gdextension", arcname="addons/nyzro_vfs/nyzro.gdextension.template")

            for arcname, src in entries:
                if not src.is_file():
                    raise FileNotFoundError(f"Missing Godot addon file: {src}")
                zf.write(src, arcname=arcname)

    print(
        f"Built Godot 4 addon ZIP: {out_zip} ({out_zip.stat().st_size:,} bytes, "
        f"gdext_win={has_win_gdext}, gdext_linux={has_linux_gdext})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
