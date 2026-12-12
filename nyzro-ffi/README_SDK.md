# Nyzro Developer & Game Engine SDK (`v0.1.11`)

> **Copyright (c) 2026 NYEO Digital - Inh. Nico Eichhorn. All Rights Reserved.**  
> **30-Day Free Local Trial:** Full hardware speed with **no license key required** for 30 days.  
> **Commercial Licensing (`Indie` / `Studio` / `Enterprise`):** `info@nyeo.eu` · <https://nyeo.eu>  
> **License Terms:** See [`LICENSE_SDK_COMMERCIAL.md`](../LICENSE_SDK_COMMERCIAL.md).

---

## Overview

The **Nyzro SDK** (`nyzro_sdk.dll` on Windows x64; C-ABI ready for Linux/SteamOS & macOS builds on studio request) exposes the `nyzro-core` Zero-Disk VFS, Binary Delta-Patching, and Lossless Codec engine over a panic-safe C-ABI with zero external runtime DLL dependencies:

- **Zero-Disk Game VFS (`NyzroArchiveMount`):** Lock-free positioned I/O (`seek_read` / `read_at`), single-flight solid stream decompression, byte-range streaming (`nyzro_vfs_read_range`) for game bundles, textures, audio, and `.safetensors` weights, plus O(1) index/directory browsing (`nyzro_vfs_entry_path_at`, `nyzro_vfs_list_dir_json`).
- **Turnkey Unity UPM Package (`unity/`):** Drop-in `com.nyeo.nyzro.vfs` package with `NyzroVfsManager`, `NyzroAssetBundleLoader` (`AssetBundle.LoadFromStream`), and the `Tools -> Nyzro -> Game VFS Packer & Delta Builder` Editor window.
- **`GameVfs` Fast-Seek Profile (`-p game-vfs` / `NYZRO_PROFILE_GAME_VFS = 3`):** `2 MiB` micro-solid blocks with folder locality and fast-decode `Zstd` / `Order-1 rANS` / optional GPU-LZ+rANS — **14.9–28.1% smaller than `LZ4 -9` (and 24.2–42.8% smaller than `LZ4 -1`)** on deterministic reference corpora while delivering **0.70–1.01 ms** mount latency, **264.5–494.3 MiB/s** cold 1-thread decode, and **1,055.8–2,603.7 MiB/s** cached 8-thread reads (per-entry SHA-256 verified once on first decode).
- **Binary Delta Patching (`.nyzd` / `NYZD`):** `nyzro_create_delta_patch` and `nyzro_apply_delta_patch` reuse unchanged SHA-256 chunks directly from `old.nzo` with atomic output and full target SHA-256 verification.
- **Live Job Control (`NyzroJobControl`):** Thread-safe cancel, pause/resume, and dynamic resource throttling (`window_mb`, `max_ram_mb`, `threads`, `high_priority`).
- **In-Memory Buffer & AI Tensor Compression (`NYZB`):** Bit-exact compression for BF16/FP16/FP32 tensors and generic buffers.
- **Offline Ed25519 Commercial Licensing (`NYZLIC-1`):** 100% offline cryptographic verification with zero network calls or cloud DRM.

---

## Platform Availability

- **Windows x64 (`bin/win-x64/nyzro_sdk.dll`, `lib/win-x64/nyzro_sdk.lib`):** Prebuilt and verified in every `Nyzro-SDK-vX.Y.Z.zip` release bundle.
- **Linux x64 / SteamOS, macOS Apple Silicon & Consoles:** The C-ABI (`nyzro_sdk.h`) is architected cleanly without OS-specific public types; custom platform SDK builds are provided under studio/commercial evaluation or license agreements via `info@nyeo.eu`.

---

## Bundle Layout (`Nyzro-SDK-v0.1.11`)

