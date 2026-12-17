# Nyzro Developer & Game Engine SDK

> **Copyright (c) 2026 Nyeo. All Rights Reserved.**  
> **30-Day Free Local Trial:** Full hardware speed with **no license key required** for 30 days.  
> **Commercial Licensing (`Indie` / `Studio` / `Enterprise`):** [Discord](https://discord.gg/cNv8P6ecm2) · `info@nyeo.eu` · <https://nyeo.eu>  
> **License Terms:** See [`LICENSE_SDK_COMMERCIAL.md`](../LICENSE_SDK_COMMERCIAL.md).

---

## SDK Verification & Benchmark Status (`v0.2.4` Baseline · `v0.2.5` Additions Verified)

> **Transparency first:** Every row below explicitly shows which integrations were **live-verified on real hardware** (`Windows 11 x64`, `i7-13700F`, `RTX 4060` — full multi-engine matrix measured on `v0.2.4` release binaries on a `95.66 MiB -> 19.11 MiB` `game-vfs` pack with a `39.4 KiB` `.nyzd` delta patch; `v0.2.5` additions `nyzro_set_allocator`, `nyzro_sdk_set_debug`, `ZstdDict`, and `nyzro-unpack rescue` live-verified on `v0.2.5`) and which ones are **CI-only or still untested**.

| SDK Integration / Engine | Bundle Path | Status | Measured Results / Notes (`v0.2.4` / `v0.2.5`) |
|---|---|---|---|
| **Unity 6 (`6000.0.85f2`) UPM** | `unity/` | **Verified (Live 3D URP Build)** | Full build `1,184.49 -> 744.73 MiB` (`-37.13%`), **`16 ms`** live mount+load, `0.73 ms` median VFS mount, `1,686.9 MiB/s` cached 8T, `66.3 KiB` `.nyzd` patch (`99.99%` saved) |
| **Godot 4 .NET (`4.8-stable` C#)** | `godot/NyzroGodotVfs.cs` | **Verified (Live Runtime)** | **`0.16 ms`** mount, `508.6 MiB/s` cold, **`5,753.2 MiB/s`** cached, `1.71 s` `.nyzd` delta patch + remount, `100%` SHA-256 |
| **Ren'Py (`8.3.7`)** | `renpy/nyzro_renpy.rpy` | **Verified (Live Runtime)** | Lint + live `renpy.loader.load_core()` hook passed, **`0.26 ms`** mount, `419.8 MiB/s` cold, **`1,559.9 MiB/s`** cached, `1.61 s` `.nyzd` patch + remount, `100%` SHA-256 |
| **LÖVE2D (`11.5`) / LuaJIT FFI** | `lua/nyzro_ffi.lua` | **Verified (Live Runtime)** | **`0.22 ms`** mount, `499.1 MiB/s` cold, **`3,213.2 MiB/s`** cached, `1.83 s` Ed25519-signed HTTP `.nyzd` update, `100%` SHA-256 |
| **Custom C / C++17 Engines & `GameUpdater.exe`** | `include/`, `cpp/`, `cmake/`, `examples/` | **Verified (MinGW `g++ -O2`)** | Inhouse/proprietary C/C++ engines (`85` C99 exports incl. `nyzro_set_allocator` & `nyzro_sdk_set_debug`, `0` external DLLs): **`0.19 ms`** mount, `553.9 MiB/s` cold, **`4,265.5 MiB/s`** cached, `GameUpdater.exe` signed HTTP update `2.05 s` |
| **C# / .NET (`8.0` / `10.0`)** | `csharp/NyzroSdk.cs` | **Verified (`.NET 8.0.428`)** | **`0.21 ms`** mount, `542.2 MiB/s` cold, **`7,077.0 MiB/s`** cached, `NyzroEntryStream` + signed HTTP update `1.82 s`, `100%` SHA-256 |
| **Python (`3.12`) VFS & AI ML** | `python/nyzro_sdk.py`, `nyzro_ml.py` | **Verified (`test_python_sdk` + `test_ml_sdk`)** | **`0.21 ms`** mount, `461.6 MiB/s` cold, **`1,704.4 MiB/s`** cached, `nyzro_updater_cli.py` `1.91 s`; RTX 4060 ML FFI `100%` bit-exact (`214.88 GB/s` GEMV) |
| **Node.js / TS / Electron** | `nodejs/nyzro_sdk.mjs` | **Verified (Node `v23.11.1` + `koffi`)** | **`0.25 ms`** mount, `563.1 MiB/s` cold, **`6,388.4 MiB/s`** cached, `1.94 s` signed HTTP `.nyzd` update, `100%` SHA-256 *(RPG Maker MZ IDE plugin runtime untested)* |
| **Safe Rust (`nyzro-sdk` crate)** | `rust/` | **Verified (`cargo --release`)** | **`0.18 ms`** mount, `774.0 MiB/s` cold, **`6,358.8 MiB/s`** cached, signed updater check passed |
| **Go (`1.27.5` `cgo`)** | `go/nyzro.go` | **Verified (`go test` + MinGW `gcc`)** | **`< 0.52 ms`** mount, `754.9 MiB/s` cold, **`8,075.3 MiB/s`** cached, signed updater check passed, `100%` SHA-256 |
| **Free Standalone Unpacker** | `nyzro-unpack/` | **Verified (Win64 + Linux CI)** | `nyzro-unpack` up to **`867.5 MiB/s`** (`silesia`), `nyzro-unpack rescue` heals FEC corruption in **`19 ms`**, `nyzro_unpack.dll` (`7` exports) verified |
| **GameMaker (`nyzro_gm_bridge.c`)** | `gamemaker/` | **Partial (C-Bridge Verified; GML IDE Untested)** | `nyzro_gm_bridge.dll` compiled & tested live via GameMaker `double`/ptr ABI (`0.20 ms` mount, `588.5 MiB/s` cold, `100%` SHA-256); GameMaker IDE/GML runtime untested |
| **Godot 4 GDScript GDExtension** | `godot/NyzroGodotExtension.hpp` | **Untested (Source Only)** | C++ GDExtension source provided (`module_registration.cpp`, `CMakeLists.txt`); requires local `godot-cpp` build |
| **Unreal Engine 5 (`5.3+`)** | `unreal/NyzroVfs.uplugin` | **Untested (Source Only)** | Plugin source, `.Build.cs`, `FNyzroArchiveMount` & `UNyzroUpdaterSubsystem` provided; live UE5 Editor/packaged build not yet tested |
| **Android (Java / Kotlin / JNI)** | `android/`, `bin/android-*/` | **CI-Built Only (Device Untested)** | `arm64-v8a` & `armeabi-v7a` `libnyzro_sdk.so` + `libnyzro_unpack.so` compiled via `cargo-ndk` in CI; real Android device validation pending |
| **Linux x64 & macOS ARM64** | `bin/linux-x64/`, `bin/macos-arm64/` | **CI-Tested Only (No Bare-Metal Desktop QA)** | Compiled & unit-tested in GitLab CI (`Linux x64`) and GitHub Actions (`macOS ARM64`); real SteamOS / macOS game reports welcome |
| **Consoles (PS5 / Xbox / Switch)** | Enterprise NDA | **On Request (NDA)** | Custom static SDK libraries built under studio NDA via `info@nyeo.eu` |

> *Running an untested target (UE5, GameMaker IDE, Godot GDExtension, RPG Maker MZ, Android device, SteamOS, or macOS)? Share your results via [GitHub Issues](https://github.com/NyboTV/Nyzro/issues) or [Discord](https://discord.gg/cNv8P6ecm2) to get credited in our verified matrix.*

---

## Standard Game Export vs. Nyzro SDK — Size, Speed & Update Comparison (`v0.2.4` Baseline · Verified Parity on `v0.2.5`)

Measured side-by-side on `Windows 11 x64` (`i7-13700F`, NVMe SSD) via `nyzro_sdk.dll` across real game workloads from **200 MiB to 9+ GiB**:

| Game Size / Workload | Standard Export (`Raw` / `.pck` / `.rpa` / Loose) | Standard ZIP (`.love` / Store ZIP) | Nyzro `game-vfs` (`.nzo`) | Space Saved | Zero-Disk Mount & Read (`nyzro_sdk.dll`) | Small Update Download (Standard vs. `.nyzd`) |
|---|---:|---:|---:|---:|---|---|
| **Small — Mixed Assets (`202.12 MiB`, 12 files)** | `202.12 MiB` | `65.06 MiB` (`DEFLATE -6`) | **`50.49 MiB`** *(L19)* · `55.26 MiB` *(L9)* · `60.55 MiB` *(L3)* | **-75.0%** vs Raw · **-22.4%** vs ZIP | **`0.28 ms`** mount · `516.8 MiB/s` cold · **`1,664.7 MiB/s`** 8T cached | `50.49 MiB` full vs. **`52.5 KiB`** `.nyzd` (**-99.90%**) |
| **Medium — 20k+ Loose Files (`1,433.11 MiB`, `20,295` files)** | `1,433.11 MiB` *(500 files OS read: **`1,942.1 ms`**)* | `977.45 MiB` *(500 files: `74.4 ms`)* | **`630.81 MiB`** | **-56.0%** vs Loose · **-35.5%** vs ZIP | `27.87 ms` mount · 500 files **`93.6 ms`** cold (**20.7x** vs OS) · **`10.9 ms`** cached (**178x** vs OS) | Re-ship loose files / `977 MiB` ZIP vs. tiny `.nyzd` delta |
| **Medium — Live Unity 6 3D URP Full Game (`1,184.49 MiB`)** | `1,184.49 MiB` (`960.55 MiB` scenes) | — | **`744.73 MiB`** (`460.43 MiB` `.nzo`) | **-37.1%** full game · **-52.1%** scenes | **`0.73 ms`** mount (`16 ms` in-game bundle load) · **`1,686.9 MiB/s`** 8T cached | `460.4 MiB` full vs. **`66.3 KiB`** `.nyzd` (**-99.99%**) |
| **Large — Godot `.pck` Pre-Compressed (`3,317.76 MiB` / `3.24 GiB`)** | `3,317.76 MiB` *(uncompressed `.pck`)* | `3,187.83 MiB` (`74.71 s`) | **`3,140.14 MiB`** (`39.61 s`, **1.9x** faster than ZIP) | **-5.4%** *(honest: already pre-compressed media)* | **`0.92 ms`** mount · `608.0 MiB/s` cold · **`1,462.8 MiB/s`** 8T · `p50` seek `1.86 ms` | `3,317.8 MiB` `.pck` vs. **`214.0 KiB`** `.nyzd` on `64 KiB` edit (**-99.993%**) |
| **Very Large — Ren'Py Game (`9,292.47 MiB` / `9.07 GiB`, `8,016` files)** | `9,292.47 MiB` *(uncompressed `.rpa`)* | `9,201.10 MiB` (`252.92 s`, `-0.98%`) | **`4,884.99 MiB`** (`32.22 s`, **7.85x** faster than ZIP) | **-47.4%** (`-4.30 GiB`) vs `.rpa` · **-46.9%** vs ZIP | **`10.96 ms`** mount · `488.4 MiB/s` cold · **`1,667.8 MiB/s`** 8T · 200 files (396 MiB) in **`0.64 s`** (`616 MiB/s`) | `9.07 GiB` `.rpa` / `4.77 GiB` full vs. sub-MB `.nyzd` |

> **Honest Engineering Takeaway:**
> * On **uncompressed assets, Unity bundles, Ren'Py PNGs/scripts, textures, meshes, and multi-thousand-file builds**, Nyzro shrinks the shipped build by **`37%–56%`** (up to **`-4.30 GiB`** on a single `9.07 GiB` game) while cutting multi-file load time by up to **`20x–178x`** vs. loose files.
> * On **already pre-compressed containers** (`.mp4`, `.ogg`, `.webp`, or pre-compressed Godot `.pck`), compression savings are naturally modest (~`5%`) — there, the decisive win is **`< 1 ms` Zero-Disk mounting** plus **`99.9%+` smaller `.nyzd` delta updates** (`214 KiB` instead of re-downloading `3.24 GiB`).

### Verified Runtime Features (`nyzro_sdk.dll` on `v0.2.5`)
* **Custom Engine Memory Allocator (`nyzro_set_allocator` + `nyzro_allocator_stats_json`):** Route 100% of SDK heap allocations through your engine's allocator (`FMemory`, custom arena, console heap) with zero overhead when unset (`126,844` verified custom allocations across a 21k-file VFS mount, `0` leaks).
* **SDK Debug Diagnostics (`nyzro_sdk_set_debug` / `NYZRO_SDK_DEBUG=1`):** Structured diagnostic log to file or `stderr` with automatic redaction of `NYZLIC-*` keys and user home paths so developers can safely share bug reports.
* **AES-256-GCM Encrypted VFS (Asset Protection):** `Plain` (`0.28 ms` mount / `516.8 MiB/s` cold / `1,664.7 MiB/s` 8T cached) vs. **`Encrypted Payload`** (`29.44 ms` one-time Argon2id mount / `433.8 MiB/s` cold / **`1,812.7 MiB/s`** 8T cached) vs. **`Encrypted Payload + Filenames`** (`65.02 ms` mount / `418.8 MiB/s` cold / **`1,796.1 MiB/s`** 8T cached) — **zero cached gameplay penalty**.
* **`NyzroMountStack` (3-Layer `Base` + `DLC` + `Mod-Override`):** `0.75 ms` setup for 3 stacked archives, **`4.76 µs`** average priority lookup + read, verified dynamic unmount fallback (`Mod -> DLC -> Base`).
* **Gameplay-Safe Bandwidth Cap (`set_budget_ex`):** Tested with `200 MiB/s` cap on the `3.24 GiB` `.pck` archive — measured **`194.7–198.1 MiB/s`** steady throughput with zero frame-time spikes (`useGpu = false` default).

### Live 120-FPS GPU Frame-Time Jitter Under Background VFS Streaming (`RTX 4060`, `3.24 GiB` `.nzo`)

Real GPU render loops running while background threads continuously stream 1 MiB ranges from a `3.24 GiB` `.nzo` archive (`useGpu = false` default):

| Engine / GPU Backend | Scenario | Avg Frame | `p99` Frame | Max Frame | Dropped (`120` / `60 FPS`) | Background Stream Rate |
|---|---|---:|---:|---:|---:|---:|
| **Native Vulkan (`wgpu 31`, 1080p Shader)** | Nyzro VFS Gameplay-Budget (`200 MiB/s`) | `1.98 ms` | **`3.92 ms`** | `4.07 ms` | **`0` / `0`** *(480f)* | `73.5 MiB/s` (`294 MiB`) |
| **Native Vulkan (`wgpu 31`, 1080p Shader)** | Nyzro VFS Unthrottled (`4T`) | `4.91 ms` | **`7.05 ms`** | `7.94 ms` | **`0` / `0`** *(480f)* | **`977.5 MiB/s`** (`3.82 GiB`) |
| **Godot `4.8-stable` (Vulkan 3D, 64 PBR Meshes)** | Baseline (3D Scene Only) | `0.22 ms` | `0.37 ms` | `0.43 ms` | `0` / `0` *(360f)* | `0 MiB/s` |
| **Godot `4.8-stable` (Vulkan 3D + `NyzroGodotVfs`)** | Nyzro VFS Gameplay-Budget (`200 MiB/s`) | `0.24 ms` | **`0.41 ms`** *(+0.04 ms)* | `0.69 ms` | **`0` / `0`** *(360f)* | **`198.1 MiB/s`** |
| **Godot `4.8-stable` (Vulkan 3D + `NyzroGodotVfs`)** | Nyzro VFS Unthrottled (`4T`) | `0.28 ms` | **`0.50 ms`** *(+0.12 ms)* | `0.77 ms` | **`0` / `0`** *(360f)* | **`1,077.5 MiB/s`** |
| **LÖVE `11.5` (OpenGL 3.3 + LuaJIT FFI)** | Baseline (GLSL Shader + 400 Quads) | `1.81 ms` | `2.88 ms` | `3.20 ms` | `0` / `0` *(360f)* | `0 MiB/s` |
| **LÖVE `11.5` (OpenGL 3.3 + `nyzro_ffi.lua`)** | Nyzro VFS Gameplay-Budget (`200 MiB/s`) | `1.79 ms` | **`2.98 ms`** *(+0.10 ms)* | `8.34 ms` | `1` / **`0`** *(360f)* | `71.9 MiB/s` |
| **LÖVE `11.5` (OpenGL 3.3 + `nyzro_ffi.lua`)** | Nyzro VFS Unthrottled | `1.81 ms` | **`3.00 ms`** *(+0.12 ms)* | `10.63 ms` | `1` / **`0`** *(360f)* | **`288.1 MiB/s`** |

---

## Overview

The **Nyzro SDK** (`nyzro_sdk.dll` on Windows x64; portable CPU-only `--no-default-features` C-ABI target for Linux/SteamOS, macOS, and Android ARM64) exposes the `nyzro-core` Zero-Disk VFS, Binary Delta-Patching, and Lossless Codec engine over a panic-safe C-ABI with zero external runtime DLL dependencies:

- **Full C-ABI Surface (`85` Exports):** In addition to Zero-Disk VFS (`76` core exports, including `nyzro_set_allocator`, `nyzro_allocator_stats_json`, and `nyzro_sdk_set_debug`) and Auto-Updater, `nyzro_sdk` exposes **Nyzro ML In-VRAM & Zero-Disk AI Streaming (`9` `nyzro_ml_*` exports)**, `NyzroMountStack` overlay priority stacks (`nyzro_stack_*`), in-memory buffer compression/profiling (`nyzro_compress_buffer`, `nyzro_decompress_buffer`, `nyzro_profile_buffer_json`), VFS prefetching (`nyzro_vfs_prefetch_json`, `nyzro_vfs_prefetch_clear`), live `NyzroJobControl` (pause/cancel/CPU-thread throttling), programmatic `pack` / `unpack` / `verify --repair` / `convert`, optional `nyzro_sdk_set_app_id` license binding, `nyzro_set_log_callback`, and thread-local JSON errors (`nyzro_last_error`).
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

> See the **[SDK Verification & Benchmark Status](#sdk-verification--benchmark-status-v024-baseline--v025-additions-verified)** table at the top of this document for live test status, hardware measurements, and untested targets.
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
3. **Commercial Shipping ([Discord](https://discord.gg/cNv8P6ecm2) / `info@nyeo.eu`):** Request an offline Ed25519 `NYZLIC-1` license (`Indie` / `Studio` / `Enterprise`) directly on our [Discord](https://discord.gg/cNv8P6ecm2) or via `info@nyeo.eu`. Optionally bind `nyzro_sdk_set_app_id("com.studio.game")` before setting the license, and activate offline via:
   - `nyzro_sdk_set_license_key("NYZLIC-1.<payload>.<sig>")`, **or**
   - `NYZRO_SDK_LICENSE_KEY` environment variable, **or**
   - `nyzro_sdk.lic` placed next to `nyzro_sdk.dll` / `libnyzro_sdk.so` / `libnyzro_sdk.dylib`.
