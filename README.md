<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/nyzro_banner_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/nyzro_banner_light.svg">
    <img alt="Nyzro — Zero-Disk Game VFS SDK & Bit-Exact .nzo Archiver" src="docs/charts/nyzro_banner_dark.svg" width="900">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/NyboTV/Nyzro/releases/latest">
    <img src="https://img.shields.io/github/v/release/NyboTV/Nyzro?style=for-the-badge&color=2563eb&label=Release" alt="Latest Release">
  </a>
  <a href="https://github.com/NyboTV/Nyzro/releases/latest">
    <img src="https://img.shields.io/github/downloads/NyboTV/Nyzro/latest/total?style=for-the-badge&color=0ea5e9&label=Latest%20Downloads" alt="Latest Release Downloads">
  </a>
  <a href="https://github.com/NyboTV/Nyzro/releases">
    <img src="https://img.shields.io/github/downloads/NyboTV/Nyzro/total?style=for-the-badge&color=16a34a&label=Total%20Downloads" alt="Total Downloads">
  </a>
  <a href="https://www.npmjs.com/package/@nyeo/nyzro-sdk">
    <img src="https://img.shields.io/npm/v/@nyeo/nyzro-sdk?style=for-the-badge&color=cb3837&logo=npm&logoColor=white&label=npm%20SDK" alt="npm @nyeo/nyzro-sdk">
  </a>
  <a href="https://discord.gg/cNv8P6ecm2">
    <img src="https://img.shields.io/badge/Discord-Nyeo%20Community-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Nyeo Discord">
  </a>
  <a href="https://trello.com/b/2XkGXaHk/nyzro-public-roadmap">
    <img src="https://img.shields.io/badge/Roadmap-Trello%20Public%20Board-0052CC?style=for-the-badge&logo=trello&logoColor=white" alt="Nyzro Public Roadmap">
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Game%20VFS-Unity%20%7C%20Godot%20%7C%20UE5%20%7C%20Ren'Py-0891b2?style=for-the-badge" alt="Zero-Disk Game VFS SDK">
  <img src="https://img.shields.io/badge/Delta%20Patches-.nyzd%2099%25%20smaller-15803d?style=for-the-badge" alt="Binary Delta Patching">
  <img src="https://img.shields.io/badge/Platforms-Win%20%7C%20Linux%20%7C%20macOS%20%7C%20Android-1e293b?style=for-the-badge" alt="Multi-Platform SDK">
  <a href="LICENSE.md">
    <img src="https://img.shields.io/badge/License-Free%20Personal%20%2F%20Commercial%20SDK-475569?style=for-the-badge" alt="Free Personal / Commercial SDK">
  </a>
</p>

<h3 align="center">
  Fast, bit-exact <code>.nzo</code> desktop archiver with self-healing Reed-Solomon recovery — plus a Zero-Disk Game VFS &amp; serverless <code>.nyzd</code> binary patch SDK for Unity, Godot 4, Unreal Engine 5, and Ren'Py.
</h3>

<p align="center">
  <a href="#-quick-start">Quick Start</a> ·
  <a href="#-game-engines--serverless-nyzd-updates">Game VFS &amp; Delta SDK</a> ·
  <a href="docs/BENCHMARKS.md">Benchmarks &amp; Methodology</a> ·
  <a href="docs/DELTA_PATCHING.md">Delta Patching (.nyzd)</a> ·
  <a href="docs/SDK_AND_VFS.md">SDK Guide</a> ·
  <a href="docs/DESKTOP_AND_CLI.md">Studio &amp; CLI Guide</a> ·
  <a href="https://trello.com/b/2XkGXaHk/nyzro-public-roadmap">Public Roadmap</a> ·
  <a href="PRIVACY.md">Privacy</a> ·
  <a href="#-free-personal-use-community-tier--commercial-licensing">Licensing</a>
</p>

---

## Why Nyzro?

**Nyzro** combines two pure-Rust products built for speed, integrity, and real-world game/archive workloads:

