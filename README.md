# Nyzro (`v0.1.0`) — High-Ratio Lossless Archiver & Zero-Disk Game VFS SDK

> **Copyright (c) 2026 NYEO Digital — Inh. Nico Eichhorn. All Rights Reserved.**  
> **Website:** <https://nyeo.eu> · **Contact & Commercial Licensing:** `info@nyeo.eu`  
> **Archive Formats:** `.nzo` (plus backward read support for `.nyz` and `.vtx`) & `.nyzd` binary delta patches  
> **Core Guarantee:** **100% bit-exact lossless compression** (`verify-on-write` stream validation + full SHA-256 verification on unpack and `verify`)

---

## Overview

**Nyzro** is a pure-Rust lossless archiver, desktop utility (**Nyzro Studio**, `NyzroStudio.exe`), CLI tool (`nyzro.exe`), Windows 11 Explorer shell extension (`nyzro_shell_ext.dll`), and embeddable **Zero-Disk Virtual File System SDK** (`nyzro_sdk.dll` / `libnyzro_sdk.so`).

Rather than forcing binaries, JSON logs, uncompressed audio, images, and AI model weights through one monolithic compressor, Nyzro inspects content structure up front, applies reversible domain-specific preconditioning, deduplicates chunks across files, groups compatible streams into isolated solid buckets, and selects the strongest multi-threaded coder per bucket — while keeping GUI, CLI, and SDK running on the exact same core engine.

- **Pure Rust & Zero Copyleft:** Built end-to-end with permissive dependencies (`MIT`, `Apache-2.0`, `BSD`, `Zlib`, `ISC`, `Unlicense`) — zero GPL/LGPL/AGPL dependencies (`eframe`/`egui` native desktop UI).
- **1 KB to Multi-TB Out-of-Core Streaming:** Scales down to `--max-ram-mb 96`..`256` for low-spec systems and VMs, or scales up to `1024 MiB` windows and many-core servers.
- **Multi-Format Foreign Unpacking & Direct In-Memory Conversion:** Extracts and directly converts `.7z` (LZMA2, BCJ2, PPMd, BZip2, Solid), `.zip`, `.rar`, `.tar*`, `.gz`, `.zst`, `.xz`, and `.bz2` into `.nzo` without temporary disk bloat.
- **Zero-Disk Game VFS & Binary Delta Patching SDK:** Mount `.nzo` archives directly in RAM (`< 7 ms`), stream byte ranges across worker threads (`1.40 GB/s` warm read on Silesia), and distribute minimal `.nyzd` launcher updates via official C, C++17, C#, and Python bindings.

---

## Architecture: How Nyzro Is Built

![Nyzro Architecture Pipeline](docs/charts/architecture_pipeline.svg)

Nyzro is structured as modular pure-Rust crates sharing one core compression and container pipeline:

1. **Bounded Streaming Ingest:** Large files and foreign archives stream through bounded memory windows (`--window-mb` and `--max-ram-mb`) so Nyzro can pack and convert multi-gigabyte workloads without loading entire source archives into RAM or staging temporary copies to `%TEMP%`.
2. **Content Classification & Bit-Exact Preconditioning:** Before entropy coding, Nyzro identifies structural patterns across media, documents, containers, executables (`PE`/`ELF`/`Mach-O`/`WASM`), tabular datasets, binary logs, and AI/ML model weights (`Safetensors`/`GGUF`/`ONNX`). Reversible transforms normalize layout redundancy (such as channel/byte-plane separation, container stream unrolling, and lossless JPEG recompression via Lepton) while preserving bit-for-bit SHA-256 identity on reverse. Optional GPU compute (`wgpu` Vulkan/DX12) accelerates entropy and byte-plane analysis on wide buffers with exact CPU SIMD parity.
3. **Content-Defined Chunking (CDC) & Deduplication:** Rolling-hash chunk boundaries eliminate cross-file duplicate data blocks regardless of byte offsets, while similarity clustering orders small files so related blocks share solid dictionaries.
4. **Isolated Multi-Bucket Solid Compression:** Compatible payloads are routed into 12 semantic solid buckets so compressed archives, text logs, executables, and tensor planes never dilute each other's compression context. Backed by multi-threaded LZMA2, Zstd (including long-distance matching), Brotli, and 4-way SIMD Order-1 Context rANS, async compression keeps CPU cores saturated during both pack and convert workloads.
5. **Verified `NYZ2` / `NYZM` Container:** Every archive carries a compact 64-byte header (`NYZ2`), a Zstd-compressed binary manifest (`NYZM`), optional AES-256-GCM encryption + Argon2id key derivation (`--encrypt-headers`), optional Reed-Solomon forward error correction (`--recovery-percent`), verify-on-write stream checksums, and atomic temp-to-target rename guarantees.

