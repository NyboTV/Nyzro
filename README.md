<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/charts/nyzro_banner_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/charts/nyzro_banner_light.svg">
  <img alt="Nyzro Lossless Archiver & Zero-Disk Game VFS SDK" src="docs/charts/nyzro_banner_dark.svg" width="100%">
</picture>

<h3>Bit-exact lossless compression engineered for speed, density, and direct game-asset streaming.</h3>

<p>
  <img src="https://img.shields.io/badge/release-v0.1.1-3B82F6?style=flat-square" alt="Release v0.1.1">
  <img src="https://img.shields.io/badge/rust-pure%20%7C%20zero%20copyleft-06B6D4?style=flat-square" alt="Pure Rust Zero Copyleft">
  <img src="https://img.shields.io/badge/integrity-SHA--256%20bit--exact-22C55E?style=flat-square" alt="SHA-256 Bit-Exact">
  <img src="https://img.shields.io/badge/platform-Windows%20x64-334155?style=flat-square" alt="Windows x64">
  <img src="https://img.shields.io/badge/SDK-C%20%7C%20C%2B%2B17%20%7C%20C%23%20%7C%20Python-A855F7?style=flat-square" alt="SDK Bindings">
</p>

<p>
  <a href="#benchmarks">Benchmarks</a> &nbsp;&bull;&nbsp;
  <a href="#nyzro-studio">Nyzro Studio</a> &nbsp;&bull;&nbsp;
  <a href="#cli-quick-start">CLI Quick Start</a> &nbsp;&bull;&nbsp;
  <a href="#developer--game-vfs-sdk">Game VFS SDK</a> &nbsp;&bull;&nbsp;
  <a href="#licensing--repository-scope">Licensing</a>
</p>

</div>

---

**Nyzro (`v0.1.1`)** is a pure-Rust lossless archiver, native desktop explorer (**Nyzro Studio**, `NyzroStudio.exe` via `eframe`/`egui`), CLI tool (`nyzro.exe`), Windows 11 Explorer shell extension (`nyzro_shell_ext.dll`), and embeddable **Zero-Disk Game VFS &amp; Binary Delta Patching SDK** (`nyzro_sdk.dll` / `libnyzro_sdk.so`).

Instead of pushing executables, telemetry logs, uncompressed media containers, and AI model weights through a single generic codec, Nyzro inspects payloads up front, applies reversible domain transforms, deduplicates cross-file chunks, routes streams into 12 isolated solid buckets, and races multi-threaded entropy coders with full SHA-256 verification.

---

## Benchmarks

> Measured with final release `nyzro.exe` using **universal out-of-the-box defaults (`--no-calibration`)** and **full 2x disk readback verification enabled by default**, on `Intel Core i7-13700F` (`16` cores / `24` threads), `31.8 GiB` RAM, `RTX 4060`, Windows 11 x64.

<p align="center">
  <img src="docs/charts/benchmark_speed_vs_size.svg" alt="Nyzro Speed vs Archive Size Frontier Benchmark" width="100%">
</p>

- **3.16x faster &amp; smaller than 7z:** On Silesia (`202.12 MiB`), **Nyzro Optimal** (`-p optimal`, default) packs to **`44.47 MiB`** in **`18.02 s`** vs `7z` (`bsdtar / liblzma 5.8.3`) at `46.94 MiB` in `56.92 s`, while shrinking **12.2%** below WinRAR `-m5 -s` (`50.66 MiB`) and **31.6%** below Windows ZIP (`65.04 MiB`).
- **2.73x faster &amp; 15.1% smaller on large binaries:** On `rust-lld.exe` (`208.37 MiB`), **Nyzro Optimal** hits **`33.08 MiB`** in **`18.80 s`** (`-6.8%` vs `7z`, `-15.1%` vs WinRAR `-m5 -s`, `-35.3%` vs ZIP); **Nyzro Maximum** reaches **`32.11 MiB`** (`84.59%` saved).
- **Zero-`%TEMP%` Direct Archive Convert:** Directly re-packs a `1.01 GiB` `.zip` (`DreamWorks`, `1.20 GiB` raw) down to **`893.46 MiB` (`-13.27%`, `143.4 MB` saved)** in `51.33 s` and shrinks a solid `.7z` (`Mario Party 5`, `583.60 MiB`) down another **`-2.67%` (`568.01 MiB`)** with zero temporary disk extraction.

