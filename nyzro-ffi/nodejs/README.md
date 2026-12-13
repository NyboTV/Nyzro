# Nyzro Node.js / TypeScript / Electron / RPG Maker MZ SDK

Uses `koffi` for zero-C++-compiler FFI access to `nyzro_sdk.dll` / `libnyzro_sdk.so` / `libnyzro_sdk.dylib`.

## Setup

### Option A: npm (`@nyeo/nyzro-sdk`)
```bash
npm install @nyeo/nyzro-sdk
```
During `postinstall`, `@nyeo/nyzro-sdk` automatically downloads the matching prebuilt native SDK library (`nyzro_sdk.dll` / `libnyzro_sdk.so` / `libnyzro_sdk.dylib`) from GitHub Releases, verifies its SHA-256 checksum against `SHA256SUMS.txt`, and places it under `native/<platform>-<arch>/`.

To skip the automatic download (for offline/air-gapped builds using your own binary path):
```bash
NYZRO_SDK_SKIP_DOWNLOAD=1 npm install @nyeo/nyzro-sdk
```

### Option B: Direct SDK Bundle (`Nyzro-SDK`)
```bash
npm install koffi
```

## Node.js / Electron Quick Start
```js
import { NyzroSDK } from './nyzro_sdk.mjs';

const sdk = new NyzroSDK(); // auto-detects win-x64 / linux-x64 / macos-arm64 library
const mount = sdk.mount('./content.nzo', { cacheMb: 128 });
console.log(mount.listDir());
const buf = mount.read('data/Actors.json');
mount.close();

// Auto-Updater (Online HTTPS/JSON or Offline .nyzd)
const plan = sdk.updaterCheck({ manifest_source: 'https://example.com/update.json', current_version: '1.0.0' });
if (plan.update_available) {
  const report = sdk.updaterApply({
    manifest_source: 'https://example.com/update.json',
    current_version: '1.0.0',
    target_archive: './content.nzo',
  });
  console.log('Updated:', report);
}
```

## RPG Maker MZ Plugin
Copy `NyzroRpgMakerPlugin.js`, `nyzro_sdk.mjs`, `koffi`, and the native SDK binary into `js/plugins/` / game root and enable `NyzroRpgMakerPlugin` in Plugin Manager.
