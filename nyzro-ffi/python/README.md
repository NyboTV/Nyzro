# Nyzro SDK for Python (`nyzro-sdk`)

Pure-Rust lossless **Zero-Disk Game VFS (`.nzo`)**, **Binary Delta Patching (`.nyzd`)**, and **AI/ML Zero-Disk Model Streaming & Tensor Delta Patching (`.nyzdelta`)** — pre-bundled with native shared libraries for Windows x64 (`nyzro_sdk.dll`), Linux x64 (`libnyzro_sdk.so`), and macOS ARM64 (`libnyzro_sdk.dylib`).

## Installation

```bash
pip install nyzro-sdk
```

No C compiler, Rust toolchain, or external downloads required — the wheel ships with the native library for your platform inside `nyzro_sdk_native/`.

## Quickstart — Archive & Zero-Disk VFS

```python
import nyzro_sdk

sdk = nyzro_sdk.NyzroSDK()
print("Nyzro SDK:", sdk.version())

# Optional: activate a commercial offline NYZLIC-2 key
# sdk.set_license_key("NYZLIC-2. ...")

# Pack a folder into a compressed .nzo archive
sdk.pack_path("./assets", "./assets.nzo", profile=nyzro_sdk.PROFILE_GAME_VFS)

# Mount and stream files directly from .nzo without unpacking to disk
with sdk.mount_archive("./assets.nzo") as mount:
    for entry in mount.list_entries():
        print(entry["path"], entry["uncompressed_size"])
    with mount.open_entry("config/settings.json") as stream:
        raw = stream.read()
```

## Quickstart — Binary Delta Patching (`.nyzd`)

```python
import nyzro_sdk

sdk = nyzro_sdk.NyzroSDK()
sdk.create_delta_patch("build_v1.nzo", "build_v2.nzo", "update_v1_to_v2.nyzd")
sdk.apply_delta_patch("build_v1.nzo", "update_v1_to_v2.nyzd", "build_v2_reconstructed.nzo")
```

## Quickstart — AI / ML Zero-Disk Model Streaming (`nyzro_ml`)

```python
import nyzro_ml

ml = nyzro_ml.NyzroMlLibrary()
with ml.open_model("model.nzo") as model:
    print("Model tensors:", len(model.list_tensors()))
```

## Licensing

- **Free for 30-day local evaluation & hobby projects** with under 50,000 EUR annual revenue (no key required to start testing).
- **Commercial Indie / Studio / Enterprise licenses** (100% offline Ed25519 `NYZLIC-2` keys, zero telemetry, zero DRM server): https://nyeo.eu/nyzro
- Full terms: see `LICENSE_SDK_COMMERCIAL.md` bundled in the package.
- Documentation & Benchmarks: https://github.com/NyboTV/Nyzro
