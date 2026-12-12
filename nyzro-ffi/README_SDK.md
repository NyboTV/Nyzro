# Nyzro Developer & Game Engine SDK (`v0.1.12`)

> **Copyright (c) 2026 NYEO Digital - Inh. Nico Eichhorn. All Rights Reserved.**  
> **30-Day Free Local Trial:** Full hardware speed with **no license key required** for 30 days.  
> **Commercial Licensing (`Indie` / `Studio` / `Enterprise`):** `info@nyeo.eu` · <https://nyeo.eu>  
> **License Terms:** See [`LICENSE_SDK_COMMERCIAL.md`](../LICENSE_SDK_COMMERCIAL.md).

---

## Overview

The **Nyzro SDK** (`nyzro_sdk.dll` on Windows x64; portable CPU-only `--no-default-features` C-ABI target for Linux/SteamOS, macOS, and Android ARM64) exposes the `nyzro-core` Zero-Disk VFS, Binary Delta-Patching, and Lossless Codec engine over a panic-safe C-ABI with zero external runtime DLL dependencies:

- **Zero-Disk Game VFS (`NyzroArchiveMount`):** Lock-free positioned I/O (`seek_read` / `read_at`), single-flight solid stream decompression, byte-range streaming (`nyzro_vfs_read_range`, `nyzro_vfs_open_reader`), and O(1) directory listing (`nyzro_vfs_entry_path_at`, `nyzro_vfs_list_dir_json`).
- **Engine Integrations Included:**
  - **Unity (`unity/`):** Turnkey UPM package `com.nyeo.nyzro.vfs` with `Plugins/x86_64/nyzro_sdk.dll` + `.meta`, `NyzroVfsManager`, `NyzroAssetBundleLoader`, and Editor packer (`Tools -> Nyzro`).
  - **Godot 4 (`godot/`):** Drop-in `NyzroGodotVfs.cs` Node for Godot .NET + `nyzro.gdextension` / `NyzroGodotExtension.hpp` / `CMakeLists.txt` template for GDScript/C++.
  - **Unreal Engine 5 (`unreal/`):** `NyzroVfs.uplugin` + `NyzroVfs.Build.cs` + `NyzroUnrealVfs.h` (`TArray<uint8>` / gameplay-safe budget defaults).
  - **Ren'Py (`renpy/`):** Drop-in `nyzro_renpy.rpy` wrapping `nyzro_sdk.py` for `.nzo` mounts and serverless `.nyzd` patch application.
- **Gameplay GPU & Frame-Time Safety:** VFS mounts default to `useGpu = false` (giving games 100% GPU ownership) and expose live thread/throughput limits (`nyzro_vfs_set_budget_ex`, `nyzro_vfs_get_stats`).
- **`GameVfs` Fast-Seek Profile (`-p game-vfs` / `NYZRO_PROFILE_GAME_VFS = 3`):** `2 MiB` micro-solid blocks with folder locality and fast-decode `Zstd` / `Order-1 rANS` — **14.9–28.1% smaller than `LZ4 -9`** with **0.70–1.01 ms** mount latency and **1,055–2,603 MiB/s** cached 8-thread reads.
- **Serverless Binary Delta Patching (`.nyzd`):** `nyzro_create_delta_patch` and `nyzro_apply_delta_patch` reuse unchanged chunks by SHA-256 directly from `old.nzo` with atomic output and full verification (98.9–99.7% download savings).
- **Offline Ed25519 Commercial Licensing (`NYZLIC-1`):** Zero network calls, zero cloud DRM.

---

## Bundle Layout (`Nyzro-SDK-v0.1.12`)

```text
Nyzro-SDK-v0.1.12/
  bin/
    win-x64/nyzro_sdk.dll
    linux-x64/libnyzro_sdk.so
    macos-arm64/libnyzro_sdk.dylib
    android-arm64/libnyzro_sdk.so
    android-armv7/libnyzro_sdk.so
  lib/win-x64/nyzro_sdk.lib
  include/nyzro_sdk.h
  cpp/NyzroGameVfs.hpp
  csharp/NyzroSdk.cs
  python/nyzro_sdk.py
  cmake/NyzroSDKConfig.cmake
  unity/
    package.json, README.md, LICENSE_SDK_COMMERCIAL.md
    Plugins/
      x86_64/nyzro_sdk.dll (+ .meta)
      Linux/x86_64/libnyzro_sdk.so (+ .meta)
      macOS/libnyzro_sdk.dylib (+ .meta)
      Android/{arm64-v8a,armeabi-v7a}/libnyzro_sdk.so (+ .meta)
    Runtime/{NyzroSdk.cs, NyzroVfsManager.cs, NyzroAssetBundleLoader.cs, Nyzro.Vfs.Runtime.asmdef}
    Editor/{NyzroBuildPackerWindow.cs, Nyzro.Vfs.Editor.asmdef}
  godot/
    README.md, NyzroGodotVfs.cs, nyzro.gdextension, NyzroGodotExtension.hpp, CMakeLists.txt
  unreal/
    README.md, NyzroVfs.uplugin
    Source/NyzroVfs/{NyzroVfs.Build.cs, Public/NyzroUnrealVfs.h}
  renpy/
    README.md, nyzro_renpy.rpy
  examples/
    cpp_vfs_demo.cpp, csharp_unity_stream.cs, python_ml_vfs.py
  README_SDK.md
  LICENSE_SDK_COMMERCIAL.md
```

---

## Engine Support & Quick Start

