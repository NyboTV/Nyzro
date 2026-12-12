<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/nyzro_banner_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/nyzro_banner_light.svg">
    <img alt="Nyzro — Zero-Disk Game VFS SDK & Bit-Exact .nzo Archiver" src="docs/charts/nyzro_banner_dark.svg" width="900">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/NyboTV/Nyzro/releases/tag/v0.1.12">
    <img src="https://img.shields.io/badge/release-v0.1.12-2563eb?style=for-the-badge" alt="Release v0.1.12">
  </a>
  <img src="https://img.shields.io/badge/Game%20VFS-Unity%20%7C%20Godot%204%20%7C%20UE5%20%7C%20Ren'Py-06b6d4?style=for-the-badge" alt="Zero-Disk Game VFS SDK">
  <img src="https://img.shields.io/badge/Delta%20Patches-.nyzd%20%E2%86%92%2098.9%E2%80%9399.7%25%20saved-22c55e?style=for-the-badge" alt="Binary Delta Patching">
  <img src="https://img.shields.io/badge/Windows%20%7C%20Linux%20%7C%20macOS%20%7C%20Android-v0.1.12%20SDK-0f172a?style=for-the-badge" alt="Multi-Platform v0.1.12">
  <a href="LICENSE.md">
    <img src="https://img.shields.io/badge/license-Free%20Forever%20Personal%20%2F%20Commercial%20Only-475569?style=for-the-badge" alt="Free Forever Personal / Commercial License Only">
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
  <a href="#-free-forever-personal-use--commercial-licensing">Licensing</a>
</p>

---

## Why Nyzro?

**Nyzro (`v0.1.12`)** combines two pure-Rust products built for speed, integrity, and real-world game/archive workloads:

1. **Nyzro Desktop Studio & CLI (`NyzroStudio.exe` / `nyzro.exe`)** — A clean, native pure-Rust (`egui` / `eframe`) `.nzo` archiver & built-in file explorer in **12 languages** (Dark/Light/Auto theme, Simple & Expert mode); opens and converts `.zip`, `.rar` (RAR4/RAR5), `.7z`, `.tar*`, `.gz`, `.zst`, `.xz`, `.bz2`, and `.nzo`; calibrates automatically to your PC hardware; verifies writes with **SHA-256**, supports **AES-256-GCM + Argon2id** encryption (with optional encrypted filenames), **Reed-Solomon auto-repair** (`3%` default in Studio GUI, `0–50%` configurable in Studio & CLI), multi-volume `.nzo.001` splitting, optional Media Shrink (`--media-optimize`), and serverless `.nyzd` delta patching (`diff`/`patch`) — **100% free forever for personal use** (zero nag screens, zero trial popups, no license keys).
2. **Zero-Disk Game VFS & `.nyzd` Delta Patch SDK (`nyzro_sdk.dll`)** — Mount compressed `.nzo` asset bundles in **< 1 ms (`0.70–1.01 ms`)** directly into memory without extracting temp folders, stream cached reads at **1,055–2,600+ MiB/s**, and let players update giant `3+ GiB` builds with tiny **`.nyzd` binary delta patches (`98.9–99.7%` smaller downloads)** hosted on MEGA, itch.io, Patreon, Gofile, or GitHub Releases — **no patch server needed**.

> **Benchmark Snapshot (`v0.1.12`, i7-13700F + RTX 4060):**
> * **Game Files (*FS25* Textures & 3D, 260.81 MiB, 173 files):** Every Nyzro profile beats `WinRAR 7.23 -m5 -s` (`158.69 MiB` / `6.96s` / `331 MiB/s` unpack) and `7-Zip 26.01 -mx9` (`151.79 MiB` / `34.69s` / `129 MiB/s`) — `nyzro fast` finishes in **1.59 s** (`919 MiB/s` unpack), and `nyzro optimal` hits **149.97 MiB** in **10.86 s** (`3.19x` faster pack & `2.89x` faster unpack than `7-Zip -mx9`).
> * **Mixed Files (Docs, Code & Binaries — *Silesia*, 202.12 MiB):** `nyzro max` beats `7-Zip -mx9` (**42.18 vs 46.43 MiB**), `nyzro optimal` finishes **3.29x faster** than `7-Zip -mx9` (`13.22 vs 43.48s`), and `nyzro fast` is **2.25x faster to pack (`1.18 vs 2.66s`)** and **1.68x faster to unpack (`706.9 vs 419.7 MiB/s`)** than `WinRAR -m3` *(while WinRAR `-m3` packs smaller at `51.71 vs 56.83 MiB`)*. → **[Full Benchmark Tables & Reproduce Script](docs/BENCHMARKS.md)**

---

## 📦 Quick Start

