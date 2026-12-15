# Nyzro Free Unpacker & Long-Term Rescuer (`nyzro-unpack` & `libnyzro_unpack`)

**100% free for personal AND commercial integration** — zero license keys, zero royalties, pure CPU, zero GPU driver requirements.

Use `nyzro-unpack` to integrate native `.nzo` extraction, listing, SHA-256 verification, and Reed-Solomon self-healing into **file managers, archive tools, mod managers, launchers, backup software, or long-term recovery workflows** — across **all `.nzo` format generations** (`VTX1`, `VTX2`, `NYZ2`, and every future generation).

---

## Contents

| File | Purpose |
|---|---|
| `nyzro-unpack.exe` / `nyzro-unpack` | Standalone CPU-only CLI unpacker, verifier & Reed-Solomon rescuer *(Windows / Linux / macOS)* |
| `nyzro_unpack.dll` / `libnyzro_unpack.so` / `libnyzro_unpack.dylib` | Standalone panic-safe C-ABI shared library *(zero packer / zero VFS / zero license checks; Android package includes `jniLibs/arm64-v8a/` & `jniLibs/armeabi-v7a/`)* |
| `nyzro_unpack.lib` | Windows import library for C / C++ / Rust / Zig linkers *(Windows bundle)* |
| `include/nyzro_unpack.h` | Public C99 / C++17 header (`7` clean functions) |
| `LICENSE_UNPACK.md` | Royalty-free personal & commercial unpacker redistribution license |
| `THIRD_PARTY_NOTICES.md` | Third-party open-source component attributions |

---

## CLI Quick Start

```powershell
# Extract a .nzo archive (auto-heals damaged Reed-Solomon shards automatically)
nyzro-unpack extract backup.nzo -o .\restored

# Extract an encrypted archive with selective glob filter
nyzro-unpack extract backup.nzo -o .\restored --password "MyPassword" --files "docs/**"

# List contents (or add --json for machine-readable manifest output)
nyzro-unpack list backup.nzo --json

# Verify SHA-256 integrity (add --repair to heal damaged Reed-Solomon parity shards in-place)
nyzro-unpack verify backup.nzo --repair

# Long-term recovery: diagnose format generation, heal FEC parity, and salvage every intact file
nyzro-unpack rescue damaged.nzo -o .\salvaged --json
```

---

## C / C++ Integration Example

```c
#include "nyzro_unpack.h"
#include <stdio.h>

int main(void) {
    char ver[32] = {0};
    nyzro_unpack_version(ver, sizeof(ver));
    printf("nyzro_unpack v%s\n", ver);

    int32_t rc = nyzro_unpack_extract("archive.nzo", "./out", NULL, NULL, NULL);
    if (rc != NYZRO_UNPACK_OK) {
        char err[512] = {0};
        nyzro_unpack_last_error(err, sizeof(err));
        fprintf(stderr, "Extract failed (%d): %s\n", rc, err);
        return 1;
    }
    return 0;
}
```

## Python (`ctypes`) Quick Example

```python
import ctypes

lib = ctypes.CDLL("./nyzro_unpack.dll")
lib.nyzro_unpack_extract.argtypes = [
    ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
    ctypes.c_void_p, ctypes.c_void_p,
]
lib.nyzro_unpack_extract.restype = ctypes.c_int32

rc = lib.nyzro_unpack_extract(b"archive.nzo", b"./out", None, None, None)
assert rc == 0, f"Extract failed: {rc}"
```

---

## Long-Term Format Compatibility Guarantee

Every `.nzo` container generation starts with a fixed magic + version header and immutable decoder paths. `nyzro-unpack` permanently preserves all historical decoders so archives created today remain **100% bit-exact extractable and repairable** years from now.

*Need Zero-Disk Game VFS mounting, `.nyzd` binary delta patching, or commercial `.nzo` creation? Visit **[github.com/NyboTV/Nyzro](https://github.com/NyboTV/Nyzro)** or contact **`info@nyeo.eu`**.*