1. **Nyzro Desktop Studio & CLI (`NyzroStudio.exe` / `nyzro.exe`)** — A clean, native pure-Rust (`egui` / `eframe`) `.nzo` archiver & built-in file explorer in **12 languages** (Dark/Light/Auto theme, Simple & Expert mode); opens and converts `.zip`, `.rar` (RAR4/RAR5), `.7z`, `.tar*`, `.gz`, `.zst`, `.xz`, `.bz2`, and `.nzo`; calibrates automatically to your PC hardware; includes an **AI Model Shrinker** tab (lossless GPU VRAM compression for `.safetensors` / `.gguf` / `.onnx`), **SHA-256** verify-on-write, **AES-256-GCM + Argon2id** encryption (with optional encrypted filenames), **Reed-Solomon auto-repair** (`3%` default in Studio GUI, `0–50%` configurable in Studio & CLI), multi-volume `.nzo.001` splitting, optional Media Shrink (`--media-optimize`), and serverless `.nyzd` delta patching (`diff`/`patch`) — **100% free forever for personal use** (zero nag screens, zero trial popups, no license keys).
2. **Zero-Disk Game VFS, AI Runtime & `.nyzd` Delta Patch SDK (`nyzro_sdk.dll` / `@nyeo/nyzro-sdk`)** — Mount compressed `.nzo` asset bundles in **< 1 ms (`0.40–1.12 ms`)** directly into memory without extracting temp folders (**`16 ms`** end-to-end in a live Unity 6 3D URP build, shrinking `1,184.49 MiB -> 744.73 MiB` / **`-37.13%`**), stream background assets at **`1,077.5 MiB/s`** with **`0` dropped 120-FPS frames** (`+0.04–0.12 ms` p99 across Native Vulkan, Godot 4.8 & LÖVE 11.5 on RTX 4060), shrink local BF16/FP16 AI models by **30–65% VRAM (`Cosine = 1.000000`)**, and update even **`960+ MiB` monolithic `.bundle` builds** or giant `3+ GiB` packages with tiny **`.nyzd` binary delta patches (`66.3 KiB`–`11 MiB`, `98.9–99.99%` smaller downloads)** hosted on MEGA, itch.io, Patreon, Gofile, or GitHub Releases — **no patch server needed**.

> **Benchmark Snapshot (`Nyzro v0.2.4` full suite + `v0.2.5` verified deltas · `i7-13700F` + `RTX 4060`):**
> * **Live Unity 6 3D URP Full Game (`1,184.49 MiB` Baseline):** Slim Nyzro build drops total folder size to **`744.73 MiB` (`-37.13%`)**; `960.55 MiB` of 3D scenes compress to **`460.43 MiB` (`-52.07%`)** and mount live zero-disk in **`16 ms`** (`0.73 ms` SDK mount / `1,686.9 MiB/s` cached), while a `4 KiB` mid-bundle update builds a **`66.3 KiB` `.nyzd` patch (`99.99%` saved)** in **`5.33 s`**.
> * **DirectX 3D Game Assets (`.dds` Textures & 3D, 260.81 MiB, 173 files):** Every Nyzro profile beats `WinRAR 7.23 -m5 -s` (`158.69 MiB` / `6.96s` / `331 MiB/s` unpack) and `7-Zip 26.01 -mx9` (`151.79 MiB` / `34.69s` / `129 MiB/s`) — `nyzro fast` finishes in **1.59 s** (`919 MiB/s` unpack), and `nyzro optimal` hits **149.97 MiB** in **10.86 s** (`3.19x` faster pack & `2.89x` faster unpack than `7-Zip -mx9`).
> * **Mixed Files (*Silesia*, 202.12 MiB), Linker Binaries (`rust-lld.exe`, 208.37 MiB) & Source (`linux-6.12.tar`, 1,474.48 MiB):** `nyzro max` beats `7-Zip -mx9` on *Silesia* (**42.01 vs 46.43 MiB**, **1.16x faster** pack) and `linux-6.12.tar` (**132.87 vs 134.44 MiB**, **3.4x less RAM**); `nyzro optimal` also beats `7-Zip -mx9` on *Silesia* (**43.29 vs 46.43 MiB**, **4.02x faster** at **10.81 s**) and `7-Zip -mx5` on `rust-lld.exe` (**32.53 vs 34.89 MiB**, **2.27x faster** pack at **15.61 s**, **240.8 MiB/s** unpack).
> * **3-Engine 120-FPS GPU Frame-Time Jitter & AI Model Shrinker (`RTX 4060`):** Streaming a `3.24 GiB` `.nzo` archive at `200 MiB/s`–`1,077.5 MiB/s` during active GPU rendering adds only **`+0.035–0.121 ms` p99** with **`0` dropped 60/120-FPS frames** (Native Vulkan `wgpu 31`, Godot `4.8-stable` 3D Forward+, LÖVE `11.5` OpenGL); lossless AI weight compression shrinks `Qwen2.5-1.5B` by **`-30.08%`** (`214.88 GB/s` fused Vulkan GEMV, `Cosine = 1.000000`), `SD-VAE` by **`-65.45%`**, and `Whisper-Small` by **`-64.28%`**.
> * **Multi-Gigabyte Real-World Workloads & Archive Conversion:** A small-file Mod Manager app tree (`21,034` files, `1.40 GiB`) packs to **611.59 MiB** in **43.44 s** (`optimal`, `v0.2.4`) or **630.82 MiB** in **29.00 s** (`game-vfs`, verified `v0.2.5`) vs `7-Zip -mx5` `892.09 MiB` (`74.68 s` / `44.26 s`); a **9.07 GiB** Ren'Py Visual Novel build (`8,016` files) shrinks to **4,885.82 MiB** (`4.77 GiB`) in **30.93 s** (`15.04 s` / `263 MiB` unpack RAM, `v0.2.4`) vs `WinRAR -m5 -s` `9,149 MiB` (`278 s`); `nyzro convert` shrinks a `1,030.18 MiB` `.zip` by **-117.00 MiB** and even beats an existing `583.60 MiB` `.7z` by **-7.78 MiB** with **2.3x faster unpack** (`546 MiB` RAM). → **[Full Benchmark Tables & Versioned Methodology](docs/BENCHMARKS.md)**

