# Nyzro LuaJIT / LÖVE2D / Defold FFI Binding (`nyzro_ffi.lua`)

Zero-compile LuaJIT FFI binding targeting `nyzro_sdk.dll` / `libnyzro_sdk.so` / `libnyzro_sdk.dylib`.

## Quick Start in LÖVE2D
```lua
local nyzro = require("nyzro_ffi")
nyzro.load() -- loads nyzro_sdk from bin/ or game directory
local mount = nyzro.mount("assets.nzo", 128)
local raw = mount:read("textures/hero.png")
mount:close()
```