<details>
<summary><b>Full Benchmark Tables, Multi-Domain Corpus, Media Bypass &amp; Charts</b> &mdash; click to expand</summary>

<br>

### 1. Silesia Corpus (`202.12 MiB` / `211,938,580` Bytes, 12 Standard Files)

![Silesia Corpus Compression Benchmark](docs/charts/benchmark_silesia_size.svg)

| Compressor / Profile | Archive Size | Space Saved | Pack Time | Unpack Speed | SHA-256 Verify | Valid |
| --- | ---: | ---: | ---: | ---: | ---: | :---: |
| **Nyzro Maximum (`-p max`)** | **43.74 MiB** (`45,863,564 B`) | **78.36%** | 65.89 s | 17.0 MB/s | 17.0 MB/s | Yes |
| **Nyzro Optimal (`-p optimal`, Default)** | **44.47 MiB** (`46,628,335 B`) | **78.00%** | **18.02 s** | 26.4 MB/s | 26.7 MB/s | Yes |
| **Nyzro Optimal (`--max-ram-mb 256`)** | 45.04 MiB (`47,226,025 B`) | 77.72% | 41.82 s | &mdash; | 35.4 MB/s | Yes |
| **7z (`Windows bsdtar / liblzma 5.8.3`)** | 46.94 MiB (`49,215,451 B`) | 76.78% | 56.92 s | &mdash; | &mdash; | &mdash; |
| **WinRAR RAR5 Best (`-m5 -s`)** | 50.66 MiB (`53,120,691 B`) | 74.94% | 4.19 s | &mdash; | &mdash; | &mdash; |
| **WinRAR RAR5 Standard (`-m3`)** | 51.71 MiB (`54,218,295 B`) | 74.42% | 2.30 s | &mdash; | &mdash; | &mdash; |
| **Nyzro Game VFS (`-p game-vfs`)** | 56.48 MiB (`59,218,024 B`) | 72.06% | 3.13 s | 222.1 MB/s | **289.9 MB/s** | Yes |
| **Nyzro Fast (`-p fast`, Full 2x Verify)** | 56.51 MiB (`59,255,642 B`) | 72.04% | **2.57 s** | **240.6 MB/s** | 277.6 MB/s | Yes |
| **Windows ZIP (`bsdtar / zlib`)** | 65.04 MiB (`68,198,675 B`) | 67.82% | 4.84 s | &mdash; | &mdash; | &mdash; |

> Configurable write verification on **Nyzro Fast** (`59,255,642 B`, Silesia): `--verify skip` finishes in **`1.96 s`**, `--verify ram` finishes in **`2.08 s`**, and `--verify full` (default 2x disk readback) finishes in **`2.57 s`** (`all_valid = true`).

### 2. Executables, Multi-Domain Corpus, Direct Convert &amp; Media Bypass

![Multi-Workload Comparison vs WinRAR, 7z & ZIP](docs/charts/benchmark_categories_winrar.svg)

**Native Executable (`rust-lld.exe` &mdash; `218,487,717` Bytes / `208.37 MiB`):**

