<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/nyzro_banner_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/nyzro_banner_light.svg">
    <img alt="Nyzro — Zero-Disk Game VFS SDK & Bit-Exact .nzo Archiver" src="docs/charts/nyzro_banner_dark.svg" width="900">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/NyboTV/Nyzro/releases/tag/v0.1.11">
    <img src="https://img.shields.io/badge/release-v0.1.11-2563eb?style=for-the-badge" alt="Release v0.1.11">
  </a>
  <img src="https://img.shields.io/badge/Zero--Disk%20VFS-Unity%20%7C%20C%23%20%7C%20C%2B%2B17%20%7C%20Python-06b6d4?style=for-the-badge" alt="Zero-Disk Game VFS SDK">
  <img src="https://img.shields.io/badge/Delta%20Patches-.nyzd%20%E2%86%92%2098.9%E2%80%9399.7%25%20saved-22c55e?style=for-the-badge" alt="Binary Delta Patching">
  <img src="https://img.shields.io/badge/Windows%20x64-Available%20Now-0f172a?style=for-the-badge" alt="Windows x64">
  <a href="LICENSE.md">
    <img src="https://img.shields.io/badge/license-Free%20Forever%20Personal%20%2F%20Commercial%20Only-475569?style=for-the-badge" alt="Free Forever Personal / Commercial License Only">
  </a>
</p>

<h3 align="center">
  Mount compressed game builds in ~1 ms (0.70–1.01 ms). Ship sub-megabyte <code>.nyzd</code> binary delta updates.<br>
  Triple-sweep DirectX BCn/3D assets, beat <code>7-Zip -mx9</code> on 4/4 corpora in <code>max</code>, and pack up to 20.2% smaller than WinRAR <code>-m5 -s</code> (7.6–20.2%).
</h3>

<p align="center">
  <a href="#-quick-start">Quick Start</a> ·
  <a href="#-zero-disk-game-vfs--delta-sdk">Game VFS SDK</a> ·
  <a href="#-verified-benchmarks">Benchmarks</a> ·
  <a href="#-desktop-studio--cli-nzo">Archiver &amp; Studio</a> ·
  <a href="#-free-forever-personal-use--commercial-licensing">Licensing</a>
</p>

---

## Why Nyzro?

Most general archivers force a false trade-off between **build size**, **runtime I/O**, and **patch bandwidth**. **Nyzro (`v0.1.11`)** solves that gap with two tightly coupled pure-Rust products:

