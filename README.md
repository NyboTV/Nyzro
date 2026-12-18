# Nyzro Game VFS & Delta Patch SDK — Unity UPM Package

> **30-Day Free Local Evaluation (No License Key Required):** Test locally at full hardware speed for 30 days with zero cloud telemetry. For commercial distribution or extended evaluation keys (`NYZLIC-1`), contact **`info@nyeo.eu`**.

---

## 5-Minute Unity Setup

### Option A: From `Nyzro-SDK-vX.Y.Z.zip` (Includes `nyzro_sdk.dll` + `.meta` Files)
1. Extract `Nyzro-SDK-vX.Y.Z.zip` and copy the `unity/` folder into a permanent folder (or `Packages/com.nyeo.nyzro.vfs/`).
2. In Unity: **Window -> Package Manager -> `+` -> Add package from disk...** -> select `unity/package.json`.
   *(In the downloaded release ZIP, `unity/Plugins/x86_64/nyzro_sdk.dll`, its `.meta` import settings, and `Runtime/link.xml` IL2CPP stripping protection are pre-configured.)*

### Option B: From GitHub Repository Source
1. The raw GitHub checkout omits compiled binaries. Download the latest `Nyzro-SDK-vX.Y.Z.zip` from [GitHub Releases](https://github.com/NyboTV/Nyzro/releases/latest) and copy `bin/win-x64/nyzro_sdk.dll` into `nyzro-ffi/unity/Plugins/x86_64/nyzro_sdk.dll`.
2. Ensure **Inspector -> Plugin Import Settings** for `nyzro_sdk.dll` enables **Editor** and **Standalone (Windows x64)**.

---

## Pack Assets & Stream `AssetBundle`s in Unity

1. Open **Tools -> Nyzro -> Game VFS Packer & Delta Builder** inside Unity Editor. Use **Step 0 (Optional)** to export tagged `UncompressedAssetBundle` bundles (if you have not exported bundles yet), then run **Step 1** to pack into `Assets/StreamingAssets/game_assets.nzo` (`GameVfs` profile) or generate `.nyzd` binary delta patches asynchronously without freezing the Editor.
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

### Early Scene Bundle Bootstrap (`BeforeSceneLoad`)

```csharp
using System.IO;
using Nyeo.Nyzro;
using UnityEngine;

public static class NyzroSceneVfsBootstrap
{
    private static NyzroVfsHost _host;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    private static void MountScenes()
    {
        string path = Path.Combine(Application.streamingAssetsPath, "game_scenes.nzo");
        if (!File.Exists(path)) return;
        _host = new NyzroVfsHost();
        var mount = _host.MountArchive("scenes", path, useGpu: false, cacheMb: 128);
        NyzroAssetBundleLoader.LoadBundle(mount, "world_scenes.bundle");
    }
}
```

## License & Commercial Distribution

Governed by [`LICENSE_SDK_COMMERCIAL.md`](./LICENSE_SDK_COMMERCIAL.md). Local evaluation requires no key for 30 days. Shipping in public/commercial builds requires a written license from **Nyeo (`info@nyeo.eu`)**.
