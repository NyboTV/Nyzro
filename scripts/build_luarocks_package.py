"""
Generates a LuaRocks rockspec (`nyzro-<ver>-1.rockspec`) for publishing the
LuaJIT / LÖVE (Love2D) binding (`nyzro-ffi/lua/nyzro_ffi.lua`) to luarocks.org.

Usage:
  python scripts/build_luarocks_package.py --version 0.3.0 --out dist-lua/
"""

from __future__ import annotations

import argparse
from pathlib import Path

DEFAULT_REPO = "NyboTV/Nyzro"


def render_rockspec(version: str, repo: str) -> str:
    repo_name = repo.split("/")[-1]
    return f"""rockspec_format = "3.0"
package = "nyzro"
version = "{version}-1"

source = {{
   url = "https://github.com/{repo}/archive/refs/tags/v{version}.tar.gz",
   dir = "{repo_name}-{version}"
}}

description = {{
   summary = "Zero-Disk Game VFS (.nzo) and Binary Delta Patching (.nyzd) LuaJIT FFI binding for LÖVE (Love2D) and Lua engines",
   detailed = [[
Nyzro provides a pure-Rust lossless Zero-Disk Virtual File System (.nzo) and
99%+ smaller binary delta patching (.nyzd) via LuaJIT FFI.
Free for 30-day evaluation and hobby projects under 50,000 EUR annual revenue.
Commercial offline keys (NYZLIC-2): https://nyeo.eu/nyzro
   ]],
   homepage = "https://nyeo.eu/nyzro",
   license = "Proprietary (see LICENSE_SDK_COMMERCIAL.md)",
   issues_url = "https://github.com/{repo}/issues",
   labels = {{ "gamedev", "love2d", "vfs", "compression", "delta-patch" }}
}}

dependencies = {{
   "lua >= 5.1"
}}

build = {{
   type = "builtin",
   modules = {{
      nyzro = "nyzro-ffi/lua/nyzro_ffi.lua"
   }}
}}
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate LuaRocks rockspec for nyzro.")
    parser.add_argument("--version", required=True, help="Release version without leading v")
    parser.add_argument("--out", required=True, type=Path, help="Output directory")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="GitHub repository owner/name")
    args = parser.parse_args()

    version = args.version.strip().lstrip("vV")
    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    rockspec_path = out_dir / f"nyzro-{version}-1.rockspec"
    rockspec_path.write_text(render_rockspec(version, args.repo), encoding="utf-8")
    print(f"Generated LuaRocks rockspec: {rockspec_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
