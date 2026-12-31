<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/nyzro_banner_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/nyzro_banner_light.svg">
    <img alt="Nyzro — Modern WinRAR and 7-Zip replacement, rebuilt in Rust" src="docs/charts/nyzro_banner_dark.svg" width="860">
  </picture>
</p>

<h2 align="center">The modern WinRAR &amp; 7-Zip replacement, built in Rust.</h2>
<p align="center">Smaller archives, lower RAM, built-in Reed-Solomon self-healing, and zero nag screens — 100% free forever for personal use.</p>

<p align="center">
  <a href="https://github.com/NyboTV/Nyzro/releases/latest">
    <img src="https://img.shields.io/github/v/release/NyboTV/Nyzro?style=for-the-badge&color=2563eb&label=Release" alt="Latest Release">
  </a>
  <a href="https://apps.microsoft.com/detail/9N65F4H9CCSW">
    <img src="https://img.shields.io/badge/Microsoft%20Store-Signed%20%2F%20Win%2011-0078D4?style=for-the-badge&logo=microsoft&logoColor=white" alt="Microsoft Store">
  </a>
  <a href="https://github.com/NyboTV/Nyzro/releases">
    <img src="https://img.shields.io/github/downloads/NyboTV/Nyzro/total?style=for-the-badge&color=16a34a&label=Downloads" alt="Total Downloads">
  </a>
  <a href="https://discord.gg/cNv8P6ecm2">
    <img src="https://img.shields.io/badge/Discord-Community-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Discord">
  </a>
  <a href="https://trello.com/b/2XkGXaHk/nyzro-public-roadmap">
    <img src="https://img.shields.io/badge/Roadmap-Trello-0052CC?style=for-the-badge&logo=trello&logoColor=white" alt="Public Roadmap">
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Windows%20%7C%20Linux%20%7C%20macOS%20%7C%20Android-native%20Rust-B7410E?style=flat-square&logo=rust&logoColor=white" alt="Platforms">
  <img src="https://img.shields.io/badge/no%20Electron-zero%20nags-6E5494?style=flat-square" alt="No Electron, zero nags">
  <img src="https://img.shields.io/badge/SHA--256%20%2B%20Reed--Solomon-self--healing-15803d?style=flat-square" alt="Self-healing archives">
  <a href="#license">
    <img src="https://img.shields.io/badge/license-Free%20Personal%20%2F%20Commercial%20SDK-555?style=flat-square" alt="License">
  </a>
</p>

<p align="center">
  <a href="#download--install"><b>Download</b></a> ·
  <a href="#benchmarks-v041">Benchmarks</a> ·
  <a href="#everyday-archiver">Features</a> ·
  <a href="#powered-by-the-same-engine">Engine &amp; SDK</a> ·
  <a href="#documentation">Docs</a> ·
  <a href="#license">License</a>
</p>

<p align="center"><img src="docs/charts/nyzro_studio_preview.png" alt="Nyzro Studio desktop archiver and file manager" width="100%"></p>
<p align="center"><sub><b>Nyzro Studio</b> — native Rust file manager &amp; archiver (no Electron, 12 languages, Dark/Light/Auto, Explorer menus)</sub></p>

<p align="center"><img src="docs/charts/nyzro_self_healing_demo.gif" alt="Built-in Reed-Solomon self-healing archive recovery demo" width="840"></p>
<p align="center"><sub><b>Real verified test (`v0.4.1`):</b> 64 KiB overwritten mid-archive in a 46.32 MiB Silesia `.nzo` (3% parity) → <b>2 shards healed in 5.20 s, 100% SHA-256 bit-exact</b>.</sub></p>

---

## Benchmarks (`v0.4.1`)

Same machine (`i7-13700F`, `RTX 4060`, `31.8 GiB` RAM, NVMe SSD, Windows 11) against **`7-Zip 26.06`**, **`WinRAR 7.23`**, and **`Zstd 1.6.0`**. Every Nyzro run includes full 2x **SHA-256 verify-on-write** (`--verify full`).

<p align="center"><img src="docs/charts/benchmark_v041_comparison.svg" alt="Nyzro v0.4.1 Benchmarks — Default vs. Calibrated against 7-Zip 26.06, WinRAR 7.23, and Zstd 1.6.0" width="100%"></p>

