<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/nyzro_banner_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/nyzro_banner_light.svg">
    <img alt="Nyzro — Zero-Disk Game VFS SDK & Bit-Exact .nzo Archiver" src="docs/charts/nyzro_banner_dark.svg" width="900">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/NyboTV/Nyzro/releases/tag/v0.1.2">
    <img src="https://img.shields.io/badge/release-v0.1.2-2563eb?style=for-the-badge" alt="Release v0.1.2">
  </a>
  <img src="https://img.shields.io/badge/Zero--Disk%20VFS-Unity%20%7C%20C%23%20%7C%20C%2B%2B17%20%7C%20Python-06b6d4?style=for-the-badge" alt="Zero-Disk Game VFS SDK">
  <img src="https://img.shields.io/badge/Delta%20Patches-.nyzd%20%E2%86%92%2099%25%2B%20saved-22c55e?style=for-the-badge" alt="Binary Delta Patching">
  <img src="https://img.shields.io/badge/Windows%20x64-Available%20Now-0f172a?style=for-the-badge" alt="Windows x64">
  <a href="LICENSE.md">
    <img src="https://img.shields.io/badge/license-Free%20Personal%20%2F%2030--Day%20Commercial%20Eval-475569?style=for-the-badge" alt="License">
  </a>
</p>

<h3 align="center">
  Mount compressed game builds in under 1 ms. Ship sub-megabyte <code>.nyzd</code> binary delta updates.<br>
  Verify every byte with SHA-256 — or pack <code>.nzo</code> archives up to 13–17% smaller than WinRAR <code>-m5 -s</code> on mixed/linker data.
</h3>

<p align="center">
  <a href="#-quick-start">Quick Start</a> ·
  <a href="#-zero-disk-game-vfs--delta-sdk">Game VFS SDK</a> ·
  <a href="#-verified-benchmarks-engine-preview">Benchmarks</a> ·
  <a href="#-desktop-studio--cli-nzo">Archiver & Studio</a> ·
  <a href="#-30-day-free-evaluation--licensing">Licensing</a>
</p>

---

## Why Nyzro?

Most general archivers force a false trade-off between **build size**, **runtime I/O**, and **patch bandwidth**. **Nyzro** combines two tightly coupled Rust components:

