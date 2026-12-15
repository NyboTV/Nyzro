# Desktop Studio, Setup & CLI Reference (`.nzo`)

> Native pure-Rust archiver (`NyzroStudio.exe` / `nyzro.exe`) with custom Win32 frameless UI on Windows x64 and cross-platform `eframe` host readiness for Linux/macOS. **100% free forever for personal, non-commercial use** — zero nag screens, zero trial popups, no license keys.

---

## 1. Desktop Studio, Explorer Integration & Smart Installer

* **Left Sidebar Navigation Views:** **Explorer** (integrated file & archive browser with Mouse4/Mouse5 Back & Forward navigation), **Create Archive** (`Pack`), **Extract** (`Unpack`), **Media Shrink** (dedicated standalone video/image shrinker tab), **AI Model Shrinker** (lossless GPU VRAM-compressed `.safetensors` / `.gguf` / `.onnx` packer & Vulkan benchmark tab), **Drive Optimizer** *(Coming Soon)*, plus Expert-mode **Inspect**, **Analyze**, redesigned **Benchmarks** (neutral Profile Benchmark, 3 GPU Kernel presets, and Simple/Advanced results), and **Settings**.
* **In-Archive Text / Hex Preview & EXE Guard:** Preview file contents directly from `.nzo` or foreign archives as text or formatted hex dump without extracting to disk, plus an **EXE Safety Guard** warning modal before running executables extracted temporarily from an archive.
* **Windows Explorer Right-Click Quick Actions & Mini Progress Window:** Right-click directly in Windows Explorer (`Quick Pack`, `Extract Here`, `Extract to Subfolder` with double-nesting prevention, `Verify`, `Convert to .nzo`) using a compact frameless mini progress window (Pause, Cancel, Live Throughput, ETA, expandable details). Per-user `HKCU` registration requires no admin rights and can be toggled in Studio, Installer, or via `nyzro register-shell` / `nyzro unregister-shell`.
* **12 Languages, Themes & UI Modes:** Built-in UI translations for `EN`, `DE`, `ES`, `FR`, `IT`, `PT`, `NL`, `PL`, `TR`, `SV`, `CS`, and `RU` (English default & fallback), Dark / Light / Auto themes, **Simple** vs. **Expert** UI mode, toast alerts, password/conflict dialogs, and keyboard shortcuts.
* **Smart Installer (`Nyzro-Setup-x64.exe`), Microsoft Store (MSIX), Portable `.nzo`/`.zip`, Scoop, Linux/macOS Shell Installer & Free Standalone Unpacker:** Multi-step wizard (`Welcome` -> `License` -> `Options` -> `Install` -> `Done`), Express or custom path/components, Modify / Repair / Uninstall, clean directory migration preserving user settings, zero-registry Portable bundle (`Nyzro-Windows-x64-Portable.nzo` / `.zip`), Scoop (`scoop bucket add nyeo https://github.com/NyboTV/scoop-nyeo && scoop install nyeo/nyzro`), SHA-256-verified Linux x64 / macOS ARM64 installation via `curl -fsSL https://raw.githubusercontent.com/NyboTV/Nyzro/main/scripts/install.sh | sh`, plus the royalty-free standalone **`nyzro-unpack`** CLI & C library (including `nyzro-unpack rescue` long-term recovery; [`nyzro-unpack/README_UNPACK.md`](../nyzro-unpack/README_UNPACK.md)). Built-in self-updater (`--check-update` / `--apply-update`, with 1-click *Restart Now* and automatic GitHub manifest fallback) defaults to **enabled** on standard installer builds and is automatically managed by the Store in MSIX Store installs and **disabled** in Portable mode.
* **Hardware Calibration (`Calibrate`):** Automatically benchmarks storage (NVMe/SSD/HDD read+write), CPU core scaling knee, RAM budget, and Vulkan/DX12 GPU compute speed so settings adapt cleanly to weak laptops and multi-core workstations alike.
* **Game Mode Auto-Throttle:** Detects Windows fullscreen / borderless games and presentation mode via `SHQueryUserNotificationState` and throttles background compression cleanly. **Enabled by default in Studio GUI** (25% CPU cap, pauses media optimization during fullscreen); **off by default in CLI**, where explicit `--cpu-limit` / `--threads` flags control load.

---

## 2. Compression Profiles, Formats, Splitting & Media Shrink

| Profile | CLI Flag | Best Used For | Behavior |
|---|---|---|---|
| **Fast** | `-p fast` | Daily backups, fast sharing, large mixed folders | Maximum throughput, ultra-fast unpack, fast-skip on incompressible media |
| **Optimal** *(Recommended)* | `-p optimal` | Balanced everyday archiving | Semantic preconditioning (`VDDS` BCn textures, `VEXE` x86/x64 BCJ2, tensors/audio/archives) + adaptive Zstd/LZMA2 selection |
| **Max** | `-p max` | Archival storage, smallest possible `.nzo` | Deepest ratio (`4/4` corpora smaller than `7-Zip -mx9` in benchmarks) at longer pack times |
| **Game-VFS** | `-p game-vfs` | Runtime asset streaming & `.nyzd` patches | `2 MiB` micro-solid blocks tuned for ~1 ms mount & high-speed random reads via `nyzro_sdk.dll` |