---

## Real-World Benchmarks

> **Test Machine:** `Intel Core i7-13700F` (`16` cores / `24` logical threads) · `31.8 GiB` RAM · `NVIDIA GeForce RTX 4060` · Windows 11 x64 (`Nyzro v0.1.0` Release build, `SHA-256` bit-exact verified on every run).

### 1. Silesia Corpus (`202.12 MiB` / `211,938,580` Bytes, 12 Standard Files)

![Silesia Corpus Compression Benchmark](docs/charts/benchmark_silesia_size.svg)

| Compressor / Profile | Archive Size | Ratio | Space Saved | Pack Time | Unpack Speed | SHA-256 Verify Speed | Verified |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| **Nyzro Ultra (`-p ultra`)** | **45.42 MiB** (`47,631,073 B`) | **22.47%** | **77.53%** | 52.54 s | 78.9 MB/s | 84.1 MB/s | Yes |
| **Nyzro Smart (`-p smart`)** | **46.35 MiB** (`48,604,360 B`) | **22.93%** | **77.07%** | 30.50 s | 91.1 MB/s | 95.1 MB/s | Yes |
| **Nyzro Smart (`--max-ram-mb 256`)** | 46.53 MiB (`48,788,792 B`) | 23.02% | 76.98% | 66.74 s | — | 105.0 MB/s | Yes |
| **7z (LZMA2 preset 5 MT)** | 47.81 MiB (`50,128,728 B`) | 23.65% | 76.35% | 48.26 s | — | — | Yes |
| **Nyzro Game VFS (`-p game-vfs`)** | 56.05 MiB (`58,772,490 B`) | 27.73% | 72.27% | 4.55 s | 205.9 MB/s | 260.7 MB/s | Yes |
| **Nyzro Turbo GPU (`-p turbo-gpu`)** | 61.39 MiB (`64,377,287 B`) | 30.38% | 69.62% | **1.84 s** | **257.1 MB/s** | **307.2 MB/s** | Yes |
| **ZIP (`Deflate Level 9`)** | 64.51 MiB (`67,644,255 B`) | 31.92% | 68.08% | 14.02 s | — | — | Yes |

- **Silesia `.7z` ➔ `.nzo` direct convert (`-p smart`):** Converts `50,128,728 B` (`.7z`) to **`48,604,940 B` (`.nzo`)** in `29.41 s` with zero intermediate disk extraction (`all_valid = true`).
- Compared to `7z (LZMA2 p5 MT)`, **Nyzro Smart** is **37% faster to pack** while producing a **3.0% smaller archive**; **Nyzro Ultra** cuts archive size by **5.0%** vs `7z` and **29.6%** vs `ZIP Deflate`.

### 2. Multi-Domain 93-File Corpus vs WinRAR RAR5

![93-File Multi-Domain Corpus vs WinRAR RAR5](docs/charts/benchmark_categories_winrar.svg)

Across 93 real-world files spanning logs, documents, databases, images/audio, AI model weights (`.safetensors`, `.gguf`, `.onnx`, `.npy`, `.npz`), executables, and compressed archives (`1,817,189 B` total):

