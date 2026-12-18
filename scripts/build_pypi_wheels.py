"""
Pure-Python PEP-427 platform wheel builder for `nyzro-sdk` (PyPI).

Builds self-contained binary wheels that bundle `nyzro_sdk.py`, `nyzro_ml.py`,
and the platform's native shared library under `nyzro_sdk_native/`:
  - win_amd64            -> nyzro_sdk_native/nyzro_sdk.dll
  - manylinux2014_x86_64 -> nyzro_sdk_native/libnyzro_sdk.so
  - macosx_11_0_arm64    -> nyzro_sdk_native/libnyzro_sdk.dylib

Usage:
  # Local test using an already-built Windows DLL:
  python scripts/build_pypi_wheels.py --version 0.3.0 --win-dll target/release/nyzro_sdk.dll --out dist/

  # Automated CI mode (downloads & SHA-256 verifies GitHub Release archives):
  python scripts/build_pypi_wheels.py --version 0.3.0 --from-release --out dist/
"""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import io
import os
import re
import shutil
import tarfile
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import Optional

DIST_NAME = "nyzro-sdk"
DIST_NORM = "nyzro_sdk"
DEFAULT_REPO = "NyboTV/Nyzro"

PLATFORM_SPECS = {
    "win_amd64": {
        "lib_name": "nyzro_sdk.dll",
        "archive_tmpl": "Nyzro-SDK-v{ver}.zip",
        "required": True,
    },
    "manylinux2014_x86_64": {
        "lib_name": "libnyzro_sdk.so",
        "archive_tmpl": "Nyzro-{ver}-Linux-x64.tar.gz",
        "required": True,
    },
    "macosx_11_0_arm64": {
        "lib_name": "libnyzro_sdk.dylib",
        "archive_tmpl": "Nyzro-{ver}-macOS-arm64.tar.gz",
        "required": False,
    },
}


def download_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "nyzro-pypi-wheel-builder/1.0"})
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


def extract_named_file_from_archive(archive_path: Path, target_filename: str, dest_path: Path) -> Path:
    if archive_path.suffix == ".zip":
        with zipfile.ZipFile(archive_path, "r") as zf:
            matches = [n for n in zf.namelist() if Path(n).name == target_filename and not n.endswith("/")]
            if not matches:
                raise FileNotFoundError(f"{target_filename} not found inside {archive_path.name}")
            # Prefer bin/win-x64/nyzro_sdk.dll if multiple exist
            matches.sort(key=lambda n: (0 if "bin/" in n else 1, len(n)))
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(matches[0], "r") as src, dest_path.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            return dest_path

    with tarfile.open(archive_path, "r:gz") as tf:
        members = [m for m in tf.getmembers() if m.isfile() and Path(m.name).name == target_filename]
        if not members:
            raise FileNotFoundError(f"{target_filename} not found inside {archive_path.name}")
        members.sort(key=lambda m: len(m.name))
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        extracted = tf.extractfile(members[0])
        if extracted is None:
            raise RuntimeError(f"Could not read {members[0].name} from {archive_path.name}")
        with extracted, dest_path.open("wb") as dst:
            shutil.copyfileobj(extracted, dst)
        return dest_path


def fetch_release_binaries(repo: str, version: str, work_dir: Path) -> dict[str, Path]:
    base_url = f"https://github.com/{repo}/releases/download/v{version}"
    sums_url = f"{base_url}/SHA256SUMS.txt"
    print(f"Downloading {sums_url} ...")
    sums = parse_sha256sums(download_bytes(sums_url).decode("utf-8"))

    resolved: dict[str, Path] = {}
    for plat_tag, spec in PLATFORM_SPECS.items():
        archive_name = spec["archive_tmpl"].format(ver=version)
        expected_hash = sums.get(archive_name)
        if not expected_hash:
            if spec["required"]:
                raise RuntimeError(f"Required release archive {archive_name} missing in SHA256SUMS.txt")
            print(f"Optional archive {archive_name} not present in v{version} SHA256SUMS.txt; skipping {plat_tag}.")
            continue

        archive_url = f"{base_url}/{archive_name}"
        print(f"Downloading & verifying {archive_url} ...")
        data = download_bytes(archive_url)
        actual_hash = hashlib.sha256(data).hexdigest().lower()
        if actual_hash != expected_hash:
            raise RuntimeError(
                f"SHA-256 mismatch for {archive_name}: expected {expected_hash}, got {actual_hash}"
            )
        archive_path = work_dir / archive_name
        archive_path.write_bytes(data)

        lib_path = work_dir / plat_tag / spec["lib_name"]
        extract_named_file_from_archive(archive_path, spec["lib_name"], lib_path)
        resolved[plat_tag] = lib_path
        print(f"Verified & extracted {plat_tag}: {lib_path.name} ({lib_path.stat().st_size:,} bytes)")

    return resolved


