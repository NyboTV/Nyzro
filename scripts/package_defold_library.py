"""
Packages `Nyzro-Defold-v<ver>.zip` and stable-URL alias `Nyzro-Defold.zip`
for Defold's `game.project` library dependency system and the Defold Asset Portal.

Usage:
  python scripts/package_defold_library.py --version 0.3.0 --win-dll target/release/nyzro_sdk.dll --out dist-defold/
  python scripts/package_defold_library.py --version 0.3.0 --from-release --out dist-defold/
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
    req = urllib.request.Request(url, headers={"User-Agent": "nyzro-defold-packager/1.0"})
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


def extract_named_file(archive_path: Path, filename: str, dest: Path) -> Optional[Path]:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if archive_path.suffix == ".zip":
        with zipfile.ZipFile(archive_path, "r") as zf:
            matches = [n for n in zf.namelist() if Path(n).name == filename and not n.endswith("/")]
            if not matches:
                return None
            matches.sort(key=lambda n: (0 if "bin/" in n or "lib/" in n else 1, len(n)))
            with zf.open(matches[0], "r") as src, dest.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            return dest
    with tarfile.open(archive_path, "r:gz") as tf:
        members = [m for m in tf.getmembers() if m.isfile() and Path(m.name).name == filename]
        if not members:
            return None
        members.sort(key=lambda m: len(m.name))
        extracted = tf.extractfile(members[0])
        if extracted is None:
            return None
        with extracted, dest.open("wb") as dst:
            shutil.copyfileobj(extracted, dst)
        return dest


def main() -> int:
    parser = argparse.ArgumentParser(description="Package Defold Asset Portal library ZIP for Nyzro.")
    parser.add_argument("--version", required=True, help="Release version without leading v")
    parser.add_argument("--out", required=True, type=Path, help="Output directory")
    parser.add_argument("--from-release", action="store_true", help="Download & SHA-256 verify binaries from GitHub Release")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="GitHub repository owner/name")
    parser.add_argument("--win-dll", type=Path, help="Local path to nyzro_sdk.dll")
    parser.add_argument("--win-lib", type=Path, help="Local path to nyzro_sdk.lib")
    parser.add_argument("--linux-so", type=Path, help="Local path to libnyzro_sdk.so")
    args = parser.parse_args()

    version = args.version.strip().lstrip("vV")
    repo_root = Path(__file__).resolve().parents[1]
    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    game_project = (
        "[project]\n"
        f"title = Nyzro Game VFS SDK\n"
        f"version = {version}\n\n"
        "[library]\n"
        "include_dirs = nyzro\n"
    )

    with tempfile.TemporaryDirectory(prefix="nyzro_defold_pkg_") as tmp:
        work = Path(tmp)
        win_dll: Optional[Path] = args.win_dll.resolve() if args.win_dll else None
        win_lib: Optional[Path] = args.win_lib.resolve() if args.win_lib else None
        linux_so: Optional[Path] = args.linux_so.resolve() if args.linux_so else None

        if args.from_release:
            base_url = f"https://github.com/{args.repo}/releases/download/v{version}"
            sums = parse_sha256sums(download_bytes(f"{base_url}/SHA256SUMS.txt").decode("utf-8"))
            sdk_name = f"Nyzro-SDK-v{version}.zip"
            if sdk_name in sums:
                data = download_bytes(f"{base_url}/{sdk_name}")
                if hashlib.sha256(data).hexdigest().lower() != sums[sdk_name]:
                    raise RuntimeError(f"SHA-256 mismatch for {sdk_name}")
                sdk_zip = work / sdk_name
                sdk_zip.write_bytes(data)
                if win_dll is None:
                    win_dll = extract_named_file(sdk_zip, "nyzro_sdk.dll", work / "nyzro_sdk.dll")
                if win_lib is None:
                    win_lib = extract_named_file(sdk_zip, "nyzro_sdk.lib", work / "nyzro_sdk.lib")
            linux_name = f"Nyzro-{version}-Linux-x64.tar.gz"
            if linux_name in sums and linux_so is None:
                data = download_bytes(f"{base_url}/{linux_name}")
                if hashlib.sha256(data).hexdigest().lower() != sums[linux_name]:
                    raise RuntimeError(f"SHA-256 mismatch for {linux_name}")
                ltgz = work / linux_name
                ltgz.write_bytes(data)
                linux_so = extract_named_file(ltgz, "libnyzro_sdk.so", work / "libnyzro_sdk.so")

        versioned_zip = out_dir / f"Nyzro-Defold-v{version}.zip"
        latest_zip = out_dir / "Nyzro-Defold.zip"

        with zipfile.ZipFile(versioned_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            zf.writestr("game.project", game_project.encode("utf-8"))
            zf.write(repo_root / "nyzro-ffi" / "defold" / "ext.manifest", arcname="nyzro/ext.manifest")
            zf.write(repo_root / "nyzro-ffi" / "defold" / "README.md", arcname="README.md")
            zf.write(repo_root / "nyzro-ffi" / "include" / "nyzro_sdk.h", arcname="nyzro/include/nyzro_sdk.h")
            zf.write(repo_root / "nyzro-ffi" / "lua" / "nyzro_ffi.lua", arcname="nyzro/nyzro.lua")
            zf.write(repo_root / "LICENSE_SDK_COMMERCIAL.md", arcname="nyzro/LICENSE_SDK_COMMERCIAL.md")
            zf.write(repo_root / "THIRD_PARTY_NOTICES.md", arcname="nyzro/THIRD_PARTY_NOTICES.md")
            if win_dll and win_dll.is_file():
                zf.write(win_dll, arcname="nyzro/res/x86_64-win32/nyzro_sdk.dll")
            if win_lib and win_lib.is_file():
                zf.write(win_lib, arcname="nyzro/lib/x86_64-win32/nyzro_sdk.lib")
            if linux_so and linux_so.is_file():
                zf.write(linux_so, arcname="nyzro/lib/x86_64-linux/libnyzro_sdk.so")
                zf.write(linux_so, arcname="nyzro/res/x86_64-linux/libnyzro_sdk.so")

        shutil.copy2(versioned_zip, latest_zip)
        print(f"Built Defold library ZIPs: {versioned_zip.name} & {latest_zip.name} ({versioned_zip.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
