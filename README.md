# Nyzro (`v0.1.0`) — High-Ratio Lossless Archiver & Zero-Disk Game VFS SDK

> **Copyright (c) 2026 NYEO Digital — Inh. Nico Eichhorn. All Rights Reserved.**  
> **Website:** `https://nyeo.eu` · **Contact:** `info@nyeo.eu`  
> **Format:** `.nyz` (`NYZ2` 64-byte header + `NYZM` streaming binary manifest + optional AES-256-GCM / Argon2id + Reed-Solomon FEC + SHA-256 verification) & `.nyzd` (`NYZD` binary launcher delta patches)  
> **Core Invariant:** **100% bit-exact lossless compression (`0` bits lost, verify-on-encode + full SHA-256 verification on unpack).**

---

## 1. Highlights (`v0.1.0`)

- **Native Windows Desktop Studio (`NyzroStudio.exe`):** Pure Rust desktop interface (`eframe` / `egui`) with instant startup, combined Windows + Archive Explorer (`Simple Mode` default + `Advanced Mode` telemetry/inspector), 12 world languages (`en, de, es, fr, it, pt, nl, pl, tr, sv, cs, ru`), Windows 11 top-level `IExplorerCommand` context menu (`nyzro_shell_ext.dll`), auto-closing mini progress dialog with expandable live pipeline graph & lossless live resource sliders (`LiveResourceControls`).
- **Out-of-Core Streaming From `1 KB` to `Multi-TB+`:** Runs comfortably under a `< 96 MiB` RAM cap on low-memory PCs (`8 MiB` streaming window) while scaling up to `1024 MiB` windows, `256+` threads, and server RAM budgets without a `512 MiB` manifest limit.
- **High-Ratio Domain Preconditioners + `Order-1 Context-rANS + RLE0`:** Lossless preconditioning (`Lepton` JPEG, `VPNG`, `VWAV`/`VAIF` LPC + ZigZag + Float32-ordered, `VY4M`/`VAVI`, `VMP3`, `VDDS`, `VZIP`/`VGZP`, `VREG` hybrid multi-region router, AI/ML safetensors/GGUF/ONNX planes, `BCJ`) combined with `Zstd`, `LZMA2`, `Brotli`, and 4-way interleaved `Order-1 rANS`.
- **Foreign Archive Unpacking:** Native multi-format extraction (`.zip`, `.rar` via `unrar-rs`, `.7z` incl. PPMd/LZMA2/BZip2/BCJ2/Solid, `.tar*`, `.gz`, `.zst`, `.xz`, `.bz2`).
- **Developer SDK & Zero-Disk Game VFS (`nyzro_sdk.dll` / `libnyzro_sdk.so`):**
  - Exact 1:1 shared core engine across GUI, CLI, and SDK.
  - Lock-free multi-thread `seek_read`/`read_at` VFS + `GameVfs` `2 MiB` micro-solid profile + `nyzro_vfs_read_range` partial streaming for `60–240 FPS` open-world games and AI/ML weights.
  - Native binary `.nyzd` delta-patching (`create_delta_patch` / `apply_delta_patch`).
  - Official C (`nyzro_sdk.h`), C++17 (`NyzroGameVfs.hpp`), C# (`NyzroSdk.cs` incl. `NyzroEntryStream`), and Python (`nyzro_sdk.py` incl. `io.RawIOBase` `open_stream()`) bindings.

---

## 2. Licensing (Proprietary — Zero-Copyleft)

- **Nyzro Studio & CLI (`LICENSE.md`):** Proprietary EULA governed by the laws of the Federal Republic of Germany (exclusive venue: Papenburg, Germany). Free for personal non-commercial use of unmodified official binaries (plus 30-day business evaluation). User-created `.nyz` archives remain 100% owned by the user. Redistribution, mirroring, modification, or reverse engineering outside mandatory statutory exceptions (e.g., Sec. 69e UrhG / EU Directive 2009/24/EC) is prohibited.
- **Nyzro Commercial SDK (`LICENSE_SDK_COMMERCIAL.md`):** Covers `nyzro_sdk.dll` / `libnyzro_sdk.so`, `nyzro_sdk.lib`, `nyzro_sdk.h`, `NyzroGameVfs.hpp`, `NyzroSdk.cs`, and `nyzro_sdk.py`. Local evaluation runs with full performance and displays an evaluation banner; shipping or production deployment requires an offline-signed commercial license (`NYZLIC-1`, contact `info@nyeo.eu`).
- **Third-Party Compliance (`THIRD_PARTY_NOTICES.md`):** Permissive dependency tree (`MIT`, `MIT-0`, `Apache-2.0`, `BSD-2/3-Clause`, `Zlib`, `ISC`, `CC0-1.0`, `BZIP2-1.0.6`, `Unlicense`, `0BSD`, `Unicode-3.0`) with zero GPL/LGPL/AGPL dependencies (`eframe`/`egui` native desktop UI).
- **Licensor:** **NYEO Digital — Inh. Nico Eichhorn**, Umländerwiek links 61, 26871 Papenburg, Germany · `info@nyeo.eu`

---

## 3. Quick CLI Usage (`nyzro.exe`)

```powershell
# Pack with balanced lossless compression & default resource auto-tuning
nyzro.exe pack .\my_folder -o .\archive.nyz -p smart

# Maximum compression with server-grade 256 MiB window
nyzro.exe pack .\my_folder -o .\compact.nyz -p ultra --window-mb 256

# Pack game assets for >1.5 GB/s lock-free Game VFS streaming
nyzro.exe pack .\GameAssets -o .\assets.nyz -p game-vfs

# Verify 100% SHA-256 archive integrity without writing to disk
nyzro.exe verify .\archive.nyz

# Unpack with full SHA-256 verification
nyzro.exe unpack .\archive.nyz -o .\restored

# Generate & apply a binary launcher delta patch (.nyzd)
nyzro.exe diff .\build_v1.nyz .\build_v2.nyz -o .\update_v1_to_v2.nyzd
nyzro.exe patch .\build_v1.nyz .\update_v1_to_v2.nyzd -o .\build_v2_rebuilt.nyz
```

---

## 4. Public Repository Scope

This public repository (`https://github.com/NyboTV/Nyzro`) provides documentation, licenses, update metadata, CMake integration, and official C / C++ / C# / Python SDK headers, bindings, and examples. Compiled binary installers, portable archives, and the Windows/Linux SDK package are distributed via GitHub Releases.
