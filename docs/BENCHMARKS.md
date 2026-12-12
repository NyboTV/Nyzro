# Verified Benchmarks & Methodology (`v0.1.12`)

> Reproducible side-by-side compression, decompression, Zero-Disk Game-VFS, and `.nyzd` binary delta benchmarks for **Nyzro**.

---

## 1. Test Hardware & Methodology Disclosures

* **Reference Workstation:** Windows 11 x64 (`26200`) · **Intel Core i7-13700F** (24 logical threads) · **NVIDIA GeForce RTX 4060** · 31.8 GiB RAM · Local NVMe SSD.
* **Run Settings:** [`scripts/benchmark_reproduce.py`](../scripts/benchmark_reproduce.py) invokes `nyzro.exe` with `--no-calibration` and default **full 2x SHA-256 Verify-on-Write** (`--verify full`, plus `--verify skip` tested on `fast`).
* **Medians & Iteration Counts:** Corpora (`160–252 MiB`) reside on local NVMe under warm OS page cache across sequential iterations:
  * **`nyzro fast`, `fast --verify skip`, `optimal`, `game-vfs`, `7-Zip -mx5`, and `WinRAR -m3 / -m5 -s`** report **3-run medians** (`--runs 3`, with exact `[min..max]` pack times).
  * Heavy **`nyzro max` and `7-Zip -mx9`** were measured in **1-run concurrent** side-by-side passes (`--sevenzip-levels 9` / `--profiles max`).
* **Concurrent vs. External Size References:** `nyzro.exe`, native `7-Zip 26.01` (`-t7z -mx=5/-mx=9 -mmt=on`), and `WinRAR 7.23` (`-m3`, `-m5 -s`) ran concurrently side-by-side on identical directories. `Zstd 1.6.0` and `LZ4 1.11.1` were not installed on the original reference host; their deterministic archive sizes over POSIX `tar` (`tar -cf - | zstd`/`lz4`) from identical unchanged corpora (`Silesia`, `FS25`, `rust-lld.exe`) are included as deterministic size references with timings omitted (`—`) to avoid non-concurrent speed comparisons. Running `benchmark_reproduce.py` on a system with `zstd` / `lz4` installed automatically runs live concurrent timings.
* **Units:** `MiB` = `1,048,576` bytes (`KiB` = `1,024` bytes); `MiB/s = raw_MiB / elapsed_s`. Commercial Oodle Kraken/Selkie libraries are not open-source redistributables and are excluded.

---

## 2. Standard & Game-Asset Corpora (All 4 Datasets)

### 2.1 Real DirectX / 3D Game Assets — *Farming Simulator 25* `.dds`/`.shapes`/`.i3d`/`.ogg` (`251.58 MiB` / `263,802,559 B`, 77 files)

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

### 2.2 Standard Corpus — Silesia (`202.12 MiB` / `211,938,580 B`, 12 mixed files)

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

### 2.3 Large Native Linker Binary — `rust-lld.exe` (`208.37 MiB` / `218,487,717 B`)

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

### 2.4 Real Unity Game Slice — *FOUNDRY* `FOUNDRY_Data` (`159.55 MiB` / `167,296,763 B`, 121 files)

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

---

## 3. Zero-Disk Game-VFS & Mutated Binary Delta (`.nyzd`) Benchmarks

### 3.1 Game-VFS Streaming Throughput (`256 MiB` LRU Cache, 8 Reader Threads)

| Workload | Raw Asset Input | Game-VFS `.nzo` Size | vs `LZ4` (Deterministic Size Ref) | Mount Time | Cold Decode (1 Thread) | Cached Read (8T, SHA-256 on 1st Read) |
|---|---:|---:|---:|---:|---:|---:|
| **Unity Build Slice (*FOUNDRY*, 121 files)** | 159.55 MiB | **36.68 MiB** (22.99%) | See footnote¹ | **0.88 ms** | **494.3 MiB/s** | **2,603.7 MiB/s** |
| **DirectX BCn `.dds`/3D (*FS25*, 77 files)** | 251.58 MiB | **122.58 MiB** (48.72%) | **-14.9%** vs `LZ4 -9` · **-24.2%** vs `LZ4 -1` | **0.85 ms** | **288.3 MiB/s** | **1,413.0 MiB/s** |
| **Silesia Mixed Corpus (12 files)** | 202.12 MiB | **54.71 MiB** (27.07%) | **-26.5%** vs `LZ4 -9` · **-42.8%** vs `LZ4 -1` | **1.01 ms** | **264.5 MiB/s** | **1,084.6 MiB/s** |
| **Native Linker Binary (`rust-lld.exe`)** | 208.37 MiB | **43.60 MiB** (20.92%) | **-28.1%** vs `LZ4 -9` · **-42.6%** vs `LZ4 -1` | **0.70 ms** | **318.3 MiB/s** | **1,055.8 MiB/s** |

