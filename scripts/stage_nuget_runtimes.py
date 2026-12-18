"""
Stages verified native `nyzro_sdk` runtime libraries into `nyzro-ffi/csharp/runtimes/`
so `dotnet pack nyzro-ffi/csharp/Nyeo.Nyzro.Sdk.csproj` produces a self-contained
cross-platform NuGet package (`Nyeo.Nyzro.Sdk`).

Usage:
  python scripts/stage_nuget_runtimes.py --version 0.3.0 --from-release
  python scripts/stage_nuget_runtimes.py --version 0.3.0 --win-dll target/release/nyzro_sdk.dll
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

DEFAULT_REPO = "NyboTV/Nyzro"

RUNTIME_SPECS = (
    ("win-x64", "nyzro_sdk.dll", "Nyzro-SDK-v{ver}.zip", True),
    ("linux-x64", "libnyzro_sdk.so", "Nyzro-{ver}-Linux-x64.tar.gz", True),
    ("osx-arm64", "libnyzro_sdk.dylib", "Nyzro-{ver}-macOS-arm64.tar.gz", False),
)


def download_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "nyzro-nuget-stager/1.0"})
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
            raise RuntimeError(f"Failed to extract {members[0].name} from {archive_path.name}")
        with extracted, dest.open("wb") as dst:
            shutil.copyfileobj(extracted, dst)


def main() -> int:
    parser = argparse.ArgumentParser(description="Stage native runtimes for Nyeo.Nyzro.Sdk NuGet package.")
    parser.add_argument("--version", required=True, help="Release version without leading v")
    parser.add_argument("--from-release", action="store_true", help="Download & SHA-256 verify GitHub Release assets")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="GitHub repository owner/name")
    parser.add_argument("--win-dll", type=Path, help="Local path to nyzro_sdk.dll")
    parser.add_argument("--linux-so", type=Path, help="Local path to libnyzro_sdk.so")
    parser.add_argument("--macos-dylib", type=Path, help="Local path to libnyzro_sdk.dylib")
    parser.add_argument("--out-runtimes", type=Path, help="Optional override for runtimes output directory")
    args = parser.parse_args()

    version = args.version.strip().lstrip("vV")
    repo_root = Path(__file__).resolve().parents[1]
    runtimes_dir = (
        args.out_runtimes.resolve()
        if args.out_runtimes
        else (repo_root / "nyzro-ffi" / "csharp" / "runtimes")
    )
    if runtimes_dir.exists():
        shutil.rmtree(runtimes_dir)

    staged = 0
    with tempfile.TemporaryDirectory(prefix="nyzro_nuget_stage_") as tmp:
        work_dir = Path(tmp)
        if args.from_release:
            base_url = f"https://github.com/{args.repo}/releases/download/v{version}"
            sums = parse_sha256sums(download_bytes(f"{base_url}/SHA256SUMS.txt").decode("utf-8"))
            for rid, lib_name, tmpl, required in RUNTIME_SPECS:
                archive_name = tmpl.format(ver=version)
                expected = sums.get(archive_name)
                if not expected:
                    if required:
                        raise RuntimeError(f"Required archive {archive_name} missing in SHA256SUMS.txt")
                    print(f"Optional archive {archive_name} not present in v{version}; skipping {rid}.")
                    continue
                data = download_bytes(f"{base_url}/{archive_name}")
                actual = hashlib.sha256(data).hexdigest().lower()
                if actual != expected:
                    raise RuntimeError(f"SHA-256 mismatch for {archive_name}: expected {expected}, got {actual}")
                archive_path = work_dir / archive_name
                archive_path.write_bytes(data)
                dest = runtimes_dir / rid / "native" / lib_name
                extract_named_file(archive_path, lib_name, dest)
                staged += 1
                print(f"Staged {rid}: {dest} ({dest.stat().st_size:,} bytes)")

        local_overrides = (
            ("win-x64", "nyzro_sdk.dll", args.win_dll),
            ("linux-x64", "libnyzro_sdk.so", args.linux_so),
            ("osx-arm64", "libnyzro_sdk.dylib", args.macos_dylib),
        )
        for rid, lib_name, src in local_overrides:
            if src is not None:
                dest = runtimes_dir / rid / "native" / lib_name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src.resolve(), dest)
                staged += 1
                print(f"Staged local {rid}: {dest} ({dest.stat().st_size:,} bytes)")

    if staged == 0:
        raise SystemExit("No native runtimes staged. Pass --from-release or --win-dll/--linux-so/--macos-dylib.")
    print(f"NuGet runtimes staging complete ({staged} runtime(s)).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