Download from **[Releases v0.1.12](https://github.com/NyboTV/Nyzro/releases/tag/v0.1.12)**:

| Download | Purpose | Notes |
|---|---|---|
| [`Nyzro-Setup-0.1.12-x64.exe`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.12/Nyzro-Setup-0.1.12-x64.exe) | Full Windows x64 Installer | Installs `NyzroStudio.exe`, `nyzro.exe`, Win11 Explorer context menu & optional SDK |
| [`Portable .nzo (14.98 MiB)`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.12/Nyzro-0.1.12-Windows-x64-Portable.nzo) · [`.zip (34.18 MiB)`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.12/Nyzro-0.1.12-Windows-x64-Portable.zip) | Portable Windows Studio + CLI | **-56.18% smaller** as `.nzo` *(incl. 3% Reed-Solomon auto-repair)*; zero registry writes |
| [`Linux .nzo (14.81 MiB)`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.12/Nyzro-0.1.12-Linux-x64.nzo) · [`.tar.gz (28.37 MiB)`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.12/Nyzro-0.1.12-Linux-x64.tar.gz) | Linux x64 Bundle *(CI Build)* | **-47.81% smaller** as `.nzo` *(incl. 3% Reed-Solomon parity)*; CPU-only binaries |
| [`macOS .nzo (8.88 MiB)`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.12/Nyzro-0.1.12-macOS-arm64.nzo) · [`.tar.gz (21.27 MiB)`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.12/Nyzro-0.1.12-macOS-arm64.tar.gz) | macOS Apple Silicon *(CI Build)* | **-58.23% smaller** as `.nzo` *(incl. 3% Reed-Solomon parity)*; CPU-only (unsigned) |
| [`SDK .nzo (20.57 MiB)`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.12/Nyzro-SDK-v0.1.12.nzo) · [`.zip (70.64 MiB)`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.12/Nyzro-SDK-v0.1.12.zip) | **Multi-Platform Game VFS SDK** | **-70.88% smaller** as `.nzo` *(incl. 3% Reed-Solomon parity)*; Win64, Linux, macOS & Android libs |
| [`SHA256SUMS.txt`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.12/SHA256SUMS.txt) | Verification Checksums | Exact SHA-256 digests for every `.exe`, `.zip`, `.tar.gz`, and `.nzo` release file |

```powershell
# Verify downloaded installer hash on Windows before running
Get-FileHash .\Nyzro-Setup-0.1.12-x64.exe -Algorithm SHA256
```

> **Windows SmartScreen Note (Early Test Phase):** Nyzro is an independently bootstrapped project in public testing. Early preview binaries are **not yet code-signed** with a paid Authenticode certificate, so Windows SmartScreen may show an *"Unknown publisher"* prompt on first run. Download exclusively from [GitHub Releases](https://github.com/NyboTV/Nyzro/releases) and verify `SHA256SUMS.txt` (Click *More info -> Run anyway*). Code signing will be added once Nyzro reaches a stable milestone.

---

## 🖥️ Studio & Performance Highlights

<p align="center">
  <img src="docs/charts/nyzro_studio_preview.png" alt="Nyzro Desktop Studio (NyzroStudio.exe)" width="880">
</p>

<p align="center">
  <img src="docs/charts/benchmark_speed_vs_size.svg" alt="Concurrent Pack Time & Unpack Speed vs 7-Zip and WinRAR (Nyzro v0.1.12)" width="880">
</p>

* **Everyday Archiving:** Drag-and-drop archiving, Explorer archive browser with Text/Hex preview & EXE safety guard, Windows Explorer right-click quick actions with mini progress window, `Fast` / `Optimal` / `Max` / `Game-VFS` presets, Game Mode auto-throttling in Studio, multi-volume `.nzo.001` splitting, optional Media Shrink, SHA-256 verify-on-write, and Reed-Solomon self-healing. → **[Full Desktop Studio & CLI Guide](docs/DESKTOP_AND_CLI.md)**
* **Full Benchmark Data:** Concurrent 3-run medians across *Farming Simulator 25* `.dds`/3D, *Silesia*, `rust-lld.exe`, *FOUNDRY* Unity assets, and `3.25 GiB` Godot builds → **[All Benchmark Tables, Methodology & Reproduce Script](docs/BENCHMARKS.md)**

---

## 🎮 Game Engines & Serverless `.nyzd` Updates

Stop forcing returning players to re-download entire `3+ GiB` game archives for every small patch:

| Update Delivery | What Players Download | Server / Store Lock-In |
|---|---|---|
| Standard Auto-Updater | Whole changed files *(3+ GB if one bundle changes)* | Custom file/manifest server required |
| Steam (SteamPipe) | Changed binary chunks only | Locked to Steam (client, rules, 30% cut) |
| **Nyzro `.nyzd` Delta** | **Changed chunks only (`405 KiB`–`11 MiB` vs `123 MiB`–`3.25 GiB`)** | **Zero patch server needed — host on MEGA, itch.io, Patreon, GitHub** |

### Built-In Engine, Language & Auto-Updater Integrations

* **Universal Auto-Updater (3 Modes):** Zero-lock-in Ed25519-signed online manifests (resumable HTTP `Range`, multi-hop delta chain, atomic rollback), Bring-Your-Own downloader (`nyzro_updater_check_json`), and offline `.nyzd` drop-in patching.
* **Unity (Turnkey UPM):** `com.nyeo.nyzro.vfs` package with pre-bundled native binaries, `NyzroVfsManager`, `AssetBundle.LoadFromStreamAsync`, `NyzroAutoUpdater`, and Editor packer/signed manifest builder (`Tools -> Nyzro`).
* **Godot 4 & Unreal Engine 5:** Godot `NyzroGodotVfs.cs` node + C++ GDExtension + `NyzroUpdaterUi.gd`; UE5 `NyzroVfs.uplugin`, `FNyzroArchiveMount`, and Blueprint `UNyzroUpdaterSubsystem`.
* **Ren'Py, GameMaker, Node.js / RPG Maker MZ & LÖVE2D / LuaJIT:** `nyzro_renpy.rpy` (automatic `renpy.loader` hook + `screen nyzro_updater`), GameMaker GML bridge, Node.js/TypeScript/Electron wrapper + `NyzroRpgMakerPlugin.js`, and zero-compile LuaJIT FFI.
* **C / C++17, C#/.NET, Python, Android JNI, Rust & Go:** `63`-export panic-safe C-ABI (`nyzro_sdk.h`, incl. in-memory buffer compression/profiling, VFS prefetching, live pause/cancel job control, and programmatic pack/unpack/verify/convert), CMake package, Android `Java_eu_nyeo_nyzro_NyzroSdk_*` JNI (`NyzroSdk.kt`/`.java`), Go `cgo`, Safe Rust wrapper, and Standalone Updater templates (`useGpu = false` default on VFS mounts + dynamic FPS throttling). *(Note: The new Universal Auto-Updater and Android JNI C-ABI symbols ship in prebuilt release binaries starting with the next release build after `v0.1.12`; on Android use the BYO-Downloader mode.)* → **[SDK Guide](docs/SDK_AND_VFS.md)**

<p align="center">
  <img src="docs/charts/game_vfs_and_ram_scaling.svg" alt="Nyzro Zero-Disk Game VFS Mount Latency, Throughput & Realistic Mutated Delta Patching" width="880">
</p>

> **Deep Dives:** **[Serverless `.nyzd` Delta Patching Guide](docs/DELTA_PATCHING.md)** · **[Zero-Disk Game VFS & Engine SDK Guide](docs/SDK_AND_VFS.md)**

---

## 🌐 Platform Support Matrix

| Platform / Target | Current Status (`v0.1.12`) | Details |
|---|---|---|
| **Windows x64** | **Prebuilt & Hardware-Verified** | Setup installer, Portable bundle, Desktop Studio, CLI, Explorer Shell Extension, GPU-enabled `nyzro_sdk.dll` + all engine SDKs |
| **Linux x64** | **Prebuilt (CI-Built & Tested)** | `Nyzro-0.1.12-Linux-x64.tar.gz` (`nyzro`, `NyzroStudio`, `libnyzro_sdk.so`) + `bin/linux-x64/` & `unity/Plugins/Linux/` in SDK ZIP *(unit-tested in CI)* |
| **macOS ARM64 (Apple Silicon)** | **Prebuilt (CI-Built & Tested)** | `Nyzro-0.1.12-macOS-arm64.tar.gz` (`nyzro`, `NyzroStudio`, `libnyzro_sdk.dylib`) + `bin/macos-arm64/` & `unity/Plugins/macOS/` in SDK ZIP *(unsigned, unit-tested in CI)* |
| **Android ARM64 / ARMv7** | **Prebuilt SDK `.so` (CI-Built)** | CPU-only `--no-default-features` libraries in `bin/android-{arm64,armv7}/` & `unity/Plugins/Android/` *(compiled with `cargo-ndk` in CI; device validation pending)* |
| **Consoles (PS5 / Xbox / Switch)** | **Enterprise NDA** | Custom static SDK libraries on studio request via [`info@nyeo.eu`](mailto:info@nyeo.eu) |

---

## 📄 Free Forever Personal Use & Commercial Licensing

* **Desktop App & CLI (`NyzroStudio.exe`, `nyzro.exe`):** **100% free forever for personal, non-commercial use** under [LICENSE.md](LICENSE.md) — **zero nag screens, zero trial popups, zero expiration, and no license key required**. Commercial/business users, freelancers, and servers receive a 30-day evaluation before requiring a paid NYEO Business License via [`info@nyeo.eu`](mailto:info@nyeo.eu).
* **Game VFS & Delta SDK (`Nyzro-SDK-v0.1.12.zip`):**
  1. **30-Day Free Local Evaluation:** Works out of the box with no key or registration (`stderr` logs one local evaluation notice).
  2. **Commercial Shipping (`NYZLIC-1`):** Contact **[`info@nyeo.eu`](mailto:info@nyeo.eu)** ([NYEO Digital](https://nyeo.eu)) for `Indie` / `Studio` / `Enterprise` offline Ed25519 license keys — **zero cloud DRM, zero phone-home telemetry**.
* See [LICENSE_SDK_COMMERCIAL.md](LICENSE_SDK_COMMERCIAL.md) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

<p align="center">
  © 2026 <strong>NYEO Digital</strong> · Nico Eichhorn · Papenburg, Germany · <a href="mailto:info@nyeo.eu">info@nyeo.eu</a>
</p>