| Engine / Profile | Archive Size | Space Saved | vs WinRAR Best (`-m5 -s`) | Verified |
| --- | ---: | ---: | ---: | :---: |
| **Nyzro Ultra (`-p ultra`)** | **465,227 B** | **74.40%** | **-13.44% smaller** | Yes |
| **Nyzro Smart (`-p smart`)** | 469,302 B | 74.17% | **-12.69% smaller** | Yes |
| **Nyzro Game VFS (`-p game-vfs`)** | 519,552 B | 71.41% | **-3.34% smaller** | Yes |
| **WinRAR RAR5 Best (`-m5 -s`)** | 537,487 B | 70.42% | Baseline | Yes |
| **Nyzro Turbo GPU (`-p turbo-gpu`)** | 537,588 B | 70.42% | Parity (`+0.02%`) | Yes |
| **WinRAR RAR5 Standard (`-m3`)** | 563,894 B | 68.97% | +4.91% larger | Yes |

> Per-category highlights (**Nyzro Ultra** vs **WinRAR RAR5 Best**): **Logs `-40.4%`** · **Docs `-28.6%`** · **Media `-22.1%`** · **Edge Cases `-16.9%`** · **Databases `-14.9%`** · **AI/ML Tensors `-13.8%`** · **Audio `-5.3%`** · **Executables `-2.1%`**.

### 3. Large Mixed Corpus (`1.30 GiB`) `.7z` ➔ `.nzo` Convert & RAM-Capped Scaling

Tested on a mixed `1,389,649,558 B` (`1.30 GiB`) workload combining the Silesia corpus, native PE executables/DLLs, unique JSONL telemetry logs, and structured binary assets:

| Conversion Run | Source `.7z` Size | Output `.nzo` Size | Size Delta vs `.7z` | Total Saved vs Raw | Verify Speed | Verified |
| --- | ---: | ---: | ---: | ---: | ---: | :---: |
| **Nyzro Smart (Auto RAM)** | 226.82 MiB (`237,836,321 B`) | **206.41 MiB** (`216,438,823 B`) | **-9.0% (-20.41 MiB)** | **84.42%** | 113.6 MB/s | Yes |
| **Nyzro Smart (`--max-ram-mb 1024`)** | 226.82 MiB (`237,836,321 B`) | **211.52 MiB** (`221,797,323 B`) | **-6.7% (-15.30 MiB)** | **84.04%** | 112.3 MB/s | Yes |

### 4. Zero-Disk Game VFS SDK & Decode Throughput

![Zero-Disk Game VFS & Throughput Benchmark](docs/charts/game_vfs_and_ram_scaling.svg)

Measured with `nyzro_sdk.dll` via [`nyzro_sdk.py`](nyzro-ffi/python/nyzro_sdk.py) on `silesia_game-vfs.nzo`:
- **Mount Latency:** **`6.07 ms`**
- **Cold Single-Thread Full Read (`read_into`):** **`224.8 MB/s`** (`899.0 ms` across all `202.12 MiB`)
- **Warm 8-Thread Concurrent Stream (`read_range`):** **`1,404.1 MB/s`** (`1.40 GB/s`, reading `1,616.9 MiB` in `1.15 s` with zero disk writes)

---

## Why Nyzro? (Comparison)

