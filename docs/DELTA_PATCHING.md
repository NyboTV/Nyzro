# Serverless Binary Delta Patching (`.nyzd`)

> Ship Steam-sized binary updates for large `.nzo` builds **without running your own patch server**. Ideal for **itch.io, Patreon, MEGA, Gofile, GitHub Releases**, or static object storage.

---

## 1. How `.nyzd` Diffs & Patches Work

When you ship a `3 GiB` game or dataset update where only `50 MiB` of assets changed, most standalone distributors force players to download the full `3+ GiB` archive all over again.

Nyzro solves this with a completely offline two-file workflow:

1. **Developer side (`nyzro diff`):** Nyzro compares `Build_v1.nzo` and `Build_v2.nzo` at solid-block and FastCDC chunk granularity, writing **only** new/changed chunks plus lightweight reconstruction instructions into a compact `.nyzd` patch file.
2. **Hosting (any file host):** Upload the full `Build_v2.nzo` for first-time users **and** the tiny `Update_v1_to_v2.nyzd` patch for returning users — **zero custom backend, zero CDN delta protocol, zero platform cut**.
3. **Player side (`nyzro patch` or in-app SDK):** Nyzro reads the unchanged `98%+` of data directly from `Build_v1.nzo` on the user's local drive, combines it with the small `.nyzd` patch, verifies every chunk's SHA-256 digest, and atomically writes the exact `Build_v2.nzo`.

---

## 2. Comparison: Nyzro `.nyzd` vs. Standard Updaters vs. SteamPipe

| Capability | Standard App Auto-Updater | Steam (SteamPipe) | **Nyzro `.nyzd` Delta Patches** |
|---|---|---|---|
| **What gets downloaded** | Whole changed files (if a 3 GB bundle changes by 1 MB, users download 3 GB) | Changed binary chunks only | **Changed binary chunks only** |
| **Custom server / platform required?** | Yes (manifest/CDN server hosting full files) | **Locked to Steam** (store rules, platform client, revenue share) | **None required** — works on MEGA, itch.io, Patreon, GitHub Releases, or offline |
| **Encryption** | Depends on transport/host | Platform-managed | **Built-in AES-256-GCM** when source `.nzo` archives use `--password` |
| **Integrity guarantee** | File-level check | Platform verification | **Per-chunk + full archive SHA-256** & atomic swap (safe against power loss/aborts) |
| **Engine / VFS integration** | Separate files on disk | Platform-managed on disk | **Native `nyzro_sdk.dll` C/C++/C#/Python APIs** + standalone `nyzro` CLI |

---

## 3. Step-by-Step Workflow

### CLI (No Engine Code Required for Archive Updates)

```powershell
# Developer: create a compact .nyzd patch between two .nzo releases
nyzro diff .\Build_v1.nzo .\Build_v2.nzo -o .\Update_v1_to_v2.nyzd

# Player: apply the patch locally onto their existing Build_v1.nzo
nyzro patch .\Build_v1.nzo .\Update_v1_to_v2.nyzd -o .\Build_v2.nzo

# Optional: verify integrity of the resulting build
nyzro verify .\Build_v2.nzo
```

If source archives are password-protected (`--password` / `--password-env`), pass `--password` to `nyzro diff` and `nyzro patch`; the resulting `.nyzd` delta payload and manifest are encrypted with AES-256-GCM as well.

### In-App / Launcher SDK Integration (`nyzro_sdk.dll`)

* **C ABI (`nyzro_sdk.h`):** `nyzro_create_delta_patch(...)` and `nyzro_apply_delta_patch(...)`
* **Python (`nyzro_sdk.py`):**

```python
from nyzro_sdk import NyzroSDK

sdk = NyzroSDK()
sdk.create_delta_patch("build_v1.nzo", "build_v2.nzo", "update_v1_to_v2.nyzd")
sdk.apply_delta_patch("build_v1.nzo", "update_v1_to_v2.nyzd", "build_v2_out.nzo")
```

* **Unity (`nyzro-ffi/unity/`), Godot 4 (`nyzro-ffi/godot/`), Unreal Engine 5 (`nyzro-ffi/unreal/`), & Ren'Py (`nyzro-ffi/renpy/`):** Turnkey wrappers exposing `ApplyDeltaPatch` directly alongside Zero-Disk `.nzo` mounting.

---

## 4. Verified Realistic Monolith & Multi-File Benchmarks

These measurements test real mutated builds (single `960.55 MiB` monolith bundle mutations, edited DLL bytes, JSON metadata, and internal texture payloads) rather than trivial single-file appends, verified 100% bit-exact across every restored file:

| Workload | Raw Dataset | Full `v2` `.nzo` | `.nyzd` Delta Patch | Bandwidth Saved | Diff Time | Apply Time |
|---|---:|---:|---:|---:|---:|---:|
| **Unity 6 3D Monolith (`world_scenes.bundle`)** *(4 KiB mid-bundle mutation, single monolith)* | 960.55 MiB | 460.36 MiB | **66.3 KiB** (`0.014%`) | **99.99%** | 5.33 s | 7.52 s |
| **Unity Slice (*FOUNDRY*, 121 files)** *(4 KiB mutated in DLLs + JSON + 64 KiB in `.assets`)* | 159.55 MiB | 36.69 MiB | **411.8 KiB** (`1.10%`) | **98.90%** | 0.37 s | 1.77 s |
| **DirectX Game Assets (*FS25*, 77 files)** *(updated `.xml` manifest + 32 KiB in `.dds` body)* | 251.58 MiB | 122.61 MiB | **405.2 KiB** (`0.32%`) | **99.68%** | 0.96 s | 3.18 s |
| **Godot 4 Indie Build (3.25 GiB Asset Pack)** *(+10 MiB update, media excluded)* | 3,247.41 MiB | 3,178.53 MiB | **11.31 MiB** (`0.36%`) | **99.64%** | 8.69 s | 20.61 s |

---

## 5. Honest Scope & Practical Notes

* **Base version matching:** A delta patch targets a specific base build (e.g. `v0.8 -> v0.9`). Players on `v0.8` apply the small `.nyzd` patch; users skipping several releases either download the latest full build or a cumulative `.nyzd` patch from an earlier milestone.
* **Archive format scope:** `nyzro diff` and `nyzro patch` operate on `.nzo` (and legacy `.nyz`/`.vtx`) archives (raw external `.pck`/`.pak` without `.nzo` are not diffed directly).
* **Already-compressed media note:** Unchanged `.mp4`, `.m4a`, `.png`, or `.jpg` entries inside an archive are reused 100% by hash during `nyzro diff` (adding **0 bytes** for untouched videos/media in updates). Newly added videos naturally still contribute their own compressed size to the patch.

---

[Back to README](../README.md) · [Benchmarks & Methodology](BENCHMARKS.md) · [Game VFS & SDK Guide](SDK_AND_VFS.md) · [Desktop Studio & CLI Reference](DESKTOP_AND_CLI.md)
