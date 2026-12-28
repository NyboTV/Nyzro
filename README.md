<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/nyzro_banner_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/nyzro_banner_light.svg">
    <img alt="Nyzro — Modern compression, rebuilt in Rust" src="docs/charts/nyzro_banner_dark.svg" width="860">
  </picture>
</p>

<h2 align="center">Your archives, minus the dead weight.</h2>
<p align="center">A native Rust archiver, file manager, and Zero-Disk Game VFS — engineered for real binaries, textures, and everyday folders.</p>

<p align="center">
  <a href="https://github.com/NyboTV/Nyzro/releases/latest">
    <img src="https://img.shields.io/github/v/release/NyboTV/Nyzro?style=for-the-badge&color=2563eb&label=Release" alt="Latest Release">
  </a>
  <a href="https://github.com/NyboTV/Nyzro/releases">
    <img src="https://img.shields.io/github/downloads/NyboTV/Nyzro/total?style=for-the-badge&color=16a34a&label=Downloads" alt="Total Downloads">
  </a>
  <a href="https://apps.microsoft.com/detail/9N65F4H9CCSW">
    <img src="https://img.shields.io/badge/Microsoft%20Store-Windows%2011-0078D4?style=for-the-badge&logo=microsoft&logoColor=white" alt="Microsoft Store">
  </a>
  <a href="https://www.npmjs.com/package/@nyeo/nyzro-sdk">
    <img src="https://img.shields.io/npm/v/@nyeo/nyzro-sdk?style=for-the-badge&color=cb3837&logo=npm&logoColor=white&label=npm%20SDK" alt="npm @nyeo/nyzro-sdk">
  </a>
  <a href="https://discord.gg/cNv8P6ecm2">
    <img src="https://img.shields.io/badge/Discord-Community-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Nyeo Discord">
  </a>
  <a href="https://trello.com/b/2XkGXaHk/nyzro-public-roadmap">
    <img src="https://img.shields.io/badge/Roadmap-Trello-0052CC?style=for-the-badge&logo=trello&logoColor=white" alt="Nyzro Public Roadmap">
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platforms-Win%20%7C%20Linux%20%7C%20macOS%20%7C%20Android-1e293b?style=flat-square" alt="Multi-Platform">
  <img src="https://img.shields.io/badge/made%20with-Rust-B7410E?style=flat-square&logo=rust&logoColor=white" alt="Rust">
  <img src="https://img.shields.io/badge/no%20Electron-native-6E5494?style=flat-square" alt="No Electron, native">
  <img src="https://img.shields.io/badge/SHA--256%20%2B%20Reed--Solomon-bit--exact-15803d?style=flat-square" alt="SHA-256 and Reed-Solomon">
  <a href="#license">
    <img src="https://img.shields.io/badge/license-Free%20Personal%20%2F%20Commercial%20SDK-555?style=flat-square" alt="Free Personal / Commercial SDK">
  </a>
</p>

<p align="center">
  <a href="#download--install"><b>Download</b></a> ·
  <a href="#why-nyzro">Why Nyzro</a> ·
  <a href="#see-it">See it</a> ·
  <a href="#quick-numbers">Benchmarks</a> ·
  <a href="docs/SDK_AND_VFS.md">SDK &amp; VFS</a> ·
  <a href="#documentation">Docs</a> ·
  <a href="#license">License</a> ·
  <a href="PRIVACY.md">Privacy</a>
</p>

<p align="center"><img src="docs/charts/nyzro_studio_preview.png" alt="Nyzro Studio desktop archiver and file manager" width="100%"></p>
<p align="center"><sub><b>Nyzro Studio</b> — native desktop archiver, multi-format browser, and storage tools (12 languages, Dark/Light/Auto)</sub></p>