| Capability | Nyzro (`v0.1.0`) | 7-Zip (`.7z`) | WinRAR (`.rar`) | Standard `.zip` |
| --- | :---: | :---: | :---: | :---: |
| **Domain Preconditioning (Images, Audio, ML, Logs, Bins)** | **Yes (Bit-Exact)** | Partial (BCJ) | Partial (Filters) | No |
| **Cross-File Content-Defined Deduplication (CDC)** | **Yes** | Solid window only | Solid window only | No |
| **Zero-Disk Multi-Threaded Game VFS SDK (`C/C++/C#/Python`)** | **Yes (`1.40 GB/s`)** | No | No | Read-only wrappers |
| **Native Binary Launcher Delta Patches (`.nyzd`)** | **Yes** | No | No | No |
| **Direct Foreign Archive Convert (`convert` without `%TEMP%`)** | **Yes** | Manual unpack/repack | Manual convert | No |
| **Built-In Verify-on-Write + SHA-256 Manifest + Reed-Solomon FEC** | **Yes** | CRC32 | BLAKE2sp + RR | CRC32 |
| **Native Pure-Rust Desktop Studio + Win11 Context Menu** | **Yes (12 Languages)** | Legacy Win32 UI | Closed Shareware | OS Built-in |
| **Bounded Low-RAM Out-of-Core Streaming (`--max-ram-mb`)** | **Yes (`>= 64 MiB`)** | Dict RAM constrained | Dict RAM constrained | Streaming deflate |

---

## Developer SDK & Zero-Disk Game VFS

The **Nyzro SDK** (`nyzro_sdk.dll` on Windows / `libnyzro_sdk.so` on Linux & SteamOS / `libnyzro_sdk.dylib` on macOS) exposes the full `nyzro-core` engine over a panic-safe C-ABI with zero external runtime dependencies. Full API details are in [`nyzro-ffi/README_SDK.md`](nyzro-ffi/README_SDK.md).

### Key Capabilities
- **Mount Once, Stream Anywhere:** `NyzroArchiveMount` parses the `NYZM` directory index once (`~6 ms`) and serves concurrent `read_range` / `open_stream` calls from any thread via single-flight block decoding and a bounded LRU stream cache.
- **`GameVfs` Fast-Seek Profile (`-p game-vfs`):** Uses compact `2 MiB` micro-solid streams with folder locality and ultra-fast `Zstd` / 4-way SIMD `Order-1 rANS` codecs so random asset reads stay responsive without unpacking an entire multi-GB archive.
- **Launcher Binary Delta Patching (`.nyzd`):** `create_delta_patch` compares SHA-256 content chunks between `build_v1.nzo` and `build_v2.nzo`, stores only changed chunks/deltas, and `apply_delta_patch` reconstructs `build_v2.nzo` atomically with full target SHA-256 verification.
- **In-Memory Buffer Codec (`NYZB`):** Compress/decompress tensors or custom packets directly in RAM using `NyzroBufferCodec`.

### Language Quick Starts

<details>
<summary><b>C++17 &amp; CMake (Unreal Engine / Custom Native Engines)</b> — click to expand</summary>

```cmake
list(APPEND CMAKE_PREFIX_PATH "${CMAKE_CURRENT_SOURCE_DIR}/Nyzro-SDK-v0.1.0/cmake")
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
Full starter: [`nyzro-ffi/examples/cpp_vfs_demo.cpp`](nyzro-ffi/examples/cpp_vfs_demo.cpp) · C header: [`nyzro-ffi/include/nyzro_sdk.h`](nyzro-ffi/include/nyzro_sdk.h) · C++ wrapper: [`nyzro-ffi/cpp/NyzroGameVfs.hpp`](nyzro-ffi/cpp/NyzroGameVfs.hpp)

</details>

<details>
<summary><b>C# / .NET (Unity AssetBundle &amp; Godot .NET Streams)</b> — click to expand</summary>

Drop `nyzro_sdk.dll` into `Plugins/x86_64/` (Unity) or next to your `.exe`, include [`NyzroSdk.cs`](nyzro-ffi/csharp/NyzroSdk.cs), and stream straight via `System.IO.Stream`:

```csharp
using Nyeo.Nyzro;

