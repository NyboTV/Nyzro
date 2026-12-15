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
# Developer: create a compact .nyzd patch between two .nzo releases OR directly between two build directories
nyzro diff .\Build_v1.nzo .\Build_v2.nzo -o .\Update_v1_to_v2.nyzd
nyzro diff .\Build_v1_Dir .\Build_v2_Dir -o .\Update_v1_to_v2.nyzd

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

## 4. Intelligent Universal Auto-Updater (3 Zero-Lock-In Modes)

Beyond manual `diff`/`patch` calls, `nyzro_sdk` ships a built-in **Universal Auto-Updater** (`nyzro_updater_*`) that gives non-Steam games (itch.io, MEGA, Patreon, Cloudflare R2, GitHub Releases, or custom launchers) full Steam-style binary delta patching — **with zero custom backend server**.

### Mode 1: Online Ed25519-Signed Manifests (GitHub Releases, Cloudflare R2, S3, BunnyCDN, Static HTTPS)
Host a tiny `manifest.json` alongside your `.nyzd` delta patches and full `.nzo` release files on any static HTTPS host. Nyzro automatically:
* Verifies the **Ed25519 manifest signature** against your pinned `public_key_b64` (rejecting tampered or MITM updates).
* Runs **Dijkstra shortest-byte path planning** across available single-hop deltas, multi-hop chains (`v1.0 -> v1.1 -> v1.2`), or full-archive fallback — always picking the smallest download automatically.
* Streams downloads with **HTTP `Range` (`206 Partial Content`) resume** + live Pause/Cancel (`NyzroJobControl`), verifies every SHA-256 digest, patches locally, and performs an **atomic swap with rollback safety**.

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
If your patches live behind MEGA links, itch.io/Patreon auth, or mobile HTTP clients (`UnityWebRequest` / `OkHttp`), let Nyzro handle **signature verification, multi-hop planning, and atomic patching** while your app downloads the bytes:

```python
# 1. Verify signed manifest and compute optimal download steps (URLs + expected SHA-256)
plan = sdk.updater_check(
    "https://your-site.example/manifest.json",
    current_version="1.1.0",
    public_key_b64=PINNED_PUBLIC_KEY_B64,
)
# 2. Download each planned .nyzd file using your own downloader (itch.io / MEGA / UnityWebRequest)
# 3. Apply each downloaded patch locally with SHA-256 verification & rollback protection
for step in plan["steps"]:
    local_patch = my_downloader.fetch(step["url"])
    sdk.updater_apply_local_patch(
        "./Data/game_assets.nzo",
        local_patch,
        expected_patch_sha256=step["sha256"],
    )
```

### Mode 3: Offline Drop-In Patcher (Zero Internet Required)
Distribute standalone `.nyzd` files on MEGA, itch.io, Patreon, or USB sticks. Pass either a single `.nyzd` file or a folder containing `.nyzd` patches to `updater_apply_local_patch("./Data/game_assets.nzo", "./patches/")` — Nyzro automatically detects the matching patch, verifies SHA-256, and swaps atomically without leaving broken builds on power loss.

### Built-In Turnkey Engine UIs & Templates
* **Unity:** `NyzroAutoUpdater` MonoBehaviour + `Tools -> Nyzro -> Game VFS Packer & Delta Builder` (includes built-in Ed25519 keygen & signed manifest generator).
* **Godot 4:** `NyzroUpdaterUi.gd` · **Unreal Engine 5:** Blueprint-callable `UNyzroUpdaterSubsystem`.
* **Ren'Py:** Drop-in `screen nyzro_updater` (`nyzro_renpy.rpy`) · **RPG Maker MZ / Electron:** `NyzroRpgMakerPlugin.js`.
* **Standalone Launcher Template:** [`nyzro-ffi/examples/standalone_updater/`](../nyzro-ffi/examples/standalone_updater/) (ready-to-customize C/C++/C#/Python launcher).

---

## 5. Verified Realistic Monolith & Multi-File Benchmarks

These measurements test real mutated builds (single `960.55 MiB` monolith bundle mutations, edited DLL bytes, JSON metadata, and internal texture payloads) rather than trivial single-file appends, verified 100% bit-exact across every restored file:

| Workload | Raw Dataset | Full `v2` `.nzo` | `.nyzd` Delta Patch | Bandwidth Saved | Diff Time | Apply Time |
|---|---:|---:|---:|---:|---:|---:|
| **Unity 6 3D Monolith (`world_scenes.bundle`)** *(4 KiB mid-bundle mutation, single monolith)* | 960.55 MiB | 460.36 MiB | **66.3 KiB** (`0.014%`) | **99.99%** | 5.33 s | 7.52 s |
| **Unity 3D Slice (121 files)** *(4 KiB mutated in DLLs + JSON + 64 KiB in `.assets`)* | 159.55 MiB | 36.69 MiB | **411.8 KiB** (`1.10%`) | **98.90%** | 0.37 s | 1.77 s |
| **DirectX 3D Game Assets (77 files)** *(updated `.xml` manifest + 32 KiB in `.dds` body)* | 251.58 MiB | 122.61 MiB | **405.2 KiB** (`0.32%`) | **99.68%** | 0.96 s | 3.18 s |
| **Godot 4 Indie Build (3.25 GiB Asset Pack)** *(+10 MiB update, media excluded)* | 3,247.41 MiB | 3,178.53 MiB | **11.31 MiB** (`0.36%`) | **99.64%** | 8.69 s | 20.61 s |

---

## 6. Honest Scope & Practical Notes

* **Base version matching:** A delta patch targets a specific base build (e.g. `v0.8 -> v0.9`). Players on `v0.8` apply the small `.nyzd` patch; users skipping several releases either download the latest full build or a cumulative `.nyzd` patch from an earlier milestone.
* **Archive format scope:** `nyzro diff` and `nyzro patch` operate on `.nzo` (and legacy `.nyz`/`.vtx`) archives (raw external `.pck`/`.pak` without `.nzo` are not diffed directly).
* **Already-compressed media note:** Unchanged `.mp4`, `.m4a`, `.png`, or `.jpg` entries inside an archive are reused 100% by hash during `nyzro diff` (adding **0 bytes** for untouched videos/media in updates). Newly added videos naturally still contribute their own compressed size to the patch.

---

[Back to README](../README.md) · [Benchmarks & Methodology](BENCHMARKS.md) · [Game VFS & SDK Guide](SDK_AND_VFS.md) · [Desktop Studio & CLI Reference](DESKTOP_AND_CLI.md)
