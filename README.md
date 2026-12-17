<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/charts/nyzro_banner_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/charts/nyzro_banner_light.svg">
    <img alt="Nyzro — Zero-Disk Game VFS SDK & Bit-Exact .nzo Archiver" src="docs/charts/nyzro_banner_dark.svg" width="900">
  </picture>
</p>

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
  <img src="https://img.shields.io/badge/Game%20VFS-Unity%20%7C%20Godot%20%7C%20UE5%20%7C%20Ren'Py-0891b2?style=for-the-badge" alt="Zero-Disk Game VFS SDK">
  <img src="https://img.shields.io/badge/Delta%20Patches-.nyzd%2099%25%20smaller-15803d?style=for-the-badge" alt="Binary Delta Patching">
  <img src="https://img.shields.io/badge/Platforms-Win%20%7C%20Linux%20%7C%20macOS%20%7C%20Android-1e293b?style=for-the-badge" alt="Multi-Platform">
  <a href="#license">
    <img src="https://img.shields.io/badge/License-Free%20Personal%20%2F%20Commercial%20SDK-475569?style=for-the-badge" alt="Free Personal / Commercial SDK">
  </a>
</p>

<h3 align="center">
  Fast, bit-exact <code>.nzo</code> desktop archiver with self-healing Reed-Solomon recovery — plus a Zero-Disk Game VFS &amp; serverless <code>.nyzd</code> binary delta SDK for Unity, Godot 4, Unreal Engine 5, and Ren'Py.
</h3>

<p align="center">
  <a href="#why-nyzro">Why Nyzro?</a> ·
  <a href="#documentation">Documentation</a> ·
  <a href="#download">Download</a> ·
  <a href="docs/BENCHMARKS.md">Benchmarks</a> ·
  <a href="#license">License</a> ·
  <a href="PRIVACY.md">Privacy</a>
</p>

---

## Why Nyzro?

**Nyzro** is a pure-Rust storage suite built for speed, bit-exact integrity, and real-world archive & game workloads. It brings together two tightly integrated tools:

1. **Nyzro Desktop Studio & CLI (`NyzroStudio.exe` / `nyzro`)** — A native desktop archiver and file manager in **12 languages** (Dark/Light/Auto theme, Simple & Expert mode) that opens and converts `.zip`, `.rar` (RAR4/RAR5), `.7z`, `.tar*`, `.gz`, `.zst`, `.xz`, `.bz2`, and `.nzo`. It includes **SHA-256 verify-on-write**, **AES-256-GCM + Argon2id** encryption (with optional encrypted filenames), **Reed-Solomon auto-repair** (`3%` default in Studio, `0–50%` configurable), multi-volume `.nzo.001` splitting, **NTFS Drive Optimizer**, **Virtual Drive** mounting, a built-in **Virus Scanner**, and an **AI Model Shrinker** for `.safetensors` / `.gguf` / `.onnx`.
2. **Zero-Disk Game VFS & Serverless `.nyzd` Delta SDK (`nyzro_sdk` / `@nyeo/nyzro-sdk`)** — Mount compressed `.nzo` asset bundles in **< 1 ms** directly from memory without extracting temp folders, stream background assets at **1,000+ MiB/s** with **0 dropped 120-FPS frames**, and ship **99%+ smaller** `.nyzd` binary delta patches over any static host (GitHub Releases, itch.io, Patreon, MEGA, S3/R2) — no patch server required.

**At a glance:**
- **100% Free Forever for Personal Use** — no account, no license key, no nag screens, and no trial popups.
- **Bit-Exact & Self-Healing** — every archive verifies SHA-256 integrity on write and can recover damaged sectors automatically via Reed-Solomon FEC parity.
- **Hardware-Calibrated Performance** — automatically adapts thread budgets, RAM caps, and pre-conditioning filters to your CPU/GPU, beating `7-Zip` and `WinRAR` on mixed, 3D/texture, and game-asset workloads ([see verified benchmarks](docs/BENCHMARKS.md)).
- **No Lock-In** — includes a royalty-free standalone unpacker (`nyzro-unpack`) and native 64-bit plugins for **7-Zip**, **NanaZip**, and **Total Commander**.

<p align="center">
  <img src="docs/charts/nyzro_studio_preview.png" alt="Screenshot of Nyzro Studio" width="880">
</p>

---

## Documentation

Everything is organized into focused guides — pick the area you need:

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

## Download

| Platform | How to Get Nyzro |
|---|---|
| **Windows x64 (Recommended)** | **[Microsoft Store (Nyzro)](https://apps.microsoft.com/detail/9N65F4H9CCSW)** *(Microsoft-signed, zero SmartScreen, auto-updates)* |
| **Windows x64 (Direct / Portable)** | [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/latest) *(Smart Installer `.exe`, Portable `.zip`, or Store `.msix`)* · Scoop (`nyeo/nyzro`) |
| **Linux x64 & macOS (Apple Silicon)** | [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/latest) or SHA-256 verified `install.sh` |
| **Game & App SDK** | `npm install @nyeo/nyzro-sdk` or download `Nyzro-SDK` from [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/latest) |

> [!TIP]
> For copy-paste install commands (Scoop, Linux/macOS `install.sh`) and Windows SmartScreen SHA-256 verification steps, see **[Desktop Studio, Setup & CLI](docs/DESKTOP_AND_CLI.md#1-installation--updates)**.

---

## License

| Component | Terms |
|---|---|
| **Nyzro Studio & CLI** | Free forever for personal, non-commercial use. Commercial/business use includes a 30-day evaluation, then €29 per seat (€199 for 10 seats). |
| **Game VFS & Delta SDK** | Free 30-day evaluation. Free to ship under €50k revenue/funding in the last 12 months (with a "Powered by Nyzro" credit); commercial tiers start at €390 per title with zero royalties. |
| **Standalone Unpacker** | Royalty-free, including commercial use (extract, verify, and repair only). |

Full legal terms: [LICENSE.md](LICENSE.md) · [LICENSE_SDK_COMMERCIAL.md](LICENSE_SDK_COMMERCIAL.md) · [LICENSE_UNPACK.md](nyzro-unpack/LICENSE_UNPACK.md) · [PRIVACY.md](PRIVACY.md) · [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

## Feedback & Contact

Found a bug, have a feature idea, or tested the SDK in your game? Open a [GitHub Issue](https://github.com/NyboTV/Nyzro/issues) or join our [Discord](https://discord.gg/cNv8P6ecm2). For commercial licenses (Studio & SDK), request a key directly on our [Discord](https://discord.gg/cNv8P6ecm2) or email [info@nyeo.eu](mailto:info@nyeo.eu).

---

© 2026 Nyeo, Papenburg, Germany
