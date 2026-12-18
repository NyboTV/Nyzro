# Nyzro Game VFS & Delta Patch SDK — Defold Library

Zero-Disk `.nzo` asset streaming and 99%+ smaller `.nyzd` binary delta patching for **Defold** (`LuaJIT FFI` + C-ABI headers).

## Installation (`game.project`)

Add the permanent latest-release ZIP dependency to your `game.project` under `[project]` -> `dependencies`:

```ini
https://github.com/NyboTV/Nyzro/releases/latest/download/Nyzro-Defold.zip
```

Then choose **Project -> Fetch Libraries** inside the Defold Editor.

## Quickstart (LuaJIT FFI)

```lua
local nyzro = require("nyzro.nyzro")
local mount = nyzro.mount("assets.nzo", 128)
local raw = mount:read("levels/level01.json")
```

## Licensing

- Free for 30-day evaluation and hobby projects under 50,000 EUR annual revenue.
- Commercial offline keys (`NYZLIC-2`): https://nyeo.eu/nyzro
- Full terms: see [`../../LICENSE_SDK_COMMERCIAL.md`](../../LICENSE_SDK_COMMERCIAL.md).
