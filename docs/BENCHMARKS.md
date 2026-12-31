# Verified Benchmarks & Methodology (`v0.4.1`)

> Reproducible side-by-side compression, decompression, Reed-Solomon self-healing, Zero-Disk Game-VFS, 220 GiB workspace stress tests, AI model streaming, and `.nyzd` binary delta benchmarks for **Nyzro `v0.4.1`**.

## Contents

1. [Test Hardware, Versions & Methodology](#1-test-hardware-versions--methodology)
2. [`v0.4.1` Side-by-Side Comparison (`Default` vs. `Calibrated`, Windows x64)](#2-v041-side-by-side-comparison-default-vs-calibrated-vs-7-zip-2606-winrar-723-zstd-160)
3. [Linux 4-vCPU Server Benchmarks (Ubuntu VPS, `nyzro 0.4.0`)](#3-linux-4-vcpu-server-benchmarks-ubuntu-vps-nyzro-040)
4. [Reed-Solomon FEC Self-Healing & `v0.4.1` Peak-RAM / Speed Improvements](#4-reed-solomon-fec-self-healing--v041-peak-ram--speed-improvements)
5. [`v0.3.0` Large Workspace & Drive Optimizer Highlights](#5-v030-large-workspace--drive-optimizer-highlights)
6. [Zero-Disk Game-VFS, `.nyzd` Delta Patching & AI Model Shrinker (`v0.2.4`–`v0.2.5`)](#6-zero-disk-game-vfs-nyzd-delta-patching--ai-model-shrinker-v024v025)
7. [Honest Trade-Offs (Where Competitors Still Win)](#7-honest-trade-offs-where-competitors-still-win)
8. [Reproduce Locally & Community Benchmarks](#8-reproduce-locally--community-benchmarks)

---

## 1. Test Hardware, Versions & Methodology

- **Reference Workstation:** Windows 11 x64 (`10.0.26200`) · **13th Gen Intel Core i7-13700F** (16 cores / 24 logical threads) · **NVIDIA GeForce RTX 4060** · `31.8 GiB` RAM · Local NVMe SSD.
- **Section 2 Tools (Live Concurrent Same-Machine Run, `2026-12-30`):**
  - **`nyzro 0.4.1`** (`--no-calibration --verify full` — includes full 2x SHA-256 readback verification inside pack time!)
  - **`7-Zip (a) 26.06 (x64)`** (`-t7z -mx=5/-mx=9 -mmt=on`)
  - **`WinRAR / RAR 7.23 x64`** (`-m3`, `-m5 -s`)
  - **`Zstandard CLI (64-bit) v1.6.0`** (`-3 -T0`, `-19 -T0`, `--ultra -22 -T0`; piped via Windows `tar` for directories, direct file for `rust-lld.exe`)
- **Profile Naming:** Current Nyzro profiles are **`fast`**, **`smart`** *(CLI default: `optimal` / `smart`)*, **`ultra`** *(CLI: `max` / `ultra`)*, and **`game-vfs`**. All historical runs below are explicitly tagged with their release version so numbers from different releases are never mixed.
- **Units:** `MiB` = `1,048,576` bytes (`KiB` = `1,024` bytes); `MiB/s = raw_MiB / elapsed_s`. Proprietary Oodle libraries are not redistributable and are excluded.

---

## 2. `v0.4.1` Side-by-Side Comparison (`Default` vs. `Calibrated` vs. `7-Zip 26.06`, `WinRAR 7.23`, `Zstd 1.6.0`)

Visual overview: ![Nyzro v0.4.1 Benchmarks SVG](charts/benchmark_v041_comparison.svg)

Every Nyzro run below uses `--verify full` (full 2x SHA-256 readback verification included inside pack time) in two distinct modes:
- **`Default` (`--no-calibration`):** Gentle universal thread caps (`40%` `fast` / `50%` `smart` / `60%` `ultra` — e.g. `10/12/14` on 24T, `6/8/10` on 16T, `3/4/5` on 8T, `2/2/3` on 4T) and conservative RAM limits so any PC stays responsive with zero setup.
- **`Calibrated` (`nyzro calibrate --save`):** Once-per-machine benchmark measured on this workstation (`schema_version=4`: NVMe `2,150 MB/s` read / `1,839 MB/s` write, `128 MiB` optimal buffer at `1,748 MB/s`, **`12/18/20` threads** for `fast`/`smart`/`ultra`, `use_gpu_cdc=false` / `use_gpu_lz_coder=false` because CPU beat RTX 4060 on small blocks). Compute-bound `smart`/`ultra` scaling is decoupled from the memory-bound `Zstd-L7` bandwidth knee (`75%/83%` vs. `50%` `fast`).

### 2.1 Mixed Files — Silesia Corpus (`202.12 MiB` / `211,938,580 B`, 12 files)

| Tool / Profile | Archive Size | Ratio | Pack Time | Unpack Time | Unpack Speed |
|---|---:|---:|---:|---:|---:|
| **`nyzro 0.4.1 ultra (calibrated)`** | **`42.84 MiB`** | **`21.19%`** | **`20.24 s`** | `4.25 s` | `47.6 MiB/s` |
| **`nyzro 0.4.1 ultra (default)`** | **`42.84 MiB`** | **`21.19%`** | `29.17 s` | `3.73 s` | `54.2 MiB/s` |
| **`nyzro 0.4.1 smart (default)`** | **`44.92 MiB`** | **`22.22%`** | **`9.53 s`** *(idle: `6.90 s`)* | `4.87 s` | `41.5 MiB/s` |
| **`nyzro 0.4.1 smart (calibrated)`** | **`44.92 MiB`** | **`22.22%`** | `10.25 s` | `4.10 s` | `49.3 MiB/s` |
| `7-Zip 26.06 (-mx9)` | `46.43 MiB` | `22.97%` | `41.57 s` | `1.35 s` | `149.6 MiB/s` |
| `7-Zip 26.06 (-mx5)` | `47.30 MiB` | `23.40%` | `20.44 s` | `0.90 s` | `223.4 MiB/s` |
| `Zstd 1.6.0 (--ultra -22)` | `49.87 MiB` | `24.67%` | `87.15 s` | `0.23 s` | `862.1 MiB/s` |
| `Zstd 1.6.0 (-19)` | `50.40 MiB` | `24.94%` | `18.82 s` | **`0.22 s`** | **`911.4 MiB/s`** |
| `WinRAR 7.23 (-m5 -s)` | `50.66 MiB` | `25.06%` | `4.32 s` | `0.45 s` | `445.4 MiB/s` |
| **`nyzro 0.4.1 game-vfs (default)`** | `51.32 MiB` | `25.39%` | `9.52 s` | `0.45 s` | `445.6 MiB/s` |
| **`nyzro 0.4.1 game-vfs (calibrated)`** | `51.32 MiB` | `25.39%` | `10.03 s` | `0.46 s` | `442.8 MiB/s` |
| `WinRAR 7.23 (-m3)` | `51.71 MiB` | `25.58%` | `2.38 s` | `0.46 s` | `434.9 MiB/s` |
| **`nyzro 0.4.1 fast (default)`** | `56.43 MiB` | `27.92%` | **`0.98 s`** *(idle: `0.80 s`)* | `0.28 s` | `713.6 MiB/s` |
| **`nyzro 0.4.1 fast (calibrated)`** | `56.57 MiB` | `27.99%` | `1.08 s` | `0.30 s` | `671.3 MiB/s` |
| `Zstd 1.6.0 (-3)` | `63.15 MiB` | `31.24%` | **`0.29 s`** | **`0.22 s`** | **`927.9 MiB/s`** |

### 2.2 Native 64-bit Binary — `rust-lld.exe` (`208.37 MiB` / `218,487,717 B`, PE/COFF x64)

| Tool / Profile | Archive Size | Ratio | Pack Time | Unpack Time | Unpack Speed |
|---|---:|---:|---:|---:|---:|
| `7-Zip 26.06 (-mx9)` | **`31.38 MiB`** | **`15.06%`** | `37.29 s` | `1.14 s` | `182.9 MiB/s` |
| **`nyzro 0.4.1 ultra (calibrated)`** | `31.61 MiB` | `15.17%` | `24.16 s` | `1.62 s` | `128.4 MiB/s` |
| **`nyzro 0.4.1 ultra (default)`** | `31.73 MiB` | `15.23%` | `22.83 s` | `2.04 s` | `101.9 MiB/s` |
| **`nyzro 0.4.1 smart (calibrated)`** | **`32.70 MiB`** | **`15.69%`** | `15.58 s` | `2.35 s` | `88.6 MiB/s` |
| **`nyzro 0.4.1 smart (default)`** | **`32.79 MiB`** | **`15.74%`** | **`14.84 s`** *(idle: `12.30 s`)* | `1.54 s` | `134.9 MiB/s` |
| `7-Zip 26.06 (-mx5)` | `34.89 MiB` | `16.74%` | `26.57 s` | `1.00 s` | `208.6 MiB/s` |
| **`nyzro 0.4.1 game-vfs (calibrated)`** | **`37.78 MiB`** | **`18.13%`** | **`8.91 s`** | **`0.48 s`** | **`430.6 MiB/s`** |
| **`nyzro 0.4.1 game-vfs (default)`** | **`37.79 MiB`** | **`18.14%`** | `9.72 s` | `0.50 s` | `419.9 MiB/s` |
| `Zstd 1.6.0 (--ultra -22)` | `37.83 MiB` | `18.16%` | `85.04 s` | `0.67 s` | `310.4 MiB/s` |
| `Zstd 1.6.0 (-19)` | `38.68 MiB` | `18.56%` | `16.04 s` | `0.63 s` | `328.6 MiB/s` |
| `WinRAR 7.23 (-m5 -s)` | `38.97 MiB` | `18.70%` | `4.72 s` | `0.52 s` | `403.3 MiB/s` |
| `WinRAR 7.23 (-m3)` | `39.47 MiB` | `18.94%` | `2.47 s` | **`0.49 s`** | **`422.7 MiB/s`** |
| **`nyzro 0.4.1 fast (default)`** | `43.71 MiB` | `20.98%` | `1.89 s` *(idle: `1.47 s`)* | `0.69 s` | `303.7 MiB/s` |
| **`nyzro 0.4.1 fast (calibrated)`** | `43.71 MiB` | `20.98%` | `2.09 s` | `0.66 s` | `313.9 MiB/s` |
| `Zstd 1.6.0 (-3)` | `49.90 MiB` | `23.95%` | **`0.13 s`** | `0.66 s` | `314.3 MiB/s` |

### 2.3 DirectX 3D Texture Pack (`.dds`, `868.77 MiB` / `910,974,959 B`, `1,393` files)

| Tool / Profile | Archive Size | Ratio | Pack Time | Unpack Time | Unpack Speed |
|---|---:|---:|---:|---:|---:|
| **`nyzro 0.4.1 ultra (calibrated)`** | **`539.62 MiB`** | **`62.11%`** | `64.78 s` | `4.35 s` | `199.8 MiB/s` |
| **`nyzro 0.4.1 ultra (default)`** | **`540.01 MiB`** | **`62.16%`** | `65.10 s` | `4.25 s` | `204.5 MiB/s` |
| `7-Zip 26.06 (-mx9)` | `551.46 MiB` | `63.48%` | `55.22 s` | `5.00 s` | `173.7 MiB/s` |
| `7-Zip 26.06 (-mx5)` | `552.87 MiB` | `63.64%` | `27.30 s` | `3.37 s` | `258.1 MiB/s` |
| **`nyzro 0.4.1 smart (default)`** | `553.70 MiB` | `63.73%` | `47.32 s` | `2.78 s` | `312.4 MiB/s` |
| **`nyzro 0.4.1 smart (calibrated)`** | `556.14 MiB` | `64.01%` | **`36.14 s`** | `2.92 s` | `297.1 MiB/s` |
| **`nyzro 0.4.1 game-vfs (calibrated)`** | `571.37 MiB` | `65.77%` | **`23.91 s`** | `1.43 s` | `608.3 MiB/s` |
| **`nyzro 0.4.1 game-vfs (default)`** | `571.43 MiB` | `65.77%` | `27.86 s` | `1.47 s` | `592.9 MiB/s` |
| **`nyzro 0.4.1 fast (calibrated)`** | **`586.57 MiB`** | **`67.52%`** | **`4.07 s`** | **`1.09 s`** | **`793.7 MiB/s`** |
| **`nyzro 0.4.1 fast (default)`** | **`589.73 MiB`** | **`67.88%`** | `4.67 s` | `1.13 s` | `772.0 MiB/s` |
| `Zstd 1.6.0 (-19)` | `590.99 MiB` | `68.03%` | `31.68 s` | `1.49 s` | `583.1 MiB/s` |
| `WinRAR 7.23 (-m5 -s)` | `594.70 MiB` | `68.45%` | `26.98 s` | `3.91 s` | `221.9 MiB/s` |
| `WinRAR 7.23 (-m3)` | `608.28 MiB` | `70.02%` | `11.59 s` | `3.87 s` | `224.2 MiB/s` |
| `Zstd 1.6.0 (-3)` | `653.88 MiB` | `75.26%` | **`1.58 s`** | `1.38 s` | `630.5 MiB/s` |

- **`nyzro fast (calibrated)`** beats `WinRAR -m5 -s` by **`-8.13 MiB`**, packs **`6.63x` faster** (`4.07 s` vs. `26.98 s`), and unpacks **`3.58x` faster** (`793.7` vs. `221.9 MiB/s`).
- **`nyzro smart (calibrated)`** packs **`1.31x` faster** than Default (`36.14 s` vs. `47.32 s`).

### 2.4 Compressed Game Asset Pack (`.pck`, `3,317.76 MiB` / `3,478,928,003 B`, 3 files)

*(High-entropy pre-compressed game bundle; everyday fast/balanced profiles compared.)*

| Tool / Profile | Archive Size | Ratio | Pack Time | Unpack Time | Unpack Speed |
|---|---:|---:|---:|---:|---:|
| `7-Zip 26.06 (-mx5)` | **`3,128.86 MiB`** | **`94.31%`** | `125.48 s` | `6.56 s` | `505.5 MiB/s` |
| **`nyzro 0.4.1 smart (calibrated)`** | **`3,133.41 MiB`** | **`94.44%`** | **`51.06 s`** | `10.94 s` | `303.2 MiB/s` |
| **`nyzro 0.4.1 game-vfs (calibrated)`** | `3,136.33 MiB` | `94.53%` | `43.56 s` | `9.65 s` | `343.9 MiB/s` |
| **`nyzro 0.4.1 game-vfs (default)`** | `3,142.18 MiB` | `94.71%` | `38.72 s` | `4.72 s` | `703.4 MiB/s` |
| `WinRAR 7.23 (-m3)` | `3,144.23 MiB` | `94.77%` | `123.50 s` | `8.39 s` | `395.2 MiB/s` |
| **`nyzro 0.4.1 smart (default)`** | `3,149.30 MiB` | `94.92%` | `33.96 s` | `6.37 s` | `521.0 MiB/s` |
| **`nyzro 0.4.1 fast (calibrated)`** | `3,163.33 MiB` | `95.35%` | **`10.69 s`** | `4.86 s` | `682.0 MiB/s` |
| **`nyzro 0.4.1 fast (default)`** | `3,164.97 MiB` | `95.39%` | `11.06 s` | `5.24 s` | `633.6 MiB/s` |
| `Zstd 1.6.0 (-3)` | `3,165.76 MiB` | `95.42%` | **`5.66 s`** | **`3.93 s`** | **`844.3 MiB/s`** |

- **`nyzro smart (calibrated)`** trims **`-15.89 MiB`** off Default (`3,133.41` vs. `3,149.30 MiB`), nearly matching `7-Zip -mx5` while packing **`2.46x` faster** (`51.06 s` vs. `125.48 s`).

### 2.5 App / Node Project Folder (`1,433.11 MiB` / `1,502,727,725 B`, `21,032` files)

Real-world multi-file application & `node_modules` directory tree (zero single-file synthetic data):

| Tool / Profile | Archive Size | Ratio | Pack Time | Unpack Time | Unpack Speed |
|---|---:|---:|---:|---:|---:|
| **`nyzro 0.4.1 smart (calibrated)`** | **`588.49 MiB`** | **`41.06%`** | **`50.24 s`** | `21.81 s` | `65.7 MiB/s` |
| **`nyzro 0.4.1 smart (default)`** | **`590.55 MiB`** | **`41.21%`** | `54.57 s` | `23.42 s` | `61.2 MiB/s` |
| **`nyzro 0.4.1 game-vfs (default)`** | `629.71 MiB` | `43.94%` | `29.57 s` | `23.67 s` | `60.5 MiB/s` |
| **`nyzro 0.4.1 game-vfs (calibrated)`** | `629.97 MiB` | `43.96%` | **`25.87 s`** | `25.76 s` | `55.6 MiB/s` |
| `7-Zip 26.06 (-mx5)` | `892.09 MiB` | `62.25%` | `70.45 s` | `25.47 s` | `56.3 MiB/s` |
| `WinRAR 7.23 (-m5 -s)` | `906.21 MiB` | `63.23%` | `38.89 s` | `20.77 s` | `69.0 MiB/s` |
| `Zstd 1.6.0 (-19)` | `913.24 MiB` | `63.72%` | `55.65 s` | **`9.61 s`** | **`149.1 MiB/s`** |
| **`nyzro 0.4.1 fast (default)`** | `926.74 MiB` | `64.67%` | `6.27 s` | `22.08 s` | `64.9 MiB/s` |
| **`nyzro 0.4.1 fast (calibrated)`** | `927.15 MiB` | `64.69%` | **`5.87 s`** | `22.47 s` | `63.8 MiB/s` |
| `WinRAR 7.23 (-m3)` | `932.88 MiB` | `65.09%` | `31.60 s` | `19.27 s` | `74.4 MiB/s` |
| `Zstd 1.6.0 (-3)` | `958.50 MiB` | `66.88%` | **`2.99 s`** | `9.86 s` | `145.3 MiB/s` |

- **`nyzro smart (calibrated)`** is **`303.60 MiB` (`-34.0%`) smaller** and **`1.40x` faster** to pack than `7-Zip 26.06 -mx5`, **`317.72 MiB` (`-35.1%`) smaller** than `WinRAR 7.23 -m5 -s`, and **`324.75 MiB` (`-35.6%`) smaller** and faster than `Zstd 1.6.0 -19`.
- **`nyzro fast (calibrated)`** beats `WinRAR 7.23 -m3` in **both** size (`-5.73 MiB`) and pack speed (**`5.38x` faster**: `5.87 s` vs. `31.60 s`).

---

## 3. Linux 4-vCPU Server Benchmarks (Ubuntu VPS, `nyzro 0.4.0`)

Not every machine has 24 threads. Measured live inside `/tmp` (`nice -n 10`) on an **Ubuntu Linux x64 VPS (`Linux 5.15`, `glibc 2.35`, `AMD Ryzen 9 7900`, `4` vCPUs assigned, `11 GiB` RAM, NVMe)** comparing the latest shipped Linux binary **`nyzro 0.4.0`** (`--verify full`) against **`7-Zip 26.06` (`7zz`)**, system **`Zstd v1.4.8` (`-T0`)**, and **`tar + gzip`**.

- **4-vCPU Calibration (`nyzro calibrate --save`):** `storage_tier=nvme`, `optimal_buffer_mb=64`, `fast=2` threads, `smart=3` threads, `max=3` threads.

### 3.1 Mixed Files — Silesia Corpus (`202.12 MiB`, `12` files, `4` vCPUs)

| Tool / Profile | Archive Size | Ratio | Pack Time | Unpack Time | Unpack Speed |
|---|---:|---:|---:|---:|---:|
| **`nyzro 0.4.0 smart (default)`** | **`43.29 MiB`** | **`21.42%`** | **`15.83 s`** | `4.28 s` | `47.2 MiB/s` |
| **`nyzro 0.4.0 smart (calibrated)`** | **`43.29 MiB`** | **`21.42%`** | `15.97 s` | `4.18 s` | `48.3 MiB/s` |
| `7-Zip 26.06 (-mx5)` | `47.30 MiB` | `23.40%` | `19.65 s` | `1.04 s` | `195.0 MiB/s` |
| `Zstd v1.4.8 (-19 -T0)` | `50.82 MiB` | `25.14%` | `26.37 s` | `0.43 s` | `470.0 MiB/s` |
| **`nyzro 0.4.0 fast (calibrated)`** | `56.69 MiB` | `28.05%` | `1.91 s` | **`0.19 s`** | **`1,069.0 MiB/s`** |
| **`nyzro 0.4.0 fast (default)`** | `56.75 MiB` | `28.07%` | **`1.80 s`** | `0.25 s` | `821.6 MiB/s` |
| `Zstd v1.4.8 (-3 -T0)` | `63.62 MiB` | `31.48%` | **`0.31 s`** | `0.32 s` | `623.2 MiB/s` |
| `tar + gzip (default)` | `65.08 MiB` | `32.20%` | `5.52 s` | `0.77 s` | `262.7 MiB/s` |

### 3.2 Linux System Tree (`/usr/share/doc`, `locale`, `python3`, `include` — `220.77 MiB`, `19,325` files, `4` vCPUs)

| Tool / Profile | Archive Size | Ratio | Pack Time | Unpack Time | Unpack Speed |
|---|---:|---:|---:|---:|---:|
| `7-Zip 26.06 (-mx5)` | **`40.25 MiB`** | **`18.23%`** | **`18.63 s`** | `1.33 s` | `165.7 MiB/s` |
| **`nyzro 0.4.0 smart (default)`** | `41.27 MiB` | `18.69%` | `23.16 s` | `5.10 s` | `43.3 MiB/s` |
| **`nyzro 0.4.0 smart (calibrated)`** | `41.27 MiB` | `18.69%` | `23.71 s` | `4.96 s` | `44.5 MiB/s` |
| `Zstd v1.4.8 (-19 -T0)` | `47.79 MiB` | `21.65%` | `20.10 s` | `1.01 s` | `219.3 MiB/s` |
| **`nyzro 0.4.0 fast (calibrated)`** | `64.38 MiB` | `29.16%` | `6.79 s` | **`0.60 s`** | **`365.4 MiB/s`** |
| **`nyzro 0.4.0 fast (default)`** | `64.39 MiB` | `29.16%` | `6.90 s` | `0.66 s` | `334.4 MiB/s` |
| `Zstd v1.4.8 (-3 -T0)` | `68.28 MiB` | `30.93%` | **`0.45 s`** | `0.88 s` | `249.5 MiB/s` |
| `tar + gzip (default)` | `81.33 MiB` | `36.84%` | `6.04 s` | `1.09 s` | `203.5 MiB/s` |

- **Linux `:` filename fix (`v0.4.1`):** In shipped `nyzro 0.4.0`, filenames containing literal `:` (such as Perl manpages like `Algorithm::Diff.3pm.gz`) were rejected on Linux unpack by the shared Windows NTFS ADS guard. Fixed in `v0.4.1` source (`#[cfg(windows)]` gated) so POSIX filenames extract cleanly while keeping Windows NTFS ADS protection intact.

---

## 4. Reed-Solomon FEC Self-Healing & `v0.4.1` Peak-RAM / Speed Improvements

### 4.1 Live `v0.4.1` Self-Healing Verification (`Silesia`, `3%` Parity, `64 KiB` Mid-Archive Wipe)

- **Pack:** `nyzro pack --no-calibration --verify full --recovery-percent 3 -p smart silesia -o silesia_fec3.nzo` → **`46.32 MiB`** (`48,568,066 B`) in **`9.44 s`**.
- **Damage injected:** Overwrote **`65,536` bytes (`64 KiB`)** with `0xFF` at exact midpoint offset `24,284,033`.
- **Auto-Repair:** `nyzro verify --repair --json silesia_fec3.nzo` → **`repaired_shards: 2`**, **`all_valid: true`**, `files_verified: 12`, `streams_verified: 15`, `corrupted_blocks: []`, `file_failures: []`, **`5.20 s`** (`5,176.2 ms`).
- **Clean Extract after Repair:** `nyzro unpack` completed in **`4.93 s`** with **100% SHA-256 bit-exact recovery**.
- **Encrypted + FEC (`v0.4.1` stress test):** AES-256-GCM + `5%` parity with `32 KiB` corruption auto-healed bit-exact on `unpack`.

### 4.2 `v0.4.1` Targeted Peak-RAM & Speed Fixes (vs. `v0.4.0`)

- **Small-bucket peak RAM cut up to `51x`:** Pledged Zstd source sizes, bounded `window_log` (`< 256 KiB`), Brotli `lgwin`, and `LZMA2` data-tier caps cut peak RAM from **`5,028 MB → 98.4 MB`** (`ultra`) and **`1,304 MB → 64.2 MB`** (`smart`) on the 10-category test suite (`92` files), and **`5,501 MB → 4,819 MB`** on a `4.03 GB` real workload.
- **Radix-LZMA2 MT cap (`<= 16 MiB`):** `94 MB` native `.exe` (`smart`) **`14.80 s / 22.28 MB → 6.88 s / 21.17 MB`** (`2.15x` faster, `-1.11 MB`); `117 MB` `.dds` folder (`smart`) **`13.94 s → 7.42 s`**.
- **Parallel batch decode fix (`lzma_mt_workers = 1`):** Eliminated thread oversubscription on unpack — `Silesia smart` unpack **`4.71 s → 3.62 s`**, `game-vfs` unpack **`0.52 s → 0.39 s` (`513.2 MiB/s`)**.
- **`v0.4.0` 24-target lossless sweep (prior baseline):** `976.18 MiB` mixed binaries/textures/data/PDFs/audio → `smart` `282.25 MiB` (`28.91%`, `-17.42%` vs. `WinRAR 7.23`), `ultra` `268.11 MiB` (`27.46%`, `-21.56%` vs. `WinRAR 7.23`), `24/24` wins.

---

## 5. `v0.3.0` Large Workspace & Drive Optimizer Highlights

### 5.1 `220.96 GiB` Mixed Dev Workspace Stress Test (`543,056` Files, `v0.3.0` Reference Run)

*(Not re-run in `v0.4.1` — measured side-by-side in `v0.3.0` on the same reference workstation: NVMe pack → cross-drive move → NVMe unpack.)*

| Tool / Profile (`v0.3.0` Run) | Archive Size | Space Saved | Pack Time | Cross-Drive Move | Unpack Time | Unpack Peak RAM | Integrity |
|---|---:|---:|---:|---:|---:|---:|---|
| **`nyzro smart`** *(`optimal`, `--verify full`)* | **`59.43 GiB`** (`26.89%`) | **`73.11%` (`161.53 GiB`)** | **`1h 23m 29s`** *(incl. 41.4s verify, 91.13 GB dedup)* | **`21.0 s`** | `19m 28s` (`193.66 MiB/s`) | **`~2.2 GiB`** | All `543,056` files SHA-256 + `1,000/1,000` spot-check |
| `7-Zip 26.01 x64 -t7z -mx=5` | `71.81 GiB` (`32.50%`) | `67.50%` (`149.15 GiB`) | `2h 12m 59s` *(+49m 30s slower)* | `25.9 s` | `17m 26s` | `6.38 GiB` *(7.77 GiB pack)* | CRC-32 |
| `WinRAR 7.23 x64 -m3` | `80.16 GiB` (`36.28%`) | `63.72%` (`140.80 GiB`) | `53m 45s` | `71.8 s` | `15m 00s` | — | CRC-32 |

### 5.2 `50.35 GiB` Unreal Engine `.pak` & NTFS Drive Optimizer (`v0.3.0`)

- **`50.35 GiB` UE `.pak` Game (`121` files, `game-vfs --full-power`):** Packed to **`35.92 GiB`** (`71.33%`, **`14.43 GiB` saved**) in `12m 50s` incl. `20.2 s` SHA-256 readback verify (`9.55 GiB` GPU chunk dedup).
- **NTFS Drive Optimizer (`wof.sys`):** Synthetic corpus `10.83 MiB → 4.44 MiB` (`XPRESS8K`), `4.22 MiB` (`LZX`). Real commercial installation: **`17 GB → 10 GB`** (`Fast` / `XPRESS8K`), **`17 GB → 8.8 GB`** (`Max` / `LZX`) vs. Windows `compact` at `12.4 GB`, with 1-click lossless rollback.

---

## 6. Zero-Disk Game-VFS, `.nyzd` Delta Patching & AI Model Shrinker (`v0.2.4`–`v0.2.5`)

### 6.1 Live Unity 6 3D URP Full-Game Build & VFS Streaming (`v0.2.4`)

| Metric | Standard Unity Export | Nyzro `game-vfs` | Gain |
|---|---:|---:|---|
| **Full Playable Build Folder** | `1,184.49 MiB` (`195` files) | **`744.73 MiB`** (`187` files) | **`-439.76 MiB` (`-37.13%`)** |
| **3D World Assets (`world_scenes.bundle`)** | `960.55 MiB` uncompressed | **`460.43 MiB`** (`game_scenes.nzo`) | **`-52.07%`** (`0.73 ms` mount, `1,686.9 MiB/s` 8T cached) |
| **Live In-Game Mount + Load** | — | **`16 ms`** end-to-end | **0 temp files on SSD** |

- **120-FPS Frame-Time Jitter (RTX 4060, `useGpu = false`, `3.24 GiB` `.nzo`):** Godot `4.8-stable` unthrottled `4T` (`1,077.5 MiB/s`) → `p99 = 0.50 ms` (`+0.12 ms`, **`0` dropped frames**); native Vulkan `wgpu` unthrottled `4T` (`977.5 MiB/s`) → `p99 = 7.05 ms` (**`0` dropped 120-FPS frames**).
- **Random-Read Seek Latency:** `64 KiB` seeks across `Silesia .nzo` → `p50 = 1.21 ms`, `p95 = 4.85 ms`, `p99 = 6.85 ms`.

### 6.2 Serverless `.nyzd` Binary Delta Patches (`v0.2.4`)

| Workload | Raw Dataset | Full `v2` `.nzo` | `.nyzd` Delta Patch | Bandwidth Saved | Diff / Apply |
|---|---:|---:|---:|---:|---:|
| **Unity 6 3D Monolith** *(4 KiB mid-bundle edit)* | `960.55 MiB` | `460.36 MiB` | **`66.3 KiB`** | **`99.99%`** | `5.33 s` / `7.52 s` |
| **Unity 3D Slice (121 files)** *(DLL + JSON + `.assets`)* | `159.55 MiB` | `36.69 MiB` | **`411.8 KiB`** | **`98.90%`** | `0.37 s` / `1.77 s` |
| **DirectX 3D Assets (77 files)** *(XML + `.dds` edit)* | `251.58 MiB` | `122.61 MiB` | **`405.2 KiB`** | **`99.68%`** | `0.96 s` / `3.18 s` |
| **Godot 4 Build (3.25 GiB)** *(+10 MiB asset update)* | `3,247.41 MiB` | `3,178.53 MiB` | **`11.31 MiB`** | **`99.64%`** | `8.69 s` / `20.61 s` |
| **Compressed `.pck` (3.24 GiB)** *(64 KiB edit)* | `3,317.76 MiB` | `3,140.14 MiB` | **`214.0 KiB`** | **`99.993%`** | `13.97 s` / — |

### 6.3 AI Model Shrinker (`nyzro-ml`, RTX 4060 Vulkan, `v0.2.4`)

| AI Model | Mode | Raw Size | Compressed VRAM | VRAM Saved | Disk `.nzo` (3% FEC) | Zero-Disk Load | Fused GEMV |
|---|---|---:|---:|---:|---:|---:|---:|
| **`SmolLM2-135M` (`BF16`)** | `lossless` | `256.60 MiB` | `187.05 MiB` | **`-27.09%`** | `181.16 MiB` | `0.96 s` | `135.17 GB/s` |
| **`Qwen2.5-0.5B` (`BF16`)** | `lossless` | `942.32 MiB` | `667.88 MiB` | **`-29.12%`** | `659.78 MiB` | `2.17 s` | `213.26 GB/s` |
| **`Qwen2.5-1.5B` (`BF16`)** | `lossless` | `2,944.44 MiB` | `2,058.81 MiB` | **`-30.08%`** | `2,064.63 MiB` | `7.06 s` | `214.88 GB/s` |
| **`SD-VAE` (`FP32/FP16`)** | `lossless` | `319.14 MiB` | `110.24 MiB` | **`-65.45%`** | `111.98 MiB` | — | container lossless |
| **`Whisper-Small`** | `lossless` | `922.20 MiB` | `329.42 MiB` | **`-64.28%`** | `322.15 MiB` | — | container lossless |

---

## 7. Honest Trade-Offs (Where Competitors Still Win)

We publish where other tools win so you can pick the right tool for each job:

- **Raw speed on fast presets:** `Zstd 1.6.0 -3` packs fastest on every tested corpus (`0.29 s` Silesia, `0.13 s` `rust-lld.exe`, `1.58 s` `.dds`, `2.99 s` App/Node folder, `5.66 s` `.pck`) and unpacks fastest on Silesia (`0.22 s`), App/Node (`9.86 s`), and `.pck` (`3.93 s`), though with substantially larger archives than Nyzro `fast` / `smart`.
- **WinRAR `-m3` vs. `nyzro fast` on mixed/binary data:** `WinRAR 7.23 -m3` produces smaller archives on Silesia (`51.71` vs. `56.43 MiB`) and `rust-lld.exe` (`39.47` vs. `43.71 MiB`), while `nyzro fast` packs faster (`0.80 s` vs. `2.38 s` on Silesia) and unpacks faster (`832.7` vs. `434.9 MiB/s`). On the `21,032`-file App/Node folder and DirectX `.dds` textures, `nyzro fast` beats `WinRAR -m3` in **both** size and speed.
- **`7-Zip 26.06` unpack speed & tight edge cases:**
  - On `Silesia` and `rust-lld.exe`, `nyzro smart`/`ultra` unpack slower (`39–168 MiB/s`) than `7-Zip`, `WinRAR`, and `Zstd` because Nyzro reverses domain preprocessors and performs SHA-256 verification. Use **`nyzro fast`** or **`nyzro game-vfs`** when unpack throughput (`420–1,069 MiB/s`) matters most.
  - On `rust-lld.exe`, `7-Zip -mx9` edges `nyzro ultra (calibrated)` by `0.23 MiB` (`31.38` vs. `31.61 MiB`), while `nyzro ultra` packs **`1.54x` faster** (`24.16 s` vs. `37.29 s`).
  - On the 4-vCPU **Linux System Tree** (`220.77 MiB`, `19,325` files), `7-Zip 26.06 -mx5` edges `nyzro 0.4.0 smart` by `1.02 MiB` (`40.25` vs. `41.27 MiB`) and packs/unpacks faster (`18.63 s / 1.33 s` vs. `23.16 s / 5.10 s`), while `nyzro smart` beats `Zstd -19` (`47.79 MiB`) and `gzip` (`81.33 MiB`).
  - On the `3.24 GiB` pre-compressed `.pck` bundle, `7-Zip -mx5` achieves `0.14%` smaller size (`3,128.86` vs. `3,133.41 MiB` calibrated) while `nyzro smart` packs **`2.46x` faster** (`51.06 s` vs. `125.48 s`).
  - On the `868.77 MiB` `.dds` folder, `7-Zip -mx5` finishes packing faster than `nyzro smart` (`27.30 s` vs. `36.14 s` calibrated) and is `0.83 MiB` smaller (`552.87` vs. `553.70 MiB` default), whereas **`nyzro ultra`** takes the overall size lead (`539.62 MiB`, `11.84 MiB` smaller than `7-Zip -mx9`) and **`nyzro fast`** crushes `WinRAR -m5 -s` and `Zstd -19`.
- **Legacy `v0.2.4` `enwik8` / `linux-6.12.tar` trade-off:** `7-Zip -mx9` edged `nyzro max` on `enwik8` by `0.19 MiB` (`23.65` vs. `23.84 MiB`, though Nyzro packed `3.29x` faster) and unpacked `linux-6.12.tar` faster.

---

## 8. Reproduce Locally & Community Benchmarks

```powershell
# Compares nyzro profiles + nyzro_sdk.dll Game-VFS directly against installed 7z, zstd, lz4, and WinRAR
python scripts/benchmark_reproduce.py --corpus C:\Path\To\YourCorpus --sdk-dll .\nyzro_sdk.dll --include-fast-skip --runs 3 --json-out bench.json
```

Submit real-world results via a [GitHub Issue](https://github.com/NyboTV/Nyzro/issues) or [Discord](https://discord.gg/cNv8P6ecm2) (aggregate metrics only — never share private source files or unreleased titles).

---

[Back to README](../README.md) · [Desktop Studio & CLI Reference](DESKTOP_AND_CLI.md) · [Game VFS & SDK Guide](SDK_AND_VFS.md) · [Serverless `.nyzd` Delta Patching](DELTA_PATCHING.md)
