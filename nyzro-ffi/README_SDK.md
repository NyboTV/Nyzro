# Nyzro Developer & Game Engine SDK (`v0.1.1`)

> **Copyright (c) 2026 NYEO Digital - Inh. Nico Eichhorn. All Rights Reserved.**  
> **Commercial Licensing (`Indie` / `Studio` / `Enterprise`):** `info@nyeo.eu` · <https://nyeo.eu>  
> **License Terms:** See [`LICENSE_SDK_COMMERCIAL.md`](LICENSE_SDK_COMMERCIAL.md).

---

## Overview

The **Nyzro SDK** (`nyzro_sdk.dll` on Windows / `libnyzro_sdk.so` on Linux & SteamOS / `libnyzro_sdk.dylib` on macOS) exposes the full `nyzro-core` engine over a panic-safe C-ABI with zero external runtime DLL dependencies:

- **Zero-Disk Game VFS (`NyzroArchiveMount`):** Lock-free positioned I/O (`seek_read` / `read_at`), single-flight solid stream decompression, byte-range streaming (`nyzro_vfs_read_range`) for multi-GB/TB assets and `.safetensors` weights, O(1) index/directory browsing (`nyzro_vfs_entry_path_at`, `nyzro_vfs_list_dir_json`).
- **`GameVfs` Fast-Seek Profile (`-p game-vfs` / `NYZRO_PROFILE_GAME_VFS = 3`):** `2 MiB` micro-solid blocks with folder locality and fast-decode `Zstd` / 4-way SIMD `Order-1 Context-rANS + RLE0` (`7.49 ms` mount, `235.7 MB/s` cold single-thread read, and `1,256.6 MB/s` warm 8-thread concurrent read throughput on Silesia).
- **Binary Delta Patching (`.nyzd` / `NYZD`):** `nyzro_create_delta_patch` and `nyzro_apply_delta_patch` reuse unchanged SHA-256 chunks directly from `old.nzo` with atomic write and full target SHA-256 verification.
- **Live Job Control (`NyzroJobControl`):** Thread-safe cancel, pause/resume, and dynamic resource throttling (`window_mb`, `max_ram_mb`, `threads`, `high_priority`).
- **In-Memory Buffer & AI Tensor Compression (`NYZB`):** GPU-accelerated (`wgpu` Vulkan/DX12) and bit-exact CPU compression for BF16/FP16/FP32 tensors and generic buffers.
- **Offline Ed25519 Commercial Licensing (`NYZLIC-1`):** 100% offline cryptographic verification with zero network calls.

---

## Bundle Layout

```text
Nyzro-SDK-v0.1.1/
  bin/win-x64/nyzro_sdk.dll
  lib/win-x64/nyzro_sdk.lib
  include/nyzro_sdk.h
  cpp/NyzroGameVfs.hpp
  csharp/NyzroSdk.cs
  python/nyzro_sdk.py
  cmake/NyzroSDKConfig.cmake
  examples/
    cpp_vfs_demo.cpp
    csharp_unity_stream.cs
    python_ml_vfs.py
  README_SDK.md
  LICENSE_SDK_COMMERCIAL.md
```

---

## Quick Start

### 1. CMake (C / C++17 / Unreal Engine)

```cmake
list(APPEND CMAKE_PREFIX_PATH "${CMAKE_CURRENT_SOURCE_DIR}/Nyzro-SDK-v0.1.1/cmake")
find_package(NyzroSDK REQUIRED)
target_link_libraries(my_game PRIVATE Nyzro::SDK)
```

```cpp
#include "NyzroGameVfs.hpp"

int main() {
    nyzro::NyzroLicense::set_license_key("NYZLIC-1.<payload>.<sig>"); // optional in local dev
    auto mount = nyzro::NyzroArchiveMount::mount("game_assets.nzo", "", true, 128);
    auto header = mount.read_range("levels/level01.pak", 0, 4096);
    return 0;
}
```

### 2. C# / .NET (Unity & Godot .NET)

Drop `nyzro_sdk.dll` into `Plugins/x86_64/` (Unity) or next to your executable (Godot/.NET), include `csharp/NyzroSdk.cs`, and stream directly via `System.IO.Stream`:

```csharp
using Nyeo.Nyzro;

NyzroLicense.SetLicenseKey(Environment.GetEnvironmentVariable("NYZRO_SDK_LICENSE_KEY"));
using var mount = NyzroArchiveMount.Mount("assets.nzo", cacheMb: 128);
using var stream = mount.OpenStream("bundles/world_01.bundle");
// Pass `stream` directly to AssetBundle.LoadFromStream(stream) or audio/video decoders.
```

### 3. Python (PyTorch / Safetensors / Build Pipelines)

```python
from nyzro_sdk import NyzroSDK

sdk = NyzroSDK()
with sdk.mount("model_weights.nzo", cache_mb=256) as m:
    with m.open_stream("model.safetensors") as f:
        header = f.read(8)
```

---

## Offline Commercial License Activation

Unlicensed evaluation builds run at full hardware speed for local testing and emit a single evaluation notice on `stderr` (and `OutputDebugStringA` on Windows) plus `"sdk_licensed": false` in JSON reports.

To activate a Commercial SDK License (`Indie`, `Studio`, or `Enterprise`) offline with zero log banners:

1. Call `nyzro_sdk_set_license_key("NYZLIC-1.<payload>.<sig>")` before your first SDK operation, **or**
2. Set the `NYZRO_SDK_LICENSE_KEY` environment variable, **or**
3. Place `nyzro_sdk.lic` containing the `NYZLIC-1...` token next to `nyzro_sdk.dll` / `libnyzro_sdk.so`.

Contact **`info@nyeo.eu`** to obtain a commercial license key.