NyzroLicense.SetLicenseKey(Environment.GetEnvironmentVariable("NYZRO_SDK_LICENSE_KEY"));
using var mount = NyzroArchiveMount.Mount("assets.nzo", cacheMb: 128);
using var stream = mount.OpenStream("bundles/world_01.bundle");
// Pass `stream` directly into AssetBundle.LoadFromStream(stream) or your asset loader.
```
Full starter: [`nyzro-ffi/examples/csharp_unity_stream.cs`](nyzro-ffi/examples/csharp_unity_stream.cs)

</details>

<details>
<summary><b>Python (AI/ML Safetensors, Build Pipelines &amp; Binary Delta Updates)</b> — click to expand</summary>

```python
from nyzro_sdk import NyzroSDK

sdk = NyzroSDK()
with sdk.mount("model_weights.nzo", cache_mb=256) as mount:
    with mount.open_stream("model.safetensors") as stream:
        header_bytes = stream.read(8)

# Generate and apply a binary delta update (.nyzd)
sdk.create_delta_patch("build_v1.nzo", "build_v2.nzo", "update.nyzd")
sdk.apply_delta_patch("build_v1.nzo", "update.nyzd", "build_v2_rebuilt.nzo")
```
Full starter: [`nyzro-ffi/examples/python_ml_vfs.py`](nyzro-ffi/examples/python_ml_vfs.py) · Module: [`nyzro-ffi/python/nyzro_sdk.py`](nyzro-ffi/python/nyzro_sdk.py)

</details>

---

## CLI Quick Reference (`nyzro.exe`)

```powershell
# Pack with balanced lossless compression & automatic resource scaling
nyzro.exe pack .\my_folder -o .\archive.nzo -p smart

# Maximum compression with server-grade 256 MiB window & recovery parity
nyzro.exe pack .\my_folder -o .\compact.nzo -p ultra --window-mb 256 --recovery-percent 5

# Convert .7z / .zip / .rar / .tar.* directly into .nzo without %TEMP% staging
nyzro.exe convert .\legacy_backup.7z -o .\backup.nzo -p smart

# Pack game assets for low-latency Zero-Disk Game VFS streaming
nyzro.exe pack .\GameAssets -o .\assets.nzo -p game-vfs

# Verify 100% SHA-256 integrity without writing files to disk
nyzro.exe verify .\archive.nzo

# Unpack with full SHA-256 verification
nyzro.exe unpack .\archive.nzo -o .\restored

# Create & apply a binary launcher delta patch (.nyzd)
nyzro.exe diff .\build_v1.nzo .\build_v2.nzo -o .\update_v1_to_v2.nyzd
nyzro.exe patch .\build_v1.nzo .\update_v1_to_v2.nyzd -o .\build_v2_rebuilt.nzo
```

---

## Licensing & Public Repository Scope

- **Nyzro Studio & CLI ([`LICENSE.md`](LICENSE.md)):** Proprietary EULA governed by the laws of the Federal Republic of Germany (exclusive venue: Papenburg, Germany). Free for personal non-commercial use of unmodified official binaries (plus 30-day business evaluation). Archives created with Nyzro remain 100% owned by the user.
- **Nyzro Commercial SDK ([`LICENSE_SDK_COMMERCIAL.md`](LICENSE_SDK_COMMERCIAL.md)):** Covers `nyzro_sdk.dll` / `libnyzro_sdk.so`, `nyzro_sdk.lib`, `nyzro_sdk.h`, `NyzroGameVfs.hpp`, `NyzroSdk.cs`, and `nyzro_sdk.py`. Local evaluation runs at full hardware speed with a console notice; commercial redistribution requires an offline Ed25519-signed commercial license (`NYZLIC-1`, contact `info@nyeo.eu`).
- **Third-Party Compliance ([`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)):** Complete attribution for all permissive open-source crates.
- **Public Repository (`https://github.com/NyboTV/Nyzro`):** Publishes documentation, benchmark charts, licenses, update metadata, CMake integration, and official C / C++ / C# / Python SDK headers, bindings, and examples. Pre-built Windows x64 installers (`Nyzro-Setup-0.1.0-x64.exe`), portable bundles, and SDK releases are published under GitHub Releases.