| Engine / Language | Bundle Path | Platform Readiness | Notes |
|---|---|---|---|
| **Unity (2021.3+)** | `unity/` | **Prebuilt: Win64, Linux x64, macOS ARM64, Android ARM64/ARMv7** | UPM (`package.json`), IL2CPP-safe, `AssetBundle.LoadFromStreamAsync` |
| **Godot 4 (.NET & GDScript)** | `godot/` | **Prebuilt C# bindings across all 5 SDK binaries**; C++ GDExtension template for Win/Linux/macOS/Android | See [`godot/README.md`](./godot/README.md) |
| **Unreal Engine 5 (5.3+)** | `unreal/` | **Prebuilt Win64/Linux/Mac/Android binaries in `bin/`** + `.Build.cs` rules included | See [`unreal/README.md`](./unreal/README.md) |
| **Ren'Py** | `renpy/` | **Prebuilt Win64/Linux/macOS/Android shared libs in `bin/`** | Drop-in `nyzro_renpy.rpy` for `.nzo` + `.nyzd` patches |
| **C / C++17 / GameMaker / Custom** | `include/`, `cpp/`, `cmake/` | `find_package(NyzroSDK)` with Win/Linux/macOS/Android resolution | See `examples/cpp_vfs_demo.cpp` |
| **C# / .NET** | `csharp/NyzroSdk.cs` | Auto-loads `nyzro_sdk` across Windows/Linux/macOS | See `examples/csharp_unity_stream.cs` |
| **Python (ML / Pipelines)** | `python/nyzro_sdk.py` | Raw `io.RawIOBase` range streaming + safetensors/PyTorch helpers | See `examples/python_ml_vfs.py` |

### 1. Unity UPM Package (`unity/`)
1. Extract `Nyzro-SDK-v0.1.12.zip`.
2. In Unity: **Window -> Package Manager -> `+` -> Add package from disk...** -> pick `Nyzro-SDK-v0.1.12/unity/package.json`.
3. Pack assets with **Tools -> Nyzro -> Game VFS Packer & Delta Builder**, attach `NyzroVfsManager`, and stream with `NyzroAssetBundleLoader.LoadBundleAsync(mount, "bundles/level_01.bundle", out stream)`.

### 2. Godot 4 / Unreal Engine 5 / Ren'Py
* **Godot 4:** Copy `csharp/NyzroSdk.cs` + `godot/NyzroGodotVfs.cs` into your C# project (or build the GDExtension via `godot/CMakeLists.txt`). See `godot/README.md`.
* **Unreal Engine 5:** Copy `unreal/` to `Plugins/NyzroVfs/` and SDK headers/libs into `Plugins/NyzroVfs/ThirdParty/NyzroSDK/`. See `unreal/README.md`.
* **Ren'Py:** Drop `python/nyzro_sdk.py` + `renpy/nyzro_renpy.rpy` + `nyzro_sdk.dll` into `game/`. See `renpy/README.md`.

### 3. CMake (C / C++17 / Custom Engines)

```cmake
list(APPEND CMAKE_PREFIX_PATH "${CMAKE_CURRENT_SOURCE_DIR}/Nyzro-SDK-v0.1.12/cmake")
find_package(NyzroSDK REQUIRED)
target_link_libraries(my_game PRIVATE Nyzro::SDK)
```

```cpp
#include "NyzroGameVfs.hpp"

int main() {
    auto mount = nyzro::NyzroArchiveMount::mount("game_assets.nzo", "", false, 128);
    mount.set_gameplay_safe_budget(); // cap background decodes for zero frame hitches
    auto header = mount.read_range("levels/level01.pak", 0, 4096);
    return 0;
}
```

---

## Runtime Throttling & CPU-Only Mobile/Server Builds

* **FPS & Thermal Protection:** Call `nyzro_vfs_set_budget_ex(handle, max_concurrent_decodes, max_throughput_mb_s, allow_gpu, throttle_foreground_reads)` (or C++/C# `set_gameplay_safe_budget()` / `SetGameplaySafeBudget()` -> `2` decodes, `200 MiB/s`, `allowGpu = false`) whenever gameplay is active, and unlock (`set_unlimited_budget()`) during loading screens.
* **Lean Mobile / Server Builds (`--no-default-features`):** Compiling `nyzro-ffi` with `--no-default-features` disables the optional `gpu` (`wgpu`/Vulkan/DX12 shader) feature so Android (`arm64-v8a` / `armeabi-v7a`), Linux servers, and slim macOS binaries build without graphics runtime dependencies while keeping 100% bit-exact `.nzo` & `.nyzd` C-ABI compatibility.

---

## 30-Day Evaluation & Offline License Activation

1. **Download:** Grab `Nyzro-SDK-v0.1.12.zip` from [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/tag/v0.1.12) (or check *"Install Developer SDK"* in `Nyzro-Setup-0.1.12-x64.exe`).
2. **30-Day Trial Without a Key:** Local evaluation runs immediately at full hardware speed with zero cloud telemetry (`stderr` and `OutputDebugStringA` log one evaluation notice; JSON reports emit `"sdk_licensed": false`).
3. **Commercial Shipping (`info@nyeo.eu`):** Request an offline Ed25519 `NYZLIC-1` license (`Indie` / `Studio` / `Enterprise`). Activate offline via:
   - `nyzro_sdk_set_license_key("NYZLIC-1.<payload>.<sig>")`, **or**
   - `NYZRO_SDK_LICENSE_KEY` environment variable, **or**
   - `nyzro_sdk.lic` placed next to `nyzro_sdk.dll` / `libnyzro_sdk.so` / `libnyzro_sdk.dylib`.
