# Nyzro Standalone Game Updater Template

Ready-to-brand standalone updater template for studios shipping a dedicated `GameUpdater.exe` / launcher alongside their game (plus offline `.nyzd` patch support).

## Included Files
* `updater_config.json` — Default manifest URL, Ed25519 public key, current version & target archive path.
* `nyzro_updater.cpp` — Minimal dependency-free C++17 updater binary using `NyzroAutoUpdater` (`NyzroGameVfs.hpp`).
* `nyzro_updater_cli.py` — Cross-platform Python starter for launchers, itch.io/MEGA manual `.nyzd` patchers, and release manifest generation.

## Quick Build (C++17)
```bash
g++ -std=c++17 -O2 -I../../include -I../../cpp nyzro_updater.cpp -L../../lib/win-x64 -lnyzro_sdk -o GameUpdater.exe
```
