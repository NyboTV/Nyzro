"""
Prepares a clean standalone staging directory for publishing the `nyzro-sdk`
Rust FFI wrapper crate to crates.io without ever exposing `.rs` or `.toml` files
in the public GitHub repository tree.

Usage:
  python scripts/prepare_crates_publish.py --version 0.3.0 --local --out /tmp/nyzro-crates
  python scripts/prepare_crates_publish.py --version 0.3.0 --from-release --out /tmp/nyzro-crates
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


def download_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "nyzro-crates-prep/1.0"})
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare nyzro-sdk Rust FFI wrapper crate for crates.io.")
    parser.add_argument("--version", required=True, help="Release version without leading v")
    parser.add_argument("--out", required=True, type=Path, help="Output staging directory")
    parser.add_argument("--local", action="store_true", help="Copy directly from local nyzro-ffi/rust/")
    parser.add_argument("--from-release", action="store_true", help="Extract from verified GitHub Release SDK ZIP")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="GitHub repository owner/name")
    args = parser.parse_args()

    version = args.version.strip().lstrip("vV")
    repo_root = Path(__file__).resolve().parents[1]
    out_dir = args.out.resolve()
    if out_dir.exists():
        shutil.rmtree(out_dir)
    crate_dir = out_dir / "crate"
    native_dir = out_dir / "native-lib"
    (crate_dir / "src").mkdir(parents=True, exist_ok=True)
    native_dir.mkdir(parents=True, exist_ok=True)

    if args.local:
        rust_src = repo_root / "nyzro-ffi" / "rust"
        for rel in ("Cargo.toml", "build.rs", "README.md", "src/lib.rs"):
            shutil.copy2(rust_src / rel, crate_dir / rel)
        shutil.copy2(repo_root / "LICENSE_SDK_COMMERCIAL.md", crate_dir / "LICENSE_SDK_COMMERCIAL.md")
        shutil.copy2(repo_root / "THIRD_PARTY_NOTICES.md", crate_dir / "THIRD_PARTY_NOTICES.md")
    elif args.from_release:
        base_url = f"https://github.com/{args.repo}/releases/download/v{version}"
        sums = parse_sha256sums(download_bytes(f"{base_url}/SHA256SUMS.txt").decode("utf-8"))

        sdk_name = f"Nyzro-SDK-v{version}.zip"
        sdk_expected = sums.get(sdk_name)
        if not sdk_expected:
            raise RuntimeError(f"{sdk_name} missing from SHA256SUMS.txt")
        sdk_bytes = download_bytes(f"{base_url}/{sdk_name}")
        if hashlib.sha256(sdk_bytes).hexdigest().lower() != sdk_expected:
            raise RuntimeError(f"SHA-256 mismatch for {sdk_name}")

        with tempfile.TemporaryDirectory(prefix="nyzro_crates_dl_") as tmp:
            tmp_path = Path(tmp)
            sdk_zip = tmp_path / sdk_name
            sdk_zip.write_bytes(sdk_bytes)
            with zipfile.ZipFile(sdk_zip, "r") as zf:
                prefix = f"Nyzro-SDK-v{version}/rust/"
                for name in zf.namelist():
                    if name.startswith(prefix) and not name.endswith("/"):
                        rel = name[len(prefix) :]
                        dst = crate_dir / rel
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        with zf.open(name, "r") as s, dst.open("wb") as d:
                            shutil.copyfileobj(s, d)

            shutil.copy2(repo_root / "LICENSE_SDK_COMMERCIAL.md", crate_dir / "LICENSE_SDK_COMMERCIAL.md")
            shutil.copy2(repo_root / "THIRD_PARTY_NOTICES.md", crate_dir / "THIRD_PARTY_NOTICES.md")

            linux_name = f"Nyzro-{version}-Linux-x64.tar.gz"
            linux_expected = sums.get(linux_name)
            if linux_expected:
                linux_bytes = download_bytes(f"{base_url}/{linux_name}")
                if hashlib.sha256(linux_bytes).hexdigest().lower() != linux_expected:
                    raise RuntimeError(f"SHA-256 mismatch for {linux_name}")
                linux_tgz = tmp_path / linux_name
                linux_tgz.write_bytes(linux_bytes)
                with tarfile.open(linux_tgz, "r:gz") as tf:
                    for m in tf.getmembers():
                        if m.isfile() and Path(m.name).name == "libnyzro_sdk.so":
                            f = tf.extractfile(m)
                            if f is not None:
                                with f, (native_dir / "libnyzro_sdk.so").open("wb") as dst:
                                    shutil.copyfileobj(f, dst)
                            break
    else:
        raise SystemExit("Pass either --local or --from-release.")

    cargo_toml = crate_dir / "Cargo.toml"
    txt = cargo_toml.read_text(encoding="utf-8")
    txt = re.sub(r'(?m)^version\s*=\s*"[^"]+"', f'version = "{version}"', txt)
    txt = re.sub(r'(?m)^publish\s*=\s*false\s*\r?\n?', '', txt)
    txt = re.sub(
        r'(?m)^license\s*=\s*"LicenseRef-[^"]+"',
        'license-file = "LICENSE_SDK_COMMERCIAL.md"',
        txt,
    )
    if "homepage =" not in txt:
        txt = txt.replace(
            'license-file = "LICENSE_SDK_COMMERCIAL.md"',
            'license-file = "LICENSE_SDK_COMMERCIAL.md"\n'
            'readme = "README.md"\n'
            'homepage = "https://nyeo.eu/nyzro"\n'
            'repository = "https://github.com/NyboTV/Nyzro"\n'
            'documentation = "https://github.com/NyboTV/Nyzro/blob/main/docs/SDK_AND_VFS.md"\n'
            'keywords = ["gamedev", "vfs", "compression", "delta-patch", "archive"]\n'
            'categories = ["game-development", "compression", "api-bindings"]',
        )
    cargo_toml.write_text(txt, encoding="utf-8")
    print(f"Prepared crates.io staging directory: {crate_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