| Engine / Profile | Archive Size | Space Saved | Pack Time | Verified |
| --- | ---: | ---: | ---: | :---: |
| **Nyzro Maximum (`-p max`)** | **32.11 MiB** (`33,674,155 B`) | **84.59%** | 54.39 s | Yes |
| **Nyzro Optimal (`-p optimal`)** | **33.08 MiB** (`34,691,582 B`) | **84.12%** | **18.80 s** | Yes |
| **7z (`Windows bsdtar / liblzma 5.8.3`)** | 35.51 MiB (`37,233,939 B`) | 82.96% | 51.33 s | &mdash; |
| **WinRAR RAR5 Best (`-m5 -s`)** | 38.97 MiB (`40,865,966 B`) | 81.30% | 4.53 s | &mdash; |
| **WinRAR RAR5 Standard (`-m3`)** | 39.47 MiB (`41,384,162 B`) | 81.06% | 2.68 s | &mdash; |
| **Nyzro Fast (`-p fast`)** | 44.01 MiB (`46,143,791 B`) | 78.88% | **1.50 s** | Yes |
| **Windows ZIP (`bsdtar / zlib`)** | 51.12 MiB (`53,605,967 B`) | 75.47% | 3.87 s | &mdash; |

**93-File Multi-Domain Corpus (`1,817,189` Bytes across logs, docs, DBs, media, AI/ML tensors, binaries, Unicode edge cases):**

- **Nyzro Maximum (`-p max`):** **`464,822 B`** (`74.42%` saved, **`-13.52%`** smaller than WinRAR `-m5 -s`, `verify_ok = true`)
- **Nyzro Optimal (`-p optimal`):** **`469,145 B`** (`74.18%` saved, **`-12.72%`** smaller than WinRAR `-m5 -s`, `0.48 s`, `verify_ok = true`)
- **Nyzro Game VFS (`-p game-vfs`):** **`507,318 B`** (`72.08%` saved, **`-5.61%`** smaller than WinRAR `-m5 -s`, `0.47 s`, `verify_ok = true`)
- **Nyzro Fast (`-p fast`):** **`526,600 B`** (`71.02%` saved, **`-2.03%`** smaller than WinRAR `-m5 -s`, `verify_ok = true`)
- **WinRAR RAR5 Best (`-m5 -s`):** `537,487 B` (`70.42%` saved) &middot; **WinRAR Standard (`-m3`):** `563,894 B` (`68.97%` saved)
- *(Note: Windows built-in `tar.exe` / `bsdtar` failed on Unicode path `./edge/unicode_names/` during `.7z`/`.zip` archival and could not complete this corpus.)*

**Direct Foreign Archive Convert (`convert` without `%TEMP%` staging) &amp; Media Bypass:**

- **`DreamWorks` `.zip` ➔ `.nzo` (`1,080,224,296 B` `.zip` / `1.20 GiB` raw):** `optimal` outputs **`936,858,798 B` (`-13.27%`, `143.37 MB` saved vs `.zip`)** in `51.33 s`; `fast` outputs **`996,496,542 B` (`-7.75%` vs `.zip`)** in `10.26 s` (`324.2 MB/s` verify).
- **`Mario Party 5` `.7z` ➔ `.nzo` (`611,945,950 B` solid `.7z` / `884 MiB` raw):** `optimal` outputs **`595,596,410 B` (`-2.67%` smaller than `.7z` solid)** in `59.45 s` (`46.8 MB/s` verify); `fast` converts in `23.95 s` (`533.5 MB/s` verify).
- **Precompressed `.mp4` Media Bypass (`123,355,984 B` video):** **Nyzro Fast** packs + SHA-256 verifies in **`0.81 s`** (`2.7x` faster than Windows ZIP at `2.19 s` and `3.4x` faster than WinRAR `-m5 -s` at `2.74 s`).

### 3. Zero-Disk Game VFS SDK &amp; Architecture Pipeline

![Zero-Disk Game VFS SDK & Throughput Benchmark](docs/charts/game_vfs_and_ram_scaling.svg)