---

## 📦 Quick Start

Download from **[Latest GitHub Release](https://github.com/NyboTV/Nyzro/releases/latest)**:

| Download | Purpose | Notes |
|---|---|---|
| [`Nyzro-Setup-0.2.5-x64.exe`](https://github.com/NyboTV/Nyzro/releases/latest) | Full Windows x64 Installer | Installs `NyzroStudio.exe`, `nyzro.exe`, Win11 Explorer context menu & optional SDK *(Microsoft Store MSIX in certification)* |
| [`Portable .nzo (19.72 MiB)`](https://github.com/NyboTV/Nyzro/releases/latest) · [`.zip (31.43 MiB)`](https://github.com/NyboTV/Nyzro/releases/latest) | Portable Windows Studio + CLI | **-37.26% smaller** as `.nzo` *(incl. 3% Reed-Solomon auto-repair)*; zero registry writes |
| [`Linux .nzo (15.85 MiB)`](https://github.com/NyboTV/Nyzro/releases/latest) · [`.tar.gz (23.77 MiB)`](https://github.com/NyboTV/Nyzro/releases/latest) | Linux x64 Bundle *(CI Build)* | **-33.32% smaller** as `.nzo` *(incl. 3% Reed-Solomon parity)*; CPU-only binaries |
| [`macOS .nzo (11.46 MiB)`](https://github.com/NyboTV/Nyzro/releases/latest) · [`.tar.gz (19.33 MiB)`](https://github.com/NyboTV/Nyzro/releases/latest) | macOS Apple Silicon *(CI Build)* | **-40.71% smaller** as `.nzo` *(incl. 3% Reed-Solomon parity)*; CPU-only (unsigned) |
| [`SDK .nzo (17.83 MiB)`](https://github.com/NyboTV/Nyzro/releases/latest) · [`.zip (55.17 MiB)`](https://github.com/NyboTV/Nyzro/releases/latest) | **Multi-Platform Game VFS SDK** | **-67.68% smaller** as `.nzo` *(incl. 3% Reed-Solomon parity)*; Win64, Linux, macOS & Android libs (`108` files) |
| [`Unpack Win (10.93 MiB)`](https://github.com/NyboTV/Nyzro/releases/latest) · [`Linux (3.83 MiB)`](https://github.com/NyboTV/Nyzro/releases/latest) · [`macOS (3.06 MiB)`](https://github.com/NyboTV/Nyzro/releases/latest) · [`Android (3.25 MiB)`](https://github.com/NyboTV/Nyzro/releases/latest) | **Free `.nzo` Unpacker & Rescuer** | Royalty-free CLI (`extract` / `list` / `verify` / `rescue`) + `nyzro_unpack.dll/.so/.dylib/.h` ([Docs](nyzro-unpack/README_UNPACK.md)) |
| [`SHA256SUMS.txt`](https://github.com/NyboTV/Nyzro/releases/latest) | Verification Checksums | Exact SHA-256 digests for every `.exe`, `.msix`, `.zip`, `.tar.gz`, and `.nzo` release file |

```powershell
# Windows: Install via Scoop (auto-updated) or verify downloaded Setup hash
scoop bucket add nyeo https://github.com/NyboTV/scoop-nyeo
scoop install nyeo/nyzro

# Or verify the downloaded installer hash before running
Get-FileHash .\Nyzro-Setup-*-x64.exe -Algorithm SHA256
```

```bash
# Linux x64 & macOS Apple Silicon (verifies SHA-256 automatically)
curl -fsSL https://raw.githubusercontent.com/NyboTV/Nyzro/main/scripts/install.sh | sh

# Node.js / Electron / TypeScript / RPG Maker MZ SDK (Verified Provenance)
npm install @nyeo/nyzro-sdk
```

> **Windows SmartScreen Note (Early Test Phase):** Nyzro is an independently bootstrapped project in public testing. Early preview binaries are **not yet code-signed** with a paid Authenticode certificate, so Windows SmartScreen may show an *"Unknown publisher"* prompt on first run. Download exclusively from [GitHub Releases](https://github.com/NyboTV/Nyzro/releases) and verify `SHA256SUMS.txt` (Click *More info -> Run anyway*). Code signing will be added once Nyzro reaches a stable milestone.

---

## 🖥️ Studio & Performance Highlights

<p align="center">
  <img src="docs/charts/nyzro_studio_preview.png" alt="Nyzro Desktop Studio (NyzroStudio.exe)" width="880">
</p>

<p align="center">
  <img src="docs/charts/benchmark_speed_vs_size.svg" alt="Concurrent Pack Time & Unpack Speed vs 7-Zip and WinRAR (Nyzro)" width="880">
</p>

* **Everyday Archiving:** Drag-and-drop archiving, Explorer archive browser with Mouse4/Mouse5 navigation, Text/Hex preview & EXE safety guard, Windows Explorer right-click quick actions with mini progress window, `Fast` / `Optimal` / `Max` / `Game-VFS` presets, neutral Profile Benchmark (`Benchmark`), real hardware Buffer-Size Sweep & Time/Size Sweet-Spot calibration (`calibrate`), CLI archive composition reports (`nyzro analyze`), Game Mode auto-throttling in Studio, multi-volume `.nzo.001` splitting, optional Media Shrink, SHA-256 verify-on-write, and Reed-Solomon self-healing. → **[Full Desktop Studio & CLI Guide](docs/DESKTOP_AND_CLI.md)**
* **Full Benchmark Data:** Concurrent 3-run medians across DirectX 3D `.dds`/mesh assets, *Silesia*, `rust-lld.exe`, Unity 3D assets, Godot `3.25 GiB` builds, and Ren'Py `9.07 GiB` builds → **[All Benchmark Tables, Methodology & Reproduce Script](docs/BENCHMARKS.md)**

---

## 🎮 Game Engines & Serverless `.nyzd` Updates

Stop forcing returning players to re-download entire `3+ GiB` game archives for every small patch:

| Update Delivery | What Players Download | Server / Store Lock-In |
|---|---|---|
| Standard Auto-Updater | Whole changed files *(3+ GB if one bundle changes)* | Custom file/manifest server required |
| Steam (SteamPipe) | Changed binary chunks only | Locked to Steam (client, rules, 30% cut) |
| **Nyzro `.nyzd` Delta** | **Changed chunks only (`66.3 KiB`–`11 MiB` vs `123 MiB`–`3.25 GiB`)** | **Zero patch server needed — host on MEGA, itch.io, Patreon, GitHub** |

### Built-In Engine, Language & Auto-Updater Integrations

* **Universal Auto-Updater (3 Modes):** Zero-lock-in Ed25519-signed online manifests (resumable HTTP `Range`, multi-hop delta chain, atomic rollback), Bring-Your-Own downloader (`nyzro_updater_check_json`), and offline `.nyzd` drop-in patching.
* **Unity (Turnkey UPM):** `com.nyeo.nyzro.vfs` package with pre-bundled native binaries, `NyzroVfsManager`, `AssetBundle.LoadFromStreamAsync`, `NyzroAutoUpdater`, and Editor packer/signed manifest builder (`Tools -> Nyzro`).
* **Godot 4 & Unreal Engine 5:** Godot `NyzroGodotVfs.cs` node + C++ GDExtension + `NyzroUpdaterUi.gd`; UE5 `NyzroVfs.uplugin`, `FNyzroArchiveMount`, and Blueprint `UNyzroUpdaterSubsystem`.
* **Ren'Py, GameMaker, Node.js / RPG Maker MZ & LÖVE2D / LuaJIT:** `nyzro_renpy.rpy` (automatic `renpy.loader` hook + `screen nyzro_updater`), GameMaker GML bridge, Node.js/TypeScript/Electron wrapper + `NyzroRpgMakerPlugin.js`, and zero-compile LuaJIT FFI.
* **C / C++17, C#/.NET, Python, Android JNI, Rust & Go:** **`85`-export** panic-safe C-ABI (`nyzro_sdk.h`, incl. **Custom Engine Memory Allocator** `nyzro_set_allocator`, **SDK Debug Mode** `nyzro_sdk_set_debug`, **Nyzro ML** `nyzro_ml_*`, `NyzroMountStack` overlay priority stacks, in-memory buffer compression/profiling, VFS prefetching, live pause/cancel job control, optional `app_id` license binding, folder-to-folder `nyzro diff`, and programmatic pack/unpack/verify/convert), CMake package, Android `Java_eu_nyeo_nyzro_NyzroSdk_*` JNI (`NyzroSdk.kt`/`.java`), Go `cgo`, Safe Rust wrapper, and Standalone Updater templates (`useGpu = false` default on VFS mounts + dynamic FPS throttling). `GameVfs` exposes 3-tier presets (`Dev` / `game-vfs-fast` L3, `Balanced` / `game-vfs-balanced` L9, and `Release` / `game-vfs` L19 default) plus optional per-archive Zstd dictionary support for compact packs so dev iterations stay fast while shipping builds stay compact with **~861–1,127 MiB/s** in-game VFS reads. → **[SDK Guide](docs/SDK_AND_VFS.md)**

<p align="center">
  <img src="docs/charts/game_vfs_and_ram_scaling.svg" alt="Nyzro Zero-Disk Game VFS Mount Latency, Throughput & Realistic Mutated Delta Patching" width="880">
</p>

> **Deep Dives:** **[Serverless `.nyzd` Delta Patching Guide](docs/DELTA_PATCHING.md)** · **[Zero-Disk Game VFS & Engine SDK Guide](docs/SDK_AND_VFS.md)**
>
> **Community SDK Benchmarks Wanted:** Testing Nyzro's Game VFS or `.nyzd` delta patches in a real Unity, Unreal, Godot, or Ren'Py build? Share your results on **[Discord](https://discord.gg/cNv8P6ecm2)** or via a **[GitHub Issue / PR](https://github.com/NyboTV/Nyzro/issues)**! Verified community reports are featured in our README & [Benchmarks](docs/BENCHMARKS.md) with your **username, UTC timestamp, Nyzro version, engine version, and public build metrics** *(never include private project files or confidential paths)*.

---

## 🌐 Platform Support Matrix

| Platform / Target | Current Status | Details |
|---|---|---|
| **Windows x64** | **Prebuilt & Hardware-Verified** | Setup installer, Portable bundle, Desktop Studio, CLI, Explorer Shell Extension, GPU-enabled `nyzro_sdk.dll` + all engine SDKs |
| **Linux x64** | **Prebuilt (CI-Built & Tested)** | `Nyzro-Linux-x64` (`.nzo` / `.tar.gz`: `nyzro`, `NyzroStudio`, `libnyzro_sdk.so`) + `bin/linux-x64/` & `unity/Plugins/Linux/` in SDK *(unit-tested in CI)* |
| **macOS ARM64 (Apple Silicon)** | **Prebuilt (CI-Built & Tested)** | `Nyzro-macOS-arm64` (`.nzo` / `.tar.gz`: `nyzro`, `NyzroStudio`, `libnyzro_sdk.dylib`) + `bin/macos-arm64/` & `unity/Plugins/macOS/` in SDK *(unsigned, unit-tested in CI)* |
| **Android ARM64 / ARMv7** | **Prebuilt SDK `.so` (CI-Built)** | CPU-only `--no-default-features` libraries in `bin/android-{arm64,armv7}/` & `unity/Plugins/Android/` *(compiled with `cargo-ndk` in CI; device validation pending)* |
| **Consoles (PS5 / Xbox / Switch)** | **Enterprise NDA** | Custom static SDK libraries on studio request via [`info@nyeo.eu`](mailto:info@nyeo.eu) |

---

## 📄 Free Personal Use, Community Tier & Commercial Licensing

* **Free Standalone Unpacker & Rescuer (`nyzro-unpack`, `nyzro_unpack.dll/.lib/.h`):** **100% royalty-free for personal AND commercial integration** under [nyzro-unpack/LICENSE_UNPACK.md](nyzro-unpack/LICENSE_UNPACK.md) — embed native `.nzo` extraction, listing, SHA-256 verification, and Reed-Solomon repair into file managers, mod managers, launchers, backup tools, or OS integrations with zero fees and zero license keys *(extraction/verification/repair only; creating an encoder/packer from it is prohibited)*.
* **Desktop App & CLI (`NyzroStudio.exe`, `nyzro.exe`):** **100% free forever for personal, non-commercial use** under [LICENSE.md](LICENSE.md) — **zero nag screens, zero trial popups, zero expiration, and no license key required**. Commercial/business users, freelancers, and servers receive a 30-day evaluation before requiring a paid NYEO Business License (`€29/seat` or `€199` 10-seat pack via [`info@nyeo.eu`](mailto:info@nyeo.eu) or [Discord](https://discord.gg/cNv8P6ecm2)).
* **Game VFS, Auto-Updater & AI SDK (`Nyzro-SDK` `.nzo` / `.zip`):**
  1. **30-Day Local Evaluation & Community Free-to-Ship (`€0` under `€50k` LTM):** Test locally out of the box with no key or registration, and even ship public indie/hobby builds free under `€50,000` trailing 12-month revenue/funding with a *"Powered by Nyzro"* credit.
  2. **Flexible Commercial Shipping (`0% Royalties`, Offline Ed25519 Keys — Zero Cloud DRM):** Perpetual per-title tiers (**Indie `€390`**, **Small Studio `€1,490`**, **Studio/AA `€4,900`** — each available as one-time purchase or **12-month Rent-to-Own**), **Publisher-Flat / Enterprise** (annual subscription from `€15,000/yr`), plus optional **20%/yr SDK update maintenance** after year 1 (existing shipped builds run forever with zero renewal required). *Tight pre-launch budget? Ask about our capped `0.5%` Zero-Upfront Revenue-Share option.*
  3. Contact **[`info@nyeo.eu`](mailto:info@nyeo.eu)** ([Nyeo](https://nyeo.eu)) or open a ticket on our **[Nyeo Discord](https://discord.gg/cNv8P6ecm2)**.
* See [LICENSE_SDK_COMMERCIAL.md](LICENSE_SDK_COMMERCIAL.md), [PRIVACY.md](PRIVACY.md), and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

<p align="center">
  © 2026 <strong>Nyeo</strong> · Papenburg, Germany · <a href="mailto:info@nyeo.eu">info@nyeo.eu</a> · <a href="https://discord.gg/cNv8P6ecm2">Discord</a> · <a href="https://trello.com/b/2XkGXaHk/nyzro-public-roadmap">Public Roadmap</a>
</p>
