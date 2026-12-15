# Nyzro Game VFS & Delta Patch SDK — Ren'Py Integration

> Mount compressed `.nzo` DLC/asset packs directly in Ren'Py and let returning players apply **sub-megabyte `.nyzd` binary delta patches** downloaded from **MEGA, itch.io, Patreon, Gofile, or GitHub Releases** — without setting up your own patch server.  
> **Status (`v0.2.4`):** **Live-Verified** on `Ren'Py 8.3.7` (official `lint` + live `renpy.loader.load_core()` hook passed; `0.26 ms` mount, `419.8 MiB/s` cold, `1,559.9 MiB/s` cached, `1.61 s` `.nyzd` delta patch + remount, `100%` SHA-256).

---

## 1. Bundle Layout Inside Your Ren'Py Project

From `Nyzro-SDK-vX.Y.Z.zip`, copy:

```text
YourRenpyGame/
  game/
    nyzro/
      nyzro_sdk.py          <- from Nyzro-SDK-vX.Y.Z/python/nyzro_sdk.py
      nyzro_renpy.rpy       <- from Nyzro-SDK-vX.Y.Z/renpy/nyzro_renpy.rpy
    libs/
      win-x64/nyzro_sdk.dll
      linux-x64/libnyzro_sdk.so         (built from cross-platform CI / Linux target)
      macos-arm64/libnyzro_sdk.dylib    (built from cross-platform CI / macOS target)
      android-arm64/libnyzro_sdk.so     (built with --no-default-features / Android NDK)
    packs/
      episodes_base.nzo
```

---

## 2. Quick Usage in Ren'Py (`script.rpy`)

```python
init python:
    # Optional during 30-day local evaluation; required when shipping commercially:
    # nyzro_vfs.sdk(license_key="NYZLIC-1.<payload>.<sig>")
    pass

label after_load:
    python:
        pack_path = os.path.join(config.gamedir, "packs", "episodes_base.nzo")
        if os.path.isfile(pack_path):
            nyzro_vfs.mount("episodes", pack_path, cache_mb=64)
            # Optional: resolve standard Ren'Py images/audio transparently from .nzo:
            nyzro_vfs.register_loader("episodes")
    return

# Show the built-in in-game Auto-Updater screen:
# call screen nyzro_updater("https://example.com/update.json", "1.0.0", config.gamedir + "/packs/episodes_base.nzo")

label apply_downloaded_patch:
    python:
        base_nzo = os.path.join(config.gamedir, "packs", "episodes_base.nzo")
        patch_file = renpy.input("Path to Update_v2.nyzd:", length=260).strip().strip('"')
        if os.path.isfile(patch_file):
            report = nyzro_vfs.apply_delta_patch(
                base_nzo,
                patch_file,
                remount_key="episodes",
            )
            renpy.notify("Nyzro updated pack cleanly! (%d bytes reused)" % report.get("reused_bytes", 0))
    return
```

---

## 3. Serverless Patch Workflow for MEGA / itch.io / Patreon Releases

1. **Pack release v1:**
   `nyzro pack .\EpisodeAssets_v1 -o episodes_base.nzo -p game-vfs --exclude *.mp4 --exclude *.webm`
   *(Videos and already-compressed `.webp`/`.opus` files should be left in `game-vfs` fast store/copy mode so packing finishes in seconds with zero CPU waste.)*
2. **Generate compact patch for v2:**
   `nyzro diff .\episodes_v1.nzo .\episodes_v2.nzo -o Update_v1_to_v2.nyzd`
3. **Upload both files:**
   * New players download `episodes_v2.nzo` (or full archive).
   * Returning players download **only** `Update_v1_to_v2.nyzd` and run `nyzro patch` (Studio/CLI) or trigger your in-game `"Apply Update (.nyzd)"` button.

---

## 4. Notes on `.rpa` & `.rpyc`

* Existing `.rpa` archives can stay untouched alongside `.nzo` extension packs, or you can consolidate unpacked mod/DLC asset folders into `.nzo` using `game-vfs` profile for sub-millisecond mounts and `.nyzd` delta updates.
* `.rpyc` files are small compiled Ren'Py bytecode scripts — keep them in Ren'Py's normal `game/` folder (or standard `.rpa`) so Ren'Py's script loader initializes cleanly before `init -50 python:` runs `nyzro_renpy.rpy`.

---

## 5. Commercial Licensing & 30-Day Free Trial

* **Free 30-Day Local Evaluation:** Full speed with zero license key required while developing locally.
* **Commercial Shipping (`Indie` / `Studio` / `Enterprise`):** Contact **`info@nyeo.eu`** ([Nyeo](https://nyeo.eu)) for an offline Ed25519 `NYZLIC-1` token. See [`../../LICENSE_SDK_COMMERCIAL.md`](../../LICENSE_SDK_COMMERCIAL.md).