1. **Zero-Disk Game VFS & Binary Delta SDK (`nyzro_sdk.dll`)** — Mount `.nzo` asset bundles in **0.64–0.90 ms** directly inside Unity (C# UPM), C++17, or Python without extracting to disk, read from a 256 MiB LRU cache at **1,265–2,597 MiB/s** across 8 threads (**205–269 MiB/s** cold 1-thread decode; Engine Preview cached SHA-256 verification), pack **23.8–30.3% smaller** builds than Unity-style `LZ4 -1`, and ship **99%+ smaller `.nyzd` binary delta patches**.
2. **Nyzro Desktop Studio & CLI (`NyzroStudio.exe` / `nyzro.exe`)** — Pure-Rust Windows x64 `.nzo` archiver built with `eframe`/`egui` (free for personal non-commercial use; 30-day commercial evaluation), featuring hardware auto-calibration, BCn/BCJ/Delta preconditioning across 12 semantic buckets, and configurable **SHA-256 Verify-on-Write** (`full` 2x default / `ram` 1x / `skip`).

> **Upfront honesty on trade-offs:** Nyzro does **not** win every metric. On Silesia raw archive size at fast presets, `WinRAR 7.23 -m3` (`51.71 MiB`) packs `4.38 MiB` tighter than `nyzro fast` (`56.09 MiB`), while `Zstd -3` / `LZ4` pack in `0.32–0.36 s` vs `1.17–2.13 s` (`nyzro fast`, verified). Reaching `optimal`/`max`'s ~13% size lead over `WinRAR -m5 -s` on Silesia takes `18.36–56.47 s` vs WinRAR's `4.17 s` (`7-Zip -mx9` `46.43 MiB` takes `40.11 s`). Where the Engine Preview stands out is **Silesia & FS25 `fast`/`game-vfs` unpack speed (`1,036–1,144 MiB/s` on Silesia, `754–797 MiB/s` on FS25 — 2.3x faster unpack than WinRAR)**, **Silesia ratio vs pack time (`44.25 MiB` in `18.36 s`)**, **FS25 `optimal` (`115.34 MiB` in `19.89 s`, faster than `7-Zip -mx5`)**, and **instant-mount VFS + AES-256-GCM `.nyzd` delta updates** in one embeddable C-ABI library. *(Note: The live [`v0.1.2` release binaries](https://github.com/NyboTV/Nyzro/releases/tag/v0.1.2) predate the post-`v0.1.2` Engine Preview charts below; `v0.1.3` packaging follows next.)*

---

## 📦 Quick Start

Download from **[Releases v0.1.2](https://github.com/NyboTV/Nyzro/releases/tag/v0.1.2)**:

| Download | Purpose | Notes |
|---|---|---|
| [`Nyzro-Setup-0.1.2-x64.exe`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.2/Nyzro-Setup-0.1.2-x64.exe) | Full Windows x64 Installer | Installs `NyzroStudio.exe`, `nyzro.exe`, Win11 Explorer context menu, & optional SDK |
| [`Nyzro-0.1.2-Windows-x64-Portable.zip`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.2/Nyzro-0.1.2-Windows-x64-Portable.zip) | Portable CLI + Studio Bundle | Zero registry writes (`nyzro.exe`, `NyzroStudio.exe`, `nyzro_sdk.dll`) |
| [`Nyzro-SDK-v0.1.2.zip`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.2/Nyzro-SDK-v0.1.2.zip) | **Game VFS & Delta SDK** | Turnkey Unity UPM (`unity/` + pre-placed `.dll` & `.meta`), C++17, C#/.NET, Python, `.lib` |
| [`SHA256SUMS.txt`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.2/SHA256SUMS.txt) | Verification Checksums | Exact SHA-256 digests for all v0.1.2 release archives |

```powershell
# Verify downloaded installer hash on Windows before running
Get-FileHash .\Nyzro-Setup-0.1.2-x64.exe -Algorithm SHA256
```

---

## 🎮 Zero-Disk Game VFS & Delta SDK

### Built for Unity, Custom Engines, Launchers & Game Servers
* **Turnkey Unity UPM Package (`unity/` in `Nyzro-SDK-v0.1.2.zip`):** Install via *Window → Package Manager → `+` → Add package from disk...* (`com.nyeo.nyzro.vfs`). Pre-bundles `nyzro_sdk.dll` + Unity `.meta` import settings (`Plugins/x86_64/`), IL2CPP-safe callbacks, `NyzroVfsManager`, `NyzroAssetBundleLoader` (`AssetBundle.LoadFromStream` / `LoadFromStreamAsync`), and the async **Tools → Nyzro → Game VFS Packer & Delta Builder** Editor window. *(Note: a raw GitHub source checkout omits binaries — download `Nyzro-SDK-v0.1.2.zip` for turnkey UPM.)*
* **No Temp-Folder Unpacking:** Assets decompress directly from `2 MiB` solid blocks via `nyzro_sdk.dll` (`useGpu = false` by default on VFS mounts so runtime games keep full GPU ownership).
* **Sub-Megabyte Live Updates (`.nyzd`):** Block/chunk binary diff (`Identity` entries deduplicated at FastCDC chunk granularity; preconditioned BCn/BCJ assets replaced at entry granularity) with AES-256-GCM encryption when source archives use `--password`.

<p align="center">
  <img src="docs/charts/game_vfs_and_ram_scaling.svg" alt="Nyzro Zero-Disk Game VFS Mount Latency, Throughput & Real Delta Patching" width="880">
</p>

### Measured SDK & Binary Delta Results (Engine Preview, post-v0.1.2)

| Real Workload (`256 MiB` LRU Cache, 8 Reader Threads) | Raw Asset Input | Game-VFS `.nzo` Size | vs Unity `LZ4 -1` | Mount Time | Cold Decode (1 Thread) | Cached Read (8 Threads, SHA-256) |
|---|---:|---:|---:|---:|---:|---:|
| **Unity Build Slice (*FOUNDRY*, 121 files, Preview)** | 159.55 MiB | **37.43 MiB** (23.46%) | — *(36.57 vs 52.45 MiB / -30.3% on `v0.1.2` 117f)* | **0.84 ms** | 204.6 MiB/s | **1,851.2 MiB/s** |
| **DirectX BCn `.dds`/3D (*FS25*, 77 files)** | 251.58 MiB | **123.36 MiB** (49.03%) | **-23.8%** smaller | **0.73 ms** | 225.0 MiB/s | **1,596.6 MiB/s** |
| **Silesia Mixed Corpus (12 files)** | 202.12 MiB | **55.72 MiB** (27.57%) | **-41.8%** smaller | **0.90 ms** | 268.6 MiB/s | **2,597.1 MiB/s** |
| **Native Linker Binary (`rust-lld.exe`)** | 208.37 MiB | **44.17 MiB** (21.20%) | **-41.9%** smaller | **0.64 ms** | 237.8 MiB/s | **1,264.7 MiB/s** |

* **Measured `.nyzd` Binary Delta Patches (Adding Real Unmodified Game Files, Verified with `nyzro verify`):**
  * **FOUNDRY Unity (`159.11 MiB` → added real `unity default resources` `1.49 MiB` + updated `ScriptingAssemblies.json`):** Full rebuild `36.85 MiB` → `.nyzd` patch **`270.2 KiB` (`0.72%` of full build, `99.28%` bandwidth saved)** · Diff `0.34 s` · Apply `1.19 s`.
  * **Farming Simulator 25 DDS/3D (`251.58 MiB` → added real `claasWeights_normal.dds` `2.67 MiB`):** Full rebuild `123.52 MiB` → `.nyzd` patch **`158.5 KiB` (`0.13%` of full build, `99.87%` bandwidth saved)** · Diff `0.74 s` · Apply `2.06 s`.

```csharp
// Unity / C# Zero-Disk Mount + Stream AssetBundle (30-day free local evaluation, zero key required)
using var mount = NyzroArchiveMount.Mount("Builds/ContentPack.nzo", cacheMb: 256);
NyzroEntryStream stream;
var req = NyzroAssetBundleLoader.LoadBundleAsync(mount, "bundles/level_01.bundle", out stream);
// Keep `stream` and `mount` alive while `req` and loaded assets remain active, then Dispose() on unload.
```

---

## 📊 Verified Benchmarks (Engine Preview, post-v0.1.2)

### Hardware, Methodology & Fair Disclosures
* **Test Hardware:** Windows 11 x64 (`26200`) · **Intel Core i7-13700F** (24 logical threads) · **NVIDIA GeForce RTX 4060**.
* **Run Settings:** [`scripts/benchmark_reproduce.py`](scripts/benchmark_reproduce.py) with `--no-calibration` and default **full 2x SHA-256 Verify-on-Write** (`--verify full`, plus `--verify skip` on `fast`). Note: `~160–252 MiB` corpora stay hot in the Windows OS page cache across sequential runs; `256 MiB` VFS LRU cache fits the `159–252 MiB` corpora in RAM after the cold decode pass, and every VFS `read_into` call verifies per-entry SHA-256 once per cached entry before subsequent zero-copy reads (**1,265–2,597 MiB/s**).
* **Engine Preview vs `v0.1.2`:** The Nyzro metrics and SVG charts below show the current **post-`v0.1.2` Engine Preview** (ahead of `v0.1.3` packaging); `7-Zip`, `Zstd`, and `LZ4` figures are baseline runs measured on identical corpora on the same `i7-13700F` host (`WinRAR 7.23` was re-run side-by-side). For *FOUNDRY*, Section 3 retains the apples-to-apples `159.11 MiB` (117-file) `v0.1.2` full competitor matrix alongside the `159.55 MiB` (121-file) Engine Preview note.
* **Native Competitor Binaries:** `7za.exe` **26.06** (`-t7z -mx=5/-mx=9 -mmt=on`), `zstd.exe` **1.6.0** (`-3`, `-19`, `--ultra -22`, `-T0` over Windows `tar.exe`), `lz4.exe` **1.11.1** (`-1`, `-9` over Windows `tar.exe` — note `tar.exe` piping adds Windows extraction overhead relative to in-memory Unity `LZ4` at `3,000+ MiB/s`), and `Rar.exe` **7.23** (`-m3`, `-m5 -s`).
* **Units:** `MiB` = `1,048,576` bytes; `MiB/s = raw_MiB / elapsed_s`. Commercial Oodle Kraken/Selkie libraries are not open-source redistributables and are excluded from automated runs.

<p align="center">
  <img src="docs/charts/benchmark_silesia_size.svg" alt="Silesia Corpus Compressed Size vs Native 7-Zip, Zstd, WinRAR, and LZ4" width="880">
</p>

<p align="center">
  <img src="docs/charts/benchmark_speed_vs_size.svg" alt="Speed vs Size Trade-off on Silesia and FS25 DDS/3D Assets" width="880">
</p>

<p align="center">
  <img src="docs/charts/benchmark_categories_winrar.svg" alt="Real Game Assets & Binary Benchmark Breakdown" width="880">
</p>

<details>
<summary><strong>Full Numeric Benchmark Tables (All 4 Corpora × All 15 Runs) — Click to Expand</strong></summary>

#### 1. Standard Corpus — Silesia (`202.12 MiB` / `211,938,580 B`, 12 mixed files — Engine Preview)
| Tool / Profile | Archive Size | Ratio | Pack Time | Unpack Time | Unpack Speed | Verify-on-Read |
|---|---:|---:|---:|---:|---:|---:|
| **`nyzro max`** | **43.74 MiB** | **21.64%** | 56.47 s | 10.22 s | 19.8 MiB/s | 39.2 MiB/s |
| **`nyzro optimal`** | **44.25 MiB** | **21.89%** | **18.36 s** | 1.84 s | **109.6 MiB/s** | 149.2 MiB/s |
| `7-Zip 26.06 -mx9` | 46.43 MiB | 22.97% | 40.11 s | 1.36 s | 148.7 MiB/s | — |
| `7-Zip 26.06 -mx5` | 47.30 MiB | 23.40% | 19.97 s | 0.88 s | 229.4 MiB/s | — |
| `Zstd 1.6.0 --ultra -22` | 49.87 MiB | 24.67% | 83.28 s | 0.21 s | 970.5 MiB/s | — |
| `Zstd 1.6.0 -19` | 50.40 MiB | 24.94% | 17.87 s | 0.23 s | 867.3 MiB/s | — |
| `WinRAR 7.23 -m5 -s` | 50.66 MiB | 25.06% | 4.17 s | 0.44 s | 459.8 MiB/s | — |
| `WinRAR 7.23 -m3` | 51.71 MiB | 25.58% | 2.29 s | 0.46 s | 442.2 MiB/s | — |
| **`nyzro game-vfs`** | 55.72 MiB | 27.57% | 3.84 s | **0.18 s** | **1,143.9 MiB/s** | 1,394.1 MiB/s |
| **`nyzro fast` (full verify)** | 56.09 MiB | 27.75% | **2.02 s** | **0.20 s** | **1,036.4 MiB/s** | **1,553.1 MiB/s** |
| `nyzro fast --verify skip` | 56.09 MiB | 27.75% | 1.87 s | 0.19 s | 1,047.6 MiB/s | 1,462.7 MiB/s |
| `Zstd 1.6.0 -3` | 63.15 MiB | 31.24% | 0.36 s | 0.21 s | 977.6 MiB/s | — |
| `LZ4 1.11.1 -9` | 74.39 MiB | 36.80% | 0.47 s | 0.17 s | 1,160.4 MiB/s | — |
| `LZ4 1.11.1 -1` | 95.69 MiB | 47.34% | 0.32 s | 0.19 s | 1,086.3 MiB/s | — |

#### 2. Real DirectX/3D Game Assets — *Farming Simulator 25* `.dds`/`.shapes`/`.i3d`/`.ogg` (`251.58 MiB`, 77 files — Engine Preview)
| Tool / Profile | Archive Size | Ratio | Pack Time | Unpack Time | Unpack Speed |
|---|---:|---:|---:|---:|---:|
| **`nyzro max`** | **114.91 MiB** | **45.67%** | 62.49 s | 2.76 s | 91.3 MiB/s |
| `7-Zip 26.06 -mx9` | 115.04 MiB | 45.73% | 43.40 s | 2.09 s | 120.6 MiB/s |
| **`nyzro optimal`** | 115.34 MiB | 45.85% | **19.89 s** | 1.46 s | **172.7 MiB/s** |
| `7-Zip 26.06 -mx5` | 115.49 MiB | 45.90% | 20.52 s | 1.17 s | 214.3 MiB/s |
| `Zstd 1.6.0 --ultra -22` | 123.01 MiB | 48.90% | 94.05 s | 0.32 s | 792.0 MiB/s |
| **`nyzro game-vfs`** | 123.36 MiB | 49.03% | 2.58 s | **0.32 s** | **796.6 MiB/s** |
| `Zstd 1.6.0 -19` | 123.81 MiB | 49.21% | 14.90 s | 0.31 s | 807.1 MiB/s |
| **`nyzro fast` (full verify)** | **123.94 MiB** | **49.26%** | **2.13 s** | **0.33 s** | **754.0 MiB/s** |
| `nyzro fast --verify skip` | 123.94 MiB | 49.26% | 1.87 s | 0.32 s | 784.7 MiB/s |
| `WinRAR 7.23 -m5 -s` | 124.58 MiB | 49.52% | 6.06 s | 0.76 s | 332.7 MiB/s |
| `WinRAR 7.23 -m3` | 124.74 MiB | 49.58% | 3.69 s | 0.71 s | 354.7 MiB/s |
| `Zstd 1.6.0 -3` | 135.57 MiB | 53.89% | 0.35 s | 0.27 s | 938.8 MiB/s |
| `LZ4 1.11.1 -9` | 143.99 MiB | 57.23% | 0.50 s | 0.23 s | 1,089.8 MiB/s |
| `LZ4 1.11.1 -1` | 161.80 MiB | 64.31% | 0.36 s | 0.24 s | 1,069.7 MiB/s |

#### 3. Real Unity Game Slice — *FOUNDRY* `FOUNDRY_Data` (`159.11 MiB`, 117 files — `v0.1.2` full baseline + Preview note)
*Engine Preview measured on the expanded `159.55 MiB` (121-file, including 4 native `Plugins/x86_64` DLLs) slice: `nyzro fast` `37.47 MiB` (`2.80 s`, `323.2 MiB/s` unpack; `--verify skip` `1.85 s`, `393.3 MiB/s`), `nyzro optimal` `30.80 MiB` (`12.61 s`, `112.8 MiB/s`), `nyzro max` `30.54 MiB` (`20.87 s`, `103.0 MiB/s`), `nyzro game-vfs` `37.43 MiB` (`2.21 s`, `341.8 MiB/s`, vs `WinRAR 7.23 -m5 -s` `30.44 MiB / 2.99 s / 346.5 MiB/s` on that same 121-file slice).*
| Tool / Profile | Archive Size | Ratio | Pack Time | Unpack Time | Unpack Speed |
|---|---:|---:|---:|---:|---:|
| `7-Zip 26.06 -mx9` | **27.44 MiB** | **17.25%** | 11.70 s | 1.00 s | 159.8 MiB/s |
| `7-Zip 26.06 -mx5` | 27.73 MiB | 17.42% | 10.48 s | 1.02 s | 155.7 MiB/s |
| `WinRAR 7.23 -m5 -s` | 29.56 MiB | 18.58% | 2.92 s | 0.45 s | 353.7 MiB/s |
| **`nyzro max`** | 29.81 MiB | 18.73% | 23.94 s | 1.92 s | 82.7 MiB/s |
| **`nyzro optimal`** | 30.05 MiB | 18.89% | 12.89 s | 1.73 s | 92.2 MiB/s |
| `WinRAR 7.23 -m3` | 30.59 MiB | 19.23% | 1.33 s | 0.43 s | 372.1 MiB/s |
| `Zstd 1.6.0 --ultra -22` | 31.62 MiB | 19.88% | 43.70 s | 0.20 s | 783.0 MiB/s |
| `Zstd 1.6.0 -19` | 31.92 MiB | 20.06% | 8.71 s | 0.21 s | 759.4 MiB/s |
| **`nyzro fast` (full verify)** | 35.86 MiB | 22.54% | 2.44 s | 1.23 s | 129.8 MiB/s |
| `nyzro fast --verify skip` | 35.86 MiB | 22.54% | 2.32 s | 0.98 s | 161.7 MiB/s |
| **`nyzro game-vfs`** | 36.57 MiB | 22.99% | 2.49 s | 1.05 s | 151.1 MiB/s |
| `Zstd 1.6.0 -3` | 38.66 MiB | 24.30% | 0.32 s | 0.23 s | 684.8 MiB/s |
| `LZ4 1.11.1 -9` | 43.64 MiB | 27.43% | 0.35 s | 0.18 s | 907.3 MiB/s |
| `LZ4 1.11.1 -1` | 52.45 MiB | 32.96% | 0.22 s | 0.17 s | 920.6 MiB/s |

#### 4. Large Native Binary — `rust-lld.exe` (`208.37 MiB` / `218,487,717 B` — Engine Preview)
| Tool / Profile | Archive Size | Ratio | Pack Time | Unpack Time | Unpack Speed |
|---|---:|---:|---:|---:|---:|
| `7-Zip 26.06 -mx9` | **31.38 MiB** | **15.06%** | 33.53 s | 1.09 s | 191.9 MiB/s |
| **`nyzro max`** | 32.10 MiB | 15.41% | 52.04 s | 1.42 s | 146.3 MiB/s |
| **`nyzro optimal`** | 33.01 MiB | 15.84% | **18.26 s** | 0.93 s | 224.4 MiB/s |
| `7-Zip 26.06 -mx5` | 34.89 MiB | 16.74% | 24.75 s | 0.96 s | 216.3 MiB/s |
| `Zstd 1.6.0 --ultra -22` | 37.83 MiB | 18.15% | 77.95 s | 0.22 s | 960.9 MiB/s |
| `Zstd 1.6.0 -19` | 38.68 MiB | 18.56% | 14.94 s | 0.20 s | 1,059.7 MiB/s |
| `WinRAR 7.23 -m5 -s` | 38.97 MiB | 18.70% | 4.33 s | 0.47 s | 447.1 MiB/s |
| `WinRAR 7.23 -m3` | 39.47 MiB | 18.94% | 2.29 s | 0.48 s | 434.2 MiB/s |
| **`nyzro fast` (full verify)** | 43.98 MiB | 21.11% | **1.17 s** | 0.47 s | 446.6 MiB/s |
| `nyzro fast --verify skip` | 43.98 MiB | 21.11% | 1.06 s | 0.47 s | 441.6 MiB/s |
| **`nyzro game-vfs`** | 44.17 MiB | 21.20% | 1.87 s | 0.46 s | 448.9 MiB/s |
| `Zstd 1.6.0 -3` | 49.90 MiB | 23.95% | 0.28 s | 0.19 s | 1,082.0 MiB/s |
| `LZ4 1.11.1 -9` | 60.62 MiB | 29.09% | 0.44 s | 0.18 s | 1,183.2 MiB/s |
| `LZ4 1.11.1 -1` | 76.00 MiB | 36.48% | 0.27 s | 0.17 s | 1,221.8 MiB/s |

</details>

### Reproduce Locally in 1 Command

```powershell
# Compares nyzro.exe + nyzro_sdk.dll Game-VFS directly against installed 7z, zstd, lz4, and WinRAR
python scripts/benchmark_reproduce.py --corpus C:\Path\To\YourCorpus --sdk-dll .\nyzro_sdk.dll --include-fast-skip --json-out bench.json
```

---

## 🖥️ Desktop Studio & CLI (`.nzo`)

<p align="center">
  <img src="docs/charts/nyzro_studio_preview.png" alt="Nyzro Desktop Studio (NyzroStudio.exe)" width="880">
</p>

<p align="center">
  <img src="docs/charts/architecture_pipeline.svg" alt="Nyzro Engine Architecture & Pipeline" width="880">
</p>

* **Desktop App (`NyzroStudio.exe`):** Built natively in pure Rust using `eframe` / `egui` — zero Chromium/Electron bloat, hardware CPU/GPU calibration, drag-and-drop packing, Win11 Explorer context-menu integration, and direct foreign archive inspection (`.zip`, `.tar`, `.gz`, `.bz2`, `.xz`, `.zst`, `.7z`, `.rar`).
* **Container Format:** Standardized on `.nzo` archives (with read compatibility for earlier `.nyz` / `.vtx` archives).
* **Security & Fuzzing:** **SHA-256 Verify-on-Write** (`full` 2x default / `ram` 1x / `skip`), optional Reed-Solomon parity recovery blocks, AES-256-GCM encryption for `.nzo` AND `.nyzd` delta patches, and **370 deterministic corrupt-archive & malformed-block fuzz cases** (`fuzz_corrupt_archives`) ensuring zero panics on truncated/tampered inputs.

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
| **Windows x64** | **Available (`v0.1.2`)** | Desktop Studio, CLI, Setup, Explorer Shell Extension, C/C++/C#/Unity/Python SDK |
| **Linux x64 / macOS ARM64** | Planned | Core Rust crates target cross-platform POSIX; prebuilt releases queued next |
| **Consoles (PS5 / Xbox / Switch)** | Enterprise NDA | Custom SDK builds & static libs on request via [`info@nyeo.eu`](mailto:info@nyeo.eu) |

---

## 📄 30-Day Free Evaluation & Licensing

* **Desktop App & CLI (`nyzro.exe`, `NyzroStudio.exe`):** Free for personal, non-commercial desktop use under [LICENSE.md](LICENSE.md). Companies, freelancers, organizations, and servers receive a **30-day free evaluation** before requiring a paid NYEO Business License via [`info@nyeo.eu`](mailto:info@nyeo.eu).
* **Game VFS & Delta SDK (`Nyzro-SDK-v0.1.2.zip`):**
  1. Download [`Nyzro-SDK-v0.1.2.zip`](https://github.com/NyboTV/Nyzro/releases/download/v0.1.2/Nyzro-SDK-v0.1.2.zip) directly from GitHub Releases — **no registration or key needed to start**.
  2. **30-Day Free Local Evaluation:** Without a license key, `nyzro_sdk.dll` runs at full speed with full VFS & `.nyzd` functionality for local development and testing (logging one evaluation notice to `stderr` and `OutputDebugStringA`).
  3. **Commercial / Public Shipping:** Contact **[`info@nyeo.eu`](mailto:info@nyeo.eu)** ([NYEO Digital](https://nyeo.eu)) for pricing (`Indie` / `Studio` / `Enterprise`) and receive an offline **Ed25519-signed `NYZLIC-1` license token**. Activate offline via `NyzroLicense.SetLicenseKey(...)`, `NYZRO_SDK_LICENSE_KEY`, or `nyzro_sdk.lic` next to your binary — **zero cloud DRM, zero phone-home telemetry**.
* See [LICENSE_SDK_COMMERCIAL.md](LICENSE_SDK_COMMERCIAL.md) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for complete terms and open-source attributions.

---

<p align="center">
  © 2026 <strong>NYEO Digital</strong> · Nico Eichhorn · Papenburg, Germany · <a href="mailto:info@nyeo.eu">info@nyeo.eu</a>
</p>