Measured with `nyzro_sdk.dll` via [`nyzro_sdk.py`](nyzro-ffi/python/nyzro_sdk.py) on Silesia (`silesia_game-vfs.nzo`):
- **Mount Latency:** **`7.49 ms`**
- **Cold 1-Thread Full Read (`read_into`):** **`235.7 MB/s`** (`857.6 ms`)
- **Warm 8-Thread Concurrent Stream (`read_range`):** **`1,256.6 MB/s`** (`1.26 GB/s`, reading `1,617.0 MiB` in `1.287 s` with zero disk writes)

![Nyzro 4-Stage Architecture Pipeline](docs/charts/architecture_pipeline.svg)

</details>

---

## Nyzro Studio

<p align="center">
  <img src="docs/charts/nyzro_studio_preview.png" alt="Nyzro Studio Explorer UI running in Dark Mode" width="100%">
</p>

- **Explorer-Style Interface:** Clickable breadcrumb path bar, quick filter (`Ctrl+K`), sortable columns (`Name`, `Type`, `Size`, `Modified`, plus semantic bucket and SHA-256 in Advanced mode), custom vector file icons, keyboard navigation (`F5`, `F2`, `Delete`, `Backspace`, `Enter`), and pure in-app modals.
- **Direct Archive Browsing &amp; Foreign Convert Prompt:** Browse `.nzo`, `.zip`, `.7z`, and `.rar` containers in-place; when packing foreign archives, Nyzro Studio offers direct zero-`%TEMP%` conversion to `.nzo`.
- **Live Telemetry &amp; Resource Control:** In-app progress drawer with throughput/ETA ring charts, Pause/Resume, CPU `%` cap presets, and configurable verification (`Skip` / `RAM 1x` / `Full 2x`).
- **1-Click Hardware Calibration &amp; 12 Languages:** Built-in PC benchmark profiles CPU scaling, GPU compute vs CPU SIMD, and storage throughput into a reusable device calibration profile. English-first UI with 12 languages.

---

## Core Highlights

- **4 Clear Profiles:** `Fast` (throughput priority), `Optimal` (default Pareto sweet spot), `Maximum` (minimum archive size), and `Game VFS` (`2 MiB` fast-seek blocks).
- **Configurable Dual-Check Integrity:** Choose between `Full 2x` (default readback verification from disk before final rename), `RAM 1x` (in-memory stream check), or `Skip` (`0x`) when maximum speed is required; backed by SHA-256 manifests, verify-on-write, and optional Reed-Solomon FEC parity.
- **Universal Multi-Core Scaling + `calibrate`:** Smooth cross-hardware thread budgeting prevents oversubscription out of the box, while `nyzro calibrate --save` tunes threads and GPU routing to each machine.
- **WGSL GPU Compute + Reversible Semantic Preconditioning:** Vulkan/DX12 compute kernels (`CDC` content-defined chunking and `GPU-LZ+rANS`) paired with exact CPU SIMD fallbacks, lossless JPEG Lepton recompression, `PE`/`ELF`/`WASM` filters, and AI/ML tensor plane splitting.
- **Bounded Streaming from 1 KB to Multi-TB:** Strict `--max-ram-mb` and `--window-mb` controls keep memory bounded without staging temporary archives in `%TEMP%`.
- **Zero-Disk Game VFS &amp; `.nyzd` Binary Delta Patches:** Mount compressed `.nzo` packages directly in memory (`7.49 ms` mount, `1,256.6 MB/s` 8-thread read) and ship minimal binary launcher diffs (`nyzro diff` / `patch`).

---

## At-a-Glance Comparison

