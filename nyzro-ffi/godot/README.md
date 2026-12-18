# Nyzro Game VFS & Delta Patch SDK — Godot 4 Integration

> Mount compressed `.nzo` asset bundles in **< 1 ms** inside **Godot 4** (either **Godot 4 .NET C#** or **GDScript via C++ GDExtension**) and ship **99%+ smaller `.nyzd` binary delta patches** with **zero custom patch server** (MEGA, itch.io, Patreon, Gofile, GitHub Releases).  
> **Status (`v0.3.0`):** **Godot 4 .NET C# (`NyzroGodotVfs.cs`) Live-Verified** on `Godot 4.8-stable` (`0.16 ms` mount, `508.6 MiB/s` cold, `5,753.2 MiB/s` cached, `1.71 s` `.nyzd` delta patch + remount, `100%` SHA-256). *GDScript C++ GDExtension (`NyzroGodotExtension.hpp`) remains Source Preview (untested).*

---

## Option A: Godot 4 .NET / C# (Fastest Drop-In — Zero C++ Build)

1. From `Nyzro-SDK-vX.Y.Z.zip`, copy:
   * `csharp/NyzroSdk.cs` -> `res://Scripts/Nyzro/NyzroSdk.cs`
   * `godot/NyzroGodotVfs.cs` -> `res://Scripts/Nyzro/NyzroGodotVfs.cs`
   * Native library (`bin/win-x64/nyzro_sdk.dll`, and platform `.so`/`.dylib` alongside exported executables)
2. Add `NyzroGodotVfs.cs` as a **Project -> Project Settings -> Autoload** (`NyzroVfs`) or attach it to your bootstrap node.
3. Pack & stream or patch in C#:

```csharp
var vfs = GetNode<Nyeo.Nyzro.Godot.NyzroGodotVfs>("/root/NyzroVfs");
vfs.MountPack("dlc", "user://packs/content_v1.nzo");

byte[] rawJson = vfs.ReadEntryBytes("dlc", "configs/items.json");
string dirJson = vfs.ListDirJson("dlc");

// Apply a compact serverless .nyzd patch downloaded by the player:
vfs.ApplyDeltaPatch("user://packs/content_v1.nzo", "user://Update_v1_to_v2.nyzd", remountKey: "dlc");

// Or run full signed online auto-update (attach NyzroUpdaterUi.gd in GDScript to connect signals!):
vfs.ApplyUpdateAsync("https://example.com/nyzro-manifest.json", "1.0.0", "user://packs/content_v1.nzo", publicKeyB64: "...", remountKey: "dlc");
```

---

## Option B: GDScript via C++ GDExtension (`nyzro.gdextension` + `NyzroGodotExtension.hpp` + `module_registration.cpp` + `build_gdextension.*`)

1. `module_registration.cpp` (registering `NyzroVfsClient` via `nyzro_gdextension_init`) is included out of the box. Run `build_gdextension.ps1 -GodotCppDir <path-to-godot-cpp>` (Windows) or `./build_gdextension.sh <path-to-godot-cpp>` (Linux/macOS) against your matching `godot-cpp` branch (`4.2+`).
2. Attach `NyzroUpdaterUi.gd` to a UI Control (`ProgressBar` + `Label`) for ready-to-use auto-updater UI.
3. Place `nyzro.gdextension` and the built binaries under `res://addons/nyzro_vfs/`:

```gdscript
var vfs := NyzroVfsClient.new()
vfs.mount_archive("dlc", ProjectSettings.globalize_path("user://packs/assets.nzo"), "", 128, false)
var data: PackedByteArray = vfs.read_entry("dlc", "scenes/intro_data.bin")
```

---

## Practical Godot `.pck` vs `.nzo` Tip (No Recompression Overhead)

* Keep Godot's lightweight scripts/menus inside your main `.pck`, and move heavy **DLC packs, texture/3D libraries, audio packs, or custom data blobs** into `GameVfs` `.nzo` (`-p game-vfs`) — **14.9–28.1% smaller than `LZ4 -9`**, **~1 ms mount**, and **99%+ bandwidth savings** on `.nyzd` updates.
* **Already-compressed media (`.mp4`, `.webm`, `.ogg`, `.jpg`, `.png`):** Pack with `--exclude *.mp4` or fast `Store`/copy routing so you don't waste CPU recompressing videos, while unchanged videos still reuse **100% by SHA-256 hash** during `.nyzd` diffing (**0 bytes** re-downloaded for untouched videos!).
* **Android ARM64 / ARMv7:** Compile `nyzro-ffi` with `--no-default-features` (`cargo ndk -t arm64-v8a build --release -p nyzro-ffi --no-default-features`) to exclude desktop `wgpu`/shader runtime crates cleanly.

---

## Commercial Licensing & 30-Day Evaluation

* **30-Day Free Local Evaluation:** Zero key required during local development and testing.
* **Commercial Shipping (`Indie` / `Studio` / `Enterprise`):** Instant offline Ed25519 `NYZLIC-2` keys at **[https://nyeo.eu/nyzro](https://nyeo.eu/nyzro)** or via **`info@nyeo.eu`**. See [`../../LICENSE_SDK_COMMERCIAL.md`](../../LICENSE_SDK_COMMERCIAL.md).
