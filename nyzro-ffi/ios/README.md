# Nyzro Game VFS & Delta Patch SDK — iOS Static Library & XCFramework

Pure-Rust CPU-only static libraries (`libnyzro_sdk.a`, `libnyzro_unpack.a`) packaged as multi-slice **Xcode XCFrameworks** (`ios-arm64` physical device + `ios-arm64-simulator` Apple Silicon Simulator).

> **No Apple Developer Account required to integrate:** The static libraries are unsigned by design; Xcode automatically links and signs them inside your own app bundle.

---

## Option A: Xcode / Swift (`NyzroSDK.xcframework`)

1. Drag **`NyzroSDK.xcframework`** into your Xcode target under **Frameworks, Libraries, and Embedded Content** (*Do Not Embed* — static library).
2. Add **`NyzroSdk.swift`** to your Swift target (the bundled `module.modulemap` automatically exposes `import NyzroSDK`).
3. Ensure **`Security.framework`** and **`Foundation.framework`** are linked (Xcode links both automatically for Swift/iOS apps).

```swift
import NyzroSDK

print("Nyzro SDK:", NyzroLicense.sdkVersion())

// Optional: activate an offline Ed25519 commercial license key
// try NyzroLicense.setLicenseKey("NYZLIC-2. ...")

let mount = try NyzroArchiveMount.open(path: packUrl.path, cacheMb: 64)
let configBytes = try mount.readEntry(path: "config/settings.json")
```

## Option B: Unity iOS (`Plugins/iOS/libnyzro_sdk.a`)

- Place `libnyzro_sdk.a` (`ios-arm64`) under `Assets/Plugins/iOS/` (or inside the Unity UPM `Plugins/iOS/` folder).
- `NyzroSdk.cs` automatically switches its P/Invoke target to **`"__Internal"`** when compiling for `UNITY_IOS`, `UNITY_TVOS`, or `UNITY_VISIONOS` outside the Editor.

## Option C: CMake / C / C++

`NyzroSDKConfig.cmake` automatically detects `IOS` and switches between `lib/ios-arm64/libnyzro_sdk.a` (device) and `lib/ios-sim-arm64/libnyzro_sdk.a` (simulator).

## Commercial Licensing

- **Free for 30-day local evaluation & hobby projects** under 50,000 EUR annual revenue.
- **Commercial offline keys (`NYZLIC-2`):** https://nyeo.eu/nyzro · `info@nyeo.eu`
- Full terms: see [`../../LICENSE_SDK_COMMERCIAL.md`](../../LICENSE_SDK_COMMERCIAL.md).
