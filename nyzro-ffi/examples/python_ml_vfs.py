"""Nyzro Python AI/ML Zero-Disk VFS & Delta-Patch Starter Example."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from nyzro_sdk import NyzroSDK  # noqa: E402


def main() -> None:
    sdk = NyzroSDK()
    print("Nyzro SDK:", sdk.version())
    print("License :", json.dumps(sdk.license_status()))

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        src_v1 = root / "v1"
        src_v2 = root / "v2"
        src_v1.mkdir()
        src_v2.mkdir()

        shared = b"TENSOR_WEIGHTS_" * 4096
        (src_v1 / "weights.safetensors").write_bytes(shared + b"V1")
        (src_v2 / "weights.safetensors").write_bytes(shared + b"V2")

        nyz_v1 = root / "build_v1.nyz"
        nyz_v2 = root / "build_v2.nyz"
        patch = root / "update.nyzd"
        nyz_patched = root / "build_v2_patched.nyz"

        sdk.pack_ex([src_v1], nyz_v1, profile="game_vfs", use_gpu=False)
        sdk.pack_ex([src_v2], nyz_v2, profile="game_vfs", use_gpu=False)

        with sdk.mount(nyz_v2, cache_mb=32) as m:
            with m.open_stream("weights.safetensors") as stream:
                stream.seek(-2, 2)
                assert stream.read(2) == b"V2"

        sdk.create_delta_patch(nyz_v1, nyz_v2, patch)
        sdk.apply_delta_patch(nyz_v1, patch, nyz_patched)
        assert sdk.verify(nyz_patched, use_gpu=False)
        print("Python VFS stream + delta patch example completed.")


if __name__ == "__main__":
    main()
