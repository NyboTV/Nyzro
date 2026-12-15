# Nyzro Game VFS & Delta Patch SDK — Ren'Py 8.x Integration

> Mount compressed `.nzo` asset/episode packs directly in **Ren'Py 8.x (Python 3)** with full `images/` auto-discovery (`listdirfiles`), seekable zero-RAM-spike streaming (`open_stream`) for large audio/video clips, automatic **crash-safe graceful fallback** on unsupported/APK builds, and **sub-megabyte `.nyzd` binary delta patches** hosted on **MEGA, itch.io, Patreon, Gofile, or GitHub Releases** — without running a patch server.  
> **Status (`v0.2.4`):** **Live-Verified** on `Ren'Py 8.3.7` — official `lint` passed (`0` errors), automatic `renpy.has_image()` discovery via `listdirfiles()` hook, `BufferedReader(open_stream)` seekable streaming (`397.7 MiB/s` cached on 4 MiB media, `1,559.9 MiB/s` cached on small assets), `0.57 s` `.nyzd` delta patch + live remount (`100%` SHA-256), and crash-safe missing-DLL/APK fallback verified.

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
      linux-x64/libnyzro_sdk.so
      macos-arm64/libnyzro_sdk.dylib
      android-arm64/libnyzro_sdk.so     (optional; fallback keeps standard .rpa working if omitted)
    packs/
      assets_main.nzo
```

---

## 2. Quick Usage in Ren'Py (`script.rpy` or `00_nyzro_init.rpy`)

Mount and register the loader at `init -40 python:` so **Ren'Py's automatic `images/` discovery, audio lookup, and main menu** resolve assets from `.nzo` immediately on launch:

```python
init -40 python:
    import os

    # Optional during 30-day local evaluation & under €50k LTM; required for commercial shipping above €50k:
    # nyzro_vfs.sdk(license_key="NYZLIC-1.<payload>.<sig>", safe=True)

    pack_path = os.path.join(config.gamedir, "packs", "assets_main.nzo")
    if nyzro_vfs.mount("main", pack_path, cache_mb=128, safe=True):
        # Transparently hooks renpy.loader.load_core, loadable, AND listdirfiles (auto images/ discovery)
        # Entries >= 1 MiB (e.g. .webm/.mp4/.ogg) stream via BufferedReader(open_stream) without RAM spikes
        nyzro_vfs.register_loader("main")
```

### Non-Blocking In-Game Auto-Updater Screen

`screen nyzro_updater(...)` runs checks & downloads on a background daemon thread with a live progress bar (never freezes the Ren'Py UI):

```python
# Call from your Main Menu or Preferences screen:
# textbutton "Check for Updates" action ShowMenu("nyzro_updater",
#     "https://example.com/update.json", config.version,
#     os.path.join(config.gamedir, "packs", "assets_main.nzo"))
```

### Offline Drop-In `.nyzd` Patch Flow (MEGA / itch.io / Patreon)

```python
label apply_downloaded_patch:
    python:
        base_nzo = os.path.join(config.gamedir, "packs", "assets_main.nzo")
        patch_file = renpy.input("Path to Update_v2.nyzd:", length=260).strip().strip('"')
        if os.path.isfile(patch_file):
            report = nyzro_vfs.apply_delta_patch(
                base_nzo,
                patch_file,
                remount_key="main",
            )
            renpy.notify("Updated cleanly! (%d bytes reused)" % report.get("reused_bytes", 0))
    return
```

---

## 3. Crash-Safe Graceful Fallback (Windows / Linux / macOS / Android APK)

`nyzro_renpy.rpy` uses **one shared codebase across all platforms** with automatic graceful fallback (`safe=True` by default):

* If `libnyzro_sdk.so` / `.dll` / `.dylib` cannot load on an unsupported device, or if `assets_main.nzo` is not shipped in a specific build (for example, an **Android APK** where you prefer Ren'Py's built-in `.rpa` packaging), `nyzro_vfs.mount()` returns `None`, sets `nyzro_vfs.available = False` + `nyzro_vfs.last_error`, and **never crashes the game**.
* Every `renpy.loader` call (`load_core`, `loadable`, `listdirfiles`) falls straight back to Ren'Py's original loader — so standard `game/` files and `.rpa` archives work completely unchanged.
* **Recommended multi-platform `options.rpy` setup:** Ship `.nzo` on PC (`windows` / `linux` / `mac`) and either `.nzo` + `android-arm64/libnyzro_sdk.so` OR classic `.rpa` on `android` — zero `#ifdef` changes in your game scripts.

---

## 4. Serverless Patch Workflow for MEGA / itch.io / Patreon Releases

1. **Pack release v1:**
   `nyzro pack .\game\images .\game\audio -o game\packs\assets_main.nzo -p game-vfs`
   *(Already-compressed `.webm`/`.mp4`/`.webp`/`.opus` entries automatically fast-store in seconds and stream via `open_stream` with zero RAM spike; uncompressed/partially compressed assets shrink dramatically.)*
2. **Generate compact patch for v2:**
   `nyzro diff .\assets_v1.nzo .\assets_v2.nzo -o Update_v1_to_v2.nyzd`
3. **Upload both files:**
   * New players download the full build.
   * Returning players download **only** `Update_v1_to_v2.nyzd` (typically KB to a few MB instead of multiple GB).

---

## 5. Notes on `.rpa`, `.rpyc` & Python Version

* **Ren'Py 8.x (Python 3)** is required (`nyzro_sdk.py` uses Python 3 syntax; legacy Ren'Py 7 / Python 2.7 is not supported).
* Existing `.rpa` archives can coexist alongside `.nzo` packs (`nyzro_renpy.rpy` checks mounted `.nzo` packs first and falls back to `.rpa` / loose files).
* Keep `.rpyc` compiled scripts in Ren'Py's normal `game/` folder (or standard `.rpa`) so Ren'Py initializes `nyzro_renpy.rpy` cleanly at `init -50 python:`.

---

## 6. Licensing & Free Evaluation

* **30-Day Free Local Evaluation & Community Free Tier (`€0` under `€50,000` LTM):** Test locally out of the box with no key or registration; public indie/hobby releases under `€50,000` trailing 12-month revenue are free with a *"Powered by Nyzro"* credit.
* **Commercial Shipping (`0%` Royalties, Offline Ed25519 Keys — Zero Cloud DRM):** Contact **`info@nyeo.eu`** or [Discord](https://discord.gg/cNv8P6ecm2). Existing shipped builds keep running forever even if optional update maintenance expires. See [`../../LICENSE_SDK_COMMERCIAL.md`](../../LICENSE_SDK_COMMERCIAL.md).
