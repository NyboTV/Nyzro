# Verified Benchmarks & Methodology

> Reproducible side-by-side compression, decompression, Zero-Disk Game-VFS, live Unity 6 3D full-game builds, and `.nyzd` binary delta benchmarks for **Nyzro**.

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

### 2.1 Game Files (Textures & 3D Assets) — *Farming Simulator 25* `.dds`/`.shapes`/`.i3d`/`.xml` (`horsch`, `260.81 MiB` / `273,475,291 B`, 173 files)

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

### 2.2 Mixed Files: Docs, Code & Binaries — Silesia (`202.12 MiB` / `211,938,580 B`, 12 files)

| Tool / Profile | Runs | Archive Size | Ratio | Pack Time `[min..max]` | Unpack Time | Unpack Speed | Verify-on-Read |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`nyzro max`** | 1 | **42.18 MiB** | **20.87%** | 61.18 s | 3.18 s | 63.6 MiB/s | 64.4 MiB/s |
| `7-Zip 26.01 -mx9` | 1 | 46.43 MiB | 22.97% | 43.48 s | 1.42 s | 142.2 MiB/s | — |
| `7-Zip 26.01 -mx5` | 3 | 47.30 MiB | 23.40% | 21.49 s `[21.24..26.91]` | 0.91 s | 221.5 MiB/s | — |
| **`nyzro optimal`** | 3 | 47.48 MiB | 23.49% | **13.22 s** `[13.11..13.64]` | 0.92 s | **220.7 MiB/s** | 237.7 MiB/s |
| `Zstd 1.6.0 --ultra -22` *(size ref)* | ref | 49.87 MiB | 24.67% | — | — | — | — |
| `Zstd 1.6.0 -19` *(size ref)* | ref | 50.40 MiB | 24.94% | — | — | — | — |
| `WinRAR 7.23 -m5 -s` | 3 | 50.66 MiB | 25.06% | 6.00 s `[5.97..6.38]` | 0.48 s | 417.0 MiB/s | — |
| `WinRAR 7.23 -m3` | 3 | 51.71 MiB | 25.58% | 2.66 s `[2.62..2.70]` | 0.48 s | 419.7 MiB/s | — |
| **`nyzro game-vfs`** | 3 | 54.71 MiB | 27.07% | 3.51 s `[3.50..3.80]` | 0.48 s | **421.7 MiB/s** | 454.0 MiB/s |
| **`nyzro fast` (full verify)** | 3 | 56.83 MiB | 28.12% | **1.18 s** `[0.98..1.19]` | **0.29 s** | **706.9 MiB/s** | **807.9 MiB/s** |
| `nyzro fast --verify skip` | 3 | 56.83 MiB | 28.12% | **1.04 s** `[0.95..1.04]` | **0.29 s** | **693.6 MiB/s** | **793.8 MiB/s** |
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
| `WinRAR 7.23 -m5 -s` | 3 | 38.97 MiB | 18.70% | 6.07 s `[6.05..6.17]` | 0.60 s | 345.8 MiB/s | — |
| `WinRAR 7.23 -m3` | 3 | 39.47 MiB | 18.94% | 3.24 s `[3.22..3.29]` | 0.61 s | 341.0 MiB/s | — |
| **`nyzro fast` (full verify)** | 3 | 42.58 MiB | 20.44% | **2.34 s** `[2.34..2.43]` | 0.67 s | 311.1 MiB/s | 386.7 MiB/s |
| `nyzro fast --verify skip` | 3 | 42.58 MiB | 20.44% | **2.15 s** `[2.10..2.17]` | 0.68 s | 308.6 MiB/s | 379.1 MiB/s |
| **`nyzro game-vfs` (Zstd-L19)** | 3 | **37.78 MiB** | **18.13%** | 10.20 s | **0.50 s** | **417.9 MiB/s** | **513.6 MiB/s** |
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

### 3.1 Live Unity 6 3D URP Full-Game Build (Standard Export vs. Nyzro `GAME_VFS` SDK)

Built inside the official **Unity 6 (`6000.0.85f2`) 3D URP Sample Project** (`TerminalScene` + 3 full 3D worlds `OasisScene`, `GardenScene`, `CockpitScene` exported via `Tools -> Nyzro -> Game VFS Packer` using uncompressed `AssetBundle` streaming and `NyzroVfsHost` + `NyzroAssetBundleLoader`):

| Metric | Standard Unity Export | Nyzro `GAME_VFS` Export | Gain |
|---|---:|---:|---|
| **Full Playable Build Folder** | `1,184.49 MiB` (`195` files) | **`744.73 MiB`** (`187` files) | **`-439.76 MiB` (`-37.13%`)** |
| **3D World Assets (`world_scenes.bundle`)** | `960.55 MiB` uncompressed (`1,007,207,648 B`) | **`460.43 MiB`** (`game_scenes.nzo`, `30.14 MiB` dedup) | **`-52.07%`** (`34.34 s`, `Full-Verify` pass) |
| **Live In-Game Player Mount + Bundle Load** | — | **`16 ms`** end-to-end (`2.50 MiB` initial read) | **0 temp files on SSD** |
| **Verified Runtime Streaming** | Standard disk load | All 3 3D scenes (`Garden`, `Oasis`, `Cockpit`) streamed live | **0 errors / clean Player.log** |

### 3.2 Game-VFS Streaming Throughput (`256 MiB` LRU Cache, 8 Reader Threads)