def build_metadata(version: str, readme_text: str) -> bytes:
    headers = [
        "Metadata-Version: 2.1",
        f"Name: {DIST_NAME}",
        f"Version: {version}",
        "Summary: Zero-Disk Game VFS (.nzo), Binary Delta Patching (.nyzd), and AI/ML Model Streaming SDK",
        "Home-page: https://nyeo.eu/nyzro",
        "Author: Nyeo (Nico Eichhorn)",
        "Author-email: info@nyeo.eu",
        "License: Proprietary - See LICENSE_SDK_COMMERCIAL.md",
        "Project-URL: Homepage, https://nyeo.eu/nyzro",
        "Project-URL: Repository, https://github.com/NyboTV/Nyzro",
        "Project-URL: Documentation, https://github.com/NyboTV/Nyzro/blob/main/docs/SDK_AND_VFS.md",
        "Project-URL: Commercial Licensing, https://nyeo.eu/nyzro",
        "Keywords: nyzro,compression,vfs,delta-patch,game-dev,ai,ml,safetensors,streaming",
        "Classifier: Development Status :: 4 - Beta",
        "Classifier: Intended Audience :: Developers",
        "Classifier: License :: Other/Proprietary License",
        "Classifier: Operating System :: Microsoft :: Windows",
        "Classifier: Operating System :: POSIX :: Linux",
        "Classifier: Operating System :: MacOS",
        "Classifier: Programming Language :: Python :: 3",
        "Classifier: Programming Language :: Python :: 3.9",
        "Classifier: Programming Language :: Python :: 3.10",
        "Classifier: Programming Language :: Python :: 3.11",
        "Classifier: Programming Language :: Python :: 3.12",
        "Classifier: Programming Language :: Python :: 3.13",
        "Classifier: Programming Language :: Rust",
        "Classifier: Topic :: Games/Entertainment",
        "Classifier: Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Classifier: Topic :: System :: Archiving :: Compression",
        "Requires-Python: >=3.9",
        "Description-Content-Type: text/markdown",
        "",
        readme_text,
    ]
    return ("\n".join(headers)).encode("utf-8")


