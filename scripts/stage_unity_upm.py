"""
Stages a complete, ready-to-import Unity Package Manager (UPM) root directory
with deterministic UUIDv5 `.meta` files and native `Plugins/` shared libraries.

Used by `.github/workflows/publish-unity-upm.yml` to push the `upm` orphan branch
so Unity projects can install via:
  https://github.com/NyboTV/Nyzro.git#upm

Usage:
  python scripts/stage_unity_upm.py --version 0.3.0 --win-dll target/release/nyzro_sdk.dll --out dist-upm/
  python scripts/stage_unity_upm.py --version 0.3.0 --from-release --out dist-upm/
"""

from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import tarfile
import tempfile
import urllib.request
import uuid
import zipfile
from pathlib import Path
from typing import Optional

DEFAULT_REPO = "NyboTV/Nyzro"

UNITY_STATIC_FILES = (
    "package.json",
    "README.md",
    "LICENSE_SDK_COMMERCIAL.md",
    "THIRD_PARTY_NOTICES.md",
    "Runtime/Nyzro.Vfs.Runtime.asmdef",
    "Runtime/NyzroSdk.cs",
    "Runtime/NyzroVfsManager.cs",
    "Runtime/NyzroAssetBundleLoader.cs",
    "Runtime/NyzroAutoUpdater.cs",
    "Runtime/NyzroMlRuntime.cs",
    "Runtime/link.xml",
    "Runtime/Addressables/Nyzro.Vfs.Addressables.asmdef",
    "Runtime/Addressables/NyzroAddressablesResourceProvider.cs",
    "Editor/Nyzro.Vfs.Editor.asmdef",
    "Editor/NyzroBuildPackerWindow.cs",
)


def unity_guid(key: str) -> str:
    return uuid.uuid5(uuid.NAMESPACE_URL, f"https://nyeo.eu/nyzro/unity/{key}").hex


def render_folder_meta(guid: str) -> str:
    return (
        f"fileFormatVersion: 2\nguid: {guid}\nfolderAsset: yes\n"
        "DefaultImporter:\n  externalObjects: {}\n  userData: \n"
        "  assetBundleName: \n  assetBundleVariant: \n"
    )


def render_file_meta(rel_path: str, guid: str) -> str:
    if rel_path.endswith(".cs"):
        return (
            f"fileFormatVersion: 2\nguid: {guid}\nMonoImporter:\n"
            "  externalObjects: {}\n  serializedVersion: 2\n  defaultReferences: []\n"
            "  executionOrder: 0\n  icon: {instanceID: 0}\n  userData: \n"
            "  assetBundleName: \n  assetBundleVariant: \n"
        )
    if rel_path.endswith(".asmdef"):
        return (
            f"fileFormatVersion: 2\nguid: {guid}\nAssemblyDefinitionImporter:\n"
            "  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
        )
    return (
        f"fileFormatVersion: 2\nguid: {guid}\nTextScriptImporter:\n"
        "  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n"
    )


def render_plugin_meta(guid: str, platform_entries: list[tuple[tuple[str, str], dict[str, str]]]) -> str:
    lines = [
        "fileFormatVersion: 2",
        f"guid: {guid}",
        "PluginImporter:",
        "  externalObjects: {}",
        "  serializedVersion: 2",
        "  iconMap: {}",
        "  executionOrder: {}",
        "  defineConstraints: []",
        "  isPreloaded: 0",
        "  isOverridable: 0",
        "  isExplicitlyReferenced: 0",
        "  validateReferences: 1",
        "  platformData:",
    ]
    for (first_k, first_v), settings in platform_entries:
        lines.append("  - first:")
        lines.append(f"      {first_k}: {first_v}")
        lines.append("    enabled: 1")
        lines.append("    settings:")
        for sk, sv in settings.items():
            lines.append(f"      {sk}: {sv}")
    lines.extend(["  userData: ", "  assetBundleName: ", "  assetBundleVariant: "])
    return "\n".join(lines) + "\n"