| Workload | Raw Asset Input | Game-VFS `.nzo` Size | vs Competitors / Notes | Mount Time | Cold Decode (1 Thread) | Cached Read (8T, SHA-256 on 1st Read) |
|---|---:|---:|---|---:|---:|---:|
| **Unity 6 3D URP Full Game (`world_scenes.bundle`)** | 960.55 MiB | **460.43 MiB** (47.93%) | `-52.07%` incl. `30.14 MiB` cross-asset dedup | **0.73 ms** | **519.3 MiB/s** | **1,686.9 MiB/s** *(128 MiB hot set)* |
| **Unity Build Slice (*FOUNDRY*, 121 files)** | 159.55 MiB | **36.68 MiB** (22.99%) | See footnote¹ | **0.88 ms** | **494.3 MiB/s** | **2,603.7 MiB/s** |
| **Game Files (`FS25 horsch`, 173 files)** | 260.81 MiB | **156.45 MiB** (59.99%) | Faster pack & smaller than `WinRAR -m5` | **1.12 ms** | **512.1 MiB/s** | **1,784.4 MiB/s** |
| **Mixed Files (Silesia, 12 files)** | 202.12 MiB | **54.71 MiB** (27.07%) | **-26.5%** vs `LZ4 -9` · **-42.8%** vs `LZ4 -1` | **0.67 ms** | **325.6 MiB/s** | **1,326.8 MiB/s** |
| **Native Linker Binary (`rust-lld.exe`, L19)** | 208.37 MiB | **37.78 MiB** (18.13%) | Smaller than `WinRAR -m5 -s` & `Zstd -22` | **0.40 ms** | **373.0 MiB/s** | **1,547.3 MiB/s** |

¹ *`LZ4 1.11.1` size references on `FOUNDRY` were captured on the earlier 117-file (`159.11 MiB`) slice before adding 4 native `Plugins/x86_64` DLLs (`nyzro game-vfs` `22.99%` / `36.57 MiB` vs `LZ4 -9` `27.43%` / `43.64 MiB` and `LZ4 -1` `32.96%` / `52.45 MiB`).*

### 3.3 Realistic Monolith & Multi-File `.nyzd` Delta Patches

| Workload | Raw Dataset | Full `v2` `.nzo` | `.nyzd` Delta Patch | Bandwidth Saved | Diff Time | Apply Time |
|---|---:|---:|---:|---:|---:|---:|
| **Unity 6 3D Monolith (`world_scenes.bundle`)** *(4 KiB mid-bundle mutation, single monolith)* | 960.55 MiB | 460.36 MiB | **66.3 KiB** (`0.014%`) | **99.99%** | 5.33 s | 7.52 s |
| **Unity Slice (*FOUNDRY*, 121 files)** *(4 KiB DLL mutation + JSON + 64 KiB `.assets`)* | 159.55 MiB | 36.69 MiB | **411.8 KiB** (`1.10%`) | **98.90%** | 0.37 s | 1.77 s |
| **DirectX Game Assets (*FS25*, 77 files)** *(updated `.xml` + 32 KiB `.dds` mutation)* | 251.58 MiB | 122.61 MiB | **405.2 KiB** (`0.32%`) | **99.68%** | 0.96 s | 3.18 s |
| **Godot 4 Indie Build (3.25 GiB Asset Pack)** *(+10 MiB asset update, media excluded)* | 3,247.41 MiB | 3,178.53 MiB | **11.31 MiB** (`0.36%`) | **99.64%** | 8.69 s | 20.61 s |

---

## 4. Large Real-World Workloads & Optical Disc Images

Concurrent head-to-head comparison on **1.20 GiB Optical Disc Image (`DreamWorks.ciso`, `1,228.03 MiB` / `1,287,684,672 B`, 1-run concurrent with `WinRAR 7.23`)**:

| Tool / Profile | Runs | Archive Size | Ratio | Pack Time | Unpack Time | Unpack Speed | Verify-on-Read |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`nyzro optimal`** | 1 | **901.98 MiB** | **73.45%** | **23.06 s** | 4.44 s | 276.8 MiB/s | 312.7 MiB/s |
| `WinRAR 7.23 -m5 -s` | 1 | 920.27 MiB | 74.94% | 33.84 s | 3.10 s | 396.6 MiB/s | — |
| `WinRAR 7.23 -m3` | 1 | 920.57 MiB | 74.96% | 28.66 s | 2.91 s | **421.3 MiB/s** | — |
| **`nyzro fast` (full verify)** | 1 | 944.75 MiB | 76.93% | **4.49 s** *(6.4x vs -m3)* | 3.00 s | **409.0 MiB/s** | 380.3 MiB/s |

Previously measured multi-thousand-file tuning gain on the same workstation (`Fs25_ModManager`, `21,032` files, `1,433 MiB`): `nyzro fast` (warm) `7.75 s` pack / `20.88 s` unpack; `nyzro optimal` `41.73 s` pack (`612.56 MiB`) / `20.19 s` unpack.

---

## 5. Honest Trade-Offs (Where Competitors Still Win)

* **Fast Non-Texture Ratios:** On non-BCn corpora at fast presets, `WinRAR 7.23 -m3` (`51.71 MiB` Silesia, `31.40 MiB` FOUNDRY, `39.47 MiB` rust-lld) still packs tighter than `nyzro fast` (`56.83` / `36.14` / `42.58 MiB`), while `nyzro fast` is **2.25x faster to pack** and **1.68x faster to unpack** on Silesia.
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
