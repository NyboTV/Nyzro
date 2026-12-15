# Nyzro Developer & Game Engine SDK

> **Copyright (c) 2026 Nyeo. All Rights Reserved.**  
> **30-Day Free Local Trial:** Full hardware speed with **no license key required** for 30 days.  
> **Commercial Licensing (`Indie` / `Studio` / `Enterprise`):** `info@nyeo.eu` · <https://nyeo.eu>  
> **License Terms:** See [`LICENSE_SDK_COMMERCIAL.md`](../LICENSE_SDK_COMMERCIAL.md).

---

## SDK Verification & Benchmark Status (`v0.2.4`)

> **Transparency first:** Every row below explicitly shows which integrations were **live-verified on real hardware** (`Windows 11 x64`, `i7-13700F`, `RTX 4060`, `v0.2.4` release binaries on a `95.66 MiB -> 19.11 MiB` `game-vfs` pack with a `39.4 KiB` `.nyzd` delta patch, unless noted otherwise) and which ones are **CI-only or still untested**.

| SDK Integration / Engine | Bundle Path | Status | Measured Results / Notes (`v0.2.4`) |
|---|---|---|---|
| **Unity 6 (`6000.0.85f2`) UPM** | `unity/` | **Verified (Live 3D URP Build)** | Full build `1,184.49 -> 744.73 MiB` (`-37.13%`), **`16 ms`** live mount+load, `0.73 ms` median VFS mount, `1,686.9 MiB/s` cached 8T, `66.3 KiB` `.nyzd` patch (`99.99%` saved) |
| **Godot 4 .NET (`4.8-stable` C#)** | `godot/NyzroGodotVfs.cs` | **Verified (Live Runtime)** | **`0.16 ms`** mount, `508.6 MiB/s` cold, **`5,753.2 MiB/s`** cached, `1.71 s` `.nyzd` delta patch + remount, `100%` SHA-256 |
| **Ren'Py (`8.3.7`)** | `renpy/nyzro_renpy.rpy` | **Verified (Live Runtime)** | Lint + live `renpy.loader.load_core()` hook passed, **`0.26 ms`** mount, `419.8 MiB/s` cold, **`1,559.9 MiB/s`** cached, `1.61 s` `.nyzd` patch + remount, `100%` SHA-256 |
| **LÖVE2D (`11.5`) / LuaJIT FFI** | `lua/nyzro_ffi.lua` | **Verified (Live Runtime)** | **`0.22 ms`** mount, `499.1 MiB/s` cold, **`3,213.2 MiB/s`** cached, `1.83 s` Ed25519-signed HTTP `.nyzd` update, `100%` SHA-256 |
| **C / C++17 & `GameUpdater.exe`** | `include/`, `cpp/`, `examples/` | **Verified (MinGW `g++ -O2`)** | **`0.19 ms`** mount, `553.9 MiB/s` cold, **`4,265.5 MiB/s`** cached, `cpp_vfs_demo` + `GameUpdater.exe` signed HTTP update `2.05 s`, `100%` SHA-256 |
| **C# / .NET (`8.0` / `10.0`)** | `csharp/NyzroSdk.cs` | **Verified (`.NET 8.0.428`)** | **`0.21 ms`** mount, `542.2 MiB/s` cold, **`7,077.0 MiB/s`** cached, `NyzroEntryStream` + signed HTTP update `1.82 s`, `100%` SHA-256 |
| **Python (`3.12`) VFS & AI ML** | `python/nyzro_sdk.py`, `nyzro_ml.py` | **Verified (`test_python_sdk` + `test_ml_sdk`)** | **`0.21 ms`** mount, `461.6 MiB/s` cold, **`1,704.4 MiB/s`** cached, `nyzro_updater_cli.py` `1.91 s`; RTX 4060 ML FFI `100%` bit-exact (`214.88 GB/s` GEMV) |
| **Node.js / TS / Electron** | `nodejs/nyzro_sdk.mjs` | **Verified (Node `v23.11.1` + `koffi`)** | **`0.25 ms`** mount, `563.1 MiB/s` cold, **`6,388.4 MiB/s`** cached, `1.94 s` signed HTTP `.nyzd` update, `100%` SHA-256 *(RPG Maker MZ IDE plugin runtime untested)* |
| **Safe Rust (`nyzro-sdk` crate)** | `rust/` | **Verified (`cargo --release`)** | **`0.18 ms`** mount, `774.0 MiB/s` cold, **`6,358.8 MiB/s`** cached, signed updater check passed |
| **Go (`1.27.5` `cgo`)** | `go/nyzro.go` | **Verified (`go test` + MinGW `gcc`)** | **`< 0.52 ms`** mount, `754.9 MiB/s` cold, **`8,075.3 MiB/s`** cached, signed updater check passed, `100%` SHA-256 |
| **Free Standalone Unpacker** | `nyzro-unpack/` | **Verified (Win64 + Linux CI)** | `nyzro-unpack` up to **`867.5 MiB/s`** (`silesia`), `64 KiB` FEC wipe healed in **`1.79 s`**, `nyzro_unpack.dll` (`7` exports) verified |
| **GameMaker (`nyzro_gm_bridge.c`)** | `gamemaker/` | **Partial (C-Bridge Verified; GML IDE Untested)** | `nyzro_gm_bridge.dll` compiled & tested live via GameMaker `double`/ptr ABI (`0.20 ms` mount, `588.5 MiB/s` cold, `100%` SHA-256); GameMaker IDE/GML runtime untested |
| **Godot 4 GDScript GDExtension** | `godot/NyzroGodotExtension.hpp` | **Untested (Source Only)** | C++ GDExtension source provided (`module_registration.cpp`, `CMakeLists.txt`); requires local `godot-cpp` build |
| **Unreal Engine 5 (`5.3+`)** | `unreal/NyzroVfs.uplugin` | **Untested (Source Only)** | Plugin source, `.Build.cs`, `FNyzroArchiveMount` & `UNyzroUpdaterSubsystem` provided; live UE5 Editor/packaged build not yet tested |
| **Android (Java / Kotlin / JNI)** | `android/`, `bin/android-*/` | **CI-Built Only (Device Untested)** | `arm64-v8a` & `armeabi-v7a` `libnyzro_sdk.so` + `libnyzro_unpack.so` compiled via `cargo-ndk` in CI; real Android device validation pending |
| **Linux x64 & macOS ARM64** | `bin/linux-x64/`, `bin/macos-arm64/` | **CI-Tested Only (No Bare-Metal Desktop QA)** | Compiled & unit-tested in GitLab CI (`Linux x64`) and GitHub Actions (`macOS ARM64`); real SteamOS / macOS game reports welcome |
| **Consoles (PS5 / Xbox / Switch)** | Enterprise NDA | **On Request (NDA)** | Custom static SDK libraries built under studio NDA via `info@nyeo.eu` |

> *Running an untested target (UE5, GameMaker IDE, Godot GDExtension, RPG Maker MZ, Android device, SteamOS, or macOS)? Share your results via [GitHub Issues](https://github.com/NyboTV/Nyzro/issues) or [Discord](https://discord.gg/cNv8P6ecm2) to get credited in our verified matrix.*

---

## Overview

The **Nyzro SDK** (`nyzro_sdk.dll` on Windows x64; portable CPU-only `--no-default-features` C-ABI target for Linux/SteamOS, macOS, and Android ARM64) exposes the `nyzro-core` Zero-Disk VFS, Binary Delta-Patching, and Lossless Codec engine over a panic-safe C-ABI with zero external runtime DLL dependencies:

- **Full C-ABI Surface (`82` Exports):** In addition to Zero-Disk VFS (`73` core exports) and Auto-Updater, `nyzro_sdk` exposes **Nyzro ML In-VRAM & Zero-Disk AI Streaming (`9` `nyzro_ml_*` exports)**, `NyzroMountStack` overlay priority stacks (`nyzro_stack_*`), in-memory buffer compression/profiling (`nyzro_compress_buffer`, `nyzro_decompress_buffer`, `nyzro_profile_buffer_json`), VFS prefetching (`nyzro_vfs_prefetch_json`, `nyzro_vfs_prefetch_clear`), live `NyzroJobControl` (pause/cancel/CPU-thread throttling), programmatic `pack` / `unpack` / `verify --repair` / `convert`, optional `nyzro_sdk_set_app_id` license binding, `nyzro_set_log_callback`, and thread-local JSON errors (`nyzro_last_error`).
- **Updater Transport Note:** Built-in HTTPS/HTTP downloads use native WinHTTP on Windows and system `curl` on Linux/macOS; on Android, pair `nyzro_updater_check_json` + `nyzro_updater_apply_local_patch` with the BYO-Downloader mode (`OkHttp` / `UnityWebRequest`).
- **Zero-Disk Game VFS (`NyzroArchiveMount`):** Lock-free positioned I/O (`seek_read` / `read_at`), single-flight solid stream decompression, byte-range streaming (`nyzro_vfs_read_range`, `nyzro_vfs_open_reader`), and O(1) directory listing (`nyzro_vfs_entry_path_at`, `nyzro_vfs_list_dir_json`).
- **Universal Auto-Updater (`nyzro_updater_*`):** Zero-lock-in auto-update engine supporting **3 modes** out of the box:
  1. **Online Signed Manifests:** Ed25519-signed `NyzroUpdateManifest` JSON over `https://`, `http://`, `file://`, or inline JSON with Dijkstra shortest-byte multi-hop `.nyzd` chain or full fallback, resumable HTTP `Range` (`206 Partial Content`), SHA-256 verification before apply, and rollback-safe atomic swap.
  2. **Bring-Your-Own Downloader (BYO):** Call `nyzro_updater_check_json` for signed verification + patch planning, download bytes via Unity `UnityWebRequest`, Unreal `IHttpRequest`, Steamworks, or custom CDN, then apply with `nyzro_updater_apply_local_patch`.
  3. **Offline / Manual Drop-In:** Drop a `.nyzd` file next to the archive or pass a file/folder path to `nyzro_updater_apply_local_patch`.
- **Engine & Language Integrations Included:**
  - **Unity (`unity/`):** Turnkey UPM package `com.nyeo.nyzro.vfs` with `Plugins/`, `NyzroVfsManager`, `NyzroAssetBundleLoader`, `NyzroAutoUpdater` MonoBehaviour, and Editor packer + signed manifest builder (`Tools -> Nyzro`).
  - **Godot 4 (`godot/`):** Drop-in `NyzroGodotVfs.cs` Node + `NyzroGodotExtension.hpp` / `NyzroUpdaterUi.gd` / `build_gdextension.{ps1,sh}` for GDScript/C++.
  - **Unreal Engine 5 (`unreal/`):** `NyzroVfs.uplugin` + `NyzroVfs.Build.cs` + `NyzroUnrealVfs.h` + Blueprint `UNyzroUpdaterSubsystem`.
  - **Ren'Py (`renpy/`):** Drop-in `nyzro_renpy.rpy` with automatic `renpy.loader` hook, `.nyzd` patching, and `screen nyzro_updater`.
  - **GameMaker (`gamemaker/`):** GML script + minimal C bridge DLL (`nyzro_gm_bridge.c` / `nyzro_gml.gml`).
  - **Node.js / TypeScript / Electron / RPG Maker MZ (`nodejs/`):** ESM wrapper (`nyzro_sdk.mjs` + `index.d.ts`) via `koffi`/`ffi-napi` plus drop-in `NyzroRpgMakerPlugin.js`.
  - **LÖVE2D / LuaJIT / Defold (`lua/`):** Pure LuaJIT FFI binding (`nyzro_ffi.lua`) requiring zero C glue.
  - **Rust / Bevy / Fyrox (`rust/`):** Safe idiomatic `nyzro-sdk` crate wrapping `nyzro_sdk` C-ABI cleanly with zero `nyzro-core` compile dependency (bundled in release ZIP / private repo).
  - **Android Java / Kotlin / libGDX (`android/`):** Native JNI entrypoints (`Java_eu_nyeo_nyzro_NyzroSdk_*`) paired with `NyzroSdk.kt` and `NyzroSdk.java`.
  - **Go (`go/`):** Portable cgo wrapper (`nyzro.go`, `go.mod`).
  - **Standalone Updater Template (`examples/standalone_updater/`):** Ready-to-customize C++17 & Python updater launcher executables for MEGA / itch.io / self-hosted builds.
- **Gameplay GPU & Frame-Time Safety:** VFS mounts default to `useGpu = false` (giving games 100% GPU ownership) and expose live thread/throughput limits (`nyzro_vfs_set_budget_ex`, `nyzro_vfs_get_stats`).
- **`GameVfs` Max-Build / Fast-Seek Presets (`NyzroPackPreset`: `Dev` / `Balanced` / `Release`, SDK Default):** Invests build-time compression (`Release` / `-p game-vfs` `Zstd Level 19`, `Balanced` / `-p game-vfs-balanced` `Zstd L9`, or `Dev` / `-p game-vfs-fast` `Zstd L3`, plus `Order-1 rANS` / `GpuLzRans` and fast asset transforms in `2 MiB` folder-local solid blocks) so dev iterations stay fast and shipping game builds stay minimal, while runtime game streaming remains ultra-fast (`~1+ GB/s` decode, sub-2 ms seek latency, zero `LZMA2`/`PPMd`/`Brotli`). *(Verified in a live Unity 6 3D URP build: `960.55 MiB` uncompressed scene bundles packed to `460.43 MiB` `.nzo` (`-52.07%`), shrinking the full game export by `-37.13%` (`1,184.49 MiB -> 744.73 MiB`) with `16 ms` live in-game mount + bundle load, `0.73 ms` median VFS mount, `1,686.9 MiB/s` cached 8T read, and zero temp files. For non-streaming offline installers, `-p max` is also available.)*
- **Serverless Binary Delta Patching (`.nyzd`):** `nyzro_create_delta_patch` and `nyzro_apply_delta_patch` use seamless byte-rolling Gear-FastCDC + SHA-256 chunk reuse directly from `old.nzo` with atomic output and full verification (tested on the `960.55 MiB` Unity monolith bundle with a `4 KiB` mutation: **`66.3 KiB`** `.nyzd` patch vs `460.36 MiB` v2 = **`99.99%` download saved**, `5.33 s` diff, `7.52 s` apply).
- **Offline Ed25519 Commercial Licensing (`NYZLIC-1`):** Zero network calls, zero cloud DRM.

---

## Bundle Layout (`Nyzro-SDK-vX.Y.Z`)

```text
Nyzro-SDK-vX.Y.Z/
  bin/
    win-x64/nyzro_sdk.dll
    linux-x64/libnyzro_sdk.so
    macos-arm64/libnyzro_sdk.dylib
    android-arm64/libnyzro_sdk.so
    android-armv7/libnyzro_sdk.so
  lib/win-x64/nyzro_sdk.lib
  include/nyzro_sdk.h
  cpp/NyzroGameVfs.hpp
  cpp/NyzroMl.hpp
  csharp/NyzroSdk.cs
  python/nyzro_sdk.py
  python/nyzro_ml.py
  cmake/NyzroSDKConfig.cmake
  unity/
    package.json, README.md, LICENSE_SDK_COMMERCIAL.md, THIRD_PARTY_NOTICES.md
    Plugins/
      x86_64/nyzro_sdk.dll (+ .meta)
      Linux/x86_64/libnyzro_sdk.so (+ .meta)
      macOS/libnyzro_sdk.dylib (+ .meta)
      Android/{arm64-v8a,armeabi-v7a}/libnyzro_sdk.so (+ .meta)
    Runtime/{NyzroSdk.cs, NyzroVfsManager.cs, NyzroAssetBundleLoader.cs, NyzroAutoUpdater.cs, NyzroMlRuntime.cs, Nyzro.Vfs.Runtime.asmdef, link.xml}
    Editor/{NyzroBuildPackerWindow.cs, Nyzro.Vfs.Editor.asmdef}
  godot/
    README.md, NyzroGodotVfs.cs, nyzro.gdextension, NyzroGodotExtension.hpp, module_registration.cpp, NyzroUpdaterUi.gd, CMakeLists.txt, build_gdextension.ps1, build_gdextension.sh
  unreal/
    README.md, NyzroVfs.uplugin
    Source/NyzroVfs/{NyzroVfs.Build.cs, Public/NyzroUnrealVfs.h, Public/NyzroUpdaterSubsystem.h, Private/NyzroVfsModule.cpp}
  renpy/
    README.md, nyzro_renpy.rpy
  gamemaker/
    README.md, nyzro_gm_bridge.c, nyzro_gml.gml
  nodejs/
    README.md, package.json, index.d.ts, nyzro_sdk.mjs, NyzroRpgMakerPlugin.js
  lua/
    README.md, nyzro_ffi.lua
  rust/
    README.md, Cargo.toml, src/lib.rs
  android/
    README.md, NyzroSdk.kt, NyzroSdk.java
  go/
    README.md, go.mod, nyzro.go
  examples/
    cpp_vfs_demo.cpp, csharp_unity_stream.cs, python_ml_vfs.py
    standalone_updater/{README.md, updater_config.json, nyzro_updater.cpp, nyzro_updater_cli.py}
  README_SDK.md
  LICENSE_SDK_COMMERCIAL.md
  THIRD_PARTY_NOTICES.md
```

---

## Engine Integration Quick Start

> See the **[SDK Verification & Benchmark Status (`v0.2.4`)](#sdk-verification--benchmark-status-v024)** table at the top of this document for live test status, hardware measurements, and untested targets.
> Multi-platform native binaries (`linux-x64`, `android-arm64`/`armeabi-v7a`, and optional `macos-arm64`) are bundled in full multi-platform release packages; local Windows developer builds include `win-x64`.

### 1. Unity UPM Package (`unity/`)
1. Extract `Nyzro-SDK-vX.Y.Z.zip`.
2. In Unity: **Window -> Package Manager -> `+` -> Add package from disk...** -> pick `Nyzro-SDK-vX.Y.Z/unity/package.json`.
3. Optionally build uncompressed AssetBundles and pack them with **Tools -> Nyzro -> Game VFS Packer & Delta Builder**, attach `NyzroVfsManager`, and stream with `NyzroAssetBundleLoader.LoadBundleAsync(mount, "bundles/level_01.bundle", out stream)`.

### 2. Godot 4 / Unreal Engine 5 / Ren'Py
* **Godot 4:** Copy `csharp/NyzroSdk.cs` + `godot/NyzroGodotVfs.cs` into your C# project (or build the GDExtension via `godot/CMakeLists.txt`). See `godot/README.md`.
* **Unreal Engine 5:** Copy `unreal/` to `Plugins/NyzroVfs/` and SDK headers/libs into `Plugins/NyzroVfs/ThirdParty/NyzroSDK/`. See `unreal/README.md`.
* **Ren'Py:** Drop `python/nyzro_sdk.py` + `renpy/nyzro_renpy.rpy` + `nyzro_sdk.dll` into `game/`. See `renpy/README.md`.

### 3. CMake (C / C++17 / Custom Engines)

```cmake
list(APPEND CMAKE_PREFIX_PATH "${CMAKE_CURRENT_SOURCE_DIR}/Nyzro-SDK-vX.Y.Z/cmake")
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

## Nyzro ML — Universal Cross-Platform In-VRAM AI Model Compression & Zero-Disk `.nzo` Streaming

Pack ANY supported AI model (**`.safetensors`**, **Multi-Shard folders / `model.safetensors.index.json`**, **`.gguf` v2/v3 (Llama / Ollama / llama.cpp)**, and **`.onnx`**, covering `BF16`, `F16`, `F32`, `FP8`, plus lossless encrypted containering for pre-quantized `Q4_K`/`Q8_0` GGUFs — zero calibration dataset required) into an AES-256-GCM encrypted, Reed-Solomon FEC-protected `.nzo` container and stream compressed `NYML v1` weight buffers directly into GPU VRAM over **Vulkan / Metal / DX12** (zero CUDA lock-in, zero disk extraction).

### C-ABI Exports (`11` functions in `nyzro_sdk.h`)
- `nyzro_ml_pack_model` / `nyzro_ml_pack_safetensors` — Pack any `.safetensors`, sharded model folder, `.gguf`, or `.onnx` into encrypted/FEC `.nzo` using 3 intuitive presets (`ML_MODE_FAST` = Lossless bit-exact, `ML_MODE_BALANCED` = SmartE8M4, `ML_MODE_MAX` = Full-Model Compact E8M3 + Zstd L19) or `ML_MODE_AUTO` with a target `vram_budget_mb`.
- `nyzro_ml_inspect_json` — Sub-millisecond header/manifest inspection and VRAM savings breakdown.
- `nyzro_ml_open_nzo` / `nyzro_ml_open_model` / `nyzro_ml_open_safetensors` — Zero-Disk mount & direct GPU VRAM upload (in-RAM AES-256-GCM decrypt + per-tensor SHA-256 verify).
- `nyzro_ml_gemv_f32` — Fused on-the-fly GPU decompress + GEMV (`y = W * x`) directly on compressed VRAM buffers (auto-selects Vulkan/Metal subgroups with automatic fallback).
- `nyzro_ml_decompress_bf16` — On-GPU scratch decompressor for Batch > 1 / PyTorch / Unity Sentis interop.
- `nyzro_ml_stats_json`, `nyzro_ml_manifest_json`, `nyzro_ml_close`.

### Quick Start (Python / C++17 / Unity C#)

```python
from nyzro_ml import NyzroMlLibrary, ML_MODE_SMART_E8M3

ml = NyzroMlLibrary()
ml.pack_safetensors("model.safetensors", "model.nzo", mode=ML_MODE_SMART_E8M3, password="secret", recovery_percent=3)

with ml.open_nzo("model.nzo", password="secret") as model:
    print(model.stats())  # VRAM saved %, GPU adapter, load time
    y = model.gemv_f32("model.layers.0.self_attn.q_proj.weight", x_vec)
```

```cpp
#include "NyzroMl.hpp"

auto model = nyzro::ml::NyzroMlModel::open_nzo("model.nzo", "secret");
auto y = model.gemv_f32("model.layers.0.self_attn.q_proj.weight", x_vec);
```

- **Unity C#:** `unity/Runtime/NyzroMlRuntime.cs` (`NyzroMlRuntime.PackSafetensors`, `NyzroMlModel.OpenNzo`, `GemvF32`, `DecompressBf16`).
- **CLI Tools:** `nyzro ml-pack`, `nyzro ml-inspect`, `nyzro ml-bench`.
- **Verified RTX 4060 Results (`Qwen2.5-0.5B-Instruct`, `942.29 MiB` BF16, AES-256-GCM + 3% FEC):**
  - `lossless`: **667.88 MiB VRAM (-29.12%)**, 659.78 MiB `.nzo` (-29.98%), bit-exact (0 bit mismatches).
  - `e8m4`: **562.08 MiB VRAM (-40.35%)**, 541.40 MiB `.nzo` (-42.54%), 97.2% Top-1 / 100.0% Top-5 parity.
  - `e8m3`: **497.16 MiB VRAM (-47.24% total / -54.65% linear)**, 483.93 MiB `.nzo` (-48.64%), 91.5% native GPU memory bandwidth.

---

## Runtime Throttling & CPU-Only Mobile/Server Builds

* **FPS & Thermal Protection:** Call `nyzro_vfs_set_budget_ex(handle, max_concurrent_decodes, max_throughput_mb_s, allow_gpu, throttle_foreground_reads)` (or C++/C# `set_gameplay_safe_budget()` / `SetGameplaySafeBudget()` -> `2` decodes, `200 MiB/s`, `allowGpu = false`) whenever gameplay is active, and unlock (`set_unlimited_budget()`) during loading screens.
* **Lean Mobile / Server Builds (`--no-default-features`):** Compiling `nyzro-ffi` with `--no-default-features` disables the optional `gpu` (`wgpu`/Vulkan/DX12 shader) feature so Android (`arm64-v8a` / `armeabi-v7a`), Linux servers, and slim macOS binaries build without graphics runtime dependencies while keeping 100% bit-exact `.nzo` & `.nyzd` C-ABI compatibility.

---

## 30-Day Evaluation & Offline License Activation

1. **Download:** Grab the latest `Nyzro-SDK-vX.Y.Z.zip` from [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/latest) (or check *"Install Developer SDK"* in `Nyzro-Setup-X.Y.Z-x64.exe`).
2. **30-Day Trial Without a Key:** Local evaluation runs immediately at full hardware speed with zero cloud telemetry (`stderr` and `OutputDebugStringA` log one evaluation notice; JSON reports emit `"sdk_licensed": false`).
3. **Commercial Shipping (`info@nyeo.eu`):** Request an offline Ed25519 `NYZLIC-1` license (`Indie` / `Studio` / `Enterprise`). Optionally bind `nyzro_sdk_set_app_id("com.studio.game")` before setting the license, and activate offline via:
   - `nyzro_sdk_set_license_key("NYZLIC-1.<payload>.<sig>")`, **or**
   - `NYZRO_SDK_LICENSE_KEY` environment variable, **or**
   - `nyzro_sdk.lic` placed next to `nyzro_sdk.dll` / `libnyzro_sdk.so` / `libnyzro_sdk.dylib`.
