"""
Compiles `nyzro-ffi/android/NyzroSdk.java` (Java 8 bytecode) and packages a
standard Android AAR (`nyzro-android-<ver>.aar`) + sources JAR for GitHub Releases
and JitPack (`com.github.NyboTV:nyzro-android`).

Usage:
  python scripts/build_android_aar.py --version 0.3.0 --out dist-aar/
  python scripts/build_android_aar.py --version 0.3.0 --from-release --mvn-install --out dist-aar/
"""

from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Optional

DEFAULT_REPO = "NyboTV/Nyzro"

ANDROID_MANIFEST = """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="eu.nyeo.nyzro">
    <uses-sdk android:minSdkVersion="21" />
</manifest>
"""


def download_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "nyzro-android-aar-builder/1.0"})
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


def collect_android_jni_from_release(repo: str, version: str, work_dir: Path) -> dict[str, Path]:
    """Extracts any Android libnyzro_sdk.so binaries from Nyzro-SDK-vX.Y.Z.zip if present."""
    base_url = f"https://github.com/{repo}/releases/download/v{version}"
    sums = parse_sha256sums(download_bytes(f"{base_url}/SHA256SUMS.txt").decode("utf-8"))
    sdk_name = f"Nyzro-SDK-v{version}.zip"
    expected = sums.get(sdk_name)
    if not expected:
        return {}
    data = download_bytes(f"{base_url}/{sdk_name}")
    if hashlib.sha256(data).hexdigest().lower() != expected:
        raise RuntimeError(f"SHA-256 mismatch for {sdk_name}")

    sdk_zip = work_dir / sdk_name
    sdk_zip.write_bytes(data)
    jni_map: dict[str, Path] = {}
    with zipfile.ZipFile(sdk_zip, "r") as zf:
        for name in zf.namelist():
            if not name.endswith("libnyzro_sdk.so"):
                continue
            low = name.lower()
            abi: Optional[str] = None
            if "arm64-v8a" in low or "android-arm64" in low:
                abi = "arm64-v8a"
            elif "armeabi-v7a" in low or "android-armv7" in low:
                abi = "armeabi-v7a"
            if abi and abi not in jni_map:
                dst = work_dir / "jni" / abi / "libnyzro_sdk.so"
                dst.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(name, "r") as src, dst.open("wb") as out:
                    shutil.copyfileobj(src, out)
                jni_map[abi] = dst
    return jni_map


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Android AAR for Nyzro SDK (GitHub Releases & JitPack).")
    parser.add_argument("--version", required=True, help="Release version without leading v")
    parser.add_argument("--out", required=True, type=Path, help="Output directory")
    parser.add_argument("--from-release", action="store_true", help="Fetch Android JNI .so from GitHub Release if present")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="GitHub repository owner/name")
    parser.add_argument("--mvn-install", action="store_true", help="Install built AAR into local Maven repo (for JitPack)")
    args = parser.parse_args()

    version = args.version.strip().lstrip("vV")
    repo_root = Path(__file__).resolve().parents[1]
    android_dir = repo_root / "nyzro-ffi" / "android"
    java_src = android_dir / "NyzroSdk.java"
    kt_src = android_dir / "NyzroSdk.kt"
    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="nyzro_aar_build_") as tmp:
        work = Path(tmp)
        classes_dir = work / "classes"
        classes_dir.mkdir(parents=True, exist_ok=True)

        res = subprocess.run(
            ["javac", "--release", "8", "-Xlint:-options", "-d", str(classes_dir), str(java_src)],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"javac failed (exit {res.returncode}): {res.stderr or res.stdout}")

        classes_jar = work / "classes.jar"
        with zipfile.ZipFile(classes_jar, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as jf:
            jf.writestr("META-INF/MANIFEST.MF", "Manifest-Version: 1.0\nCreated-By: nyzro-build-android-aar\n")
            for cls in sorted(classes_dir.rglob("*.class")):
                jf.write(cls, arcname=cls.relative_to(classes_dir).as_posix())

        jni_libs: dict[str, Path] = {}
        if args.from_release:
            jni_libs = collect_android_jni_from_release(args.repo, version, work)

        aar_path = out_dir / f"nyzro-android-{version}.aar"
        with zipfile.ZipFile(aar_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as aar:
            aar.writestr("AndroidManifest.xml", ANDROID_MANIFEST.encode("utf-8"))
            aar.writestr("R.txt", b"")
            aar.write(classes_jar, arcname="classes.jar")
            aar.write(repo_root / "LICENSE_SDK_COMMERCIAL.md", arcname="META-INF/LICENSE_SDK_COMMERCIAL.md")
            aar.write(repo_root / "THIRD_PARTY_NOTICES.md", arcname="META-INF/THIRD_PARTY_NOTICES.md")
            for abi, so_path in sorted(jni_libs.items()):
                aar.write(so_path, arcname=f"jni/{abi}/libnyzro_sdk.so")

        sources_jar = out_dir / f"nyzro-android-{version}-sources.jar"
        with zipfile.ZipFile(sources_jar, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as sj:
            sj.write(java_src, arcname="eu/nyeo/nyzro/NyzroSdk.java")
            if kt_src.is_file():
                sj.write(kt_src, arcname="eu/nyeo/nyzro/NyzroSdk.kt")

    print(f"Built Android AAR: {aar_path} ({aar_path.stat().st_size:,} bytes, jni_abis={sorted(jni_libs.keys())})")

    if args.mvn_install:
        mvn_cmd = [
            "mvn",
            "install:install-file",
            f"-Dfile={aar_path}",
            f"-Dsources={sources_jar}",
            "-DgroupId=com.github.NyboTV",
            "-DartifactId=nyzro-android",
            f"-Dversion={version}",
            "-Dpackaging=aar",
            "-DgeneratePom=true",
        ]
        mres = subprocess.run(mvn_cmd, check=False)
        if mres.returncode != 0:
            raise SystemExit(mres.returncode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