- **Default (blue, `--no-calibration`):** Gentle universal thread caps (`40/50/60%` for `fast`/`smart`/`ultra` — e.g. `10/12/14` on 24T, `6/8/10` on 16T, `3/4/5` on 8T) safe on any PC with zero setup.
- **Calibrated (green, `nyzro calibrate --save`):** Unlocks your machine's optimal buffer (`128 MiB`), higher compute threads (`12/18/20` on 24T), and skips slower GPU offloads — cutting `Silesia ultra` **`29.17 s → 20.24 s` (`1.44x`)**, `.dds smart` **`47.32 s → 36.14 s` (`1.31x`)**, and `.pck smart` by **`-15.89 MiB`**.
- **220.96 GiB Workspace *(`v0.3.0` ref run)*:** `nyzro smart` **`59.43 GiB`** (`1h 23m`, `~2.2 GiB` unpack RAM) vs. `7-Zip -mx5` `71.81 GiB` (`2h 13m`, `6.38 GiB` unpack RAM) vs. `WinRAR -m3` `80.16 GiB` (`53m 45s`).

<sub>**Honest trade-offs:** `Zstd -3` is fastest to pack (`0.29–5.66 s`) and unpack (`0.22–9.86 s`) with larger archives. `WinRAR -m3` packs tighter than `nyzro fast` on Silesia (`51.71` vs. `56.43 MiB`), while `nyzro fast` dominates the `21k`-file App/Node folder (`5.87–6.27 s` vs. `31.60 s`) and `.dds` textures (`4.07 s` vs. `11.59 s` `-m3` / `26.98 s` `-m5 -s`). `7-Zip -mx5` edges `.pck` size by `0.14%` (`calibrated`). Full tables including **single-binary** and **4-vCPU Linux VPS** benchmarks: **[docs/BENCHMARKS.md](docs/BENCHMARKS.md)**.</sub>

---

## Everyday Archiver

Everything you expect from WinRAR or 7-Zip — without 1990s dialogs, trial popups, or external `.par2` tools:

| Feature | What You Get |
|---|---|
| **All Common Formats** | Opens and extracts `.zip`, `.rar` (RAR4/5), `.7z`, `.tar*`, `.gz`, `.zst`, `.xz`, `.bz2`, and `.nzo` — plus 1-click conversion to `.nzo`. |
| **Smaller & Lower RAM** | Content-aware preconditioning (executables, DirectX `.dds` textures, images, structured data) + FastCDC deduplication. `v0.4.1` cuts small-bucket peak RAM up to `51x` (`5,028 MB → 98.4 MB`). |
| **Self-Healing by Default** | Built-in **Reed-Solomon parity** (`3%` default in Studio, `0–50%` configurable) + mandatory **SHA-256 verify-on-write** repairs bit-rot and bad sectors automatically. |
| **Strong Encryption** | Optional **AES-256-GCM + Argon2id** encryption with optional encrypted filenames and keyfile / 2FA support. |
| **Archive Virus Scanner** | Scans `.nzo` (even encrypted) and `.zip`/`.rar`/`.7z` for malware and spoofed double-extensions via Windows AMSI / Defender **before** extraction. |
| **Multi-Volume & Targets** | Stream-split archives directly to `.nzo.001` or target presets (`discord`, `email`, `whatsapp`, custom sizes) with zero temp files. |
| **Fast Desktop UX** | Native Windows 10/11 Explorer context menus, 2-pane Studio explorer, detached progress windows, 12 languages, Dark/Light/Auto themes, and Game Mode auto-throttle. |
| **100% Free Personal Use** | No account, no license key, no nag screens, and no ads — forever. |

---

## Powered by the Same Engine

Beyond everyday zipping and unzipping, Nyzro ships specialized tools built on the exact same Rust compression core:

- **Virtual Drive (Mount `.nzo` Live):** Mount archives as Windows drive letters or NTFS folders (optional Dokany 2 driver) — read or write encrypted vaults without extracting to disk, with USB-collision protection.
- **NTFS Drive Optimizer:** Transparently shrink installed folders and games in-place via Windows `wof.sys` (`XPRESS8K` / `XPRESS16K` / `LZX`, e.g. `17 GB → 8.8 GB`) with SSD Guard, automatic exclusions, and 1-click lossless rollback.
- **Zero-Disk Game VFS & `.nyzd` Delta Patches (SDK):** Mount `.nzo` bundles straight from memory in **`< 1 ms`** (`1,000+ MiB/s` cached reads, **0 dropped 120-FPS frames**), plus serverless binary delta patches up to **`99.99%` smaller** (e.g. `960 MiB → 66.3 KiB`, `3.25 GiB → 11.31 MiB`). Bindings for Unity, Godot 4, Unreal 5, Ren'Py, GameMaker, LÖVE, C/C++, C#, Python, Node.js, Rust, Go, Android, and iOS.
- **AI Model Shrinker (`nyzro-ml`):** Lossless `BF16` / `FP16` / `FP32` compression for `.safetensors`, `.gguf`, and `.onnx` (e.g. `Qwen2.5-1.5B` `-30.08%`, `SD-VAE` `-65.45%`) with direct Vulkan GPU streaming.
- **7-Zip, NanaZip & Total Commander Plugins:** Native 64-bit read-only plugins (`Formats/nyzro.dll`, `nyzro.wcx64`) plus a royalty-free standalone unpacker (`nyzro-unpack`) so your archives are never locked in.

