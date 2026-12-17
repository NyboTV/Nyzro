# Zero-Disk Game VFS & Multi-Engine SDK (`nyzro_sdk`)

> Mount compressed `.nzo` asset bundles in **< 1 ms**, stream byte ranges directly into engine memory with zero temp-folder extraction, keep 100% GPU headroom during gameplay, and ship **98.9–99.99% smaller `.nyzd` updates**.

## Contents

1. [How the Nyzro SDK Works](#1-how-the-nyzro-sdk-works)
2. [Engine & Language Support Matrix](#2-engine--language-support-matrix)
3. [Included Binaries & Per-Engine Packages](#3-included-binaries--per-engine-packages)
4. [Quick Integration Examples](#4-quick-integration-examples)
5. [Gameplay Safety, FPS Throttling & Presets](#5-gameplay-safety-fps-throttling--presets)
6. [Universal Auto-Updater (3 Modes)](#6-universal-auto-updater-3-modes)
7. [Full C-ABI Surface (`86` Exports) & Nyzro ML](#7-full-c-abi-surface-86-exports--nyzro-ml)
8. [Verified SDK Benchmarks Summary](#8-verified-sdk-benchmarks-summary)
9. [Platform Support & Offline Licensing](#9-platform-support--offline-licensing)

---

## 1. How the Nyzro SDK Works

Instead of shipping uncompressed asset folders or extracting huge ZIP files onto your player's SSD before launch, the Nyzro SDK gives your game a **Zero-Disk Virtual File System (VFS)**:

1. **Pack once at build time** using the `game-vfs` profile (`2 MiB` micro-solid blocks tuned for random access).
2. **Mount in `< 1 ms` at startup** via `nyzro_sdk` — no temp directory, no disk writes.
3. **Stream assets on demand** by path or byte range with an in-RAM LRU cache, optional AES-256-GCM encryption, and `NyzroMountStack` layering (Base + DLC + Mods + Loose Directories).
4. **Update with `.nyzd` binary deltas** — players download only changed chunks instead of multi-gigabyte re-downloads.

---

## 2. Engine & Language Support Matrix

Every binding below is listed with its **honest verification status** and live hardware measurements (`Windows 11 x64`, `i7-13700F`, `RTX 4060`). The baseline multi-engine matrix was measured on `v0.2.4`; `v0.2.5` (custom allocator, debug mode, dictionary, rescue) and `v0.3.0` (`86`-export C-ABI including Open Hybrid VFS Stack `nyzro_stack_add_directory`) are live-verified. See also [`nyzro-ffi/README_SDK.md`](../nyzro-ffi/README_SDK.md).

### Hardware-Verified Engines & Languages

| Engine / Language | Verification Status | Live Measured Results |
|---|---|---|
| **Unity 6 (`6000.0.85f2`) UPM** | **Verified (Live 3D URP Build)** | `1,184.49 → 744.73 MiB` (`-37.13%`), **`16 ms`** live mount+load, `0.73 ms` mount, `1,686.9 MiB/s` cached 8T, `66.3 KiB` `.nyzd` (`99.99%` saved) |
| **Godot 4 .NET (`4.8-stable` C#)** | **Verified (Live Runtime)** | **`0.16 ms`** mount, `508.6 MiB/s` cold, **`5,753.2 MiB/s`** cached, `1.71 s` `.nyzd` delta + remount, `100%` SHA-256 |
| **Ren'Py (`8.3.7`)** | **Verified (Live Runtime)** | Lint + live `renpy.loader` hook OK, **`0.26 ms`** mount, `419.8 MiB/s` cold, **`1,559.9 MiB/s`** cached, `1.61 s` `.nyzd` patch + remount |
| **LÖVE2D (`11.5`) / LuaJIT FFI** | **Verified (Live Runtime)** | **`0.22 ms`** mount, `499.1 MiB/s` cold, **`3,213.2 MiB/s`** cached, `1.83 s` signed HTTP `.nyzd` update |
| **Custom C / C++17 & `GameUpdater.exe`** | **Verified (MinGW `g++ -O2`)** | `86` C99 exports (`0` external DLLs): **`0.19 ms`** mount, `553.9 MiB/s` cold, **`4,265.5 MiB/s`** cached, `2.05 s` signed HTTP `.nyzd` update |
| **C# / .NET (`8.0` / `10.0`)** | **Verified (`.NET 8.0.428`)** | **`0.21 ms`** mount, `542.2 MiB/s` cold, **`7,077.0 MiB/s`** cached, `1.82 s` signed HTTP `.nyzd` update |
| **Python (`3.12`) VFS & AI ML** | **Verified (`test_python_sdk` + `test_ml_sdk`)** | **`0.21 ms`** mount, `461.6 MiB/s` cold, **`1,704.4 MiB/s`** cached; RTX 4060 ML FFI `100%` bit-exact (`214.88 GB/s` GEMV) |
| **Node.js / TS / Electron (`koffi`)** | **Verified (Node `v23.11.1`)** | **`0.25 ms`** mount, `563.1 MiB/s` cold, **`6,388.4 MiB/s`** cached, `1.94 s` signed HTTP update *(RPG Maker MZ IDE untested)* |
| **Safe Rust (`nyzro-sdk` crate)** | **Verified (`cargo --release`)** | **`0.18 ms`** mount, `774.0 MiB/s` cold, **`6,358.8 MiB/s`** cached, signed updater check OK |
| **Go (`1.27.5` `cgo`)** | **Verified (`go test`)** | **`< 0.52 ms`** mount, `754.9 MiB/s` cold, **`8,075.3 MiB/s`** cached, signed updater check OK |
| **Standalone Unpacker (`nyzro-unpack`)** | **Verified (Win64 + Linux/macOS CI)** | Up to **`867.5 MiB/s`** unpack (`v0.2.4`); `nyzro-unpack rescue` heals FEC corruption in **`19.0 ms`** (`v0.2.5`) |

### Partial / CI-Only / Source-Only Targets

| Engine / Platform | Current Status | Notes |
|---|---|---|
| **GameMaker (`nyzro_gm_bridge.c`)** | **Partial (C-Bridge OK; GML IDE Untested)** | `nyzro_gm_bridge.dll` live-verified (`0.20 ms` mount, `588.5 MiB/s` cold, `100%` SHA-256); GameMaker IDE untested |
| **Godot 4 GDExtension (C++)** | **Untested (Source Only)** | Source and build scripts included; requires local `godot-cpp` build |
| **Unreal Engine 5 (`5.3+`)** | **Untested (Source Only)** | Full plugin source provided; live UE5 Editor/packaged build pending |
| **Android (Java / Kotlin / JNI)** | **CI-Built Only (Device Untested)** | `arm64-v8a` & `armeabi-v7a` `.so` compiled in CI; physical device validation pending |
| **Linux x64 & macOS ARM64** | **CI-Tested Only** | Compiled & unit-tested in CI; bare-metal SteamOS/macOS game builds welcome |

---

## 3. Included Binaries & Per-Engine Packages

Download the latest `Nyzro-SDK` (`.nzo` or `.zip`) bundle from [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/latest) (or run `npm install @nyeo/nyzro-sdk` for Node.js/TypeScript).

### Prebuilt Native Libraries
- **Windows x64:** `bin/win-x64/nyzro_sdk.dll` & `lib/win-x64/nyzro_sdk.lib` (GPU + CPU, hardware-verified)
- **Linux x64 (CI-built):** `bin/linux-x64/libnyzro_sdk.so` (CPU-only `--no-default-features`)
- **macOS ARM64 (CI-built):** `bin/macos-arm64/libnyzro_sdk.dylib` (Apple Silicon, CPU-only)
- **Android ARM64 & ARMv7 (CI-built):** `bin/android-arm64/libnyzro_sdk.so` & `bin/android-armv7/libnyzro_sdk.so` (CPU-only via `cargo-ndk`)

### Engine & Language Wrapper Guides
- **Unity UPM (`unity/`):** Install via *Window → Package Manager → `+` → Add package from disk…* (`unity/package.json`). Includes multi-platform `Plugins/` binaries + `.meta` files, IL2CPP-safe callbacks, `NyzroVfsManager`, `NyzroAssetBundleLoader`, `NyzroAutoUpdater`, and Editor tool **Tools → Nyzro → Game VFS Packer & Delta Builder** (with Ed25519 keygen & signed manifest generator).
- **Godot 4 (`godot/`):** Drop-in .NET `NyzroGodotVfs.cs` node, `NyzroUpdaterUi.gd`, and C++ GDExtension bridge (`nyzro.gdextension` / `NyzroGodotExtension.hpp`). → [`nyzro-ffi/godot/README.md`](../nyzro-ffi/godot/README.md)
- **Unreal Engine 5 (`unreal/`):** Drop-in `NyzroVfs.uplugin`, `NyzroVfs.Build.cs` (`Win64`, `Linux`, `Mac`, `Android`), `NyzroUnrealVfs.h`, and Blueprint-callable `UNyzroUpdaterSubsystem`. → [`nyzro-ffi/unreal/README.md`](../nyzro-ffi/unreal/README.md)
- **Ren'Py (`renpy/`):** Drop-in `nyzro_renpy.rpy` with automatic `renpy.loader` `.nzo` hook, `.nyzd` patch applier, and built-in `screen nyzro_updater`. → [`nyzro-ffi/renpy/README.md`](../nyzro-ffi/renpy/README.md)
- **GameMaker (`gamemaker/`):** GML wrapper + minimal C bridge (`nyzro_gm_bridge.c`, `nyzro_gml.gml`). → [`nyzro-ffi/gamemaker/README.md`](../nyzro-ffi/gamemaker/README.md)
- **Node.js / TypeScript / Electron / RPG Maker MZ (`nodejs/`):** ESM wrapper (`nyzro_sdk.mjs` + `index.d.ts`) + drop-in `NyzroRpgMakerPlugin.js`. → [`nyzro-ffi/nodejs/README.md`](../nyzro-ffi/nodejs/README.md)
- **LÖVE2D / LuaJIT / Defold (`lua/`):** Zero-compile LuaJIT FFI binding (`nyzro_ffi.lua`). → [`nyzro-ffi/lua/README.md`](../nyzro-ffi/lua/README.md)
- **Android Java / Kotlin / libGDX (`android/`):** Native JNI entrypoints (`Java_eu_nyeo_nyzro_NyzroSdk_*`) with `NyzroSdk.kt` & `NyzroSdk.java`. → [`nyzro-ffi/android/README.md`](../nyzro-ffi/android/README.md)
- **Go (`go/`):** Portable `cgo` binding (`nyzro.go`, `go.mod`). → [`nyzro-ffi/go/README.md`](../nyzro-ffi/go/README.md)
- **Safe Rust / Bevy / Fyrox (`rust/`):** Included in `Nyzro-SDK-vX.Y.Z.zip` (safe wrapper over `nyzro_sdk` C-ABI, zero `nyzro-core` compile overhead).
- **C / C++17 & CMake (`include/`, `cpp/`, `cmake/`):** Panic-safe C-ABI (`nyzro_sdk.h`), RAII `NyzroGameVfs.hpp` (including `NyzroAutoUpdater`), `find_package(NyzroSDK REQUIRED)`.
- **C# / .NET (`csharp/`), Python (`python/`) & Standalone Launcher (`examples/standalone_updater/`):** Complete VFS + 3-mode Auto-Updater bindings and customizable launcher templates.

---

## 4. Quick Integration Examples

### Unity C# (`AssetBundle.LoadFromStreamAsync`)

```csharp
using var mount = NyzroArchiveMount.Mount("Builds/ContentPack.nzo", cacheMb: 256);
NyzroEntryStream stream;
var req = NyzroAssetBundleLoader.LoadBundleAsync(mount, "bundles/level_01.bundle", out stream);
// Keep `stream` and `mount` alive while `req` and loaded assets remain active, then Dispose() on unload.
```

### Godot 4 C# (`NyzroGodotVfs`)

```csharp
var vfs = GetNode<Nyeo.Nyzro.Godot.NyzroGodotVfs>("/root/NyzroVfs");
vfs.MountPack("dlc", "user://packs/content_v1.nzo");
byte[] config = vfs.ReadEntryBytes("dlc", "configs/items.json");
vfs.ApplyDeltaPatch("user://packs/content_v1.nzo", "user://Update_v1_to_v2.nyzd", remountKey: "dlc");
```

### Unreal Engine 5 (`NyzroUnrealVfs.h`)

```cpp
auto Mount = NyzroUE::FNyzroArchiveMount::Mount(
    FPaths::ProjectContentDir() / TEXT("Packs/WorldData.nzo"),
    TEXT(""), false, 256
);
TArray<uint8> Header = Mount.ReadRange(TEXT("meshes/hero_chunk.bin"), 0, 4096);
```

### C++17 (`NyzroGameVfs.hpp`)

```cpp
#include "NyzroGameVfs.hpp"

int main() {
    auto mount = nyzro::NyzroArchiveMount::mount("game_assets.nzo", "", false, 128);
    mount.set_gameplay_safe_budget(); // cap concurrent decodes & MB/s for stable FPS
    auto header = mount.read_range("levels/level01.pak", 0, 4096);
    auto entries_json = mount.list_dir();
    return 0;
}
```

### Python (`nyzro_sdk.py`)

```python
from nyzro_sdk import NyzroSDK

sdk = NyzroSDK()
sdk.pack_ex(["./assets"], "game_assets.nzo", profile="game_vfs", use_gpu=False)

with sdk.mount("game_assets.nzo", cache_mb=128) as m:
    with m.open_stream("levels/config.json") as stream:
        data = stream.read()
```

---

## 5. Gameplay Safety, FPS Throttling & Presets

### 3-Tier `GameVfs` Presets
Nyzro intentionally invests build time during packing so runtime decompression stays ultra-fast (`~1+ GB/s`, `< 2 ms` block seek — never using slow runtime decoders like `LZMA2`, `PPMd`, or `Brotli`):
- **`game-vfs` (Zstd L19 — Shipping Default, `NYZRO_PROFILE_GAME_VFS = 3`):** Packs into `2 MiB` folder-local solid blocks with asset transforms (`Vdds`/`KTX2`, `Vmesh` `STL`/`GLB`, `Vexe`, `Vwav`) for the smallest player download.
- **`game-vfs-balanced` (Zstd L9):** Fast iteration with strong compression.
- **`game-vfs-fast` (Zstd L3):** Fastest local dev iteration.
- *(Use `-p max` only for offline installers where random-access streaming latency does not matter.)*

### Protecting Frame Times During Gameplay
- **100% GPU Ownership:** VFS mounts default to `useGpu = false` so your game keeps full GPU render/compute capacity with zero VRAM contention.
- **Dynamic CPU/Throughput Budgeting:** Call `nyzro_vfs_set_budget_ex(handle, max_concurrent_decodes, max_throughput_mb_s, allow_gpu, throttle_foreground_reads)` (or `set_gameplay_safe_budget()` → `2` workers, `200 MiB/s`, `allowGpu = false`) during gameplay, and `set_unlimited_budget()` during loading screens. Monitor live cache hits and active decodes via `nyzro_vfs_get_stats`.
- **Hybrid Mod & DLC Layering (`NyzroMountStack`):** Stack base packs, DLCs, hotfix `.nzo` archives, and loose external directories (`nyzro_stack_add_directory`, added in `v0.3.0` with traversal & symlink-escape protection) into one priority-ordered handle (`0.75 ms` setup for 3 layers, `4.76 µs` avg lookup+read).
- **Encrypted Builds:** Full AES-256-GCM support for payloads, manifests, and `.nyzd` delta patches (`29.4 ms` payload-only / `65.0 ms` payload+filenames one-time startup mount, **`0%` cached read penalty** at `1,796–1,813 MiB/s` 8T).
- **CPU-Only Mobile & Server Builds:** Compile with `--no-default-features` to strip desktop GPU (`wgpu`/shader) overhead on Android (`arm64-v8a` / `armeabi-v7a`) and headless Linux build/patch servers.

### Verified 120-FPS GPU Frame-Time Jitter (`RTX 4060`, Streaming from `3.24 GiB` `.nzo`)
- **Native Vulkan (`wgpu 31`, 1080p):** **`0 / 480`** dropped 120-FPS frames with Gameplay-Budget (`p99 = 3.92 ms`) and even unthrottled at **`977.5 MiB/s`** (`3.82 GiB` in `4 s`, `p99 = 7.05 ms`).
- **Godot `4.8-stable` (Vulkan 3D):** **`0 / 360`** dropped frames — `p99` shifts by only **`+0.04 ms`** (`0.37 → 0.41 ms`) at `198.1 MiB/s` Gameplay-Budget and **`+0.12 ms`** (`0.50 ms`) at **`1,077.5 MiB/s`** 4-thread unthrottled.
- **LÖVE `11.5` (OpenGL 3.3 + LuaJIT FFI):** **`0 / 360`** dropped 60-FPS frames — `p99` shifts by only **`+0.10 ms`** (`2.88 → 2.98 ms`) at Gameplay-Budget and **`+0.12 ms`** (`3.00 ms`) at `288.1 MiB/s`.

---

## 6. Universal Auto-Updater (3 Modes)

The C-ABI exports 5 updater functions (`nyzro_updater_keygen_json`, `nyzro_updater_build_manifest_json`, `nyzro_updater_check_json`, `nyzro_updater_apply`, `nyzro_updater_apply_local_patch`), wrapped across all supported engines and languages:

1. **Online Signed Manifests:** Host `manifest.json` + `.nyzd` / `.nzo` files on any static HTTPS host (GitHub Releases, Cloudflare R2, S3, BunnyCDN, Nginx). Validates Ed25519 signatures against your pinned `public_key_b64`, picks the shortest-byte multi-hop delta chain or full-archive fallback via Dijkstra, streams with HTTP `Range` (`206`) resume + Pause/Cancel (`NyzroJobControl`), verifies SHA-256, and swaps atomically with rollback safety.
2. **Bring-Your-Own Downloader (BYO):** Call `nyzro_updater_check_json` for signature validation and step planning, download bytes with your own transport (`UnityWebRequest`, `OkHttp`, Steamworks, itch.io, MEGA), and apply locally with `nyzro_updater_apply_local_patch`.
3. **Offline Drop-In Patcher:** Distribute standalone `.nyzd` files on itch.io, MEGA, or USB and pass a single `.nyzd` file or folder to `nyzro_updater_apply_local_patch`.

> **Transport Note:** Built-in HTTP/HTTPS downloads use native **WinHTTP** on Windows and system **`curl`** on Linux/macOS. On **Android** (where `curl` is not in the app `PATH`), use **BYO-Downloader mode** (`OkHttp` / `UnityWebRequest` / `HttpURLConnection` + `nyzro_updater_check_json` + `nyzro_updater_apply_local_patch`). For full walkthroughs and code samples, see **[Serverless Delta Patching (`.nyzd`)](DELTA_PATCHING.md)**.

---

## 7. Full C-ABI Surface (`86` Exports) & Nyzro ML

`nyzro_sdk.h` exposes **`86` panic-safe C exports** (`77` core VFS, updater, archiver, and runtime exports + `9` `nyzro_ml_*` AI streaming exports):

- **VFS & Overlay Priority Stacks (`NyzroMountStack`):** Layer `.nzo` archives and loose directories (`nyzro_stack_add_directory`), background prefetching (`nyzro_vfs_prefetch_json`, `nyzro_vfs_prefetch_clear`), `nyzro_vfs_set_verify_on_read`, safe teardown (`nyzro_unmount_archive_ex`, `nyzro_shutdown_all`).
- **Custom Engine Allocator & Debug Logging:** Route SDK allocations through your engine's allocator (`nyzro_set_allocator`, `nyzro_allocator_stats_json`) and enable structured file logging (`nyzro_sdk_set_debug` / `NYZRO_SDK_DEBUG=1`, with automatic `NYZLIC-*` key and user home-path redaction).
- **In-Memory Buffer Compression:** `nyzro_compress_buffer`, `nyzro_decompress_buffer`, and `nyzro_profile_buffer_json` for savegames, network packets, or tensors without touching disk.
- **Live Job Control & Programmatic Archiver:** `NyzroJobControl` (`create`, `destroy`, `cancel`, `set_paused`, `set_resources`), optional `app_id` commercial license binding, `nyzro_pack_ex` / `unpack_ex` / `verify_ex` (with Reed-Solomon repair), `nyzro_inspect_json`, `nyzro_convert_to_nzo`, `nyzro_detect_gpu_json`, `nyzro_set_log_callback`, and thread-local JSON errors (`nyzro_last_error`).
- **Nyzro ML In-VRAM & Zero-Disk AI Streaming (`9` `nyzro_ml_*` exports):** Pack AI models (`.safetensors`, Multi-Shard `.index.json` folders, `.gguf` v2/v3, `.onnx` — `BF16`, `F16`, `F32`, `FP8`, plus lossless containering for pre-quantized `Q4_K`/`Q8_0` GGUFs) into AES-256-GCM encrypted + Reed-Solomon `.nzo` archives (`nyzro_ml_pack_model`), inspect VRAM budgets in `< 1 ms` (`nyzro_ml_inspect_json`), stream compressed `NYML v1` weights zero-disk straight into GPU VRAM over Vulkan / Metal / DX12 (`nyzro_ml_open_nzo`, `nyzro_ml_open_model`), and run fused on-the-fly `GEMV` (`nyzro_ml_gemv_f32`) or on-GPU BF16 decompression (`nyzro_ml_decompress_bf16`). Wrappers included in `python/nyzro_ml.py` (with optional PyTorch/ComfyUI `nn.Linear` adapter), `cpp/NyzroMl.hpp`, and `unity/Runtime/NyzroMlRuntime.cs`.

---

## 8. Verified SDK Benchmarks Summary

Measured on Windows 11 x64 (`i7-13700F`, `256 MiB` LRU cache, `8` reader threads — full methodology and all tables in **[Verified Benchmarks](BENCHMARKS.md)**):

### Standard Export vs. Nyzro `game-vfs` by Game Size (`v0.2.4`)

| Game Size / Workload | Standard Export | Standard ZIP | Nyzro `game-vfs` (`.nzo`) | Mount & Read Speed | Small Update (`.nyzd`) |
|---|---:|---:|---:|---|---|
| **Small (`202 MiB`, Mixed)** | `202.12 MiB` | `65.06 MiB` | **`50.49 MiB`** (**-75.0%** vs Raw, **-22.4%** vs ZIP) | `0.28 ms` mount · `1,665 MiB/s` 8T | **`52.5 KiB`** (**-99.90%**) |
| **Medium (`1.40 GiB`, `20k+` loose files)** | `1,433.11 MiB` (`1,942 ms`/500f) | `977.45 MiB` (`74 ms`/500f) | **`630.81 MiB`** (**-56.0%** vs Raw, **-35.5%** vs ZIP) | `27.9 ms` mount · **`10.9 ms`** cached/500f (**178x** vs OS) | Sub-MB delta vs full ZIP |
| **Medium (`1.18 GiB`, Live Unity 6 3D)** | `1,184.49 MiB` | — | **`744.73 MiB`** (**-37.1%** full / **-52.1%** scenes) | `0.73 ms` mount (`16 ms` in-game) · `1,687 MiB/s` 8T | **`66.3 KiB`** (**-99.99%**) |
| **Large (`3.24 GiB`, Godot `.pck` pre-comp.)** | `3,317.76 MiB` | `3,187.83 MiB` (`74.7 s`) | **`3,140.14 MiB`** (**-5.4%**, `39.6 s`) | `0.92 ms` mount · `1,463 MiB/s` 8T · `p50` `1.86 ms` | **`214.0 KiB`** on `64 KiB` edit (**-99.993%**) |
| **Very Large (`9.07 GiB`, Ren'Py `8k` files)** | `9,292.47 MiB` (`.rpa`) | `9,201.10 MiB` (`252.9 s`) | **`4,884.99 MiB`** (**-47.4% / -4.30 GiB**, `32.2 s`) | `10.96 ms` mount · `1,668 MiB/s` 8T · 200f in `0.64 s` | Sub-MB `.nyzd` vs `9.07 GiB` `.rpa` |

### Core VFS Streaming Benchmarks

| Workload | Raw Size | `game-vfs` `.nzo` | vs `LZ4` Size Ref | Mount Latency | Cold 1T Decode | Cached 8T Read |
|---|---:|---:|---:|---:|---:|---:|
| **Unity 3D Game Slice (121 files)** | 159.55 MiB | **36.68 MiB** (22.99%) | — | **0.88 ms** | **494.3 MiB/s** | **2,603.7 MiB/s** |
| **DirectX 3D Game Assets (`.dds`/3D, 173 files)** | 260.81 MiB | **156.45 MiB** (59.99%) | Smaller & faster than `WinRAR -m5` | **1.12 ms** | **512.1 MiB/s** | **1,784.4 MiB/s** |
| **Mixed Files (Silesia, 12 files)** | 202.12 MiB | **54.71 MiB** (27.07%) | **-26.5%** vs `LZ4 -9` · **-42.8%** vs `LZ4 -1` | **0.67 ms** | **325.6 MiB/s** | **1,326.8 MiB/s** |
| **Native Binary (`rust-lld.exe`)** | 208.37 MiB | **43.60 MiB** (20.92%) | **-28.1%** vs `LZ4 -9` · **-42.6%** vs `LZ4 -1` | **0.70 ms** | **318.3 MiB/s** | **1,055.8 MiB/s** |

---

## 9. Platform Support & Offline Licensing

| Platform / Target | Status | Details |
|---|---|---|
| **Windows x64** | **Prebuilt & Hardware-Verified (`nyzro_sdk.dll`)** | Turnkey Unity UPM, Godot 4, Unreal 5, Ren'Py, GameMaker, Node.js/RPG Maker MZ, LuaJIT, Rust, Go, C/C++17, C#/.NET, Python |
| **Linux x64 / macOS ARM64** | **Prebuilt (CI-Built & Tested)** | `libnyzro_sdk.so` / `libnyzro_sdk.dylib` (CPU-only `--no-default-features`, same 86-export C-ABI + wrappers) |
| **Android ARM64 / ARMv7** | **Prebuilt CPU-Only `.so` (`cargo-ndk`)** | `bin/android-{arm64,armv7}/libnyzro_sdk.so` + native JNI (`android/NyzroSdk.kt`/`.java`); device validation pending |
| **Consoles (PS5 / Xbox / Switch)** | **Enterprise NDA** | Custom static libraries via [`info@nyeo.eu`](mailto:info@nyeo.eu) |

- **30-Day Free Local Evaluation:** Works immediately out of the box with no key or registration (logs one evaluation notice to `stderr` and `OutputDebugStringA`).
- **Commercial / Public Shipping (`NYZLIC-1`):** Free to ship under €50k revenue/funding in the last 12 months (with a *"Powered by Nyzro"* credit). Above that, offline Ed25519-signed licenses (`Indie` / `Studio` / `Enterprise`, starting at €390 per title, zero royalties) are available via **[`info@nyeo.eu`](mailto:info@nyeo.eu)** or our **[Nyeo Discord](https://discord.gg/cNv8P6ecm2)**. Activate via `NyzroLicense.SetLicenseKey(...)`, `NYZRO_SDK_LICENSE_KEY`, or a `nyzro_sdk.lic` file next to your binary — **zero cloud DRM, zero telemetry**.
- Full terms: [`LICENSE_SDK_COMMERCIAL.md`](../LICENSE_SDK_COMMERCIAL.md) · [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md).

---

[Back to README](../README.md) · [Desktop Studio & CLI Reference](DESKTOP_AND_CLI.md) · [Serverless `.nyzd` Delta Patching](DELTA_PATCHING.md) · [Verified Benchmarks](BENCHMARKS.md)
