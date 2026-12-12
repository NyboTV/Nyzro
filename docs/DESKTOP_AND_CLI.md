# Desktop Studio, Setup & CLI Reference (`.nzo`)

> Native pure-Rust archiver (`NyzroStudio.exe` / `nyzro.exe`) with custom Win32 frameless UI on Windows x64 and cross-platform `eframe` host readiness for Linux/macOS. **100% free forever for personal, non-commercial use** — zero nag screens, zero trial popups, no license keys.

---

## 1. Desktop Studio & Smart Installer

* **Installer (`Nyzro-Setup-0.1.12-x64.exe`):** Multi-step setup wizard (`Welcome` -> `License` -> `Options` -> `Install` -> `Done`), Express or custom path/components, optional Windows 11 Explorer shell menu (`.nzo`, `.zip`, `.rar`, `.7z`, `.tar*`, `.gz`, `.zst`, `.xz`, `.bz2`), clean directory migration when changing install locations, and opt-out Auto-Update check.
* **Portable Bundle (`Nyzro-0.1.12-Windows-x64-Portable.zip`):** Zero registry writes (`nyzro.exe`, `NyzroStudio.exe`, `nyzro_sdk.dll`).
* **Hardware Calibration (`Calibrate`):** Automatically benchmarks storage (NVMe/SSD/HDD read+write), CPU core scaling knee, RAM budget, and Vulkan/DX12 GPU compute speed so settings adapt cleanly to weak laptops and multi-core workstations alike.
* **Game Mode Auto-Throttle:** Detects fullscreen games/presentations and throttles background compression cleanly so active gaming stays smooth.

---

## 2. Compression Profiles

| Profile | CLI Flag | Best Used For | Behavior |
|---|---|---|---|
| **Fast** | `-p fast` | Daily backups, fast sharing, large mixed folders | Maximum throughput, ultra-fast unpack, fast-skip on incompressible media |
| **Optimal** *(Recommended)* | `-p optimal` | Balanced everyday archiving | Semantic preconditioning (`VDDS` BCn textures, `VEXE` x86/x64 BCJ2, tensors/audio/archives) + adaptive Zstd/LZMA2 selection |
| **Max** | `-p max` | Archival storage, smallest possible `.nzo` | Deepest ratio (`4/4` corpora smaller than `7-Zip -mx9` in benchmarks) at longer pack times |
| **Game-VFS** | `-p game-vfs` | Runtime asset streaming & `.nyzd` patches | `2 MiB` micro-solid blocks tuned for ~1 ms mount & high-speed random reads via `nyzro_sdk.dll` |

> **Note on already-compressed media (`.mp4`, `.mkv`, `.jpg`, `.webp`):** Lossless archiving cannot shrink pre-compressed video streams significantly (~1–3%). Nyzro automatically detects high-entropy payloads to avoid wasting time; an opt-in visually-lossless media shrink pass is available separately in Studio/CLI (`--media-optimize`).

---

## 3. Data Integrity, Auto-Repair & Encryption

* **SHA-256 Verify-on-Write (`--verify`):**
  * `full` *(default)*: 2x end-to-end verification (in-memory block verification + post-write disk readback verification).
  * `ram`: Fast single-pass in-memory verification before writing.
  * `skip`: Skip post-encode verify pass for maximum raw write speed.
* **3% Reed-Solomon Parity (`--recovery-percent`):** Embedded forward error correction (`0–50%`, default `3%`) enables automatic self-healing during `nyzro unpack` or `nyzro verify --repair` if sectors suffer bit rot.
* **AES-256-GCM Encryption (`--password` / `--password-env` / `--encrypt-headers`):** Strong authenticated encryption with Argon2id key derivation covering payloads, filenames/manifests, and `.nyzd` delta patches.

---

## 4. CLI Command Reference (`nyzro.exe`)

```powershell
# Pack files or directories
nyzro pack .\Assets -o .\Assets.nzo -p optimal --verify full

# Unpack an archive (full SHA-256 check on every restored file)
nyzro unpack .\Assets.nzo -o .\Restored

# List contents or inspect streams, transforms & compression ratio in O(1)
nyzro list .\Assets.nzo --long
nyzro inspect .\Assets.nzo

# Verify integrity & auto-repair corrupted blocks via Reed-Solomon FEC
nyzro verify .\Assets.nzo --repair

# Convert existing .zip / .7z / .rar / .tar* / .gz / .zst / .xz / .bz2 to .nzo
nyzro convert .\LegacyPack.zip -o .\Assets.nzo -p optimal

# Create and apply serverless .nyzd binary delta patches
nyzro diff .\Build_v1.nzo .\Build_v2.nzo -o .\Update_v1_to_v2.nyzd
nyzro patch .\Build_v1.nzo .\Update_v1_to_v2.nyzd -o .\Build_v2.nzo

# Run local hardware calibration or profile a single file
nyzro calibrate --save
nyzro analyze .\SomeGameFile.dds
```

---

## 5. Windows SmartScreen Verification

Nyzro is an independently bootstrapped project in its public test phase. Early preview binaries are not yet Authenticode code-signed, so Windows SmartScreen may show an *"Unknown publisher"* warning until stable milestone signing is added. Verify every official download from [GitHub Releases](https://github.com/NyboTV/Nyzro/releases) against `SHA256SUMS.txt`:

```powershell
Get-FileHash .\Nyzro-Setup-0.1.12-x64.exe -Algorithm SHA256
```

---

[Back to README](../README.md) · [Benchmarks & Methodology](BENCHMARKS.md) · [Serverless `.nyzd` Delta Patching](DELTA_PATCHING.md) · [Game VFS & SDK Guide](SDK_AND_VFS.md)