* **Supported Foreign Archives (`open`, `unpack`, `convert`):** `.zip`, `.rar` (RAR4 & RAR5), `.7z`, `.tar`, `.tar.gz`, `.tar.zst`, `.tar.xz`, `.tar.bz2`, `.gz`, `.zst`, `.xz`, and `.bz2` — including password-protected source archives (`--source-password` / `--source-password-env`).
* **Multi-Volume Splitting (`--split-mb`):** Splits large output archives into fixed-size volumes (`.nzo.001`, `.nzo.002`, …).
* **Selective Extract, Exclusions & Metadata:** Filter specific entries (`--filter` / `--files`), avoid double-nested folders (`--smart-extract`), resolve collisions (`--overwrite`), skip junk files (`--exclude`, `--exclude-junk`), and preserve timestamps/permissions (`--preserve-metadata`).
* **Opt-In Visually-Lossless Media Shrink (`--media-optimize` / Studio *Media Shrink*):** Already-compressed media (`.mp4`, `.mkv`, `.mov`, `.webm`, `.m4v`, `.jpg`, `.jpeg`, `.webp`) cannot shrink significantly via lossless compression alone. When opted in (`high`, `balanced`, or `max`, using GPU NVENC/AMF/QSV when available), Nyzro re-encodes media and replaces an entry **only if the result is >= 5% smaller (`< 95%` of original)**; in Studio Pack, a **5-second countdown confirmation modal** lets you run, skip, or cancel before re-encoding starts.

---

## 3. Data Integrity, Auto-Repair, Encryption & Safety Guards

* **SHA-256 Verify-on-Write (`--verify`):**
  * `full` *(default)*: 2x end-to-end verification (in-memory block verification + post-write disk readback verification).
  * `ram`: Fast single-pass in-memory verification before writing.
  * `skip`: Skip post-encode verify pass for maximum raw write speed.
* **Reed-Solomon Self-Healing Parity (`--recovery-percent`):** Embedded forward error correction (`0–50%`) enables automatic self-healing during `unpack` or `verify --repair` when storage sectors suffer bit rot. **Defaults to `3%` in Studio GUI** and **`0%` in CLI** (pass `--recovery-percent 3` in CLI to embed recovery shards).
* **AES-256-GCM + Argon2id Encryption (`--password` / `--password-env` / `--encrypt` / `--encrypt-headers`):** Strong authenticated encryption (`64 MiB` Argon2id default KDF) optionally encrypting filenames/manifests as well as payloads and `.nyzd` delta patches.
* **Malicious Archive Protection:** Automatic zip-bomb expansion ratio guard (`--max-expansion-ratio`, default `1000`), path-traversal blocking (`../`), and symlink escape protection (`--allow-symlinks` off by default).

---

## 4. Full CLI Command Reference (`nyzro.exe`)

All commands support `--json` for script/backup automation, and global `--debug` enables verbose diagnostics + pack/unpack performance trace recording.

```powershell
# Pack files or directories (with 3% recovery parity and 4 GiB volume split)
nyzro pack .\Assets -o .\Assets.nzo -p optimal --verify full --recovery-percent 3 --split-mb 4096

# Pack with opt-in Media Shrink, junk exclusion, and resource caps
nyzro pack .\Media -o .\Media.nzo --media-optimize --media-quality balanced --exclude-junk --cpu-limit 75

# Selective unpack with Smart Extract (every restored file verified via SHA-256)
nyzro unpack .\Assets.nzo -o .\Restored --filter "docs/*" --smart-extract

# List contents or inspect streams, transforms, encryption & ratio in O(1)
nyzro list .\Assets.nzo --long
nyzro inspect .\Assets.nzo

# Verify cryptographic integrity & auto-repair corrupted blocks via Reed-Solomon FEC
nyzro verify .\Assets.nzo --repair

# Convert existing .zip / .rar / .7z / .tar* / .gz / .zst / .xz / .bz2 to .nzo
nyzro convert .\LegacyPack.rar -o .\Assets.nzo -p optimal --source-password secret

# Create and apply serverless .nyzd binary delta patches (supports .nzo archives OR folder-to-folder diffs)
nyzro diff .\Build_v1.nzo .\Build_v2.nzo -o .\Update_v1_to_v2.nyzd
nyzro diff .\Build_v1_Dir .\Build_v2_Dir -o .\Update_v1_to_v2.nyzd
nyzro patch .\Build_v1.nzo .\Update_v1_to_v2.nyzd -o .\Build_v2.nzo

# Hardware calibration, file analysis & Explorer context-menu registration
nyzro calibrate --save
nyzro analyze .\SomeGameFile.dds
nyzro register-shell

# Hardware & engine benchmarks (GPU throughput & local profile suite)
nyzro gpu-bench --size-mb 64
nyzro engine-matrix-bench --suite

# Nyzro ML: Pack, inspect & GPU-benchmark .safetensors / .gguf / .onnx models in encrypted Zero-Disk .nzo (presets: fast | balanced | max)
nyzro ml-pack .\model.safetensors -o .\model.nzo --mode max --password secret --recovery-percent 3
nyzro ml-inspect .\model.nzo --password secret --json
nyzro ml-bench .\model.nzo --password secret --reps 20
```

---

## 5. Windows SmartScreen Verification

Nyzro is an independently bootstrapped project in its public test phase. Early preview binaries are not yet Authenticode code-signed, so Windows SmartScreen may show an *"Unknown publisher"* warning until stable milestone signing is added. Verify every official download from [GitHub Releases](https://github.com/NyboTV/Nyzro/releases) against `SHA256SUMS.txt`:

```powershell
Get-FileHash .\Nyzro-Setup-*-x64.exe -Algorithm SHA256
```

---

[Back to README](../README.md) · [Benchmarks & Methodology](BENCHMARKS.md) · [Serverless `.nyzd` Delta Patching](DELTA_PATCHING.md) · [Game VFS & SDK Guide](SDK_AND_VFS.md)
