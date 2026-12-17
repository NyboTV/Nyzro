# Nyzro Unpacker Plugins (7-Zip / NanaZip & Total Commander)

Read-only native 64-bit Windows unpacker plugins for browsing, testing, and extracting `.nzo` (plus legacy `.nyz` / `.vtx`) archives directly inside **7-Zip**, **NanaZip**, and **Total Commander**.

Both plugins are built in pure Rust directly on `nyzro-core` (CPU-only, zero GPU runtime dependencies), stream entries with bit-exact SHA-256 verification, and support AES-256-GCM password-protected archives.

> **Read-Only Scope:** Creating or updating `.nzo` archives remains exclusive to **Nyzro Studio** and the **Nyzro CLI** (`nyzro`).

---

## 1. 7-Zip & NanaZip Format Plugin (`nyzro.dll`)

### Installation
1. Create a `Formats` subfolder inside your 7-Zip installation directory (e.g., `C:\Program Files\7-Zip\Formats\`).
2. Copy `nyzro.dll` into that `Formats` folder.
3. Restart 7-Zip File Manager (or run `7z l archive.nzo` / `7z t archive.nzo` / `7z x archive.nzo`).

### Capabilities
- Automatic magic-byte detection (`NYZ2`, `VTX2`, `VTX1`) and extension matching (`.nzo`, `.nyz`, `.vtx`).
- Full metadata display: relative path, directory flag, uncompressed size, proportional packed size, modification timestamp, attributes, encryption flag, and codec/transform summary.
- Streaming extraction (`7z x`, `7z e`, GUI drag-and-drop) and integrity verification (`7z t`) with SHA-256 validation.
- Native 7-Zip password prompt integration (`ICryptoGetTextPassword`) for AES-256-GCM encrypted `.nzo` archives.
- Works directly over 7-Zip's `IInStream`, including nested `.nzo` files inside `.zip` or `.tar` containers.

---

## 2. Total Commander Packer Plugin (`nyzro.wcx64`)

### Installation
- **Automatic (ZIP package):** Package `nyzro.wcx64` and `pluginst.inf` into a `.zip` file and double-click it inside Total Commander — Total Commander installs and registers the `.nzo` association automatically.
- **Manual:** Open *Configuration -> Options -> Plugins -> Packer plugins (.WCX) -> Configure*, enter extension `nzo`, and select `nyzro.wcx64`.

### Capabilities
- Content-based archive detection (`PK_CAPS_BY_CONTENT` via `CanYouHandleThisFileW`).
- Full Unicode paths (`OpenArchiveW`, `ReadHeaderExW`, `ProcessFileW`) and 64-bit file sizes (> 4 GiB).
- Browse (`Enter` / `Ctrl+PgDn`), search text inside archives (`PK_CAPS_SEARCHTEXT`), test (`Alt+Shift+F9`), and extract (`F5`) with live progress callbacks and SHA-256 integrity checks.
- Encrypted archive password prompting via Total Commander's `PkSetCryptCallbackW` (`PK_CAPS_ENCRYPT`).