---

## Download & Install

| Platform | Install |
|---|---|
| **Windows x64 *(Recommended)*** | **[Microsoft Store (Nyzro)](https://apps.microsoft.com/detail/9N65F4H9CCSW)** — Microsoft-signed, **zero SmartScreen prompt**, automatic updates. |
| **Windows x64 *(Direct / Portable)*** | **[GitHub Releases](https://github.com/NyboTV/Nyzro/releases/latest)** — Smart Installer (`Nyzro-Setup-x64.exe`), Portable `.zip` (`NyzroStudio.exe` + `nyzro.exe`), or `.msix`. |
| **Windows x64 *(Scoop)*** | `scoop bucket add nyeo https://github.com/NyboTV/scoop-nyeo && scoop install nyeo/nyzro` |
| **Windows x64 *(WinGet)*** | Package PR submitted (`Nyeo.Nyzro`) — awaiting upstream merge to `microsoft/winget-pkgs`. |
| **Linux x64 & macOS *(Apple Silicon)*** | `curl -fsSL https://raw.githubusercontent.com/NyboTV/Nyzro/main/scripts/install.sh \| sh` *(SHA-256 verified)* |
| **SDK Packages** | `npm install @nyeo/nyzro-sdk` · PyPI `nyzro-sdk` · NuGet `Nyeo.Nyzro.Sdk` · crates.io `nyzro-sdk` |

> [!NOTE]
> **SmartScreen notice for direct `.exe` downloads.** The [Microsoft Store build](https://apps.microsoft.com/detail/9N65F4H9CCSW) is Microsoft-signed with zero warnings. Direct `.exe` installers from GitHub Releases are not yet Authenticode-signed (EV / Azure Trusted Signing pending), so Windows SmartScreen may show *"Unknown publisher"* on first launch. Always download from official GitHub Releases, check `SHA256SUMS.txt` (`Get-FileHash .\Nyzro-Setup-*-x64.exe -Algorithm SHA256`), and review the VirusTotal scan link attached to the release.

**1-line CLI example:**

```bash
nyzro pack -p smart my_folder -o archive.nzo
```

*(Profiles: `fast`, `smart` / `optimal`, `ultra` / `max`, `game-vfs`.)*

---

## Documentation

[Desktop Studio, Setup & CLI](docs/DESKTOP_AND_CLI.md) · [Verified Benchmarks (`v0.4.1`)](docs/BENCHMARKS.md) · [Game VFS & SDK Guide](docs/SDK_AND_VFS.md) · [Serverless `.nyzd` Delta Patching](docs/DELTA_PATCHING.md) · [7-Zip & TC Plugins](nyzro-plugins/README.md) · [Standalone Unpacker](nyzro-unpack/README_UNPACK.md) · [SDK Reference](nyzro-ffi/README_SDK.md)

---

## License

- **Nyzro Studio & CLI:** Free forever for personal, non-commercial use. Commercial/business use includes a 30-day evaluation, then €29/seat (€199 for 10 seats).
- **Game VFS & Delta SDK:** Free 30-day evaluation; free to ship under €50k annual revenue/funding (with credit). Commercial tiers start at €390/title, zero royalties.
- **Standalone Unpacker (`nyzro-unpack`):** Royalty-free, including commercial use (extract, verify, and repair).

Legal: [LICENSE.md](LICENSE.md) · [LICENSE_SDK_COMMERCIAL.md](LICENSE_SDK_COMMERCIAL.md) · [nyzro-unpack/LICENSE_UNPACK.md](nyzro-unpack/LICENSE_UNPACK.md) · [PRIVACY.md](PRIVACY.md) · [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)

Feedback, bugs, or commercial keys: [GitHub Issues](https://github.com/NyboTV/Nyzro/issues) · [Discord](https://discord.gg/cNv8P6ecm2) · [info@nyeo.eu](mailto:info@nyeo.eu) · © 2026 Nyeo, Papenburg, Germany
