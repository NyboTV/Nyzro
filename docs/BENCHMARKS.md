# Verified Benchmarks & Methodology

> Reproducible side-by-side compression, decompression, Zero-Disk Game-VFS, live Unity 6 3D full-game builds, 220 GiB workspace stress tests, AI model streaming, and `.nyzd` binary delta benchmarks for **Nyzro**.

## Contents

1. [Test Hardware, Versions & Methodology](#1-test-hardware-versions--methodology)
2. [`v0.3.0` Highlights: 220 GiB Workspace, 50 GiB UE `.pak` & Plugins](#2-v030-highlights-220-gib-workspace-50-gib-ue-pak--plugins)
3. [Standard & Game-Asset Corpora (All 6 Datasets — `v0.2.4`)](#3-standard--game-asset-corpora-all-6-datasets--v024)
4. [Zero-Disk Game-VFS & `.nyzd` Delta Patching (`v0.2.4`)](#4-zero-disk-game-vfs--nyzd-delta-patching-v024)
5. [Large Real-World Workloads, Conversion, AI/ML & `v0.2.5` Regression](#5-large-real-world-workloads-conversion-aiml--v025-regression)
6. [Honest Trade-Offs (Where Competitors Still Win)](#6-honest-trade-offs-where-competitors-still-win)
7. [Reproduce Locally & Community Benchmarks](#7-reproduce-locally--community-benchmarks)

---

## 1. Test Hardware, Versions & Methodology

- **Latest Local Engine Highlights (`v0.4.0` prep, neutral workloads):**
  - **24-target lossless sweep (`976.18 MB` mixed binaries, textures, structured data, PDFs, audio, containers):** `Nyzro Smart` **`282.25 MB` (`28.91%`, `-17.42%` vs. WinRAR 7.23 Best Solid, `-33.34%` vs. ZIP6)** · `Nyzro Ultra` **`268.11 MB` (`27.46%`, `-21.56%` vs. WinRAR 7.23, `-36.68%` vs. ZIP6)** (`24/24` wins in both profiles, 100% SHA-256 bit-exact).
  - **Zstd MT `JobSize` + `OverlapSizeLog(4)` speedup (`v0.4.0` prep):**
    - Large 8-bit PNG (`12.78 MB`): **`39.02 s → 6.05 s` (`6.45x` faster)**, **`11.34 MB` (`88.75%`, `-34.9 KB` smaller)**, `9.2 ms` verify.
    - DirectX texture folder (`122.67 MB`, 261 `.dds` files): **`28.46 s → 12.99 s` (`2.19x` faster)**, **`97.86 MB` (`79.78%`)**, `54.1 ms` verify.
  - **Pure-Rust `64 MiB` Radix-LZMA2 & `VREG` speedups:** Native 64-bit game binary (`98.6 MB`) **`41.26 s → 19.34 s` (`2.13x`)** at `23.69%`; mixed game asset folder (`275.5 MB`, 5,071 files) **`42.61 s → 27.39 s` (`1.56x`)** at `10.23%`; compressed archive (`.scs`, `28.0 MB`) **`14.03 s → 12.29 s`** at `37.58%` (`-55.56%` vs. WinRAR).

- **Reference Workstation:** Windows 11 x64 (`26200`) · **Intel Core i7-13700F** (24 logical threads) · **NVIDIA GeForce RTX 4060** · 31.8 GiB RAM · Local NVMe SSD.
- **Explicit Version Transparency:** Every section below states the exact Nyzro release version measured (`v0.3.0` for Section 2; `v0.2.4` for Sections 3, 4, and 5.1–5.2; `v0.2.5` for Section 5.3) so numbers from different releases are never mixed.
- **Run Settings:** [`scripts/benchmark_reproduce.py`](../scripts/benchmark_reproduce.py) invokes `nyzro.exe` with `--no-calibration` and default **full 2x SHA-256 Verify-on-Write** (`--verify full`, plus `--verify skip` tested on `fast`).
- **Medians & Iteration Counts:** Standard corpora (`160–261 MiB`) reside on local NVMe under warm OS page cache:
  - **`nyzro fast`, `fast --verify skip`, `optimal`, `game-vfs`, `7-Zip -mx5`, and `WinRAR -m3 / -m5 -s`** report **3-run medians** (`--runs 3`, with exact `[min..max]` pack times).
  - Heavy **`nyzro max` and `7-Zip -mx9`** were measured in **1-run concurrent** side-by-side passes (`--sevenzip-levels 9` / `--profiles max`).
- **Concurrent vs. External Size References:** `nyzro.exe`, native `7-Zip 26.01` (`-t7z -mx=5/-mx=9 -mmt=on`), and `WinRAR 7.23` (`-m3`, `-m5 -s`) ran concurrently side-by-side on identical directories. `Zstd 1.6.0` and `LZ4 1.11.1` were not installed on the original reference host; their deterministic archive sizes over POSIX `tar` (`tar -cf - | zstd`/`lz4`) on identical unchanged corpora are included as size references with timings omitted (`—`). Running `benchmark_reproduce.py` on a machine with `zstd` / `lz4` installed automatically runs live concurrent timings.
- **Units:** `MiB` = `1,048,576` bytes (`KiB` = `1,024` bytes); `MiB/s = raw_MiB / elapsed_s`. Commercial Oodle Kraken/Selkie libraries are not open-source redistributables and are excluded.

---

## 2. `v0.3.0` Highlights: 220 GiB Workspace, 50 GiB UE `.pak` & Plugins

### 2.1 `220.96 GiB` Mixed Dev Workspace Stress Test (`543,056` Files, `v0.3.0`)

Measured side-by-side on the reference workstation (local NVMe pack → cross-drive move → NVMe unpack) using each tool's default everyday profile (`--verify full` enabled on Nyzro):

| Tool / Profile (`v0.3.0` Stress Test) | Archive Size | Space Saved | Pack Time | Cross-Drive Move | Unpack Time | Unpack Peak RAM | Integrity Verification |
|---|---:|---:|---:|---:|---:|---:|---|
| **`nyzro optimal`** *(default + full verify)* | **`59.43 GiB`** (`26.89%`) | **`73.11%` (`161.53 GiB`)** | **`1h 23m 29s`** *(incl. 41.4s readback verify, 91.13 GB dedup)* | **`21.0 s`** | `19m 28s` (`193.66 MiB/s`) | **`~2.2 GiB`** | All `543,056` files SHA-256 + `1,000/1,000` random spot-check bit-exact |
| `7-Zip 26.01 x64 -t7z -mx=5` *(Normal)* | `71.81 GiB` (`32.50%`) | `67.50%` (`149.15 GiB`) | `2h 12m 59s` *(+49m 30s slower)* | `25.9 s` | `17m 26s` | `6.38 GiB` *(7.77 GiB pack)* | CRC-32 |
| `WinRAR 7.23 x64 -m3` *(Normal)* | `80.16 GiB` (`36.28%`) | `63.72%` (`140.80 GiB`) | `53m 45s` | `71.8 s` | `15m 00s` | — | CRC-32 |

- **Single-Pass Stream-Order + Parallel-NYZS Unpacker (`v0.3.0`):** Decodes all `6,010/6,010` solid streams strictly `1.0x` in sequential archive-offset order across CPU cores while parallelizing `NYZS` reverse transforms on large monoliths (`> 256 MiB`).

### 2.2 `50.35 GiB` Unreal Engine `.pak` Steam Game (`v0.3.0` `game-vfs` SDK Test)

- **Input:** `54,064,976,324 bytes` (`50.35 GiB`, `121` files — `92.8%` Unreal Engine `.pak` archives + `1.99 GB` `.pdb` symbols).
- **Command / Profile:** `nyzro pack --profile game-vfs --full-power` (`2 MiB` VFS micro-solid random-access blocks, Vulkan RTX 4060 acceleration, `--verify full`).
- **Measured Output:** **`38,566,494,441 bytes` (`35.92 GiB`)** — **Ratio `71.33%` (`-28.67%` / `14.43 GiB` saved)** in **`12m 50s` (`769.3 s`, `67.02 MB/s`)** including **`20.2 s` full SHA-256 readback verify**.
- **Pipeline Breakdown:** GPU chunk deduplication eliminated **`9.55 GiB`** (`10,255,645,388 bytes` across `291,018` duplicate chunks) across already-packed Unreal `.pak` files, while `8` pre-compressed media files (`687.88 MB`) were auto-stored 1:1 with zero wasted CPU time.

### 2.3 Drive Optimizer & Third-Party Unpacker Plugins (`v0.3.0`)

- **NTFS Drive Optimizer (`nyzro optimize` & Studio Tab):** Live-verified on Windows 11 NTFS (`wof.sys` `XPRESS8K` / `XPRESS16K` / `LZX`):
  - Synthetic corpus: `10.83 MiB → 4.44 MiB` (`-59.0%` `XPRESS8K`), `4.22 MiB` (`LZX`).
  - Real commercial Steam game installation: **`17 GB → 10 GB`** on `Fast` (`XPRESS8K`), **`17 GB → 8.8 GB`** on `Max` (`LZX`) vs. Windows built-in `compact` at `12.4 GB`.
  - Verified 0-write SSD Guard skip on high-entropy packs, automatic system/anti-cheat/save/shader exclusions, and 1-click lossless rollback (`100%` SHA-256 bit-exact).
- **7-Zip / NanaZip Plugin (`Formats/nyzro.dll`):** Live-verified against **`7-Zip 26.01 x64`** (`7z l`, `7z t`, `7z x` on plain & AES-256-GCM encrypted `.nzo`, wrong-password rejection, Unicode paths, empty directories, `100%` SHA-256 bit-exact).
- **Total Commander Plugin (`nyzro.wcx64`):** Verified across full Unicode WCX lifecycle (`CanYouHandleThisFileW`, `OpenArchiveW`, `ReadHeaderExW`, `ProcessFileW` Skip/Test/Extract, `PkSetCryptCallbackW` encrypted prompt, `100%` SHA-256 bit-exact).

---

## 3. Standard & Game-Asset Corpora (All 6 Datasets — `v0.2.4`)

### 3.1 DirectX 3D Simulation Game Assets (`.dds` Textures & 3D Meshes, `260.81 MiB` / `273,475,291 B`, 173 files)

| Tool / Profile | Runs | Archive Size | Ratio | Pack Time `[min..max]` | Unpack Time | Unpack Speed | Verify-on-Read |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`nyzro max`** | 1 | **149.73 MiB** | **57.41%** | 59.88 s | 2.05 s | 127.0 MiB/s | 129.9 MiB/s |
| **`nyzro optimal`** | 3 | **149.97 MiB** | **57.50%** | **10.86 s** `[10.56..10.95]` | **0.70 s** | **372.1 MiB/s** | 401.4 MiB/s |
| `7-Zip 26.01 -mx9` | 1 | 151.79 MiB | 58.20% | 34.69 s | 2.03 s | 128.8 MiB/s | — |
| `7-Zip 26.01 -mx5` | 3 | 152.03 MiB | 58.29% | 13.21 s `[13.06..13.28]` | 1.25 s | 209.4 MiB/s | — |
| **`nyzro game-vfs`** | 3 | **156.45 MiB** | **59.99%** | **3.22 s** `[3.21..3.26]` | **0.29 s** | **902.4 MiB/s** | **1,226.4 MiB/s** |
| **`nyzro fast` (full verify)** | 3 | **156.96 MiB** | **60.18%** | **1.59 s** `[1.58..2.11]` | **0.28 s** | **919.1 MiB/s** | 1,179.2 MiB/s |
| `nyzro fast --verify skip` | 3 | 156.96 MiB | 60.18% | **1.31 s** `[1.27..1.32]` | 0.33 s | 799.0 MiB/s | 1,079.1 MiB/s |
| `WinRAR 7.23 -m5 -s` | 3 | 158.69 MiB | 60.85% | 6.96 s `[6.82..7.04]` | 0.79 s | 331.4 MiB/s | — |
| `WinRAR 7.23 -m3` | 3 | 158.72 MiB | 60.86% | 3.59 s `[3.52..3.74]` | 0.65 s | 401.5 MiB/s | — |

### 3.2 Mixed Files: Docs, Code & Binaries — Silesia (`202.12 MiB` / `211,938,580 B`, 12 files)

| Tool / Profile | Runs | Archive Size | Ratio | Pack Time `[min..max]` | Unpack Time | Unpack Speed | Peak RAM / Notes |
|---|---:|---:|---:|---:|---:|---:|---|
| **`nyzro max`** | 1 | **42.01 MiB** | **20.78%** | **37.58 s** | 3.83 s | 52.8 MiB/s | `3,149 / 692 MiB` (`-4.42 MiB` & faster vs `7z -mx9`) |
| **`nyzro optimal`** | 1 | **43.29 MiB** | **21.42%** | **10.81 s** | 2.38 s | 84.8 MiB/s | `758 / 505 MiB` (`4.02x` faster & `-3.14 MiB` vs `7z -mx9`) |
| `7-Zip 26.01 -mx9` | 1 | 46.43 MiB | 22.97% | 43.48 s | 1.42 s | 142.2 MiB/s | concurrent baseline |
| `7-Zip 26.01 -mx5` | 3 | 47.30 MiB | 23.40% | 21.49 s `[21.24..26.91]` | 0.91 s | 221.5 MiB/s | concurrent baseline |
| `Zstd 1.6.0 --ultra -22` *(size ref)* | ref | 49.87 MiB | 24.67% | — | — | — | deterministic size ref |
| `Zstd 1.6.0 -19` *(size ref)* | ref | 50.40 MiB | 24.94% | — | — | — | deterministic size ref |
| **`nyzro game-vfs`** *(Zstd L19)* | 1 | **50.49 MiB** | **24.98%** | **8.81 s** | 0.48 s | **421.0 MiB/s** | `1,071 / 422 MiB` *(beats `WinRAR -m5`)* |
| `WinRAR 7.23 -m5 -s` | 3 | 50.66 MiB | 25.06% | 6.00 s `[5.97..6.38]` | 0.48 s | 417.0 MiB/s | concurrent baseline |
| `WinRAR 7.23 -m3` | 3 | 51.71 MiB | 25.58% | 2.66 s `[2.62..2.70]` | 0.48 s | 419.7 MiB/s | concurrent baseline |
| **`nyzro game-vfs-balanced`** *(L9)* | 1 | 55.26 MiB | 27.34% | **2.79 s** | 0.57 s | 351.6 MiB/s | **294.2 MiB** |
| **`nyzro fast`** *(full verify)* | 1 | 56.83 MiB | 28.12% | **1.08 s** | **0.25 s** | **803.0 MiB/s** | `417 / 307 MiB` *(1.9x faster unpack vs WinRAR)* |
| `nyzro fast --verify skip` *(baseline)* | 3 | 56.83 MiB | 28.12% | **1.04 s** `[0.95..1.04]` | **0.29 s** | **693.6 MiB/s** | — |
| **`nyzro game-vfs-fast`** *(L3)* | 1 | 60.55 MiB | 29.96% | **2.29 s** | 0.58 s | 345.6 MiB/s | **255.7 MiB** |
| `Zstd 1.6.0 -3` *(size ref)* | ref | 63.15 MiB | 31.24% | — | — | — | deterministic size ref |
| `LZ4 1.11.1 -9` *(size ref)* | ref | 74.39 MiB | 36.80% | — | — | — | deterministic size ref |
| `LZ4 1.11.1 -1` *(size ref)* | ref | 95.69 MiB | 47.34% | — | — | — | deterministic size ref |

*(Single-tarball `silesia.tar` (`202.14 MiB`): `nyzro max` packs to **44.76 MiB** (`22.14%`, `46.92 s`) vs `7-Zip -mx9` `46.43 MiB`; `nyzro optimal` packs to **48.79 MiB** (`24.14%`, `18.24 s`, `361.1 MiB/s` unpack) vs `WinRAR -m5 -s` `50.69 MiB`.)*

### 3.3 Large Native Linker Binary — `rust-lld.exe` (`208.37 MiB` / `218,487,717 B`)

| Tool / Profile | Runs | Archive Size | Ratio | Pack Time `[min..max]` | Unpack Time | Unpack Speed | Peak RAM / Notes |
|---|---:|---:|---:|---:|---:|---:|---|
| **`nyzro max`** | 1 | **31.14 MiB** | **14.95%** | **64.35 s** | 1.70 s | 122.7 MiB/s | `2,697 / 748 MiB` (`-26.5 s` faster vs v0.2.0) |
| `7-Zip 26.01 -mx9` | 1 | 31.38 MiB | 15.06% | 50.18 s | 1.35 s | 154.0 MiB/s | concurrent baseline |
| **`nyzro optimal`** | 1 | **32.53 MiB** | **15.61%** | **15.61 s** | **0.87 s** | **240.8 MiB/s** | `1,484 / 749 MiB` (`2.27x` faster & `-2.36 MiB` vs `7z -mx5`) |
| `7-Zip 26.01 -mx5` | 3 | 34.89 MiB | 16.74% | 35.45 s `[35.35..35.80]` | 1.19 s | 174.8 MiB/s | concurrent baseline |
| **`nyzro game-vfs` (Zstd-L19)** | 1 | **37.79 MiB** | **18.14%** | **9.41 s** | **0.51 s** | **409.1 MiB/s** | `1,089 / 750 MiB` *(beats `WinRAR -m5` & `Zstd -22`)* |
| `Zstd 1.6.0 --ultra -22` *(size ref)* | ref | 37.83 MiB | 18.15% | — | — | — | deterministic size ref |
| `Zstd 1.6.0 -19` *(size ref)* | ref | 38.68 MiB | 18.56% | — | — | — | deterministic size ref |
| `WinRAR 7.23 -m5 -s` | 3 | 38.97 MiB | 18.70% | 6.07 s `[6.05..6.17]` | 0.60 s | 345.8 MiB/s | concurrent baseline |
| `WinRAR 7.23 -m3` | 3 | 39.47 MiB | 18.94% | 3.24 s `[3.22..3.29]` | 0.61 s | 341.0 MiB/s | concurrent baseline |
| **`nyzro fast` (full verify)** | 1 | 44.02 MiB | 21.13% | **1.48 s** | **0.55 s** | **376.9 MiB/s** | `482 / 748 MiB` (`2.19x` faster pack vs `WinRAR -m3`) |
| `Zstd 1.6.0 -3` *(size ref)* | ref | 49.90 MiB | 23.95% | — | — | — | deterministic size ref |
| `LZ4 1.11.1 -9` *(size ref)* | ref | 60.62 MiB | 29.09% | — | — | — | deterministic size ref |
| `LZ4 1.11.1 -1` *(size ref)* | ref | 76.00 MiB | 36.48% | — | — | — | deterministic size ref |

### 3.4 Real Unity 3D Game Data Slice (`159.55 MiB` / `167,296,763 B`, 121 files)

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

### 3.5 Standard Text/XML Corpus — `enwik8` (LTCB `100,000,000 B` / `95.37 MiB`)

Concurrent 1-run pass on the reference workstation (`--no-calibration --deterministic --verify full`):

| Tool / Profile | Archive Size | Ratio | Pack Time | Unpack Speed | Peak RAM |
|---|---:|---:|---:|---:|---:|
| `7-Zip 26.01 -mx9` | **23.65 MiB** (`24,799,463 B`) | **24.80%** | 70.75 s | 106.3 MiB/s | 1,000.0 MiB |
| **`nyzro max`** | **23.84 MiB** (`24,995,859 B`) | **25.00%** | **21.52 s** *(3.29x vs 7z -mx9)* | 25.9 MiB/s | 3,297.7 MiB |
| `7-Zip 26.01 -mx5` | 24.22 MiB (`25,399,244 B`) | 25.40% | 50.24 s | 119.8 MiB/s | 383.4 MiB |
| `WinRAR 7.23 -m5 -s` | 26.08 MiB (`27,351,410 B`) | 27.35% | 4.18 s | 255.5 MiB/s | 578.1 MiB |
| **`nyzro optimal`** | 26.33 MiB (`27,605,200 B`) | 27.61% | 7.39 s | **279.2 MiB/s** | 1,208.9 MiB |
| **`nyzro game-vfs`** *(Release L19)* | 28.57 MiB (`29,953,513 B`) | 29.95% | 5.78 s | **860.9 MiB/s** | 940.5 MiB |
| **`nyzro game-vfs-balanced`** *(L9)* | 30.88 MiB (`32,377,201 B`) | 32.38% | **0.97 s** | **892.5 MiB/s** | **246.4 MiB** |
| **`nyzro fast`** *(full verify)* | 31.41 MiB (`32,935,398 B`) | 32.94% | **0.77 s** | 413.1 MiB/s | 276.4 MiB |
| **`nyzro game-vfs-fast`** *(Dev L3)* | 34.08 MiB (`35,733,928 B`) | 35.73% | **0.47 s** | **861.2 MiB/s** | **199.2 MiB** |

### 3.6 Linux Kernel Source Tarball — `linux-6.12.tar` (`1,474.48 MiB` / `1,546,106,880 B`)

Concurrent 1-run pass on the reference workstation (`--no-calibration --deterministic --verify full`):

| Tool / Profile | Archive Size | Ratio | Pack Time | Unpack Speed | Peak RAM |
|---|---:|---:|---:|---:|---:|
| **`nyzro max`** | **132.87 MiB** (`139,323,463 B`) | **9.01%** | 162.21 s | 65.5 MiB/s | 4,375.6 MiB *(3.4x less vs 7z -mx9)* |
| `7-Zip 26.01 -mx9` | 134.44 MiB (`140,971,601 B`) | 9.12% | 98.02 s | 796.4 MiB/s | 14,982.8 MiB |
| `7-Zip 26.01 -mx5` | 143.03 MiB (`149,972,766 B`) | 9.70% | 47.80 s | **1,060.0 MiB/s** | 5,532.6 MiB |
| **`nyzro optimal`** | **147.27 MiB** (`154,422,605 B`) | **9.99%** | 52.93 s | 617.9 MiB/s | **3,761.0 MiB** *(beats WinRAR)* |
| `WinRAR 7.23 -m5 -s` | 150.99 MiB (`158,319,604 B`) | 10.24% | — | — | deterministic tarball size ref |
| `WinRAR 7.23 -m3` | 155.96 MiB (`163,536,622 B`) | 10.58% | — | — | deterministic tarball size ref |
| **`nyzro game-vfs`** *(Release L19)* | 164.39 MiB (`172,379,739 B`) | 11.15% | 60.54 s | **1,126.6 MiB/s** | 1,918.9 MiB |
| **`nyzro fast`** *(full verify)* | 182.72 MiB (`191,599,593 B`) | 12.39% | **4.36 s** | 633.8 MiB/s | 1,356.1 MiB |
| **`nyzro game-vfs-balanced`** *(L9)* | 184.40 MiB (`193,358,069 B`) | 12.51% | **6.54 s** | **1,028.0 MiB/s** | **1,081.3 MiB** |
| **`nyzro game-vfs-fast`** *(Dev L3)* | 215.07 MiB (`225,515,055 B`) | 14.59% | **4.38 s** | **1,095.5 MiB/s** | **839.4 MiB** |

---

## 4. Zero-Disk Game-VFS & `.nyzd` Delta Patching (`v0.2.4`)

### 4.1 Live Unity 6 3D URP Full-Game Build (Standard Export vs. Nyzro `GAME_VFS`)

Built inside the official **Unity 6 (`6000.0.85f2`) 3D URP Sample Project** (`TerminalScene` + 3 full 3D worlds `OasisScene`, `GardenScene`, `CockpitScene` exported via `Tools → Nyzro → Game VFS Packer` using uncompressed `AssetBundle` streaming and `NyzroVfsHost` + `NyzroAssetBundleLoader`):

| Metric | Standard Unity Export | Nyzro `GAME_VFS` Export | Gain |
|---|---:|---:|---|
| **Full Playable Build Folder** | `1,184.49 MiB` (`195` files) | **`744.73 MiB`** (`187` files) | **`-439.76 MiB` (`-37.13%`)** |
| **3D World Assets (`world_scenes.bundle`)** | `960.55 MiB` uncompressed (`1,007,207,648 B`) | **`460.43 MiB`** (`game_scenes.nzo`, `30.14 MiB` dedup) | **`-52.07%`** (`34.34 s`, `Full-Verify` pass) |
| **Live In-Game Player Mount + Bundle Load** | — | **`16 ms`** end-to-end (`2.50 MiB` initial read) | **0 temp files on SSD** |
| **Verified Runtime Streaming** | Standard disk load | All 3 3D scenes (`Garden`, `Oasis`, `Cockpit`) streamed live | **0 errors / clean Player.log** |

### 4.2 Game-VFS Streaming Throughput (`256 MiB` LRU Cache, 8 Reader Threads)

| Workload | Raw Asset Input | Game-VFS `.nzo` Size | vs Competitors / Notes | Mount Time | Cold Decode (1T) | Cached Read (8T, SHA-256 on 1st Read) |
|---|---:|---:|---|---:|---:|---:|
| **Unity 6 3D URP Full Game (`world_scenes.bundle`)** | 960.55 MiB | **460.43 MiB** (47.93%) | `-52.07%` incl. `30.14 MiB` cross-asset dedup | **0.73 ms** | **519.3 MiB/s** | **1,686.9 MiB/s** *(128 MiB hot set)* |
| **Unity 3D Game Slice (121 files)** | 159.55 MiB | **36.68 MiB** (22.99%) | See footnote¹ | **0.88 ms** | **494.3 MiB/s** | **2,603.7 MiB/s** |
| **DirectX 3D Game Assets (`.dds`/3D, 173 files)** | 260.81 MiB | **156.45 MiB** (59.99%) | Faster pack & smaller than `WinRAR -m5` | **1.12 ms** | **512.1 MiB/s** | **1,784.4 MiB/s** |
| **Mixed Files (Silesia, 12 files)** | 202.12 MiB | **50.49 MiB** (24.98%) | Beats `WinRAR -m5 -s`, `-32.1%` vs `LZ4 -9` | **0.67 ms** | **325.6 MiB/s** | **1,326.8 MiB/s** |
| **Native Linker Binary (`rust-lld.exe`, L19)** | 208.37 MiB | **37.78 MiB** (18.13%) | Smaller than `WinRAR -m5 -s` & `Zstd -22` | **0.40 ms** | **373.0 MiB/s** | **1,547.3 MiB/s** |

> **Random-Read Latency:** On 64 random `64 KiB` seeks across `Silesia` `.nzo`, measured VFS latency was **`p50 = 1.214 ms`**, **`p95 = 4.851 ms`**, **`p99 = 6.854 ms`**; cold unbuffered NVMe reads (`FILE_FLAG_NO_BUFFERING`) finished in **`0.011 s`** from `.nzo` vs **`0.060 s`** raw (`320 MiB`).

¹ *`LZ4 1.11.1` size references on the Unity 3D game slice were captured on the earlier 117-file (`159.11 MiB`) slice before adding 4 native `Plugins/x86_64` DLLs (`nyzro game-vfs` `22.99%` / `36.57 MiB` vs `LZ4 -9` `27.43%` / `43.64 MiB` and `LZ4 -1` `32.96%` / `52.45 MiB`).*

### 4.3 Standard Game Export vs. Nyzro `game-vfs` Across 4 Game Sizes (`v0.2.4`)

Direct side-by-side comparison measured through `nyzro_sdk.dll` (`i7-13700F`, NVMe SSD):

| Tier / Workload | Standard Export | Standard ZIP | Nyzro `game-vfs` (`.nzo`) | Mount Median | Cold / 8T Cached Read | Seek Latency (`64 KiB` `p50` / `p99`) | Key Advantage vs. Standard |
|---|---:|---:|---:|---:|---:|---:|---|
| **Small (`202.12 MiB`, Silesia)** | `202.12 MiB` | `65.06 MiB` (`DEFLATE -6`) | **`50.49 MiB`** (`-75.0%` / `-22.4%` vs ZIP) | **0.28 ms** | `516.8` / **`1,664.7 MiB/s`** | `1.21` / `6.85 ms` | Smaller & faster than ZIP + `52.5 KiB` `.nyzd` |
| **Medium (`1,433.11 MiB`, `20,295` files)** | `1,433.11 MiB` (`1,942.1 ms`/500f) | `977.45 MiB` (`74.4 ms`/500f) | **`630.81 MiB`** (`-56.0%` / `-35.5%` vs ZIP) | **27.87 ms** | `93.6 ms` cold / **`10.9 ms`** cached (500f) | — | **20.7x–178x faster** multi-file load vs loose OS files |
| **Large (`3,317.76 MiB`, Godot `.pck`)** | `3,317.76 MiB` | `3,187.83 MiB` (`74.71 s`) | **`3,140.14 MiB`** (`-5.35%`, `39.61 s`) | **0.92 ms** | `608.0` / **`1,462.8 MiB/s`** | `1.86` / `3.86 ms` | **1.9x** faster than ZIP + **`214 KiB` `.nyzd`** (`-99.993%`) |
| **Very Large (`9,292.47 MiB`, Ren'Py)** | `9,292.47 MiB` (`.rpa`) | `9,201.10 MiB` (`252.92 s`, `-0.98%`) | **`4,884.99 MiB`** (`-47.43%`, `32.22 s`) | **10.96 ms** | `488.4` / **`1,667.8 MiB/s`** | `1.80` / `5.48 ms` | **`-4.30 GiB` smaller**, **7.85x** faster than ZIP, 200f 8T in `0.64 s` |

- **AES-256-GCM Encrypted VFS vs. Plain (`202 MiB`):** Payload-only `29.44 ms` mount / `433.8 MiB/s` cold / **`1,812.7 MiB/s`** 8T cached; Payload + Encrypted Filenames `65.02 ms` mount / `418.8 MiB/s` cold / **`1,796.1 MiB/s`** 8T cached (`0%` cached overhead).
- **`NyzroMountStack` (`Base` + `DLC` + `Mod-Override`):** `0.75 ms` setup for 3 layers, **`4.76 µs`** avg priority lookup + read, verified live unmount fallback.
- **`set_budget_ex` Gameplay Throttle (`200 MiB/s` cap on `3.24 GiB` `.pck`):** Measured **`194.7–198.1 MiB/s`** steady throughput.
- **Live 120-FPS GPU Frame-Time Jitter (`RTX 4060`, concurrent streaming from `3.24 GiB` `.nzo`, `useGpu = false`):**
  - **Native Vulkan (`wgpu 31`, 1080p shader, `480` frames @ 120 FPS):** Gameplay-Budget `p99 = 3.92 ms` (`0` dropped); Unthrottled `4T` at **`977.5 MiB/s`** (`3.82 GiB` in `4 s`) → `p99 = 7.05 ms`, `max = 7.94 ms` (**`0` dropped 120-FPS frames**).
  - **Godot `4.8-stable` (Vulkan 3D, 64 PBR meshes, `360` frames):** Baseline `p99 = 0.37 ms` → Gameplay-Budget (`198.1 MiB/s`) **`p99 = 0.41 ms`** (`+0.04 ms`, `0` dropped) → Unthrottled `4T` (**`1,077.5 MiB/s`**) **`p99 = 0.50 ms`** (`+0.12 ms`, **`0` dropped**).
  - **LÖVE `11.5` (OpenGL 3.3 + LuaJIT FFI, `360` frames):** Baseline `p99 = 2.88 ms` → Gameplay-Budget **`p99 = 2.98 ms`** (`+0.10 ms`, `0` dropped 60-FPS) → Unthrottled (`288.1 MiB/s`) **`p99 = 3.00 ms`** (`+0.12 ms`, `0` dropped 60-FPS).

### 4.4 Realistic Monolith & Multi-File `.nyzd` Delta Patches

| Workload | Raw Dataset | Full `v2` `.nzo` | `.nyzd` Delta Patch | Bandwidth Saved | Diff Time | Apply Time |
|---|---:|---:|---:|---:|---:|---:|
| **Unity 6 3D Monolith (`world_scenes.bundle`)** *(4 KiB mid-bundle mutation)* | 960.55 MiB | 460.36 MiB | **66.3 KiB** (`0.014%`) | **99.99%** | 5.33 s | 7.52 s |
| **Unity 3D Slice (121 files)** *(4 KiB DLL + JSON + 64 KiB `.assets` edits)* | 159.55 MiB | 36.69 MiB | **411.8 KiB** (`1.10%`) | **98.90%** | 0.37 s | 1.77 s |
| **DirectX 3D Game Assets (77 files)** *(updated `.xml` + 32 KiB `.dds` edit)* | 251.58 MiB | 122.61 MiB | **405.2 KiB** (`0.32%`) | **99.68%** | 0.96 s | 3.18 s |
| **Godot 4 Indie Build (3.25 GiB Asset Pack)** *(+10 MiB update, media excluded)* | 3,247.41 MiB | 3,178.53 MiB | **11.31 MiB** (`0.36%`) | **99.64%** | 8.69 s | 20.61 s |
| **Godot `.pck` Monolith (`3.24 GiB`, pre-compressed)** *(64 KiB mid-`.pck` edit)* | 3,317.76 MiB | 3,140.14 MiB | **214.0 KiB** (`0.007%`) | **99.993%** | 13.97 s | — |

---

## 5. Large Real-World Workloads, Conversion, AI/ML & `v0.2.5` Regression

### 5.1 Large Real-World Workloads, Archive Conversion & Optical Disc Images (`v0.2.4`)

All workloads below were verified 100% SHA-256 bit-exact on the reference workstation (`--no-calibration --verify full`):

| Workload | Raw Size / Files | Profile / Tool | Output Size | Ratio / Delta | Pack / Convert | Unpack | Peak RAM (Pack / Unpack) |
|---|---|---|---:|---:|---:|---:|---:|
| **Small-File Mod Manager Tree** *(21k files)* | `1,433.11 MiB` (`21,032` files) | **`nyzro optimal`** | **611.59 MiB** | **42.68%** | **43.44 s** | **18.70 s** | `2,699 / 2,148 MiB` |
| **Small-File Mod Manager Tree** | `1,433.11 MiB` (`21,032` files) | **`nyzro game-vfs`** | **630.77 MiB** | **44.01%** | **30.41 s** | **19.03 s** | `1,747 / 742 MiB` |
| **Small-File Mod Manager Tree** | `1,433.11 MiB` (`21,032` files) | `7-Zip 26.01 -mx5` | 892.09 MiB | 62.25% | 74.68 s | 44.26 s | — |
| **Godot 4 3D Game Build (`.pck`)** | `3,317.76 MiB` (`3` files) | **`nyzro optimal`** | **3,134.01 MiB** | **94.46%** | **24.87 s** | **4.29 s** (`772.6 MiB/s`) | `2,475 / 388 MiB` *(vs `7z` `7.2 / 6.1 GiB`)* |
| **Godot 4 3D Game Build (`.pck`)** | `3,317.76 MiB` (`3` files) | **`nyzro game-vfs`** | **3,140.14 MiB** | **94.65%** | 38.90 s | **3.03 s** (`1,095.5 MiB/s`) | `2,020 / 391 MiB` |
| **Ren'Py Visual Novel Build** | `9,292.47 MiB` (`8,016` files) | **`nyzro game-vfs`** | **4,885.82 MiB** | **52.58%** | **30.93 s** | **15.04 s** (`617.9 MiB/s`) | `1,745 / 263 MiB` |
| **Ren'Py Visual Novel Build** | `9,292.47 MiB` (`8,016` files) | **`nyzro optimal`** | **4,968.58 MiB** | **53.47%** | **89.86 s** | **33.33 s** (`278.8 MiB/s`) | `1,871 / 2,055 MiB` *(vs `WinRAR -m5 -s` `9,149 MiB` / `278 s`)* |
| **H.264 720p Video (`.mp4`)** | `1,270.90 MiB` (`1` file) | **`nyzro optimal`** | 1,270.90 MiB | 100.00% *(fast passthrough)* | **3.59 s** *(10.1x vs `7z -mx5`)* | **1.35 s** (`943.5 MiB/s`) | `1,156 / 586 MiB` |
| **H.264 720p Video (`.mp4`)** | `1,270.90 MiB` (`1` file) | **`nyzro game-vfs`** | **1,267.69 MiB** | **99.75%** | **3.39 s** | **1.11 s** (`1,144.1 MiB/s`) | `960 / 33 MiB` |
| **Optical Disc Image (`.ciso`)** | `1,228.03 MiB` (`1` file) | **`nyzro optimal`** | **913.18 MiB** | **74.36%** | **16.10 s** *(2.1x vs WinRAR)* | **3.00 s** (`409.1 MiB/s`) | `2,420 / 871 MiB` |
| **Optical Disc Image (`.ciso`)** | `1,228.03 MiB` (`1` file) | **`nyzro fast`** | 936.71 MiB | 76.28% | **4.80 s** *(6.0x vs `-m3`)* | **2.61 s** (`470.3 MiB/s`) | `1,764 / 759 MiB` |
| **Optical Disc Image (`.ciso`)** | `1,228.03 MiB` (`1` file) | `WinRAR 7.23 -m5 -s` | 920.27 MiB | 74.94% | 33.84 s | 3.10 s (`396.6 MiB/s`) | concurrent baseline |
| **Convert Optical Disc `.zip → .nzo`** | `1,030.18 MiB` `.zip` | **`nyzro convert optimal`** | **913.18 MiB** | **`-117.00 MiB`** vs `.zip` | **17.80 s** | **2.95 s** (`415.8 MiB/s`) | `2,178 / 870 MiB` |
| **Convert Optical Disc `.7z → .nzo`** | `583.60 MiB` `.7z` | **`nyzro convert optimal`** | **575.82 MiB** | **`-7.78 MiB`** vs `.7z` | **47.95 s** | **6.26 s** *(2.3x vs `7z`)* | `1,583 / 546 MiB` |

### 5.2 AI Model Shrinker (`nyzro-ml` on RTX 4060 Vulkan), GUI Defaults & Unpacker (`v0.2.4`)

Measured on `Windows 11 x64` · `i7-13700F` · `NVIDIA GeForce RTX 4060` (Vulkan Subgroups enabled) with `v0.2.4` release binaries (`--recovery-percent 3`, `15` GEMV reps):

| AI Model (`tests/ml_models/`) | Mode | Raw Size | Compressed VRAM | VRAM Saved | Disk `.nzo` (3% FEC) | Disk Saved | Pack Time | Zero-Disk GPU Load | RTX 4060 Fused GEMV |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`SmolLM2-135M-Instruct` (`BF16`)** | `lossless` | `256.60 MiB` | **187.05 MiB** | **-27.09%** | **181.16 MiB** | **-29.39%** | `1.86 s` | `0.96 s` | **135.17 GB/s** (`0.42 ms`) |
| **`SmolLM2-135M-Instruct` (`BF16`)** | `hybrid` | `256.60 MiB` | **149.22 MiB** | **-41.84%** | **141.84 MiB** | **-44.72%** | `2.12 s` | `0.83 s` | **136.54 GB/s** (`0.41 ms`) |
| **`SmolLM2-135M-Instruct` (`BF16`)** | `e8m3` | `256.60 MiB` | **136.53 MiB** | **-46.79%** | **128.25 MiB** | **-50.01%** | `3.79 s` | `0.84 s` | **135.20 GB/s** (`0.42 ms`) |
| **`Qwen2.5-0.5B` (`BF16`)** | `lossless` | `942.32 MiB` | **667.88 MiB** | **-29.12%** | **659.78 MiB** | **-29.98%** | `4.14 s` | `2.17 s` | **213.26 GB/s** (`1.28 ms`) |
| **`Qwen2.5-0.5B` (`BF16`)** | `hybrid` | `942.32 MiB` | **518.18 MiB** | **-45.01%** | **504.09 MiB** | **-46.50%** | `4.71 s` | `1.77 s` | **186.09 GB/s** (`1.46 ms`) |
| **`Qwen2.5-1.5B` (`BF16`)** | `lossless` | `2,944.44 MiB` | **2,058.81 MiB** | **-30.08%** | **2,064.63 MiB** | **-29.88%** | `11.34 s` | `7.06 s` | **214.88 GB/s** (`2.17 ms`) |
| **`SD-VAE` (`FP32/FP16`)** | `lossless` | `319.14 MiB` | **110.24 MiB** | **-65.45%** | **111.98 MiB** | **-64.91%** | `1.29 s` | — | container lossless |
| **`Whisper-Small`** | `lossless` | `922.20 MiB` | **329.42 MiB** | **-64.28%** | **322.15 MiB** | **-65.06%** | `4.00 s` | — | container lossless |
| **`SmolLM2-135M Q4_K_M` (`.gguf`)** | `lossless` | `100.57 MiB` | `98.87 MiB` | `0.00%` *(pre-quantized)* | `99.80 MiB` | `-0.94%` *(+3% FEC)* | `1.30 s` | — | Universal Loader pass |

- **GUI Defaults (`-p optimal --window-mb 32 --recovery-percent 3 --verify full`) & Studio QA:**
  - `NyzroStudio.exe` (`27.09 MiB`): `29/29` Rust release unit tests passed (`2.07 s`), `0` leaked local paths, clean live startup & shutdown.
  - `silesia` GUI default (`46.28 MiB` in `9.76 s`): **`64 KiB` mid-archive byte wipe** auto-healed **100% SHA-256 bit-exact** via `nyzro-unpack verify --repair` in **`1.79 s`** (`fec_repaired_shards=2`).
  - `Game_Test_1` (`3,317.76 MiB` Godot `.pck`, GUI default `3%` FEC): packed to `3,229.87 MiB` in `31.07 s`, unpacked via `nyzro-unpack.exe` in **`4.42 s` (`751.5 MiB/s`)**.
- **Free Standalone Unpacker (`nyzro-unpack.exe` / `nyzro_unpack.dll`):** Unpacks `silesia` (`fast`) in **`0.233 s` (`867.5 MiB/s`)**, `game-vfs` in **`0.425 s` (`475.6 MiB/s`)**, and `rust-lld.exe` (`game-vfs`) in **`0.484 s` (`430.5 MiB/s`)**.
- **Multi-Engine & Language SDK Verification Matrix:** See the complete live-verified matrix in **[`docs/SDK_AND_VFS.md`](SDK_AND_VFS.md#2-engine--language-support-matrix)** and **[`nyzro-ffi/README_SDK.md`](../nyzro-ffi/README_SDK.md)**.

### 5.3 `v0.2.5` Release Verification & Regression Benchmarks (`Nyzro v0.2.5`)

Measured on `Windows 11 x64` · `i7-13700F` · `RTX 4060` with `v0.2.5` release binaries (`nyzro.exe`, `nyzro_sdk.dll`, `nyzro-unpack.exe`):

| Test / Workload (`v0.2.5`) | Input | Measured Result (`v0.2.5`) | vs. `v0.2.4` Baseline / Notes |
|---|---|---|---|
| **Small-File App Tree (`game-vfs`, `--verify full`)** | `1,433.11 MiB` (`21,034` files) | **`630.82 MiB`** (`44.02%`) · **`29.00 s`** pack · `20.47 s` unpack | **`-1.41 s` faster** vs `v0.2.4` (`30.41 s`), `0` size regression |
| **Silesia (`game-vfs`, `--verify full`)** | `202.12 MiB` (`12` files) | **`50.49 MiB`** (`24.98%`) · `8.90 s` pack · `0.48 s` unpack · `0.87 ms` mount | 100% parity with `v0.2.4` |
| **Custom Engine Allocator (`nyzro_set_allocator`)** | `21,034`-file VFS mount + read | `custom_active=true` · **`126,844`** custom allocs · `0` leaks | Zero overhead when unset |
| **SDK Debug Mode (`nyzro_sdk_set_debug`)** | Live `nyzro_sdk.dll` log | Structured file log written · **`0`** leaked `NYZLIC-*` secrets | Auto-redacts keys & user home paths |
| **Folder-to-Folder Diff (`nyzro diff <dirA> <dirB>`)** | `40 → 41` files (2 updated) | **`5,336 B`** `.nyzd` patch in **`0.34 s`** | 100% SHA-256 bit-exact after `nyzro patch` |
| **Long-Term Recovery (`nyzro-unpack rescue`)** | Corrupted `3%` FEC `.nzo` | `NYZ2` detected · `1` shard healed · **`40/40`** files in **`19.0 ms`** | 100% SHA-256 bit-exact recovery |

---

## 6. Honest Trade-Offs (Where Competitors Still Win)

- **Fast Non-Texture Ratios:** On non-BCn corpora at fast presets, `WinRAR 7.23 -m3` (`51.71 MiB` Silesia, `31.40 MiB` Unity slice, `39.47 MiB` rust-lld) packs tighter than `nyzro fast` (`56.83` / `36.14` / `44.02 MiB`), while `nyzro fast` is **2.46x faster to pack** and **1.91x faster to unpack** (`803.0 MiB/s`) on Silesia.
- **Heavy CPU Trade-Off on `nyzro max` / Small Archives:** On the Unity 3D slice (`121` files), `nyzro max` edges `7-Zip -mx9` by `4.1 KiB` (`4,213 bytes`) while packing `3.4x` slower (`60.17s vs 17.49s`), and on `enwik8` `7-Zip -mx9` is `0.19 MiB` smaller (`23.65 vs 23.84 MiB`) though `nyzro max` packs `3.29x` faster (`21.52s vs 70.75s`). On `linux-6.12.tar`, `nyzro optimal` finishes `5.1s` slower than `7-Zip -mx5` (`147.27 vs 143.03 MiB`) while using `1.77 GiB` less RAM and beating `WinRAR -m5 -s` (`150.99 MiB`).
- **Choosing a Profile:** `nyzro max` maximizes archival density; **`nyzro optimal`** is the recommended daily default (beating `7-Zip -mx9` on *Silesia* and DirectX 3D `.dds` assets); **`nyzro fast`** maximizes throughput; and **`nyzro game-vfs`** (`Dev` L3 / `Balanced` L9 / `Release` L19) targets Zero-Disk game mounts.

---

## 7. Reproduce Locally & Community Benchmarks

### Reproduce in 1 Command

```powershell
# Compares selected nyzro profiles + nyzro_sdk.dll Game-VFS directly against installed 7z (-mx=5/-mx=9), zstd, lz4, and WinRAR
python scripts/benchmark_reproduce.py --corpus C:\Path\To\YourCorpus --sdk-dll .\nyzro_sdk.dll --include-fast-skip --runs 3 --json-out bench.json
```

### Submit Community SDK Benchmarks

We continuously test `nyzro_sdk.dll`, C-ABI, Python SDK, and engine bridges, but we cannot run multi-hour full game builds on every engine version locally. If you test **Nyzro Game-VFS** or **`.nyzd` Delta Patching** on a real Unity, Unreal, Godot, or Ren'Py project, we would love to feature your results here:

- **How to submit:** Open a **GitHub Issue / Pull Request** on [NyboTV/Nyzro](https://github.com/NyboTV/Nyzro) or share your output on our [Discord](https://discord.gg/cNv8P6ecm2).
- **What we credit:** Your chosen **username**, **UTC date/timestamp**, **Nyzro version**, **engine & build version**, profile used, and public aggregate metrics (raw size, `.nzo`/`.nyzd` size, mount/load timing, basic CPU/SSD tier).
- **Privacy guarantee:** Never include private source files, studio secrets, local paths, or unreleased game identifiers — only public aggregate metrics are published.

---

[Back to README](../README.md) · [Desktop Studio & CLI Reference](DESKTOP_AND_CLI.md) · [Game VFS & SDK Guide](SDK_AND_VFS.md) · [Serverless `.nyzd` Delta Patching](DELTA_PATCHING.md)
