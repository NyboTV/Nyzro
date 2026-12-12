# Nyzro GameMaker Extension (`nyzro_gm_bridge` + GML)

GameMaker's native extension ABI only passes `double` and `const char*` (and pointer handles as `double` or hex strings). `nyzro_gm_bridge.c` bridges cleanly between GameMaker (`2022+` / `2024+`) and `nyzro_sdk.dll` / `libnyzro_sdk.so` / `libnyzro_sdk.dylib`.

## Build Glue DLL / SO
Compile `nyzro_gm_bridge.c` alongside `include/nyzro_sdk.h` and link `nyzro_sdk`:
```bash
# Windows (MSVC / MinGW)
gcc -shared -O2 -I../include nyzro_gm_bridge.c -L../lib/win-x64 -lnyzro_sdk -o nyzro_gm_bridge.dll

# Linux x64
gcc -shared -fPIC -O2 -I../include nyzro_gm_bridge.c -L../bin/linux-x64 -lnyzro_sdk -Wl,-rpath,'$ORIGIN' -o libnyzro_gm_bridge.so
```

## Quick GML Usage (`nyzro_gml.gml`)
```gml
nyzro_gm_set_license(""); // optional 30-day free local evaluation
var m = nyzro_gm_mount("datafiles/game_assets.nzo", 128);
var json_files = nyzro_gm_list_dir(m, "");
var size = nyzro_gm_entry_size(m, "levels/stage01.json");
var dst = buffer_create(max(1, size), buffer_fixed, 1);
nyzro_gm_read_entry(m, "levels/stage01.json", buffer_get_address(dst), size);

// Auto-Updater (online JSON/HTTPS manifest or offline .nyzd)
var plan = nyzro_gm_updater_check("{\"manifest_source\":\"https://example.com/update.json\",\"current_version\":\"1.0.0\"}");
```