¹ *`LZ4 1.11.1` size references on `FOUNDRY` were captured on the earlier 117-file (`159.11 MiB`) slice before adding 4 native `Plugins/x86_64` DLLs (`nyzro game-vfs` `22.99%` / `36.57 MiB` vs `LZ4 -9` `27.43%` / `43.64 MiB` and `LZ4 -1` `32.96%` / `52.45 MiB`).*

### 3.2 Realistic In-Place Mutated & Real-Game `.nyzd` Delta Patches

| Workload | Raw Dataset | Full `v2` `.nzo` | `.nyzd` Delta Patch | Bandwidth Saved | Diff Time | Apply Time |
|---|---:|---:|---:|---:|---:|---:|
| **Unity Slice (*FOUNDRY*, 121 files)** *(4 KiB DLL mutation + JSON + 64 KiB `.assets`)* | 159.55 MiB | 36.69 MiB | **411.8 KiB** (`1.10%`) | **98.90%** | 0.37 s | 1.77 s |
| **DirectX Game Assets (*FS25*, 77 files)** *(updated `.xml` + 32 KiB `.dds` mutation)* | 251.58 MiB | 122.61 MiB | **405.2 KiB** (`0.32%`) | **99.68%** | 0.96 s | 3.18 s |
| **Godot Indie Asset Pack (`Diminishment` runtime, 3.25 GiB)** *(+10 MiB asset update, media excluded)* | 3,247.41 MiB | 3,178.53 MiB | **11.31 MiB** (`0.36%`) | **99.64%** | 8.69 s | 20.61 s |

---

## 4. Global Engine Tuning on Large Real Datasets (`v0.1.12`)

Compared directly on the reference workstation before vs. after the engine optimization pass (`Smart-Gate-6%` in `optimal`, `Zstd-L6 + LDM` in `fast`, overlapped large-stream writer, `min_grant = 2` worker scheduling, `preserve_metadata: false` default in Studio QuickActions):

| Dataset | Profile | Before | After | Output Size | Gain |
|---|---|---|---|---|---|
| **ISO/Disc Image (`DreamWorks.ciso`, 1,228 MiB)** | `fast` | 7.50 s | **4.92 s** | 972.96 MiB | **-34.4% pack time** |
| **ISO/Disc Image (`DreamWorks.ciso`, 1,228 MiB)** | `optimal` | 35.68 s | **21.25 s** | 903.82 MiB | **-40.4% pack time** (unpack `4.99s -> 4.25s`) |
| **21,032-File Folder (`Fs25_ModManager`, 1,433 MiB)** | `fast` *(warm)* | 8.39 s | **7.75 s** | — | Unpack `22.99s -> 20.88s` |
| **21,032-File Folder (`Fs25_ModManager`, 1,433 MiB)** | `optimal` | 46.05 s | **41.73 s** | 612.56 MiB | Unpack `25.01s -> 20.19s` |

---

## 5. Honest Trade-Offs (Where Competitors Still Win)

* **Fast Non-Texture Ratios:** On non-BCn corpora at fast presets, `WinRAR 7.23 -m3` (`51.71 MiB` Silesia, `31.40 MiB` FOUNDRY, `39.47 MiB` rust-lld) still packs tighter than `nyzro fast` (`54.78` / `36.14` / `42.58 MiB`).
* **Small-Archive Optimal vs `7-Zip -mx5`:** On the 121-file Unity `FOUNDRY` slice, `nyzro max` edges `7-Zip -mx9` by `4.1 KiB` (`4,213 bytes`) while packing `3.4x` slower (`60.17s vs 17.49s`), and `nyzro optimal` trails `7-Zip -mx5` slightly in size (`28.68 vs 28.43 MiB`) while unpacking `1.44x` faster (`185.7 vs 129.1 MiB/s`).
* **Profile Choice:** `nyzro max` intentionally trades heavy CPU time (`60–95 s`) for archival density; **`nyzro optimal`** is the recommended daily default, **`nyzro fast`** maximizes throughput, and **`nyzro game-vfs`** targets live Zero-Disk game mounts.

---

## 6. Reproduce Locally in 1 Command

```powershell
# Compares selected nyzro profiles + nyzro_sdk.dll Game-VFS directly against installed 7z (-mx=5/-mx=9), zstd, lz4, and WinRAR
python scripts/benchmark_reproduce.py --corpus C:\Path\To\YourCorpus --sdk-dll .\nyzro_sdk.dll --include-fast-skip --runs 3 --json-out bench.json
```

---

[Back to README](../README.md) · [Serverless `.nyzd` Delta Patching](DELTA_PATCHING.md) · [Game VFS & SDK Guide](SDK_AND_VFS.md) · [Desktop Studio & CLI Reference](DESKTOP_AND_CLI.md)
