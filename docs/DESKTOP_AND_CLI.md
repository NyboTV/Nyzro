# Desktop Studio, Setup & CLI Reference

> Everything about installing Nyzro, using the **Nyzro Studio** desktop app, optimizing folders on NTFS, mounting `.nzo` archives as virtual drives, scanning archives for malware, and automating workflows with the **`nyzro`** command-line tool.
>
> **Free forever for personal, non-commercial use** — zero nag screens, zero trial popups, and no license keys required.

## Contents

1. [Installation & Updates](#1-installation--updates)
2. [Nyzro Studio Desktop App](#2-nyzro-studio-desktop-app)
3. [Storage, Explorer & Third-Party Plugins](#3-storage-explorer--third-party-plugins)
4. [Security, Integrity & Malware Protection](#4-security-integrity--malware-protection)
5. [Compression Profiles, Formats & Media Shrink](#5-compression-profiles-formats--media-shrink)
6. [Complete CLI Command Reference (`nyzro`)](#6-complete-cli-command-reference-nyzro)

---

## 1. Installation & Updates

Nyzro is built in pure Rust (`NyzroStudio.exe` and `nyzro.exe` on Windows x64, with a cross-platform `egui` / `eframe` desktop host for Linux and macOS). Choose the installation method that fits your setup:

| Platform | Method | Best For |
|---|---|---|
| **Windows x64** | [Microsoft Store](https://apps.microsoft.com/detail/9N65F4H9CCSW) | Signed package with automatic Store updates (zero SmartScreen warning) |
| **Windows x64** | `Nyzro-Setup-x64.exe` from [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/latest) | Full Smart Installer wizard (Express or custom path, Virtual Drive driver option, Modify/Repair/Uninstall) |
| **Windows x64** | `Nyzro-Windows-x64-Portable.nzo` / `.zip` | Zero-registry portable usage on USB sticks or locked-down machines |
| **Windows x64** | Scoop package manager | Fast CLI-driven updates |
| **Linux x64 / macOS ARM64** | `install.sh` or [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/latest) | SHA-256 verified binary installation |

### Quick Install Commands

```powershell
# Windows (Scoop)
scoop bucket add nyeo https://github.com/NyboTV/scoop-nyeo
scoop install nyeo/nyzro
```

```bash
# Linux x64 & macOS Apple Silicon (verifies SHA-256 automatically)
curl -fsSL https://raw.githubusercontent.com/NyboTV/Nyzro/main/scripts/install.sh | sh
```

### Smart Installer & Safe Self-Updater
- **Guided Setup (`Nyzro-Setup-x64.exe`):** Walks through `Welcome → License → Options → Install → Done`, recommends installing the optional Virtual Drive driver by default, supports Modify/Repair/Uninstall, and migrates settings cleanly if you change the install folder.
- **Non-Disruptive Updates (`--check-update` / `--apply-update`):** Standard installer builds check for updates automatically (with a 1-click *Restart Now* or optional **Apply on Next Startup** mode so active Virtual Drives are never interrupted). Store installs update through the Microsoft Store; Portable builds disable self-updates by default.
- **Standalone Unpacker:** If you only need to extract, verify, or repair `.nzo` archives (even in commercial environments), use the royalty-free **`nyzro-unpack`** CLI and C library (including `nyzro-unpack rescue` for long-term recovery) — see [`nyzro-unpack/README_UNPACK.md`](../nyzro-unpack/README_UNPACK.md).

### Windows SmartScreen Verification

GitHub release binaries are not yet Authenticode code-signed, so Windows SmartScreen may show an *"Unknown publisher"* warning (Microsoft Store builds are signed and do not show this prompt). Always download from the official [GitHub Releases](https://github.com/NyboTV/Nyzro/releases) page and verify your file against `SHA256SUMS.txt`:

```powershell
Get-FileHash .\Nyzro-Setup-*-x64.exe -Algorithm SHA256
```

Once the hash matches, choose **More info → Run anyway**.

---

## 2. Nyzro Studio Desktop App

Nyzro Studio combines a fast two-pane file manager with dedicated tools for archiving, storage optimization, media shrinking, and security.

### Workspace & Navigation
- **Top Menu Bar:** Organized into `Explorer`, `Storage ▾` (*Drive Optimizer* and *Virtual Drive*), `Media ▾` (*Media Shrink* and *AI Models*), `Tools ▾` (*Virus Scanner*, plus Expert-mode *Inspect*, *File & Folder Analyzer*, and *Benchmarks*), alongside *Credits* and *Settings*.
- **2-Pane File Explorer:** Opens directly at `C:\` with a clean navigation, breadcrumb, and search bar plus an instant action strip (`Pack`, `Quick Pack`, `Extract`, `Convert`, `Verify`, `Virus Scan`, `Optimize`, `Mount`, `New Folder`).
- **Detached Progress Windows:** Every Pack, Extract, Convert, Verify, and Virus Scan job opens in its own detached progress window (with Pause, Cancel, live throughput, Elapsed/ETA, and interactive *Retry / Skip / Skip All / Cancel* error recovery) so the main Studio window stays responsive.

### Personalization & Performance Tuning
- **12 Languages:** Built-in UI translations for `EN`, `DE`, `ES`, `FR`, `IT`, `PT`, `NL`, `PL`, `TR`, `SV`, `CS`, and `RU` (English default and fallback).
- **Themes & Modes:** Switch between **Dark / Light / Auto** themes and **Simple** (streamlined everyday controls) vs. **Expert** mode (full diagnostics, stream inspector, analyzer, and local benchmarks).
- **Hardware Calibration (`Calibrate`):** Measures your storage speed (NVMe/SSD/HDD), CPU core scaling, RAM budget, and Vulkan/DX12 GPU compute throughput so Nyzro adapts cleanly to both lightweight laptops and multi-core workstations.
- **Game Mode Auto-Throttle:** Detects Windows fullscreen/borderless games and presentation mode via `SHQueryUserNotificationState` and automatically throttles background compression (**enabled by default in Studio GUI** at 25% CPU cap while pausing media optimization; **off by default in CLI**, where `--cpu-limit` and `--threads` give you explicit control).

---

## 3. Storage, Explorer & Third-Party Plugins

### NTFS Drive Optimizer (Transparent In-Place Compression)
Shrinks installed games and application folders directly on NTFS using Windows Overlay Filter (`wof.sys` — `XPRESS8K`, `XPRESS16K`, or `LZX`) without breaking shortcuts or requiring extraction:
- **Safe by Design:** Includes an SSD Guard that skips already-compressed high-entropy files with zero wasted writes, automatic exclusions for system/anti-cheat/save/shader files, and **1-click lossless restore**.
- **Auto Drive Optimizer:** Can monitor selected folders in the background, automatically skips active Steam/Epic/browser downloads, and waits 10 minutes after the last file change before optimizing. Available right from the Windows Explorer folder menu (*Enable Auto Drive Optimizer (Fast)*).

### Virtual Drive (Mount `.nzo` as a Drive or Folder)
Uses the optional **Dokany 2** (LGPL/MIT) driver to mount `.nzo` archives as live Windows drives or folders without extracting them to disk:
- **Writable Drives:** Create empty encrypted `.nzo` vaults with Live-Append compression (fast Zstd-L3 on write, deep Zstd-L14 idle refinement), Best-Fit slot reuse on overwrites/deletes, and idle compaction.
- **USB-Collision Protection & Folder Mounts:** Persistent drives support both classic drive letters (`Z:`–`D:`) and **collision-free NTFS folder mounts** (e.g., `C:\NyzroDrives\Games`, auto-created if missing). For drive letters, Studio warns about boot-risk letters (`D:`–`H:`) and lets you choose per drive:
  - **Fallback Mode:** Immediately mounts on the next free letter downward (e.g. `Y:`), notifies you via tray balloon, and automatically reclaims your preferred letter when the blocking USB device is unplugged.
  - **Strict Mode:** Waits without breaking fixed shortcuts, shows which USB/disk label is blocking the letter, and auto-mounts the instant the letter becomes free.

### Windows Explorer Context Menus (`Nyzro ▸`)
Right-click menus work natively on Windows 10 and Windows 11 with per-user `HKCU` registration (no admin rights required via `nyzro register-shell` / `nyzro unregister-shell`):
- **On `.nzo` archives:** *Open in Nyzro*, *Extract Here*, *Extract to `<Name>\`*, *Extract to…*, *Scan for Viruses*, *Mount as Virtual Drive*, *Verify Archive Integrity*.
- **On foreign archives (`.zip`, `.rar`, `.7z`, `.tar*`, etc.):** *Open*, *Extract Here*, *Extract to `<Name>\`*, *Extract to…*, *Scan for Viruses*, *Convert to `.nzo`*.
- **On folders:** *Add to Archive…*, *Quick Pack*, *Optimize Folder Size*, *Enable Auto Drive Optimizer (Fast)*.
- **On files / multi-selections:** *Add to Archive…*, *Quick Pack*.

### 7-Zip, NanaZip & Total Commander Plugins (Read-Only)
Native 64-bit pure-Rust plugins allow browsing, testing, and SHA-256-verified extraction (including AES-256-GCM password prompts) directly inside third-party file managers:
- **7-Zip / NanaZip:** `Formats/nyzro.dll`
- **Total Commander:** `nyzro.wcx64` + `pluginst.inf`
- Setup instructions: [`nyzro-plugins/README.md`](../nyzro-plugins/README.md)

---

## 4. Security, Integrity & Malware Protection

### Built-In Archive Virus Scanner
Scan `.nzo` (including AES-256-GCM encrypted archives) and foreign archives (`.zip`, `.rar`, `.7z`, `.tar*`, `.gz`, `.zst`, `.xz`, `.bz2`) **before** extracting anything to your user folders:
- Detects both malware payloads and deceptive **double-extension / Unicode-RLO filename spoofing**.
- Powered out of the box by Windows Antimalware (`amsi.dll` in-RAM up to 64 MiB + Microsoft Defender `MpCmdRun.exe` fallback), or any custom antivirus `.exe` configured in `Settings → Files & Temp` using the `%f` placeholder.

### EXE Safety Guard & Zero-Disk `.exe` Streaming
When you inspect an archive in Studio (with built-in Text/Hex preview) and try to launch an executable inside it, the **EXE Safety Guard** intervenes first and offers:
1. **Run Directly via Zero-Disk Stream** (for `.nzo` archives when the Virtual Drive driver is installed),
2. **Virus Scan** before running, or
3. **Extract All First** (fallback when the Virtual Drive driver is not installed or for foreign formats).

### Integrity, Self-Healing & Encryption
- **SHA-256 Verify-on-Write (`--verify`):**
  - `full` *(default)* — 2x end-to-end verification (in-memory block check + post-write disk readback).
  - `ram` — Fast single-pass in-memory verification before writing.
  - `skip` — Skips post-encode verify for maximum raw write speed.
- **Reed-Solomon Self-Healing Parity (`--recovery-percent`):** Embeds `0–50%` forward error correction so `unpack` or `verify --repair` can automatically heal bit rot or damaged sectors. **Defaults to `3%` in Studio GUI** and **`0%` in CLI** (add `--recovery-percent 3` in CLI to embed recovery shards).
- **AES-256-GCM + Argon2id Encryption (`--password`, `--password-env`, `--encrypt`, `--encrypt-headers`):** Authenticated encryption with `64 MiB` Argon2id key derivation; optionally encrypts filenames/manifests as well as payloads and `.nyzd` delta patches.
- **Malicious Archive Guards:** Built-in zip-bomb expansion ratio cap (`--max-expansion-ratio`, default `1000`), path-traversal blocking (`../`), and symlink-escape blocking (`--allow-symlinks` is off by default).

---

## 5. Compression Profiles, Formats & Media Shrink

### Choosing the Right Profile

| Profile | CLI Flag | Best Used For | How It Works |
|---|---|---|---|
| **Fast** | `-p fast` | Daily backups, quick sharing, large mixed folders | Maximum throughput, ultra-fast unpack, fast-skip on incompressible media |
| **Optimal** *(Recommended)* | `-p optimal` | Balanced everyday archiving | Semantic preconditioning (`VDDS` BCn textures, `VEXE` x86/x64 BCJ2, tensors/audio/archives) + adaptive Zstd/LZMA2 selection |
| **Max** | `-p max` | Long-term archival, smallest possible `.nzo` | Deepest compression ratio at longer pack times |
| **Game-VFS** | `-p game-vfs` | Game asset streaming & `.nyzd` delta patches | `2 MiB` micro-solid blocks tuned for `< 1 ms` mount and high-speed random reads via `nyzro_sdk` |

### Foreign Archive Formats & Extraction Options
- **Supported Foreign Formats (`open`, `unpack`, `convert`, `scan`):** `.zip`, `.rar` (RAR4 & RAR5), `.7z`, `.tar`, `.tar.gz`, `.tar.zst`, `.tar.xz`, `.tar.bz2`, `.gz`, `.zst`, `.xz`, and `.bz2` — including password-protected archives (`--source-password` / `--source-password-env`).
- **Multi-Volume Splitting (`--split-mb`):** Splits large archives into fixed-size parts (`.nzo.001`, `.nzo.002`, …).
- **Smart Extraction & Filtering:** Extract specific entries (`--filter` / `--files`), avoid redundant nested folders (`--smart-extract`), handle name conflicts (`--overwrite`), skip junk files (`--exclude`, `--exclude-junk`), skip locked transient files (`--skip-unreadable`), and preserve timestamps/permissions (`--preserve-metadata`).

### Opt-In Visually-Lossless Media Shrink (`--media-optimize`)
Already-compressed media (`.mp4`, `.mkv`, `.mov`, `.webm`, `.m4v`, `.jpg`, `.jpeg`, `.webp`) barely shrinks with lossless compression alone. When you explicitly opt in (`high`, `balanced`, or `max`, using GPU NVENC/AMF/QSV where available):
- Nyzro re-encodes media and replaces an entry **only if the result is at least 5% smaller (`< 95%` of original)**.
- In Studio Pack, a **5-second countdown confirmation modal** lets you run, skip, or cancel before any re-encoding begins.

---

## 6. Complete CLI Command Reference (`nyzro`)

All commands support `--json` for scripting and automation. Global `--debug` enables verbose diagnostics and pack/unpack performance traces.

### Archiving, Unpacking & Converting

```powershell
# Pack files or directories (3% Reed-Solomon recovery parity + 4 GiB multi-volume split)
nyzro pack .\Assets -o .\Assets.nzo -p optimal --verify full --recovery-percent 3 --split-mb 4096

# Pack with opt-in Media Shrink, junk exclusion, and CPU cap
nyzro pack .\Media -o .\Media.nzo --media-optimize --media-quality balanced --exclude-junk --cpu-limit 75

# Pack an active workspace while non-interactively skipping locked/unreadable files
nyzro pack .\Workspace -o .\Workspace.nzo -p optimal --skip-unreadable

# Selective unpack with Smart Extract (every restored file is SHA-256 verified)
nyzro unpack .\Assets.nzo -o .\Restored --filter "docs/*" --smart-extract

# Convert .zip / .rar / .7z / .tar* / .gz / .zst / .xz / .bz2 into .nzo
nyzro convert .\LegacyPack.rar -o .\Assets.nzo -p optimal --source-password secret
```

### Inspecting, Verifying & Malware Scanning

```powershell
# List archive contents or inspect streams, transforms, encryption & ratio in O(1)
nyzro list .\Assets.nzo --long
nyzro inspect .\Assets.nzo

# Verify SHA-256 integrity and auto-repair corrupted blocks via Reed-Solomon FEC
nyzro verify .\Assets.nzo --repair

# Scan .nzo or foreign archives (.zip / .rar / .7z / .tar*) for malware & filename spoofing
nyzro scan .\Download.zip
nyzro scan .\Encrypted.nzo --password secret --json
nyzro scan .\Bundle.7z --scanner "C:\Program Files\ClamAV\clamscan.exe" --scanner-args "--no-summary %f"
```

### Serverless Delta Patching (`.nyzd`)

```powershell
# Create a compact .nyzd binary delta between two .nzo archives OR two directories
nyzro diff .\Build_v1.nzo .\Build_v2.nzo -o .\Update_v1_to_v2.nyzd
nyzro diff .\Build_v1_Dir .\Build_v2_Dir -o .\Update_v1_to_v2.nyzd

# Apply a .nyzd patch onto an existing local build
nyzro patch .\Build_v1.nzo .\Update_v1_to_v2.nyzd -o .\Build_v2.nzo
```

### NTFS Drive Optimizer & Virtual Drive

```powershell
# Analyze, optimize in-place (with SSD Guard), or 1-click restore a folder on NTFS
nyzro optimize "D:\Games\MyGame" --analyze --mode fast
nyzro optimize "D:\Games\MyGame" --mode fast
nyzro optimize "D:\Games\MyGame" --restore

# Check Dokany 2 Virtual Drive driver, create a writable encrypted vault, and mount as drive or folder
nyzro mount --check-driver
nyzro create-drive .\Vault.nzo --password secret --encrypt-headers
nyzro mount .\Vault.nzo Z: --writable --max-size-gb 50 --password secret
nyzro mount .\Vault.nzo C:\NyzroDrives\Vault --writable --max-size-gb 50 --password secret
nyzro merge-overlay .\Vault.nzo --password secret
```

### Calibration, Diagnostics, Benchmarks & AI/ML Models

```powershell
# Hardware calibration, file/container analysis, and Explorer context-menu registration
nyzro calibrate --save
nyzro analyze .\SomeGameFile.dds
nyzro register-shell

# Local GPU throughput and profile benchmarks
nyzro gpu-bench --size-mb 64
nyzro engine-matrix-bench --suite

# Nyzro ML: pack, inspect & GPU-benchmark .safetensors / .gguf / .onnx models (modes: fast | balanced | max)
nyzro ml-pack .\model.safetensors -o .\model.nzo --mode max --password secret --recovery-percent 3
nyzro ml-inspect .\model.nzo --password secret --json
nyzro ml-bench .\model.nzo --password secret --reps 20
```

---

[Back to README](../README.md) · [Game VFS & SDK Guide](SDK_AND_VFS.md) · [Serverless `.nyzd` Delta Patching](DELTA_PATCHING.md) · [Verified Benchmarks](BENCHMARKS.md)