> [!NOTE]
> **SmartScreen & install note.** The [Microsoft Store build](https://apps.microsoft.com/detail/9N65F4H9CCSW) is Microsoft-signed, opens with zero SmartScreen prompts, and updates automatically. Direct `.exe` downloads from GitHub Releases are currently unsigned, so Windows SmartScreen may prompt on first run — every release includes SHA-256 checksums and VirusTotal scan links.

<details>
<summary><b>Table of contents</b></summary>

- [Why Nyzro](#why-nyzro)
- [See it](#see-it)
- [Quick numbers](#quick-numbers)
- [Download & Install](#download--install)
- [Documentation](#documentation)
- [License](#license)
- [Feedback & Contact](#feedback--contact)

</details>

---

## Why Nyzro

<p align="center"><b>28.9%</b> avg lossless size · <b>&lt; 1 ms</b> VFS mount · <b>99%</b> smaller delta patches · <b>12</b> languages</p>

<table>
<tr>
<td width="33%" valign="top"><b>Smaller</b><br>Content-aware preconditioning for binaries, textures, audio, and structured data with bit-exact compression.</td>
<td width="33%" valign="top"><b>Faster</b><br>Pure Rust multi-core pipeline with hardware calibration and optional GPU acceleration; no Electron, no .NET runtime.</td>
<td width="33%" valign="top"><b>Bit-Exact &amp; Self-Healing</b><br>SHA-256 verify-on-write on every archive plus optional Reed-Solomon parity (<code>3%</code> default in Studio, <code>0–50%</code> configurable).</td>
</tr>
<tr>
<td width="33%" valign="top"><b>Everyday Archiver</b><br>Opens and converts <code>.zip</code>, <code>.rar</code> (RAR4/5), <code>.7z</code>, <code>.tar*</code>, <code>.gz</code>, <code>.zst</code>, <code>.xz</code>, <code>.bz2</code>, and <code>.nzo</code>, plus Virtual Drive, NTFS Drive Optimizer, and Virus Scanner.</td>
<td width="33%" valign="top"><b>Zero-Disk Game VFS</b><br>Mount <code>.nzo</code> bundles in <code>&lt; 1 ms</code> directly from memory without temp folders, plus serverless <code>.nyzd</code> binary delta patches for Unity, Godot 4, UE5, and Ren'Py.</td>
<td width="33%" valign="top"><b>No Lock-In</b><br>Royalty-free standalone unpacker (<code>nyzro-unpack</code>) and native 64-bit plugins for 7-Zip, NanaZip, and Total Commander.</td>
</tr>
</table>

---

## See it

Nyzro pairs a calm, native desktop app (**Nyzro Studio**) with a scriptable CLI (`nyzro`) and a lightweight Game VFS & Delta SDK (`nyzro_sdk`). Simple mode keeps everyday packing and extracting clean; Expert mode exposes profiles, split volumes, encryption, repair parity, and hardware tuning.

- **100% Free Forever for Personal Use** — no account, no license key, no nag screens, and no trial popups.
- **Native Desktop & CLI** — 12 languages, Dark/Light/Auto themes, Windows Explorer integration, and an AI model shrinker for `.safetensors` / `.gguf` / `.onnx`.
- **Direct Storage for Games** — stream assets straight out of compressed `.nzo` packs at **1,000+ MiB/s** with **0 dropped 120-FPS frames**, and host `.nyzd` patches on any static CDN (GitHub Releases, itch.io, Patreon, MEGA, S3/R2).

---

## Quick numbers

One machine, real game & asset files, 100% SHA-256 bit-exact verification on every archive (`verify=0`):

| Workload | Original | Nyzro Smart (size) | Nyzro Fast (time) |
|---|---:|---:|---:|
| Mixed game asset folder (5,071 files) | `275.5 MB` | **`28.2 MB`** (`10.2%`) | **`2.05 s`** |
| Native 64-bit game binary (`.exe`) | `98.6 MB` | **`23.4 MB`** (`23.7%`) | **`1.37 s`** |
| Compressed game archive (`.scs`) | `28.0 MB` | **`10.5 MB`** (`37.6%`) | **`0.46 s`** |
| DirectX texture pack (261 DDS files) | `122.7 MB` | **`97.9 MB`** (`79.8%`) | **`0.96 s`** |
| Unreal Engine game patch (`.nyzd` delta) | `3.25 GB` update | **`11 MB`** (`99.6%` smaller) | — |

Full methodology, hardware specs, and reproducible scripts: **[Verified Benchmarks & Methodology](docs/BENCHMARKS.md)**.

---

## Download & Install

| Platform | How to Get Nyzro |
|---|---|
| **Windows x64 (Recommended)** | **[Microsoft Store (Nyzro)](https://apps.microsoft.com/detail/9N65F4H9CCSW)** *(Microsoft-signed, zero SmartScreen, auto-updates)* |
| **Windows x64 (Direct / Portable)** | [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/latest) *(Smart Installer `.exe`, Portable `.zip` with `NyzroStudio.exe` & `nyzro.exe`, or Store `.msix`)* |
| **Windows x64 (Scoop)** | `scoop bucket add nyeo https://github.com/NyboTV/scoop-nyeo && scoop install nyeo/nyzro` |
| **Linux x64 & macOS (Apple Silicon)** | [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/latest) or SHA-256 verified `install.sh` |
| **Game & App SDK** | `npm install @nyeo/nyzro-sdk` · PyPI `nyzro-sdk` · NuGet `Nyeo.Nyzro.Sdk` · crates.io `nyzro-sdk` · [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/latest) |

Quick CLI example:

```bash
nyzro pack -p optimal my_folder -o archive.nzo
```

---

## Documentation

| Guide | What You Will Find Inside |
|---|---|
| **[Desktop Studio, Setup & CLI](docs/DESKTOP_AND_CLI.md)** | Installation (Microsoft Store, Smart Installer, Portable, Scoop, Linux/macOS), Nyzro Studio UI & Explorer menus, NTFS Drive Optimizer, Virtual Drive, built-in Virus Scanner, compression profiles, security & integrity, and the full `nyzro` CLI reference. |
| **[Game VFS & Multi-Engine SDK](docs/SDK_AND_VFS.md)** | Zero-disk `.nzo` asset mounting (`< 1 ms`), engine & language bindings (Unity, Godot 4, Unreal 5, Ren'Py, GameMaker, LÖVE, C/C++, C#, Python, Node.js, Rust, Go, Android), gameplay FPS throttling, AI/ML VRAM streaming, and the 86-export C-ABI. |
| **[Serverless Delta Patching (`.nyzd`)](docs/DELTA_PATCHING.md)** | How binary delta updates work without a patch server (GitHub Releases, itch.io, Patreon, MEGA, R2/S3), CLI & SDK workflows, and the 3-mode Ed25519-signed Auto-Updater. |
| **[Verified Benchmarks & Methodology](docs/BENCHMARKS.md)** | Reproducible benchmarks across a 220 GiB workspace, 50 GiB Unreal Engine `.pak` game, 6 standard corpora, Game-VFS throughput, 120-FPS frame-time jitter, AI models, honest trade-offs, and local reproduction scripts. |

**Companion Packages & Plugins:**
- **[Standalone Unpacker (`nyzro-unpack`)](nyzro-unpack/README_UNPACK.md)** — Royalty-free CLI & C library for extracting, verifying, and Reed-Solomon repairing `.nzo` archives (including commercial use).
- **[7-Zip, NanaZip & Total Commander Plugins](nyzro-plugins/README.md)** — Native 64-bit read-only plugins (`Formats/nyzro.dll`, `nyzro.wcx64`) to browse, test, and extract `.nzo` files in third-party file managers.
- **[SDK Package Reference (`nyzro-ffi`)](nyzro-ffi/README_SDK.md)** — Detailed ABI, header, and per-engine integration index included in the SDK release bundle.

---

## License

| Component | Terms |
|---|---|
| **Nyzro Studio & CLI** | Free forever for personal, non-commercial use. Commercial/business use includes a 30-day evaluation, then €29 per seat (€199 for 10 seats). |
| **Game VFS & Delta SDK** | Free 30-day evaluation. Free to ship under €50k revenue/funding in the last 12 months (with a "Powered by Nyzro" credit); commercial tiers start at €390 per title with zero royalties. |
| **Standalone Unpacker** | Royalty-free, including commercial use (extract, verify, and repair only). |

Full legal terms: [LICENSE.md](LICENSE.md) · [LICENSE_SDK_COMMERCIAL.md](LICENSE_SDK_COMMERCIAL.md) · [nyzro-unpack/LICENSE_UNPACK.md](nyzro-unpack/LICENSE_UNPACK.md) · [PRIVACY.md](PRIVACY.md) · [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

## Feedback & Contact

Found a bug, have a feature idea, or tested the SDK in your game? Open a [GitHub Issue](https://github.com/NyboTV/Nyzro/issues) or join our [Discord](https://discord.gg/cNv8P6ecm2). For commercial licenses (Studio & SDK), request a key directly on our [Discord](https://discord.gg/cNv8P6ecm2) or email [info@nyeo.eu](mailto:info@nyeo.eu).

---

© 2026 Nyeo, Papenburg, Germany