```text
Nyzro-SDK-v0.1.11/
  bin/win-x64/nyzro_sdk.dll
  lib/win-x64/nyzro_sdk.lib
  include/nyzro_sdk.h
  cpp/NyzroGameVfs.hpp
  csharp/NyzroSdk.cs
  python/nyzro_sdk.py
  cmake/NyzroSDKConfig.cmake
  unity/
    package.json
    README.md
    Plugins/x86_64/nyzro_sdk.dll
    Runtime/{NyzroSdk.cs, NyzroVfsManager.cs, NyzroAssetBundleLoader.cs, Nyzro.Vfs.Runtime.asmdef}
    Editor/{NyzroBuildPackerWindow.cs, Nyzro.Vfs.Editor.asmdef}
  examples/
    cpp_vfs_demo.cpp
    csharp_unity_stream.cs
    python_ml_vfs.py
  README_SDK.md
  LICENSE_SDK_COMMERCIAL.md
```

---

## Quick Start

### 1. Unity UPM Package (`unity/`)
1. Extract `Nyzro-SDK-v0.1.11.zip`.
2. In Unity: **Window -> Package Manager -> `+` -> Add package from disk...** -> pick `Nyzro-SDK-v0.1.11/unity/package.json`.
3. Pack your assets with **Tools -> Nyzro -> Game VFS Packer & Delta Builder**, add `NyzroVfsManager`, and stream directly with `NyzroAssetBundleLoader.LoadBundle(mount, "bundles/level_01.bundle")`.

### 2. CMake (C / C++17 / Unreal Engine)

```cmake
list(APPEND CMAKE_PREFIX_PATH "${CMAKE_CURRENT_SOURCE_DIR}/Nyzro-SDK-v0.1.11/cmake")
find_package(NyzroSDK REQUIRED)
target_link_libraries(my_game PRIVATE Nyzro::SDK)

# Copy nyzro_sdk.dll next to your executable automatically on Windows:
add_custom_command(TARGET my_game POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_if_different
        $<TARGET_FILE:Nyzro::SDK> $<TARGET_FILE_DIR:my_game>
)
```

```cpp
#include "NyzroGameVfs.hpp"

int main() {
    // Optional during 30-day local evaluation; required when shipping commercially:
    // nyzro::NyzroLicense::set_license_key("NYZLIC-1.<payload>.<sig>");
    auto mount = nyzro::NyzroArchiveMount::mount("game_assets.nzo", "", false, 128);
    auto header = mount.read_range("levels/level01.pak", 0, 4096);
    return 0;
}
```

### 3. Standalone C# / .NET (`NyzroSdk.cs`)

```csharp
using Nyeo.Nyzro;

using var mount = NyzroArchiveMount.Mount("assets.nzo", cacheMb: 128);
using var stream = mount.OpenStream("bundles/world_01.bundle");
```

### 4. Python (PyTorch / Safetensors / Build Pipelines)

```python
from nyzro_sdk import NyzroSDK

sdk = NyzroSDK()
with sdk.mount("model_weights.nzo", cache_mb=256) as m:
    with m.open_stream("model.safetensors") as f:
        header = f.read(8)
```

---

## Distribution, 30-Day Evaluation & Offline License Activation

1. **Download:** Grab `Nyzro-SDK-v0.1.11.zip` directly from [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/tag/v0.1.11) (or select *"Install Developer SDK (C / C++ / C# / Python & Game VFS)"* in `Nyzro-Setup-0.1.11-x64.exe`).
2. **30-Day Trial Without a Key:** Unlicensed local development runs immediately at full hardware speed with zero cloud phone-home (`stderr` and `OutputDebugStringA` log one evaluation notice; JSON reports emit `"sdk_licensed": false`).
3. **Commercial Distribution (`info@nyeo.eu`):** Email **`info@nyeo.eu`** with your project/company name and target tier (`Indie`, `Studio`, or `Enterprise`) to receive a signed offline Ed25519 `NYZLIC-1` token. Activate offline with zero log banners via:
   - `nyzro_sdk_set_license_key("NYZLIC-1.<payload>.<sig>")`, **or**
   - the `NYZRO_SDK_LICENSE_KEY` environment variable, **or**
   - placing `nyzro_sdk.lic` next to `nyzro_sdk.dll`.