def build_wheel_file(
    *,
    repo_root: Path,
    version: str,
    plat_tag: str,
    native_lib_path: Path,
    out_dir: Path,
) -> Path:
    lib_name = PLATFORM_SPECS[plat_tag]["lib_name"]
    dist_info = f"{DIST_NORM}-{version}.dist-info"
    wheel_name = f"{DIST_NORM}-{version}-py3-none-{plat_tag}.whl"
    wheel_path = out_dir / wheel_name

    nyzro_sdk_py = repo_root / "nyzro-ffi" / "python" / "nyzro_sdk.py"
    nyzro_ml_py = repo_root / "nyzro-ffi" / "python" / "nyzro_ml.py"
    readme_md = repo_root / "nyzro-ffi" / "python" / "README.md"
    license_md = repo_root / "LICENSE_SDK_COMMERCIAL.md"
    notices_md = repo_root / "THIRD_PARTY_NOTICES.md"

    for req_file in (nyzro_sdk_py, nyzro_ml_py, readme_md, license_md, notices_md, native_lib_path):
        if not req_file.is_file():
            raise FileNotFoundError(f"Required wheel input missing: {req_file}")

    native_init = (
        f'"""Bundled native runtime library for nyzro-sdk ({version}, {plat_tag})."""\n\n'
        f'from pathlib import Path\n\n'
        f'__version__ = "{version}"\n'
        f'LIBRARY_NAME = "{lib_name}"\n\n'
        f'def get_bundled_library_path() -> Path:\n'
        f'    return Path(__file__).resolve().parent / LIBRARY_NAME\n'
    ).encode("utf-8")

    wheel_meta = (
        "Wheel-Version: 1.0\n"
        "Generator: nyzro-build-pypi-wheels (1.0)\n"
        "Root-Is-Purelib: false\n"
        f"Tag: py3-none-{plat_tag}\n"
    ).encode("utf-8")

    metadata_bytes = build_metadata(version, readme_md.read_text(encoding="utf-8"))

    entries: list[tuple[str, bytes, int]] = [
        ("nyzro_sdk.py", nyzro_sdk_py.read_bytes(), 0o644),
        ("nyzro_ml.py", nyzro_ml_py.read_bytes(), 0o644),
        ("nyzro_sdk_native/__init__.py", native_init, 0o644),
        (f"nyzro_sdk_native/{lib_name}", native_lib_path.read_bytes(), 0o755),
        (f"{dist_info}/METADATA", metadata_bytes, 0o644),
        (f"{dist_info}/WHEEL", wheel_meta, 0o644),
        (f"{dist_info}/licenses/LICENSE_SDK_COMMERCIAL.md", license_md.read_bytes(), 0o644),
        (f"{dist_info}/licenses/THIRD_PARTY_NOTICES.md", notices_md.read_bytes(), 0o644),
    ]

    out_dir.mkdir(parents=True, exist_ok=True)
    record_rows: list[list[str]] = []

    with zipfile.ZipFile(wheel_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for arcname, payload, mode in entries:
            zi = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = (mode & 0xFFFF) << 16
            zf.writestr(zi, payload)
            digest = base64.urlsafe_b64encode(hashlib.sha256(payload).digest()).rstrip(b"=").decode("ascii")
            record_rows.append([arcname, f"sha256={digest}", str(len(payload))])

        record_arcname = f"{dist_info}/RECORD"
        record_rows.append([record_arcname, "", ""])
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator="\n")
        writer.writerows(record_rows)
        rec_zi = zipfile.ZipInfo(record_arcname, date_time=(2026, 1, 1, 0, 0, 0))
        rec_zi.compress_type = zipfile.ZIP_DEFLATED
        rec_zi.external_attr = (0o644 & 0xFFFF) << 16
        zf.writestr(rec_zi, buf.getvalue().encode("utf-8"))

    print(f"Built wheel: {wheel_path} ({wheel_path.stat().st_size:,} bytes)")
    return wheel_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Build PEP-427 platform wheels for nyzro-sdk.")
    parser.add_argument("--version", required=True, help="Release version without leading v (e.g. 0.3.0)")
    parser.add_argument("--out", required=True, help="Output directory for generated .whl files")
    parser.add_argument("--from-release", action="store_true", help="Download & verify binaries from GitHub Release")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="GitHub repository owner/name")
    parser.add_argument("--win-dll", type=Path, help="Local path to nyzro_sdk.dll (win_amd64)")
    parser.add_argument("--linux-so", type=Path, help="Local path to libnyzro_sdk.so (manylinux2014_x86_64)")
    parser.add_argument("--macos-dylib", type=Path, help="Local path to libnyzro_sdk.dylib (macosx_11_0_arm64)")
    args = parser.parse_args()

    version = args.version.strip().lstrip("vV")
    repo_root = Path(__file__).resolve().parents[1]
    out_dir = Path(args.out).resolve()

    with tempfile.TemporaryDirectory(prefix="nyzro_pypi_build_") as tmp:
        work_dir = Path(tmp)
        binaries: dict[str, Path] = {}
        if args.from_release:
            binaries.update(fetch_release_binaries(args.repo, version, work_dir))
        if args.win_dll:
            binaries["win_amd64"] = args.win_dll.resolve()
        if args.linux_so:
            binaries["manylinux2014_x86_64"] = args.linux_so.resolve()
        if args.macos_dylib:
            binaries["macosx_11_0_arm64"] = args.macos_dylib.resolve()

        if not binaries:
            raise SystemExit("No native binaries supplied. Pass --from-release or --win-dll/--linux-so/--macos-dylib.")

        built: list[Path] = []
        for plat_tag, lib_path in sorted(binaries.items()):
            built.append(
                build_wheel_file(
                    repo_root=repo_root,
                    version=version,
                    plat_tag=plat_tag,
                    native_lib_path=lib_path,
                    out_dir=out_dir,
                )
            )
        print(f"Successfully built {len(built)} wheel(s) for nyzro-sdk {version}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
