# Nyzro Game VFS & Delta Patch SDK — Unity UPM Package

> **30-Day Free Local Evaluation (No License Key Required):** Test locally at full hardware speed for 30 days with zero cloud telemetry. For commercial distribution or extended evaluation keys (`NYZLIC-1`), contact **`info@nyeo.eu`**.

---

## 5-Minute Unity Setup

### Option A: From `Nyzro-SDK-v0.1.12.zip` (Includes `nyzro_sdk.dll` + `.meta` Files)
1. Extract `Nyzro-SDK-v0.1.12.zip` and copy the `unity/` folder into a permanent folder (or `Packages/com.nyeo.nyzro.vfs/`).
2. In Unity: **Window -> Package Manager -> `+` -> Add package from disk...** -> select `unity/package.json`.
   *(In the downloaded release ZIP, `unity/Plugins/x86_64/nyzro_sdk.dll` and its `.meta` import settings are pre-configured.)*

### Option B: From GitHub Repository Source
1. The raw GitHub checkout omits compiled binaries. Download `Nyzro-SDK-v0.1.12.zip` from [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/tag/v0.1.12) and copy `bin/win-x64/nyzro_sdk.dll` into `nyzro-ffi/unity/Plugins/x86_64/nyzro_sdk.dll`.
2. Ensure **Inspector -> Plugin Import Settings** for `nyzro_sdk.dll` enables **Editor** and **Standalone (Windows x64)**.

---

## Pack Assets & Stream `AssetBundle`s in Unity

1. Open **Tools -> Nyzro -> Game VFS Packer & Delta Builder** inside Unity Editor to pack `Assets/NyzroSourceAssets` (or your `AssetBundles/` staging directory) into `Assets/StreamingAssets/game_assets.nzo` (`GameVfs` profile) or generate `.nyzd` binary delta patches asynchronously without freezing the Editor.
2. Add the **`NyzroVfsManager`** component to a scene object and stream bundles directly from memory via `AssetBundle.LoadFromStream` / `LoadFromStreamAsync`:

```csharp
using Nyeo.Nyzro;
using UnityEngine;

public sealed class LoadLevelExample : MonoBehaviour
{
    private UnityBundleStreamHandle _handle;

    private void Start()
    {
        var mount = NyzroVfsManager.Instance.DefaultMount;
        _handle = NyzroAssetBundleLoader.LoadBundle(mount, "bundles/level_01.bundle");
        var prefab = _handle.Bundle.LoadAsset<GameObject>("LevelRoot");
        Instantiate(prefab);
    }

    private void OnDestroy()
    {
        _handle?.Dispose();
    }
}
```

## License & Commercial Distribution

Governed by [`LICENSE_SDK_COMMERCIAL.md`](./LICENSE_SDK_COMMERCIAL.md). Local evaluation requires no key for 30 days. Shipping in public/commercial builds requires a written license from **NYEO Digital (`info@nyeo.eu`)**.
