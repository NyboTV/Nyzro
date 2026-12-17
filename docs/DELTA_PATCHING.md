# Serverless Binary Delta Patching (`.nyzd`)

> Ship Steam-sized binary updates for large `.nzo` builds **without running your own patch server**. Ideal for **itch.io, Patreon, MEGA, Gofile, GitHub Releases, Cloudflare R2**, or any static file host.

## Contents

1. [How `.nyzd` Delta Patching Works](#1-how-nyzd-delta-patching-works)
2. [Comparison: Nyzro `.nyzd` vs. Standard Updaters vs. SteamPipe](#2-comparison-nyzro-nyzd-vs-standard-updaters-vs-steampipe)
3. [Step-by-Step Workflow (CLI & SDK)](#3-step-by-step-workflow-cli--sdk)
4. [Universal Auto-Updater (3 Zero-Lock-In Modes)](#4-universal-auto-updater-3-zero-lock-in-modes)
5. [Verified Realistic Delta Benchmarks](#5-verified-realistic-delta-benchmarks)
6. [Scope, Limitations & Practical Tips](#6-scope-limitations--practical-tips)

---

## 1. How `.nyzd` Delta Patching Works

When you release an update to a `3 GiB` game or dataset where only `50 MiB` actually changed, standard file hosts force returning users to re-download all `3+ GiB`.

Nyzro replaces full re-downloads with a completely serverless three-step workflow:

1. **Generate the diff (`nyzro diff`):** On your build machine, Nyzro compares `Build_v1.nzo` and `Build_v2.nzo` (or two build folders directly) at solid-block and FastCDC chunk granularity. It writes **only the changed chunks** plus compact reconstruction instructions into a tiny `.nyzd` patch file.
2. **Host anywhere:** Upload the full `Build_v2.nzo` for new users **and** the small `Update_v1_to_v2.nyzd` for returning users — no custom backend, no special CDN delta protocol, and no platform cut.
3. **Patch locally (`nyzro patch` or SDK):** On the user's machine, Nyzro reuses the unchanged `98%+` of bytes directly from their local `Build_v1.nzo`, applies the `.nyzd` patch, verifies every chunk's SHA-256 digest, and atomically swaps in the exact `Build_v2.nzo` (safe against power loss or aborted updates).

---

## 2. Comparison: Nyzro `.nyzd` vs. Standard Updaters vs. SteamPipe

| Capability | Standard App Auto-Updater | Steam (SteamPipe) | **Nyzro `.nyzd` Delta Patches** |
|---|---|---|---|
| **What gets downloaded** | Whole changed files (a 1 MB edit inside a 3 GB pack re-downloads 3 GB) | Changed binary chunks only | **Changed binary chunks only** |
| **Custom server / platform required?** | Yes (manifest/CDN server hosting full files) | **Locked to Steam** (store rules, platform client, revenue share) | **None required** — works on GitHub Releases, itch.io, Patreon, MEGA, R2/S3, or offline |
| **Encryption** | Depends on transport/host | Platform-managed | **Built-in AES-256-GCM** when source `.nzo` archives use `--password` |
| **Integrity guarantee** | File-level check | Platform verification | **Per-chunk + full archive SHA-256** & atomic swap with rollback safety |
| **Engine / VFS integration** | Separate files on disk | Platform-managed on disk | **Native `nyzro_sdk` C/C++/C#/Python/Engine APIs** + standalone `nyzro` CLI |

---

## 3. Step-by-Step Workflow (CLI & SDK)

### CLI Workflow (Zero Code Required)

```powershell
# Developer: build a .nyzd delta patch between two .nzo archives OR directly between two directories
nyzro diff .\Build_v1.nzo .\Build_v2.nzo -o .\Update_v1_to_v2.nyzd
nyzro diff .\Build_v1_Dir .\Build_v2_Dir -o .\Update_v1_to_v2.nyzd

# Player / User: apply the patch onto their existing local Build_v1.nzo
nyzro patch .\Build_v1.nzo .\Update_v1_to_v2.nyzd -o .\Build_v2.nzo

# Optional: verify full cryptographic integrity of the resulting archive
nyzro verify .\Build_v2.nzo
```

> **Encrypted Builds:** If your `.nzo` archives are encrypted (`--password` / `--password-env`), pass `--password` to `nyzro diff` and `nyzro patch`. Both the `.nyzd` delta payload and its manifest will be encrypted with AES-256-GCM.

### Direct SDK Integration (`nyzro_sdk`)

- **C ABI (`nyzro_sdk.h`):** `nyzro_create_delta_patch(...)` and `nyzro_apply_delta_patch(...)`
- **Engine Wrappers:** Unity (`nyzro-ffi/unity/`), Godot 4 (`nyzro-ffi/godot/`), Unreal Engine 5 (`nyzro-ffi/unreal/`), and Ren'Py (`nyzro-ffi/renpy/`) expose `ApplyDeltaPatch` directly alongside Zero-Disk `.nzo` mounting.
- **Python (`nyzro_sdk.py`):**

```python
from nyzro_sdk import NyzroSDK

sdk = NyzroSDK()
sdk.create_delta_patch("build_v1.nzo", "build_v2.nzo", "update_v1_to_v2.nyzd")
sdk.apply_delta_patch("build_v1.nzo", "update_v1_to_v2.nyzd", "build_v2_out.nzo")
```

---

## 4. Universal Auto-Updater (3 Zero-Lock-In Modes)

For games and apps that want automatic version checking and updating without building a custom backend, `nyzro_sdk` includes a built-in **Universal Auto-Updater** (`nyzro_updater_*`) with three deployment modes.

### Mode 1: Online Ed25519-Signed Manifests (GitHub Releases, R2, S3, BunnyCDN, Static HTTPS)

Host a tiny signed `manifest.json` next to your `.nyzd` patches and full `.nzo` releases on any static HTTPS host. Nyzro automatically:
- Verifies the **Ed25519 signature** against your pinned `public_key_b64` (blocking tampered or MITM updates).
- Runs **Dijkstra shortest-byte path planning** across single-hop deltas, multi-hop chains (`v1.0 → v1.1 → v1.2`), or full-archive fallbacks — always choosing the smallest download.
- Streams downloads with **HTTP `Range` (`206 Partial Content`) resume** + live Pause/Cancel (`NyzroJobControl`), verifies SHA-256, patches locally, and swaps atomically.

```python
from nyzro_sdk import NyzroSDK

sdk = NyzroSDK()

# 1. One-time developer setup: generate your Ed25519 release signing keypair
keys = sdk.updater_keygen()
# Embed keys["public_key_b64"] in your game/launcher; keep keys["private_key_b64"] offline!

# 2. At release time: sign manifest.json pointing to static URLs (GitHub Releases / R2 / CDN)
manifest = sdk.updater_build_manifest({
    "latest_version": "1.2.0",
    "private_key_b64": keys["private_key_b64"],
    "releases": [
        {"version": "1.2.0", "full_url": "https://cdn.example.com/game_v1.2.0.nzo", "full_size": 482000000, "full_sha256": "<sha256>"}
    ],
    "deltas": [
        {"from_version": "1.1.0", "to_version": "1.2.0", "url": "https://cdn.example.com/patch_1.1_to_1.2.nyzd", "size": 67890, "sha256": "<sha256>"}
    ]
})

# 3. Inside your game or launcher: 1 call checks, downloads, verifies & atomically patches
result = sdk.updater_apply(
    "https://cdn.example.com/manifest.json",
    current_version="1.1.0",
    target_archive="./Data/game_assets.nzo",
    public_key_b64=keys["public_key_b64"],
)
```

### Mode 2: Bring-Your-Own Downloader (MEGA, itch.io, Patreon, Authenticated Launchers, Android)

If your files live behind authenticated hosts or mobile HTTP stacks (`UnityWebRequest`, `OkHttp`), let Nyzro handle **signature verification, multi-hop planning, and atomic patching** while your own code downloads the files:

```python
# 1. Verify signed manifest and compute optimal download steps (URLs + expected SHA-256)
plan = sdk.updater_check(
    "https://your-site.example/manifest.json",
    current_version="1.1.0",
    public_key_b64=PINNED_PUBLIC_KEY_B64,
)

# 2. Download each planned .nyzd file with your own downloader and apply with SHA-256 verification
for step in plan["steps"]:
    local_patch = my_downloader.fetch(step["url"])
    sdk.updater_apply_local_patch(
        "./Data/game_assets.nzo",
        local_patch,
        expected_patch_sha256=step["sha256"],
    )
```

### Mode 3: Offline Drop-In Patcher (Zero Internet Required)

Distribute standalone `.nyzd` files on MEGA, itch.io, Patreon, or USB drives. Pass either a single `.nyzd` file or a folder containing patches to `updater_apply_local_patch("./Data/game_assets.nzo", "./patches/")` — Nyzro automatically detects the matching patch, verifies SHA-256, and swaps atomically without risking broken builds.

### Turnkey Engine UIs & Launcher Templates
- **Unity:** `NyzroAutoUpdater` MonoBehaviour + `Tools → Nyzro → Game VFS Packer & Delta Builder` (includes built-in Ed25519 keygen & signed manifest generator).
- **Godot 4:** `NyzroUpdaterUi.gd` · **Unreal Engine 5:** Blueprint-callable `UNyzroUpdaterSubsystem`.
- **Ren'Py:** Drop-in `screen nyzro_updater` (`nyzro_renpy.rpy`) · **RPG Maker MZ / Electron:** `NyzroRpgMakerPlugin.js`.
- **Standalone Launcher Template:** [`nyzro-ffi/examples/standalone_updater/`](../nyzro-ffi/examples/standalone_updater/) (ready-to-customize C/C++/C#/Python launcher).

---

## 5. Verified Realistic Delta Benchmarks

These measurements test **real mutated builds** (mid-bundle mutations inside a `960.55 MiB` monolith, edited DLL bytes, JSON metadata, and internal texture payloads) rather than trivial file appends — verified 100% bit-exact across every restored file:

| Workload | Raw Dataset | Full `v2` `.nzo` | `.nyzd` Delta Patch | Bandwidth Saved | Diff Time | Apply Time |
|---|---:|---:|---:|---:|---:|---:|
| **Unity 6 3D Monolith (`world_scenes.bundle`)** *(4 KiB mid-bundle mutation)* | 960.55 MiB | 460.36 MiB | **66.3 KiB** (`0.014%`) | **99.99%** | 5.33 s | 7.52 s |
| **Unity 3D Slice (121 files)** *(4 KiB DLL + JSON + 64 KiB `.assets` edits)* | 159.55 MiB | 36.69 MiB | **411.8 KiB** (`1.10%`) | **98.90%** | 0.37 s | 1.77 s |
| **DirectX 3D Game Assets (77 files)** *(updated `.xml` + 32 KiB `.dds` edit)* | 251.58 MiB | 122.61 MiB | **405.2 KiB** (`0.32%`) | **99.68%** | 0.96 s | 3.18 s |
| **Godot 4 Indie Build (3.25 GiB Asset Pack)** *(+10 MiB update, media excluded)* | 3,247.41 MiB | 3,178.53 MiB | **11.31 MiB** (`0.36%`) | **99.64%** | 8.69 s | 20.61 s |
| **Godot `.pck` Monolith (`3.24 GiB`, pre-compressed)** *(64 KiB mid-`.pck` edit)* | 3,317.76 MiB | 3,140.14 MiB | **214.0 KiB** (`0.007%`) | **99.993%** | 13.97 s | — |

---

## 6. Scope, Limitations & Practical Tips

- **Base Version Matching:** Every `.nyzd` patch binds cryptographically to its base container's manifest SHA-256 (`old_manifest_sha256`, e.g., `v1.0 → v1.1`). For players skipping multiple versions, either publish cumulative deltas (`v1.0 → latest`) or generate sequential hop deltas (`v1.1 → v1.2`) against the intermediate patched container so Dijkstra multi-hop planning can chain them automatically.
- **Archive Format Scope:** `nyzro diff` and `nyzro patch` operate on `.nzo` (and legacy `.nyz`/`.vtx`) containers or build directories (raw external `.pck`/`.pak` files without `.nzo` are not diffed directly).
- **Already-Compressed Media (`0`-Byte Reuse):** Untouched `.mp4`, `.m4a`, `.png`, or `.jpg` entries inside an archive are reused 100% by hash during `nyzro diff` — adding **0 bytes** to the patch. Newly added videos naturally contribute their own compressed size.

---

[Back to README](../README.md) · [Desktop Studio & CLI Reference](DESKTOP_AND_CLI.md) · [Game VFS & SDK Guide](SDK_AND_VFS.md) · [Verified Benchmarks](BENCHMARKS.md)