1. **Zero-Disk Game VFS & Binary Delta SDK (`nyzro_sdk.dll`)** — Mount `.nzo` asset bundles in **0.70–1.01 ms** inside Unity (C# UPM), C++17, or Python without unpacking to disk, decode cold on 1 thread at **264.5–494.3 MiB/s**, serve cached 8-thread reads (256 MiB LRU, per-entry SHA-256 verified once on first decode) at **1,055.8–2,603.7 MiB/s**, and distribute **98.90–99.68% smaller `.nyzd` binary delta updates** on realistic mutated DLL/JSON/asset/DDS diffs (`405–412 KiB` vs `36.7–122.6 MiB` full builds).
2. **Nyzro Desktop Studio & CLI (`NyzroStudio.exe` / `nyzro.exe`)** — Native `eframe`/`egui` Windows x64 `.nzo` archiver featuring **VDDS Mode 6** (`BC1–BC7` endpoint/index & mode-group stream splitting), **VEXE v3** (multi-stream BCJ2 + `0x0F 0x80..0x8F` `Jcc` x86/x64 transforms), hardware calibration, and **SHA-256 Verify-on-Write** (`full` 2x default / `ram` 1x / `skip`) — **free forever for personal non-commercial use (zero nag screens, zero trial popups, no license keys; commercial licensing applies to business use only)**:
   * **4/4 corpora smaller than `7-Zip 26.01 -mx9`** in `nyzro max` (`FS25`: `112.44 vs 115.04 MiB`; `Silesia`: `42.09 vs 46.43 MiB`; `rust-lld.exe`: `31.10 vs 31.38 MiB`; `FOUNDRY`: `28.12 vs 28.13 MiB`).
   * **FS25 DirectX BCn/3D sweep:** `nyzro optimal` (`112.79 MiB`) packs **smaller** than `7-Zip -mx9` (`-2.25 MiB`), **2.73x faster to pack** (`24.37s vs 66.43s`), and **2.25x faster to unpack** (`202.6 vs 89.9 MiB/s`), while `nyzro fast` (`122.25 MiB`, `2.47s`, `691.0 MiB/s`) and `nyzro game-vfs` (`122.58 MiB`, `3.10s`, `731.4 MiB/s`) triple-sweep both `WinRAR 7.23 -m3` and `-m5 -s`.
   * **Fastest pack time vs WinRAR `-m3`** across **all 4 corpora** (`1.79–2.47s` vs `2.03–5.14s`, with default `--verify full` enabled).

> **Upfront honesty on trade-offs:** Nyzro does **not** win every metric. On non-BCn workloads at fast settings, `WinRAR 7.23 -m3` (`51.71 MiB` Silesia, `31.40 MiB` FOUNDRY, `39.47 MiB` rust-lld) still packs tighter than `nyzro fast` (`54.78` / `36.14` / `42.58 MiB`). On the 121-file Unity `FOUNDRY` slice, `nyzro max` edges `7-Zip -mx9` by `4.1 KiB` (`4,213 bytes`) while packing `3.4x` slower (`60.17s vs 17.49s`), and `nyzro optimal` trails `7-Zip -mx5` slightly on size (`28.68 vs 28.43 MiB`) while unpacking `1.44x` faster (`185.7 vs 129.1 MiB/s`). Finally, `nyzro max` targets archival density (`60–95s` pack); **`nyzro optimal`** is the recommended daily default, and **`nyzro fast` / `game-vfs`** target maximum I/O throughput.

---

## 📦 Quick Start

Download from **[Releases v0.1.11](https://github.com/NyboTV/Nyzro/releases/tag/v0.1.11)**:

| Download | Purpose | Notes |
|---|---|---|
| [`Nyzro-Setup-0.1.11-x64.exe`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.11/Nyzro-Setup-0.1.11-x64.exe) | Full Windows x64 Installer | Installs `NyzroStudio.exe`, `nyzro.exe`, Win11 Explorer context menu, & optional SDK |
| [`Nyzro-0.1.11-Windows-x64-Portable.zip`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.11/Nyzro-0.1.11-Windows-x64-Portable.zip) | Portable CLI + Studio Bundle | Zero registry writes (`nyzro.exe`, `NyzroStudio.exe`, `nyzro_sdk.dll`) |
| [`Nyzro-SDK-v0.1.11.zip`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.11/Nyzro-SDK-v0.1.11.zip) | **Game VFS & Delta SDK** | Turnkey Unity UPM (`unity/` + pre-placed `.dll` & `.meta`), C++17, C#/.NET, Python, `.lib` |
| [`SHA256SUMS.txt`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.11/SHA256SUMS.txt) | Verification Checksums | Exact SHA-256 digests for all v0.1.11 release archives |

```powershell
# Verify downloaded installer hash on Windows before running
Get-FileHash .\Nyzro-Setup-0.1.11-x64.exe -Algorithm SHA256
```

> **Windows SmartScreen Note (Early Test Releases):** Nyzro is currently an independently bootstrapped project in its public test phase. To keep initial development focused on the engine and SDK rather than recurring Authenticode certificate fees at day zero, early preview binaries are **not yet code-signed** and Windows SmartScreen may show an *"Unknown publisher"* prompt.
> Official downloads are published **exclusively** on [GitHub Releases](https://github.com/NyboTV/Nyzro/releases) together with exact `SHA256SUMS.txt` hashes so you can verify every file before running it (Click *More info -> Run anyway*). Paid EV / Azure Trusted Signing will be added once Nyzro reaches a stable release milestone.

---

## 🎮 Zero-Disk Game VFS & Delta SDK

### Built for Unity, Custom Engines, Launchers & Game Servers
* **Turnkey Unity UPM Package (`unity/` in `Nyzro-SDK-v0.1.11.zip`):** Install via *Window → Package Manager → `+` → Add package from disk...* (`com.nyeo.nyzro.vfs`). Pre-bundles `nyzro_sdk.dll` + Unity `.meta` import settings (`Plugins/x86_64/`), IL2CPP-safe callbacks, `NyzroVfsManager`, `NyzroAssetBundleLoader` (`AssetBundle.LoadFromStream` / `LoadFromStreamAsync`), and the async **Tools → Nyzro → Game VFS Packer & Delta Builder** Editor window. *(Note: a raw GitHub source checkout omits binaries — download `Nyzro-SDK-v0.1.11.zip` for turnkey UPM.)*
* **No Temp-Folder Unpacking:** Assets decompress directly from `2 MiB` solid blocks via `nyzro_sdk.dll` (`useGpu = false` by default on VFS mounts so runtime games keep full GPU ownership).
* **Sub-Megabyte Live Updates (`.nyzd`):** Block/chunk binary diff (`Identity` entries deduplicated at FastCDC chunk granularity; preconditioned BCn/BCJ assets replaced cleanly per changed entry) with AES-256-GCM encryption when source archives use `--password`.

<p align="center">
  <img src="docs/charts/game_vfs_and_ram_scaling.svg" alt="Nyzro Zero-Disk Game VFS Mount Latency, Throughput & Realistic Mutated Delta Patching" width="880">
</p>

### Measured SDK & Realistic Binary Delta Results (`v0.1.11`)

| Real Workload (`256 MiB` LRU Cache, 8 Reader Threads) | Raw Asset Input | Game-VFS `.nzo` Size | vs `LZ4` (Deterministic Size Ref) | Mount Time | Cold Decode (1 Thread) | Cached Read (8T, SHA-256 on 1st Read) |
|---|---:|---:|---:|---:|---:|---:|
| **Unity Build Slice (*FOUNDRY*, 121 files)** | 159.55 MiB | **36.68 MiB** (22.99%) | See footnote¹ | **0.88 ms** | **494.3 MiB/s** | **2,603.7 MiB/s** |
| **DirectX BCn `.dds`/3D (*FS25*, 77 files)** | 251.58 MiB | **122.58 MiB** (48.72%) | **-14.9%** vs `LZ4 -9` · **-24.2%** vs `LZ4 -1` | **0.85 ms** | **288.3 MiB/s** | **1,413.0 MiB/s** |
| **Silesia Mixed Corpus (12 files)** | 202.12 MiB | **54.71 MiB** (27.07%) | **-26.5%** vs `LZ4 -9` · **-42.8%** vs `LZ4 -1` | **1.01 ms** | **264.5 MiB/s** | **1,084.6 MiB/s** |
| **Native Linker Binary (`rust-lld.exe`)** | 208.37 MiB | **43.60 MiB** (20.92%) | **-28.1%** vs `LZ4 -9` · **-42.6%** vs `LZ4 -1` | **0.70 ms** | **318.3 MiB/s** | **1,055.8 MiB/s** |

¹ *`LZ4 1.11.1` size references on `FOUNDRY` were captured on the earlier 117-file (`159.11 MiB`) slice before adding 4 native `Plugins/x86_64` DLLs (`nyzro game-vfs` `22.99%` / `36.57 MiB` vs `LZ4 -9` `27.43%` / `43.64 MiB` and `LZ4 -1` `32.96%` / `52.45 MiB`).*

* **Measured `.nyzd` Binary Delta Patches (Realistic In-Place Mutated Updates, Verified 100% Bit-Exact Across All Unpacked Files):**
  * **FOUNDRY Unity Realistic Patch (`159.55 MiB`, 121 files):** Mutated `4 KiB` in `Assembly-CSharp.dll` + `FoundryNative.dll`, updated `ScriptingAssemblies.json`, and mutated `64 KiB` inside `sharedassets2.assets` → Full v2 build `36.69 MiB` → `.nyzd` patch **`411.8 KiB` (`1.10%` of v2 build, `98.90%` saved)** · Diff `0.37 s` · Apply `1.77 s` (121/121 verified).
  * **Farming Simulator 25 Realistic Patch (`251.58 MiB`, 77 files):** Updated `.xml` manifest + mutated `32 KiB` inside the largest `.dds` texture body → Full v2 build `122.61 MiB` → `.nyzd` patch **`405.2 KiB` (`0.32%` of v2 build, `99.68%` saved)** · Diff `0.96 s` · Apply `3.18 s` (77/77 verified).

```csharp
// Unity / C# Zero-Disk Mount + Stream AssetBundle (30-day free local evaluation, zero key required)
using var mount = NyzroArchiveMount.Mount("Builds/ContentPack.nzo", cacheMb: 256);
NyzroEntryStream stream;
var req = NyzroAssetBundleLoader.LoadBundleAsync(mount, "bundles/level_01.bundle", out stream);
// Keep `stream` and `mount` alive while `req` and loaded assets remain active, then Dispose() on unload.
```

---

## 📊 Verified Benchmarks

### Hardware, Methodology & Fair Disclosures
* **Test Hardware:** Windows 11 x64 (`26200`) · **Intel Core i7-13700F** (24 logical threads) · **NVIDIA GeForce RTX 4060** · 31.8 GiB RAM.
* **Run Settings:** [`scripts/benchmark_reproduce.py`](scripts/benchmark_reproduce.py) invokes `nyzro.exe` with `--no-calibration` and default **full 2x SHA-256 Verify-on-Write** (`--verify full`, plus `--verify skip` on `fast`). Corpora (`160–252 MiB`) reside on local NVMe and warm OS page cache across sequential iterations; **`nyzro fast`, `fast --verify skip`, `optimal`, `game-vfs`, `7-Zip -mx5`, and `WinRAR -m3 / -m5 -s`** report **3-run medians** (`--runs 3`, with exact `[min..max]` pack ranges in tables), while heavy **`nyzro max` & `7-Zip -mx9`** were measured in **1-run concurrent** side-by-side passes (`--sevenzip-levels 9` / `--profiles max`).
* **Concurrent vs Size References:** `nyzro.exe`, native `7-Zip 26.01` (`-t7z -mx=5/-mx=9 -mmt=on`), and `WinRAR 7.23` (`-m3`, `-m5 -s`) ran concurrently side-by-side on identical directories (`v0.1.11` preserves the verified `v0.1.3+` codec ratios while adding universal CPU budget scaling, incompressible fast-skip, default 3% RS-FEC automatic unpack repair, frameless native Studio UI, unified official icon branding, and a redesigned multi-step Setup with clean path migration). `Zstd 1.6.0` and `LZ4 1.11.1` are not installed on the current host; their deterministic archive sizes over POSIX `tar` (`tar -cf - | zstd`/`lz4`, including tar 512 B header framing) from identical unchanged corpora (`Silesia`, `FS25`, `rust-lld.exe`) are shown as size references with timings omitted (`—`) to avoid non-concurrent speed comparisons. Running `benchmark_reproduce.py` on a machine with `zstd` / `lz4` installed automatically runs live `-3/-9/-12/-19/-22` and `-1/-9` timings.
* **Units:** `MiB` = `1,048,576` bytes (`KiB` = `1,024` bytes); `MiB/s = raw_MiB / elapsed_s`. Commercial Oodle Kraken/Selkie libraries are not open-source redistributables and are excluded.

<p align="center">
  <img src="docs/charts/benchmark_silesia_size.svg" alt="Silesia Corpus Compressed Size vs Native 7-Zip, WinRAR, and Zstd/LZ4 References" width="880">
</p>

<p align="center">
  <img src="docs/charts/benchmark_speed_vs_size.svg" alt="Concurrent Pack Time & Unpack Speed vs 7-Zip and WinRAR on Silesia and FS25 DDS/3D" width="880">
</p>

<p align="center">
  <img src="docs/charts/benchmark_categories_winrar.svg" alt="Real Game Assets & Binary Benchmark Breakdown (Nyzro v0.1.11 vs 7-Zip and WinRAR)" width="880">
</p>

<details>
<summary><strong>Full Numeric Benchmark Tables (All 4 Corpora — Concurrent 3x Medians + Min/Max Ranges) — Click to Expand</strong></summary>

#### 1. Real DirectX/3D Game Assets — *Farming Simulator 25* `.dds`/`.shapes`/`.i3d`/`.ogg` (`251.58 MiB` / `263,802,559 B`, 77 files)
| Tool / Profile | Runs | Archive Size | Ratio | Pack Time `[min..max]` | Unpack Time | Unpack Speed | Verify-on-Read |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`nyzro max`** | 1 | **112.44 MiB** | **44.69%** | 95.16 s | 2.11 s | 119.4 MiB/s | 123.9 MiB/s |
| **`nyzro optimal`** | 3 | **112.79 MiB** | **44.83%** | **24.37 s** `[24.16..24.49]` | **1.24 s** | **202.6 MiB/s** | 216.6 MiB/s |
| `7-Zip 26.01 -mx9` | 1 | 115.04 MiB | 45.73% | 66.43 s | 2.80 s | 89.9 MiB/s | — |
| `7-Zip 26.01 -mx5` | 3 | 115.49 MiB | 45.90% | 30.78 s `[30.46..30.92]` | 1.53 s | 164.0 MiB/s | — |
| **`nyzro fast` (full verify)** | 3 | **122.25 MiB** | **48.59%** | **2.47 s** `[2.43..2.60]` | **0.36 s** | **691.0 MiB/s** | 906.7 MiB/s |
| `nyzro fast --verify skip` | 3 | 122.25 MiB | 48.59% | **2.20 s** `[2.19..2.30]` | 0.37 s | 684.2 MiB/s | 907.7 MiB/s |
| **`nyzro game-vfs`** | 3 | **122.58 MiB** | **48.72%** | **3.10 s** `[3.07..3.13]` | **0.34 s** | **731.4 MiB/s** | **959.9 MiB/s** |
| `Zstd 1.6.0 --ultra -22` *(size ref)* | ref | 123.01 MiB | 48.90% | — | — | — | — |
| `Zstd 1.6.0 -19` *(size ref)* | ref | 123.81 MiB | 49.21% | — | — | — | — |
| `WinRAR 7.23 -m5 -s` | 3 | 124.58 MiB | 49.52% | 8.69 s `[8.67..8.81]` | 0.98 s | 257.8 MiB/s | — |
| `WinRAR 7.23 -m3` | 3 | 124.74 MiB | 49.58% | 5.14 s `[5.11..5.32]` | 0.91 s | 277.2 MiB/s | — |
| `Zstd 1.6.0 -3` *(size ref)* | ref | 135.57 MiB | 53.89% | — | — | — | — |
| `LZ4 1.11.1 -9` *(size ref)* | ref | 143.99 MiB | 57.23% | — | — | — | — |
| `LZ4 1.11.1 -1` *(size ref)* | ref | 161.80 MiB | 64.31% | — | — | — | — |

#### 2. Standard Corpus — Silesia (`202.12 MiB` / `211,938,580 B`, 12 mixed files)
| Tool / Profile | Runs | Archive Size | Ratio | Pack Time `[min..max]` | Unpack Time | Unpack Speed | Verify-on-Read |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`nyzro max`** | 1 | **42.09 MiB** | **20.82%** | 92.44 s | 4.11 s | 49.2 MiB/s | 50.3 MiB/s |
| **`nyzro optimal`** | 3 | **45.62 MiB** | **22.57%** | 30.98 s `[30.85..31.22]` | 1.15 s | **175.2 MiB/s** | 180.7 MiB/s |
| `7-Zip 26.01 -mx9` | 1 | 46.43 MiB | 22.97% | 57.58 s | 1.64 s | 123.1 MiB/s | — |
| `7-Zip 26.01 -mx5` | 3 | 47.30 MiB | 23.40% | 30.15 s `[30.12..30.37]` | 1.11 s | 182.1 MiB/s | — |
| `Zstd 1.6.0 --ultra -22` *(size ref)* | ref | 49.87 MiB | 24.67% | — | — | — | — |
| `Zstd 1.6.0 -19` *(size ref)* | ref | 50.40 MiB | 24.94% | — | — | — | — |
| `WinRAR 7.23 -m5 -s` | 3 | 50.66 MiB | 25.06% | 5.83 s `[5.80..6.00]` | 0.58 s | 348.8 MiB/s | — |
| `WinRAR 7.23 -m3` | 3 | 51.71 MiB | 25.58% | 3.11 s `[3.07..3.18]` | 0.57 s | 353.3 MiB/s | — |
| **`nyzro game-vfs`** | 3 | 54.71 MiB | 27.07% | 4.63 s `[4.58..4.67]` | 0.59 s | 345.0 MiB/s | 390.5 MiB/s |
| **`nyzro fast` (full verify)** | 3 | 54.78 MiB | 27.10% | **2.19 s** `[2.18..2.20]` | **0.36 s** | **562.0 MiB/s** | **620.1 MiB/s** |
| `nyzro fast --verify skip` | 3 | 54.78 MiB | 27.10% | **2.02 s** `[2.00..2.06]` | **0.36 s** | **555.0 MiB/s** | **638.3 MiB/s** |
| `Zstd 1.6.0 -3` *(size ref)* | ref | 63.15 MiB | 31.24% | — | — | — | — |
| `LZ4 1.11.1 -9` *(size ref)* | ref | 74.39 MiB | 36.80% | — | — | — | — |
| `LZ4 1.11.1 -1` *(size ref)* | ref | 95.69 MiB | 47.34% | — | — | — | — |

#### 3. Large Native Linker Binary — `rust-lld.exe` (`208.37 MiB` / `218,487,717 B`)
| Tool / Profile | Runs | Archive Size | Ratio | Pack Time `[min..max]` | Unpack Time | Unpack Speed | Verify-on-Read |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`nyzro max`** | 1 | **31.10 MiB** | **14.92%** | 90.84 s | 1.99 s | 104.5 MiB/s | 111.2 MiB/s |
| `7-Zip 26.01 -mx9` | 1 | 31.38 MiB | 15.06% | 50.18 s | 1.35 s | 154.0 MiB/s | — |
| **`nyzro optimal`** | 3 | **32.75 MiB** | **15.72%** | **25.79 s** `[25.79..26.24]` | 1.20 s | 173.6 MiB/s | 191.9 MiB/s |
| `7-Zip 26.01 -mx5` | 3 | 34.89 MiB | 16.74% | 35.45 s `[35.35..35.80]` | 1.19 s | 174.8 MiB/s | — |
| `Zstd 1.6.0 --ultra -22` *(size ref)* | ref | 37.83 MiB | 18.15% | — | — | — | — |
| `Zstd 1.6.0 -19` *(size ref)* | ref | 38.68 MiB | 18.56% | — | — | — | — |
| `WinRAR 7.23 -m5 -s` | 3 | 38.97 MiB | 18.70% | 6.07 s `[6.05..6.17]` | 0.60 s | **345.8 MiB/s** | — |
| `WinRAR 7.23 -m3` | 3 | 39.47 MiB | 18.94% | 3.24 s `[3.22..3.29]` | 0.61 s | 341.0 MiB/s | — |
| **`nyzro fast` (full verify)** | 3 | 42.58 MiB | 20.44% | **2.34 s** `[2.34..2.43]` | 0.67 s | 311.1 MiB/s | 386.7 MiB/s |
| `nyzro fast --verify skip` | 3 | 42.58 MiB | 20.44% | **2.15 s** `[2.10..2.17]` | 0.68 s | 308.6 MiB/s | 379.1 MiB/s |
| **`nyzro game-vfs`** | 3 | 43.60 MiB | 20.92% | 2.80 s `[2.78..2.86]` | 0.61 s | 344.4 MiB/s | **416.6 MiB/s** |
| `Zstd 1.6.0 -3` *(size ref)* | ref | 49.90 MiB | 23.95% | — | — | — | — |
| `LZ4 1.11.1 -9` *(size ref)* | ref | 60.62 MiB | 29.09% | — | — | — | — |
| `LZ4 1.11.1 -1` *(size ref)* | ref | 76.00 MiB | 36.48% | — | — | — | — |

#### 4. Real Unity Game Slice — *FOUNDRY* `FOUNDRY_Data` (`159.55 MiB` / `167,296,763 B`, 121 files)
| Tool / Profile | Runs | Archive Size | Ratio | Pack Time `[min..max]` | Unpack Time | Unpack Speed | Verify-on-Read |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`nyzro max`** | 1 | **28.12 MiB** | **17.63%** | 60.17 s | 1.57 s | 101.8 MiB/s | 103.9 MiB/s |
| `7-Zip 26.01 -mx9` | 1 | 28.13 MiB | 17.63% | 17.49 s | 1.24 s | 129.0 MiB/s | — |
| `7-Zip 26.01 -mx5` | 3 | 28.43 MiB | 17.82% | 15.25 s `[15.02..15.30]` | 1.24 s | 129.1 MiB/s | — |
| **`nyzro optimal`** | 3 | 28.68 MiB | 17.97% | 16.87 s `[16.72..17.00]` | **0.86 s** | **185.7 MiB/s** | 203.8 MiB/s |
| `WinRAR 7.23 -m5 -s` | 3 | 30.44 MiB | 19.08% | 4.15 s `[4.14..4.25]` | 0.56 s | 284.4 MiB/s | — |
| `WinRAR 7.23 -m3` | 3 | 31.40 MiB | 19.68% | 2.03 s `[2.01..2.25]` | 0.56 s | 284.6 MiB/s | — |
| **`nyzro fast` (full verify)** | 3 | 36.14 MiB | 22.65% | **1.79 s** `[1.72..2.79]` | 0.46 s | 345.5 MiB/s | 589.5 MiB/s |
| `nyzro fast --verify skip` | 3 | 36.14 MiB | 22.65% | **1.67 s** `[1.67..1.79]` | 0.42 s | 376.9 MiB/s | 589.1 MiB/s |
| **`nyzro game-vfs`** | 3 | 36.68 MiB | 22.99% | **1.86 s** `[1.86..1.91]` | **0.40 s** | **398.7 MiB/s** | **881.9 MiB/s** |

</details>

### Reproduce Locally in 1 Command

```powershell
# Compares all selected nyzro profiles + nyzro_sdk.dll Game-VFS directly against installed 7z (-mx=5/-mx=9), zstd, lz4, and WinRAR (use --profiles / --sevenzip-levels to narrow)
python scripts/benchmark_reproduce.py --corpus C:\Path\To\YourCorpus --sdk-dll .\nyzro_sdk.dll --include-fast-skip --runs 3 --json-out bench.json
```

---

## 🖥️ Desktop Studio & CLI (`.nzo`)

<p align="center">
  <img src="docs/charts/nyzro_desktop_highlights.svg" alt="Nyzro v0.1.11 Desktop Studio, Smart Setup &amp; Self-Healing .nzo Highlights" width="880">
</p>

<p align="center">
  <img src="docs/charts/nyzro_studio_preview.png" alt="Nyzro Desktop Studio (NyzroStudio.exe)" width="880">
</p>

<p align="center">
  <img src="docs/charts/architecture_pipeline.svg" alt="Nyzro Engine Architecture & Pipeline" width="880">
</p>

* **Desktop App (`NyzroStudio.exe`) & Multi-Step Setup:** Built natively in pure Rust using `eframe` / `egui` with frameless custom window chrome, unified file-icon branding, zero scrollbars in the multi-step Setup & Uninstall wizards, Auto-Update enabled by default (opt-out), clean old-folder migration when changing install directories, hardware CPU/GPU calibration, and Win11 Explorer context-menu + `.zip`/`.tar`/`.gz`/`.bz2`/`.xz`/`.zst`/`.7z`/`.rar` support.
* **Container Format:** Standardized on `.nzo` archives (with read compatibility for earlier `.nyz` / `.vtx` archives) and universal CPU budget scaling (`40% / 50% / 70%` safe defaults) with incompressible fast-skip (`Zstd-3 -> Store`).
* **Security, Auto-Repair & Fuzzing:** **SHA-256 Verify-on-Write** (`full` 2x default / `ram` 1x / `skip`), default **3% Reed-Solomon parity** with automatic self-healing repair during unpack, AES-256-GCM encryption for `.nzo` AND `.nyzd` delta patches, and **370+ deterministic corrupt-archive & malformed-block fuzz/transform safety cases** ensuring zero panics on truncated or tampered inputs.

```powershell
nyzro pack .\Assets -o Assets.nzo -p optimal --verify full
nyzro verify .\Assets.nzo
nyzro convert .\LegacyPack.zip -o .\Assets.nzo -p fast
nyzro diff .\Build_v1.nzo .\Build_v2.nzo -o .\Patch_v2.nyzd
```

---

## 📋 Platform Roadmap

| Platform / Target | Status | Notes |
|---|---|---|
| **Windows x64** | **Available (`v0.1.11`)** | Desktop Studio, CLI, Setup, Explorer Shell Extension, C/C++/C#/Unity/Python SDK |
| **Linux x64 / macOS ARM64** | Planned | Core Rust crates target cross-platform POSIX; prebuilt releases queued next |
| **Consoles (PS5 / Xbox / Switch)** | Enterprise NDA | Custom SDK builds & static libs on request via [`info@nyeo.eu`](mailto:info@nyeo.eu) |

---

## 📄 Free Forever Personal Use & Commercial Licensing

* **Desktop App & CLI (`nyzro.exe`, `NyzroStudio.exe`):** **100% free forever for personal, non-commercial use** under [LICENSE.md](LICENSE.md) — **zero nag screens, zero trial popups, zero expiration, and no license key required**. Paid licensing applies **exclusively** to commercial/business use: companies, freelancers, organizations, and servers receive a 30-day evaluation before requiring a paid NYEO Business License via [`info@nyeo.eu`](mailto:info@nyeo.eu).
* **Game VFS & Delta SDK (`Nyzro-SDK-v0.1.11.zip`):**
  1. Download [`Nyzro-SDK-v0.1.11.zip`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.11/Nyzro-SDK-v0.1.11.zip) directly from GitHub Releases — **no registration or key needed to start**.
  2. **30-Day Free Local Evaluation:** Without a license key, `nyzro_sdk.dll` runs at full speed with full VFS & `.nyzd` functionality for local development and testing (logging one evaluation notice to `stderr` and `OutputDebugStringA`).
  3. **Commercial / Public Shipping:** Contact **[`info@nyeo.eu`](mailto:info@nyeo.eu)** ([NYEO Digital](https://nyeo.eu)) for pricing (`Indie` / `Studio` / `Enterprise`) and receive an offline **Ed25519-signed `NYZLIC-1` license token**. Activate offline via `NyzroLicense.SetLicenseKey(...)`, `NYZRO_SDK_LICENSE_KEY`, or `nyzro_sdk.lic` next to your binary — **zero cloud DRM, zero phone-home telemetry**.
* See [LICENSE_SDK_COMMERCIAL.md](LICENSE_SDK_COMMERCIAL.md) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for complete terms and open-source attributions.

---

<p align="center">
  © 2026 <strong>NYEO Digital</strong> · Nico Eichhorn · Papenburg, Germany · <a href="mailto:info@nyeo.eu">info@nyeo.eu</a>
</p>