def download_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "nyzro-unity-upm-stager/1.0"})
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Stage Unity UPM package tree with native plugins and .meta files.")
    parser.add_argument("--version", required=True, help="Release version without leading v")
    parser.add_argument("--out", required=True, type=Path, help="Output UPM directory")
    parser.add_argument("--from-release", action="store_true", help="Download & SHA-256 verify binaries from GitHub Release")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="GitHub repository owner/name")
    parser.add_argument("--win-dll", type=Path, help="Local path to nyzro_sdk.dll")
    parser.add_argument("--linux-so", type=Path, help="Local path to libnyzro_sdk.so")
    parser.add_argument("--macos-dylib", type=Path, help="Local path to libnyzro_sdk.dylib")
    args = parser.parse_args()

    version = args.version.strip().lstrip("vV")
    repo_root = Path(__file__).resolve().parents[1]
    unity_src = repo_root / "nyzro-ffi" / "unity"
    out_dir = args.out.resolve()
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for rel in UNITY_STATIC_FILES:
        src = unity_src / rel
        if not src.is_file():
            raise FileNotFoundError(f"Missing Unity UPM file: {src}")
        dst = out_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if rel == "package.json":
            txt = src.read_text(encoding="utf-8")
            txt = re.sub(r'(^\s*"version":\s*")([^"]+)(")', rf'\g<1>{version}\g<3>', txt, flags=re.MULTILINE)
            dst.write_text(txt, encoding="utf-8")
        else:
            shutil.copy2(src, dst)
        (out_dir / f"{rel}.meta").write_text(render_file_meta(rel, unity_guid(f"file/{rel}")), encoding="utf-8")

    # Also provide standard Unity "Third-Party Notices.txt"
    shutil.copy2(repo_root / "THIRD_PARTY_NOTICES.md", out_dir / "Third-Party Notices.txt")
    (out_dir / "Third-Party Notices.txt.meta").write_text(
        render_file_meta("Third-Party Notices.txt", unity_guid("file/Third-Party Notices.txt")),
        encoding="utf-8",
    )

    folders: set[str] = {"Runtime", "Runtime/Addressables", "Editor", "Plugins"}

    with tempfile.TemporaryDirectory(prefix="nyzro_upm_stage_") as tmp:
        work = Path(tmp)
        win_dll: Optional[Path] = args.win_dll.resolve() if args.win_dll else None
        linux_so: Optional[Path] = args.linux_so.resolve() if args.linux_so else None
        macos_dylib: Optional[Path] = args.macos_dylib.resolve() if args.macos_dylib else None

        if args.from_release:
            base_url = f"https://github.com/{args.repo}/releases/download/v{version}"
            sums = parse_sha256sums(download_bytes(f"{base_url}/SHA256SUMS.txt").decode("utf-8"))
            specs = (
                ("win", f"Nyzro-SDK-v{version}.zip", "nyzro_sdk.dll", True),
                ("linux", f"Nyzro-{version}-Linux-x64.tar.gz", "libnyzro_sdk.so", True),
                ("macos", f"Nyzro-{version}-macOS-arm64.tar.gz", "libnyzro_sdk.dylib", False),
            )
            for key, arc_name, lib_name, required in specs:
                expected = sums.get(arc_name)
                if not expected:
                    if required:
                        raise RuntimeError(f"Required release archive {arc_name} missing in SHA256SUMS.txt")
                    continue
                data = download_bytes(f"{base_url}/{arc_name}")
                actual = hashlib.sha256(data).hexdigest().lower()
                if actual != expected:
                    raise RuntimeError(f"SHA-256 mismatch for {arc_name}: expected {expected}, got {actual}")
                arc = work / arc_name
                arc.write_bytes(data)
                extracted = work / lib_name
                extract_named_file(arc, lib_name, extracted)
                if key == "win" and win_dll is None:
                    win_dll = extracted
                elif key == "linux" and linux_so is None:
                    linux_so = extracted
                elif key == "macos" and macos_dylib is None:
                    macos_dylib = extracted

        plugin_specs = [
            (
                win_dll,
                ["Plugins/x86_64"],
                "Plugins/x86_64/nyzro_sdk.dll",
                [
                    (("Editor", "Editor"), {"CPU": "x86_64", "DefaultValueInitialized": "true", "OS": "Windows"}),
                    (("Standalone", "Win64"), {"CPU": "x86_64"}),
                ],
            ),
            (
                linux_so,
                ["Plugins/Linux", "Plugins/Linux/x86_64"],
                "Plugins/Linux/x86_64/libnyzro_sdk.so",
                [
                    (("Editor", "Editor"), {"CPU": "x86_64", "DefaultValueInitialized": "true", "OS": "Linux"}),
                    (("Standalone", "Linux64"), {"CPU": "x86_64"}),
                ],
            ),
            (
                macos_dylib,
                ["Plugins/macOS"],
                "Plugins/macOS/libnyzro_sdk.dylib",
                [
                    (("Editor", "Editor"), {"CPU": "ARM64", "DefaultValueInitialized": "true", "OS": "OSX"}),
                    (("Standalone", "OSXUniversal"), {"CPU": "ARM64"}),
                ],
            ),
        ]

        staged_bins = 0
        for src_bin, extra_folders, rel_dst, plat_data in plugin_specs:
            if src_bin is None or not src_bin.is_file():
                continue
            for f in extra_folders:
                folders.add(f)
            dst_bin = out_dir / rel_dst
            dst_bin.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_bin, dst_bin)
            (out_dir / f"{rel_dst}.meta").write_text(
                render_plugin_meta(unity_guid(f"file/{rel_dst}"), plat_data),
                encoding="utf-8",
            )
            staged_bins += 1

    if staged_bins == 0:
        raise SystemExit("No native plugin binaries staged. Pass --from-release or --win-dll/--linux-so.")

    for folder in sorted(folders):
        (out_dir / folder).mkdir(parents=True, exist_ok=True)
        (out_dir / f"{folder}.meta").write_text(render_folder_meta(unity_guid(f"folder/{folder}")), encoding="utf-8")

    print(f"Staged Unity UPM package v{version} ({staged_bins} native plugin(s)) -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