| Capability | Nyzro (`v0.1.1`) | WinRAR (`.rar`) | 7-Zip (`.7z`) | Standard `.zip` |
| --- | :---: | :---: | :---: | :---: |
| **Domain Preconditioning (Images, Audio, ML, Logs, Bins)** | **Yes (Bit-Exact)** | Partial (Filters) | Partial (BCJ) | No |
| **Cross-File Content-Defined Deduplication (CDC)** | **Yes** | Solid window only | Solid window only | No |
| **Zero-Disk Multi-Threaded Game VFS SDK (`C/C++/C#/Python`)** | **Yes (`1.26 GB/s`)** | No | No | Read-only wrappers |
| **Native Binary Launcher Delta Patches (`.nyzd`)** | **Yes** | No | No | No |
| **Direct Foreign Archive Convert (Zero `%TEMP%` staging)** | **Yes** | Manual convert | Manual repack | No |
| **Configurable Readback Verification + SHA-256 + FEC** | **Yes (`Skip`/`1x`/`2x`)** | BLAKE2sp + RR | CRC32 | CRC32 |
| **Pure-Rust Desktop UI + Win11 Context Menu** | **Yes (12 Languages)** | Closed Shareware | Legacy Win32 UI | OS Built-in |
| **Bounded Low-RAM Out-of-Core Streaming (`--max-ram-mb`)** | **Yes (`>= 64 MiB`)** | Dict RAM constrained | Dict RAM constrained | Streaming deflate |

---

## CLI Quick Start

```powershell
# Default balanced lossless pack with full 2x readback verification
nyzro.exe pack .\my_folder -o .\archive.nzo -p optimal

# Fast pack with 1x RAM check and explicit CPU usage cap
nyzro.exe pack .\my_folder -o .\fast.nzo -p fast --verify ram --cpu-limit 65

# Maximum compression with 256 MiB window & 5% Reed-Solomon recovery shards
nyzro.exe pack .\my_folder -o .\compact.nzo -p max --window-mb 256 --recovery-percent 5

# Calibrate once for the current PC's CPU, GPU, RAM, and NVMe/SSD tier
nyzro.exe calibrate --save

# Convert .zip / .7z / .rar / .tar.* directly into .nzo without %TEMP% staging
nyzro.exe convert .\legacy_backup.7z -o .\backup.nzo -p optimal

# Pack game assets for low-latency Zero-Disk Game VFS streaming
nyzro.exe pack .\GameAssets -o .\assets.nzo -p game-vfs

# Verify 100% SHA-256 integrity or unpack to disk
nyzro.exe verify .\archive.nzo
nyzro.exe unpack .\archive.nzo -o .\restored

# Generate & apply binary launcher delta patches (.nyzd)
nyzro.exe diff .\build_v1.nzo .\build_v2.nzo -o .\update_v1_to_v2.nyzd
nyzro.exe patch .\build_v1.nzo .\update_v1_to_v2.nyzd -o .\build_v2_rebuilt.nzo
```

---

## Developer &amp; Game VFS SDK

The **Nyzro SDK** (`nyzro_sdk.dll` on Windows / `libnyzro_sdk.so` on Linux &amp; SteamOS / `libnyzro_sdk.dylib` on macOS) exposes the entire pure-Rust engine over a panic-safe C-ABI with zero external runtime dependencies. Full reference: [`nyzro-ffi/README_SDK.md`](nyzro-ffi/README_SDK.md).

<details>
<summary><b>C++17 &amp; CMake (Unreal Engine / Native Engines)</b> &mdash; click to expand</summary>

```cmake
list(APPEND CMAKE_PREFIX_PATH "${CMAKE_CURRENT_SOURCE_DIR}/Nyzro-SDK-v0.1.1/cmake")
find_package(NyzroSDK REQUIRED)
target_link_libraries(my_game PRIVATE Nyzro::SDK)
```

