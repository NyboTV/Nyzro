# Nyzro Game VFS & Delta Patch SDK — Unreal Engine 5 Integration (`v0.1.12`)

> Integrate Nyzro's **~1 ms Zero-Disk `.nzo` VFS** and **serverless `.nyzd` binary delta patching** directly into **Unreal Engine 5** (`Win64` prebuilt + cross-platform `Linux`, `Mac`, `Android` module rules).

---

## 1. Setup Inside Your UE5 Project

1. Copy `Nyzro-SDK-v0.1.12/unreal/` to `YourProject/Plugins/NyzroVfs/`.
2. Copy `Nyzro-SDK-v0.1.12/{include,cpp,bin,lib}` into:
   `YourProject/Plugins/NyzroVfs/ThirdParty/NyzroSDK/`
3. Add `"NyzroVfs"` to `PublicDependencyModuleNames` in your game module `.Build.cs` and regenerate project files.

---

## 2. Example Usage (`NyzroUnrealVfs.h` & Blueprint `UNyzroUpdaterSubsystem`)

For Blueprints & UMG launch screens, use the included **`UNyzroUpdaterSubsystem`** (`UGameInstanceSubsystem`): call `CheckForUpdate`, `ApplyUpdateAsync` (fires `OnUpdateProgress`, `OnUpdateCompleted`, `OnUpdateFailed` on GameThread), `ApplyLocalPatch`, `MountPack`, and `ReadEntryBytes` directly from Blueprint nodes. For C++ streaming:

```cpp
#include "NyzroUnrealVfs.h"

void StreamFromNzoPack()
{
    // Optional during 30-day local evaluation; required when shipping commercially:
    // NyzroUE::SetLicenseKey(TEXT("NYZLIC-1.<payload>.<sig>"));

    auto Mount = NyzroUE::FNyzroArchiveMount::Mount(
        FPaths::ProjectContentDir() / TEXT("Packs/WorldData.nzo"),
        TEXT(""),
        false, // keep GPU free for Unreal Engine rendering
        256    // LRU block cache in MiB
    );

    TArray<uint8> HeaderBytes = Mount.ReadRange(TEXT("meshes/hero_chunk.bin"), 0, 4096);
}
```

---

## 3. Gameplay GPU / Frame-Time Safety

* `NyzroUE::FNyzroArchiveMount::Mount` automatically applies `set_gameplay_safe_budget()` (`2` concurrent workers, `200 MiB/s` decode cap, `bAllowGpu = false`) so background asset streaming never steals VRAM/compute shaders or stalls frame pacing.
* Adjust dynamically anytime via `Mount.SetBudget(maxDecodes, maxMbPerSec, bAllowGpu)` (`0` = unlimited).

---

## 4. Commercial Licensing & 30-Day Evaluation

* **30-Day Free Local Evaluation:** Zero license key required for local studio evaluation.
* **Commercial Shipping (`Indie` / `Studio` / `Enterprise`):** Email **`info@nyeo.eu`** ([NYEO Digital](https://nyeo.eu)) for an offline Ed25519 `NYZLIC-1` token. See [`../../LICENSE_SDK_COMMERCIAL.md`](../../LICENSE_SDK_COMMERCIAL.md).
