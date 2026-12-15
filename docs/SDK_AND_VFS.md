# Zero-Disk Game VFS & Delta SDK (`nyzro_sdk.dll`)

> Mount compressed `.nzo` asset bundles in **< 1 ms**, stream byte ranges directly into engine memory with zero temp-folder extraction, keep 100% GPU headroom during gameplay, and ship **98.9–99.99% smaller `.nyzd` updates**.

---

## 0. SDK Verification & Benchmark Status (`v0.2.4` Matrix · `v0.2.5` Updates Verified)

Full hardware measurements (`Windows 11 x64`, `i7-13700F`, `RTX 4060`) & honest status for every included binding (baseline multi-engine matrix measured on `v0.2.4`; `v0.2.5` C-ABI `85` exports, `nyzro_set_allocator`, `nyzro_sdk_set_debug`, `ZstdDict`, and `nyzro-unpack rescue` live-verified on `v0.2.5`) — see also [`nyzro-ffi/README_SDK.md`](../nyzro-ffi/README_SDK.md):

| Engine / Language | Status (`v0.2.4` / `v0.2.5`) | Live Measured Results |
|---|---|---|
| **Unity 6 (`6000.0.85f2`) UPM** | **Verified (Live 3D URP Build)** | `1,184.49 -> 744.73 MiB` (`-37.13%`), **`16 ms`** live mount+load, `0.73 ms` mount, `1,686.9 MiB/s` cached 8T, `66.3 KiB` `.nyzd` (`99.99%` saved) |
| **Godot 4 .NET (`4.8-stable` C#)** | **Verified (Live Runtime)** | **`0.16 ms`** mount, `508.6 MiB/s` cold, **`5,753.2 MiB/s`** cached, `1.71 s` `.nyzd` delta + remount, `100%` SHA-256 |
| **Ren'Py (`8.3.7`)** | **Verified (Live Runtime)** | Lint + live `renpy.loader` hook OK, **`0.26 ms`** mount, `419.8 MiB/s` cold, **`1,559.9 MiB/s`** cached, `1.61 s` `.nyzd` patch + remount |
| **LÖVE2D (`11.5`) / LuaJIT FFI** | **Verified (Live Runtime)** | **`0.22 ms`** mount, `499.1 MiB/s` cold, **`3,213.2 MiB/s`** cached, `1.83 s` signed HTTP `.nyzd` update |
| **Custom C / C++17 Engines & `GameUpdater.exe`** | **Verified (MinGW `g++ -O2`)** | Inhouse/proprietary C/C++ engines (`85` C99 exports incl. `nyzro_set_allocator` & `nyzro_sdk_set_debug`, `0` external DLLs): **`0.19 ms`** mount, `553.9 MiB/s` cold, **`4,265.5 MiB/s`** cached, `2.05 s` signed HTTP `.nyzd` update |
| **C# / .NET (`8.0` / `10.0`)** | **Verified (`.NET 8.0.428`)** | **`0.21 ms`** mount, `542.2 MiB/s` cold, **`7,077.0 MiB/s`** cached, `1.82 s` signed HTTP `.nyzd` update |
| **Python (`3.12`) VFS & AI ML** | **Verified (`test_python_sdk` + `test_ml_sdk`)** | **`0.21 ms`** mount, `461.6 MiB/s` cold, **`1,704.4 MiB/s`** cached; RTX 4060 ML FFI `100%` bit-exact (`214.88 GB/s` GEMV) |
| **Node.js / TS / Electron (`koffi`)** | **Verified (Node `v23.11.1`)** | **`0.25 ms`** mount, `563.1 MiB/s` cold, **`6,388.4 MiB/s`** cached, `1.94 s` signed HTTP update *(RPG Maker MZ IDE untested)* |
| **Safe Rust (`nyzro-sdk` crate)** | **Verified (`cargo --release`)** | **`0.18 ms`** mount, `774.0 MiB/s` cold, **`6,358.8 MiB/s`** cached, signed updater check OK |
| **Go (`1.27.5` `cgo`)** | **Verified (`go test`)** | **`< 0.52 ms`** mount, `754.9 MiB/s` cold, **`8,075.3 MiB/s`** cached, signed updater check OK |
| **Free Standalone Unpacker** | **Verified (Win64 + Linux/macOS CI)** | `nyzro-unpack` up to **`867.5 MiB/s`** (`v0.2.4`), `nyzro-unpack rescue` heals FEC corruption in **`19.0 ms`** (`v0.2.5`) |
| **GameMaker (`nyzro_gm_bridge.c`)** | **Partial (C-Bridge OK; GML IDE Untested)** | `nyzro_gm_bridge.dll` live-verified (`0.20 ms` mount, `588.5 MiB/s` cold, `100%` SHA-256); GameMaker IDE untested |
| **Godot 4 GDExtension (C++)** | **Untested (Source Only)** | Requires local `godot-cpp` build |
| **Unreal Engine 5 (`5.3+`)** | **Untested (Source Only)** | Plugin source provided; live UE5 Editor/packaged build pending |
| **Android (Java / Kotlin / JNI)** | **CI-Built Only (Device Untested)** | `arm64-v8a` & `armeabi-v7a` `.so` compiled in CI; physical device validation pending |
| **Linux x64 & macOS ARM64** | **CI-Tested Only** | Compiled & unit-tested in CI; bare-metal SteamOS/macOS game builds welcome |

### Standard Export vs. Nyzro `game-vfs` by Game Size (`v0.2.4`, `nyzro_sdk.dll`)

| Game Size / Workload | Standard Export | Standard ZIP | Nyzro `game-vfs` (`.nzo`) | Mount & Read Speed | Small Update (`.nyzd`) |
|---|---:|---:|---:|---|---|
| **Small (`202 MiB`, Mixed)** | `202.12 MiB` | `65.06 MiB` | **`50.49 MiB`** (**-75.0%** vs Raw, **-22.4%** vs ZIP) | `0.28 ms` mount · `1,665 MiB/s` 8T | **`52.5 KiB`** (**-99.90%**) |
| **Medium (`1.40 GiB`, `20k+` loose files)** | `1,433.11 MiB` (`1,942 ms`/500f) | `977.45 MiB` (`74 ms`/500f) | **`630.81 MiB`** (**-56.0%** vs Raw, **-35.5%** vs ZIP) | `27.9 ms` mount · **`10.9 ms`** cached/500f (**178x** vs OS) | Sub-MB delta vs full ZIP |
| **Medium (`1.18 GiB`, Live Unity 6 3D)** | `1,184.49 MiB` | — | **`744.73 MiB`** (**-37.1%** full / **-52.1%** scenes) | `0.73 ms` mount (`16 ms` in-game) · `1,687 MiB/s` 8T | **`66.3 KiB`** (**-99.99%**) |
| **Large (`3.24 GiB`, Godot `.pck` pre-comp.)** | `3,317.76 MiB` | `3,187.83 MiB` (`74.7 s`) | **`3,140.14 MiB`** (**-5.4%**, `39.6 s`) | `0.92 ms` mount · `1,463 MiB/s` 8T · `p50` `1.86 ms` | **`214.0 KiB`** on `64 KiB` edit (**-99.993%**) |
| **Very Large (`9.07 GiB`, Ren'Py `8k` files)** | `9,292.47 MiB` (`.rpa`) | `9,201.10 MiB` (`252.9 s`) | **`4,884.99 MiB`** (**-47.4% / -4.30 GiB**, `32.2 s`) | `10.96 ms` mount · `1,668 MiB/s` 8T · 200f in `0.64 s` | Sub-MB `.nyzd` vs `9.07 GiB` `.rpa` |

* **AES-256-GCM Encrypted VFS:** `29.4 ms` (payload) / `65.0 ms` (payload + filenames) one-time startup mount, **`0%` cached read penalty** (`1,796–1,813 MiB/s` 8T).
* **`NyzroMountStack` (`Base` + `DLC` + `Mod`):** `0.75 ms` setup for 3 layers, **`4.76 µs`** avg override lookup+read; **`set_budget_ex` (`200 MiB/s` cap):** `194.7–198.1 MiB/s` verified on `3.24 GiB` `.pck`.
* **Live 120-FPS GPU Frame-Time Jitter (`RTX 4060`, streaming from `3.24 GiB` `.nzo`):**
  * **Native Vulkan (`wgpu 31`, 1080p):** **`0 / 480`** dropped 120-FPS frames with Gameplay-Budget (`p99 = 3.92 ms`) AND even unthrottled at **`977.5 MiB/s`** (`3.82 GiB` in `4 s`, `p99 = 7.05 ms`).
  * **Godot `4.8-stable` (Vulkan 3D):** **`0 / 360`** dropped frames — `p99` shifts by only **`+0.04 ms`** (`0.37 -> 0.41 ms`) at `198.1 MiB/s` Gameplay-Budget and **`+0.12 ms`** (`0.50 ms`) at **`1,077.5 MiB/s`** 4-thread unthrottled.
  * **LÖVE `11.5` (OpenGL 3.3 + LuaJIT FFI):** **`0 / 360`** dropped 60-FPS frames — `p99` shifts by only **`+0.10 ms`** (`2.88 -> 2.98 ms`) at Gameplay-Budget and **`+0.12 ms`** (`3.00 ms`) at `288.1 MiB/s`.

---

## 1. Engine & Language Support (`Nyzro-SDK`)

Download the latest `Nyzro-SDK` (`.nzo` or `.zip`) bundle from [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/latest):

* **Prebuilt Native Binaries Included:**
  * **Windows x64:** `bin/win-x64/nyzro_sdk.dll` & `lib/win-x64/nyzro_sdk.lib` (GPU + CPU, hardware-verified)
  * **Linux x64 (CI-built):** `bin/linux-x64/libnyzro_sdk.so` (CPU-only `--no-default-features`)
  * **macOS ARM64 (CI-built):** `bin/macos-arm64/libnyzro_sdk.dylib` (Apple Silicon, CPU-only)
  * **Android ARM64 & ARMv7 (CI-built):** `bin/android-arm64/libnyzro_sdk.so` & `bin/android-armv7/libnyzro_sdk.so` (CPU-only via `cargo-ndk`)
* **Unity UPM (`unity/`):** Install via *Window -> Package Manager -> `+` -> Add package from disk...* (`unity/package.json`)
  * Pre-bundled `Plugins/` binaries + `.meta` files across Windows x64, Linux x64, macOS ARM64, and Android (`arm64-v8a` / `armeabi-v7a`), IL2CPP-safe callbacks, `NyzroVfsManager`, `NyzroAssetBundleLoader` (`AssetBundle.LoadFromStream` / `LoadFromStreamAsync`), and `NyzroAutoUpdater` MonoBehaviour
  * Built-in Editor tool: **Tools -> Nyzro -> Game VFS Packer & Delta Builder** (now includes Ed25519 keygen & signed update manifest generator)
* **Godot 4 (`godot/`):** Drop-in Godot 4 .NET `NyzroGodotVfs.cs` node + `NyzroUpdaterUi.gd` + `nyzro.gdextension` / `NyzroGodotExtension.hpp` / `build_gdextension.{ps1,sh}` C++ GDExtension bridge for GDScript. → [`nyzro-ffi/godot/README.md`](../nyzro-ffi/godot/README.md)
* **Unreal Engine 5 (`unreal/`):** Ready-to-drop `NyzroVfs.uplugin` + `NyzroVfs.Build.cs` (`Win64`, `Linux`, `Mac`, `Android`) + `NyzroUnrealVfs.h` + Blueprint-callable `UNyzroUpdaterSubsystem`. → [`nyzro-ffi/unreal/README.md`](../nyzro-ffi/unreal/README.md)
* **Ren'Py (`renpy/`):** Drop-in `nyzro_renpy.rpy` with automatic `renpy.loader` `.nzo` hook, `.nyzd` patch applier, and built-in `screen nyzro_updater`. → [`nyzro-ffi/renpy/README.md`](../nyzro-ffi/renpy/README.md)
* **GameMaker (`gamemaker/`):** GML wrapper + minimal C bridge (`nyzro_gm_bridge.c`, `nyzro_gml.gml`) for VFS & Auto-Updater. → [`nyzro-ffi/gamemaker/README.md`](../nyzro-ffi/gamemaker/README.md)
* **Node.js / TypeScript / Electron / RPG Maker MZ (`nodejs/`):** ESM wrapper (`nyzro_sdk.mjs` + `index.d.ts`) plus drop-in `NyzroRpgMakerPlugin.js` launcher updater. → [`nyzro-ffi/nodejs/README.md`](../nyzro-ffi/nodejs/README.md)
* **LÖVE2D / LuaJIT / Defold (`lua/`):** Zero-compile LuaJIT FFI binding (`nyzro_ffi.lua`). → [`nyzro-ffi/lua/README.md`](../nyzro-ffi/lua/README.md)
* **Safe Rust / Bevy / Fyrox:** Included as `rust/` inside `Nyzro-SDK-vX.Y.Z.zip` (safe Rust wrapper over `nyzro_sdk` C-ABI, zero `nyzro-core` compile overhead).
* **Android Java / Kotlin / libGDX (`android/`):** Native JNI entrypoints compiled into `nyzro-ffi` (`Java_eu_nyeo_nyzro_NyzroSdk_*`) with `NyzroSdk.kt` & `NyzroSdk.java`. → [`nyzro-ffi/android/README.md`](../nyzro-ffi/android/README.md)
* **Go (`go/`):** Portable `cgo` binding (`nyzro.go`, `go.mod`). → [`nyzro-ffi/go/README.md`](../nyzro-ffi/go/README.md)
* **C / C++17 & CMake (`include/`, `cpp/`, `cmake/`):** Panic-safe C-ABI (`nyzro_sdk.h`), RAII `NyzroGameVfs.hpp` (including `NyzroAutoUpdater`), `find_package(NyzroSDK REQUIRED)` with Win/Linux/macOS/Android targets.
* **C# / .NET (`csharp/`), Python (`python/`) & Standalone Updater (`examples/standalone_updater/`):** Full VFS + 3-mode Auto-Updater bindings and customizable launcher templates.

---

## 2. Quick Integration Examples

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

### C++17 (`NyzroGameVfs.hpp`) & Python (`nyzro_sdk.py`)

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

```python
from nyzro_sdk import NyzroSDK

sdk = NyzroSDK()
sdk.pack_ex(["./assets"], "game_assets.nzo", profile="game_vfs", use_gpu=False)

with sdk.mount("game_assets.nzo", cache_mb=128) as m:
    with m.open_stream("levels/config.json") as stream:
        data = stream.read()
```

* **Platform / Target Support Matrix:**
  * **Desktop:** Windows x64 (`nyzro_sdk.dll` + WinHTTP native HTTPS/Range), Linux x64 & SteamOS (`libnyzro_sdk.so`), macOS ARM64 (`libnyzro_sdk.dylib`).
  * **Mobile:** Android `arm64-v8a` / `armeabi-v7a` (`libnyzro_sdk.so` compiled with `--no-default-features` + native `Java_eu_nyeo_nyzro_NyzroSdk_*` JNI entrypoints).

---

## 3. Universal Auto-Updater (3 Modes — Zero CDN Lock-In)

The C-ABI exports 5 universal updater functions (`nyzro_updater_keygen_json`, `nyzro_updater_build_manifest_json`, `nyzro_updater_check_json`, `nyzro_updater_apply`, `nyzro_updater_apply_local_patch`), wrapped cleanly in C++ (`NyzroAutoUpdater`), C# (`NyzroUpdater`), Python (`NyzroSDK.updater_*`), Unity, Godot, Unreal Blueprint, Ren'Py, GameMaker, Node.js/TypeScript, LuaJIT, Android JNI, Rust, and Go:

1. **Online Signed Manifests:** Host `manifest.json` + `.nyzd` / `.nzo` files on any static HTTPS/HTTP host (GitHub Releases, Cloudflare R2, S3, BunnyCDN, Nginx). Signs manifests with Ed25519 (`nyzro_updater_keygen_json` / `nyzro_updater_build_manifest_json`), validates signatures via pinned `public_key_b64`, picks the shortest-byte multi-hop delta chain or full-archive fallback via Dijkstra, streams downloads with HTTP `Range` (`206 Partial Content`) resume + Pause/Cancel (`NyzroJobControl`), verifies SHA-256 before patching, and swaps targets atomically with rollback safety.
2. **Bring-Your-Own Downloader (BYO):** Call `nyzro_updater_check_json` for signature validation and step planning (`steps[].url`, `sha256`), download bytes with your own transport (`UnityWebRequest`, Steamworks, itch.io, MEGA, or custom launcher auth), and pass local `.nyzd` files to `nyzro_updater_apply_local_patch`.
3. **Offline Drop-In Patcher:** Distribute standalone `.nyzd` files on itch.io, MEGA, or USB; call `nyzro_updater_apply_local_patch` with either a `.nyzd` path or a folder containing `.nyzd` patches (auto-applies the latest valid patch cleanly).

> **Multi-Hop & Platform Transport Notes:** Because `.nyzd` delta patches bind cryptographically to the base container's manifest SHA-256 (`old_manifest_sha256`), publish either cumulative per-release deltas (`v1.0.0 -> latest`, `v1.1.0 -> latest`) or generate sequential hop deltas (`v1.1.0 -> v1.2.0`) against the intermediate patched container. For built-in HTTP/HTTPS manifest & payload downloads, Nyzro uses native **WinHTTP** on Windows and system **`curl`** on Linux/macOS; on **Android** (where `curl` is absent from the app `PATH`), use the **BYO-Downloader mode** (`OkHttp` / `UnityWebRequest` / `HttpURLConnection` + `nyzro_updater_check_json` + `nyzro_updater_apply_local_patch`).

### Full C-ABI Surface (`85` Exports in `nyzro_sdk.h`)

Beyond VFS mounting (`76` core exports) and the 3-mode Auto-Updater, `nyzro_sdk` exposes the full archiver engine, **Custom Engine Allocator (`nyzro_set_allocator`, `nyzro_allocator_stats_json`)**, **SDK Debug Logging (`nyzro_sdk_set_debug` / `NYZRO_SDK_DEBUG=1`, with automatic `NYZLIC-*` & home-path redaction)**, and **Nyzro ML In-VRAM AI Streaming (`9` `nyzro_ml_*` exports)** through one panic-safe C interface:

* **Nyzro ML Universal In-VRAM & Zero-Disk AI Streaming (`nyzro_ml_*`):** Pack any AI model (`.safetensors`, Multi-Shard model folders / `.index.json`, `.gguf` v2/v3, `.onnx` — supporting `BF16`, `F16`, `F32`, `FP8`, plus lossless containering for pre-quantized `Q4_K`/`Q8_0` GGUFs, zero calibration) into AES-256-GCM encrypted + Reed-Solomon `.nzo` containers (`nyzro_ml_pack_model`), inspect VRAM budgets in `< 1 ms` (`nyzro_ml_inspect_json`), stream compressed `NYML v1` weights zero-disk straight into GPU VRAM over Vulkan / Metal / DX12 (`nyzro_ml_open_nzo`, `nyzro_ml_open_model`), run fused on-the-fly compressed `GEMV` (`nyzro_ml_gemv_f32`) or on-GPU BF16 scratch decompression (`nyzro_ml_decompress_bf16`). Wrappers included in `python/nyzro_ml.py` (with optional PyTorch/ComfyUI `nn.Linear` adapter), `cpp/NyzroMl.hpp`, and `unity/Runtime/NyzroMlRuntime.cs`. CLI counterparts: `nyzro ml-pack`, `nyzro ml-inspect`, `nyzro ml-bench`.

* **Overlay Priority Stacks (`NyzroMountStack`):** Layer base packs, DLCs, hotfix `.nzo` archives, and priority weights into one unified lookup handle (`nyzro_vfs_stack_*`).
* **In-Memory Buffer Compression & Profiling:** `nyzro_compress_buffer`, `nyzro_decompress_buffer`, and `nyzro_profile_buffer_json` (compress/decompress savegames, network packets, or ML tensors in RAM without touching disk).
* **VFS Background Prefetching & Safe Teardown:** `nyzro_vfs_prefetch_json`, `nyzro_vfs_prefetch_clear`, `nyzro_vfs_set_verify_on_read`, `nyzro_unmount_archive_ex` (grace-timeout + double-free safe), and `nyzro_shutdown_all`.
* **Live Job Control, License App-Binding & Programmatic Archiver:** `NyzroJobControl` (`create` / `destroy` / `cancel` / `set_paused` / `set_resources` for live CPU/thread throttling), optional `app_id` commercial license binding, `nyzro_pack_ex` / `unpack_ex` / `verify_ex` (with Reed-Solomon repair), `nyzro_inspect_json`, `nyzro_convert_to_nzo`, `nyzro_detect_gpu_json`, `nyzro_set_log_callback`, and thread-local JSON errors (`nyzro_last_error`).

---

## 4. Runtime Safety, FPS Throttling & Mobile CPU-Only Builds

* **3-Tier `GameVfs` Presets (`game-vfs-fast` L3, `game-vfs-balanced` L9, `game-vfs` L19 default):** Recommended SDK shipping default (`NYZRO_PROFILE_GAME_VFS = 3`, `game-vfs` L19). Packs into `2 MiB` folder-local solid blocks using **maximum build-time `Zstd Level 19`**, `Order-1 rANS` / `GpuLzRans`, and fast asset transforms (`Vdds`/`KTX2`, `Vmesh` `STL`/`GLB`, `Vexe`, `Vwav`) for minimal download size (**deliberately investing build time at compile/pack step**), while keeping runtime game streaming at **~1+ GB/s** (`< 2 ms` block seek, **never** slow runtime decoders like `LZMA2`/`PPMd`/`Brotli`). Use `game-vfs-fast` (L3) or `game-vfs-balanced` (L9) for rapid dev iterations, and `-p max` (`ULTRA`) only for offline installers where runtime random-access latency does not matter.
* **Full Game GPU Ownership:** VFS mounts default to `useGpu = false` so the running game keeps 100% of GPU compute/render capacity with zero VRAM contention.
* **Dynamic Developer FPS/CPU/Throughput Throttling:**
  * Call `nyzro_vfs_set_budget_ex(handle, max_concurrent_decodes, max_throughput_mb_s, allow_gpu, throttle_foreground_reads)` (or C++/C# `set_gameplay_safe_budget()` -> `2` workers, `200 MiB/s`, `allowGpu = false`) during active gameplay, or `set_unlimited_budget()` during loading screens.
  * Inspect live cache hits, cold bytes decoded, and active decodes via `nyzro_vfs_get_stats`.
* **CPU-Only Mobile / Server Flag (`--no-default-features`):** Compiles `nyzro-core` and `nyzro-ffi` without desktop GPU (`wgpu`/shader) runtime overhead — designed for Android (`arm64-v8a` / `armeabi-v7a`) and headless Linux patch/build servers.
* **Encrypted Builds:** Full AES-256-GCM support for payloads, manifests, and `.nyzd` delta patches via `--password`.

---

## 5. Verified Game-VFS Benchmarks

Measured on Windows 11 x64 (`i7-13700F`, `256 MiB` LRU cache, `8` reader threads — full methodology & tables in **[Verified Benchmarks](BENCHMARKS.md)**):

| Workload | Raw Size | `game-vfs` `.nzo` | vs `LZ4` Size Ref | Mount Latency | Cold 1T Decode | Cached 8T Read |
|---|---:|---:|---:|---:|---:|---:|
| **Unity 3D Game Slice (121 files)** | 159.55 MiB | **36.68 MiB** (22.99%) | — | **0.88 ms** | **494.3 MiB/s** | **2,603.7 MiB/s** |
| **DirectX 3D Game Assets (`.dds`/3D, 173 files)** | 260.81 MiB | **156.45 MiB** (59.99%) | Smaller & faster than `WinRAR -m5` | **1.12 ms** | **512.1 MiB/s** | **1,784.4 MiB/s** |
| **Mixed Files (Silesia, 12 files)** | 202.12 MiB | **54.71 MiB** (27.07%) | **-26.5%** vs `LZ4 -9` · **-42.8%** vs `LZ4 -1` | **0.67 ms** | **325.6 MiB/s** | **1,326.8 MiB/s** |
| **Native Binary (`rust-lld.exe`)** | 208.37 MiB | **43.60 MiB** (20.92%) | **-28.1%** vs `LZ4 -9` · **-42.6%** vs `LZ4 -1` | **0.70 ms** | **318.3 MiB/s** | **1,055.8 MiB/s** |

---

## 6. Platform Support & Offline Licensing

| Platform / Target | Status | Details |
|---|---|---|
| **Windows x64** | **Prebuilt & Hardware-Verified (`nyzro_sdk.dll`)** | Turnkey Unity UPM, Godot 4, Unreal 5, Ren'Py, GameMaker, Node.js/RPG Maker MZ, LuaJIT, Rust, Go, C/C++17, C#/.NET, Python |
| **Linux x64 / macOS ARM64** | **Prebuilt (CI-Built & Tested)** | `libnyzro_sdk.so` / `libnyzro_sdk.dylib` (CPU-only `--no-default-features`, same 85-export C-ABI + wrappers) |
| **Android ARM64 / ARMv7** | **Prebuilt CPU-Only `.so` (`cargo-ndk`)** | `bin/android-{arm64,armv7}/libnyzro_sdk.so` + native `Java_eu_nyeo_nyzro_NyzroSdk_*` JNI (`android/NyzroSdk.kt`/`.java`); device validation pending |
| **Consoles (PS5 / Xbox / Switch)** | **Enterprise NDA** | Custom static libraries via [`info@nyeo.eu`](mailto:info@nyeo.eu) |

* **30-Day Free Local Evaluation:** Works immediately out of the box with no key or registration (logs one evaluation notice to `stderr` and `OutputDebugStringA`).
* **Commercial / Public Shipping (`NYZLIC-1`):** Contact **[`info@nyeo.eu`](mailto:info@nyeo.eu)** or open a licensing ticket on our **[Nyeo Discord](https://discord.gg/cNv8P6ecm2)** for offline Ed25519-signed licenses (`Indie` / `Studio` / `Enterprise`). Activate via `NyzroLicense.SetLicenseKey(...)`, `NYZRO_SDK_LICENSE_KEY`, or `nyzro_sdk.lic` next to your binary — **zero cloud DRM, zero telemetry**.
* Full terms: [`LICENSE_SDK_COMMERCIAL.md`](../LICENSE_SDK_COMMERCIAL.md) · [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md).

---

[Back to README](../README.md) · [Benchmarks & Methodology](BENCHMARKS.md) · [Serverless `.nyzd` Delta Patching](DELTA_PATCHING.md) · [Desktop Studio & CLI Reference](DESKTOP_AND_CLI.md)