```cpp
#include "NyzroGameVfs.hpp"

int main() {
    nyzro::NyzroLicense::set_license_key("NYZLIC-1.<payload>.<sig>"); // optional in local evaluation
    auto mount = nyzro::NyzroArchiveMount::mount("game_assets.nzo", "", true, 128);
    auto header = mount.read_range("levels/level01.pak", 0, 4096);
    return 0;
}
```
Starter: [`nyzro-ffi/examples/cpp_vfs_demo.cpp`](nyzro-ffi/examples/cpp_vfs_demo.cpp) &middot; C header: [`nyzro-ffi/include/nyzro_sdk.h`](nyzro-ffi/include/nyzro_sdk.h) &middot; C++ wrapper: [`nyzro-ffi/cpp/NyzroGameVfs.hpp`](nyzro-ffi/cpp/NyzroGameVfs.hpp)

</details>

<details>
<summary><b>C# / .NET (Unity AssetBundle &amp; Godot .NET Streams)</b> &mdash; click to expand</summary>

```csharp
using Nyeo.Nyzro;

NyzroLicense.SetLicenseKey(Environment.GetEnvironmentVariable("NYZRO_SDK_LICENSE_KEY"));
using var mount = NyzroArchiveMount.Mount("assets.nzo", cacheMb: 128);
using var stream = mount.OpenStream("bundles/world_01.bundle");
// Pass `stream` directly into AssetBundle.LoadFromStream(stream) or custom asset decoders.
```
Starter: [`nyzro-ffi/examples/csharp_unity_stream.cs`](nyzro-ffi/examples/csharp_unity_stream.cs) &middot; Bindings: [`nyzro-ffi/csharp/NyzroSdk.cs`](nyzro-ffi/csharp/NyzroSdk.cs)

</details>

<details>
<summary><b>Python (AI/ML Safetensors, Build Pipelines &amp; Binary Delta Updates)</b> &mdash; click to expand</summary>

```python
from nyzro_sdk import NyzroSDK

sdk = NyzroSDK()
with sdk.mount("model_weights.nzo", cache_mb=256) as mount:
    with mount.open_stream("model.safetensors") as stream:
        header_bytes = stream.read(8)

sdk.create_delta_patch("build_v1.nzo", "build_v2.nzo", "update.nyzd")
sdk.apply_delta_patch("build_v1.nzo", "update.nyzd", "build_v2_rebuilt.nzo")
```
Starter: [`nyzro-ffi/examples/python_ml_vfs.py`](nyzro-ffi/examples/python_ml_vfs.py) &middot; Wrapper: [`nyzro-ffi/python/nyzro_sdk.py`](nyzro-ffi/python/nyzro_sdk.py)

</details>

---

## Licensing &amp; Repository Scope

- **Nyzro Studio &amp; CLI ([`LICENSE.md`](LICENSE.md)):** Proprietary EULA by **NYEO Digital — Inh. Nico Eichhorn**, governed by the laws of the Federal Republic of Germany (exclusive venue: Papenburg, Germany). Free for personal non-commercial use of unmodified official binaries (plus 30-day business evaluation). Archives created with Nyzro remain 100% owned by the user.
- **Nyzro Commercial SDK ([`LICENSE_SDK_COMMERCIAL.md`](LICENSE_SDK_COMMERCIAL.md)):** Covers `nyzro_sdk.dll` / `libnyzro_sdk.so`, `nyzro_sdk.lib`, `nyzro_sdk.h`, `NyzroGameVfs.hpp`, `NyzroSdk.cs`, and `nyzro_sdk.py`. Local evaluation runs at full hardware speed with a console notice; commercial redistribution requires an offline Ed25519 commercial license (`NYZLIC-1`, contact `info@nyeo.eu`).
- **Third-Party Compliance ([`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)):** Attribution for all permissive open-source crates (`MIT`, `Apache-2.0`, `BSD`, `Zlib`, `ISC`, `Unlicense`).
- **Public Repository (`https://github.com/NyboTV/Nyzro`):** Publishes documentation, benchmark charts, licenses, update metadata, CMake integration, and official C / C++ / C# / Python SDK headers, bindings, and examples. Contact: **`info@nyeo.eu`** &middot; **<https://nyeo.eu>**.
