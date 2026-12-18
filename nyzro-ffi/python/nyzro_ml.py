"""
Nyzro ML SDK — Python C-ABI Wrapper & Optional PyTorch / ComfyUI Drop-In Adapter
Cross-platform In-VRAM AI Weight Compression & Zero-Disk .nzo GPU Streaming (Vulkan/Metal/DX12).
"""

from __future__ import annotations

import ctypes
import json
import os
import platform
from pathlib import Path
from typing import Any, Optional

ML_MODE_AUTO = 0
ML_MODE_LOSSLESS = 1
ML_MODE_FAST = 1
ML_MODE_SMART_E8M4 = 2
ML_MODE_BALANCED = 2
ML_MODE_HYBRID = 3
ML_MODE_SMART_E8M3 = 4
ML_MODE_MAX = 5


class NyzroMlError(RuntimeError):
    def __init__(self, code: int, message: str):
        super().__init__(f"Nyzro ML error ({code}): {message}")
        self.code = code
        self.detail = message


def _default_lib_name() -> str:
    sys_name = platform.system().lower()
    if sys_name == "windows":
        return "nyzro_sdk.dll"
    if sys_name == "darwin":
        return "libnyzro_sdk.dylib"
    return "libnyzro_sdk.so"


def _resolve_library(lib_path: Optional[str | os.PathLike[str]] = None) -> Path:
    if lib_path is not None:
        p = Path(lib_path)
        if not p.is_file():
            raise FileNotFoundError(f"Nyzro SDK library not found at {p}")
        return p

    env_p = os.environ.get("NYZRO_SDK_LIB")
    if env_p and Path(env_p).is_file():
        return Path(env_p)

    name = _default_lib_name()
    here = Path(__file__).resolve().parent
    candidates = [
        here / name,
        here / "nyzro_sdk_native" / name,
        here.parent / "bin" / "win-x64" / name,
        here.parent / "bin" / "linux-x64" / name,
        here.parent / "bin" / "macos-arm64" / name,
        here.parent.parent / "target" / "release" / name,
        here.parent.parent / "target" / "debug" / name,
    ]
    for c in candidates:
        if c.is_file():
            return c
    raise FileNotFoundError(
        f"Could not locate {name}. Pass lib_path=... or set NYZRO_SDK_LIB."
    )


class NyzroMlLibrary:
    """Thin ctypes binding to nyzro_ml_* exports in nyzro_sdk."""

    def __init__(self, lib_path: Optional[str | os.PathLike[str]] = None):
        self.path = _resolve_library(lib_path)
        self._lib = ctypes.CDLL(str(self.path))
        self._bind()

    def _bind(self) -> None:
        c = ctypes
        lib = self._lib

        lib.nyzro_last_error.argtypes = []
        lib.nyzro_last_error.restype = c.c_char_p

        lib.nyzro_free_buffer.argtypes = [c.c_void_p, c.c_size_t]
        lib.nyzro_free_buffer.restype = None

        lib.nyzro_ml_pack_safetensors.argtypes = [
            c.c_char_p,
            c.c_char_p,
            c.c_uint32,
            c.c_uint32,
            c.c_char_p,
            c.c_uint8,
            c.POINTER(c.c_void_p),
            c.POINTER(c.c_size_t),
        ]
        lib.nyzro_ml_pack_safetensors.restype = c.c_int32

        lib.nyzro_ml_inspect_json.argtypes = [
            c.c_char_p,
            c.c_uint32,
            c.c_uint32,
            c.c_char_p,
            c.POINTER(c.c_void_p),
            c.POINTER(c.c_size_t),
        ]
        lib.nyzro_ml_inspect_json.restype = c.c_int32

        lib.nyzro_ml_open_nzo.argtypes = [
            c.c_char_p,
            c.c_char_p,
            c.POINTER(c.c_void_p),
        ]
        lib.nyzro_ml_open_nzo.restype = c.c_int32

        lib.nyzro_ml_open_safetensors.argtypes = [
            c.c_char_p,
            c.c_uint32,
            c.c_uint32,
            c.POINTER(c.c_void_p),
        ]
        lib.nyzro_ml_open_safetensors.restype = c.c_int32

        lib.nyzro_ml_close.argtypes = [c.c_void_p]
        lib.nyzro_ml_close.restype = None

        lib.nyzro_ml_stats_json.argtypes = [
            c.c_void_p,
            c.POINTER(c.c_void_p),
            c.POINTER(c.c_size_t),
        ]
        lib.nyzro_ml_stats_json.restype = c.c_int32

        lib.nyzro_ml_manifest_json.argtypes = [
            c.c_void_p,
            c.POINTER(c.c_void_p),
            c.POINTER(c.c_size_t),
        ]
        lib.nyzro_ml_manifest_json.restype = c.c_int32

        lib.nyzro_ml_gemv_f32.argtypes = [
            c.c_void_p,
            c.c_char_p,
            c.POINTER(c.c_float),
            c.c_size_t,
            c.POINTER(c.c_float),
            c.c_size_t,
        ]
        lib.nyzro_ml_gemv_f32.restype = c.c_int32

        lib.nyzro_ml_decompress_bf16.argtypes = [
            c.c_void_p,
            c.c_char_p,
            c.POINTER(c.c_uint16),
            c.c_size_t,
            c.POINTER(c.c_size_t),
        ]
        lib.nyzro_ml_decompress_bf16.restype = c.c_int32

        # #8: AI/ML Delta Patching & Zero-Disk Tensor Streaming
        lib.nyzro_ml_create_delta_patch.argtypes = [
            c.c_char_p,
            c.c_char_p,
            c.c_char_p,
            c.c_char_p,
            c.POINTER(c.c_void_p),
            c.POINTER(c.c_size_t),
        ]
        lib.nyzro_ml_create_delta_patch.restype = c.c_int32

        lib.nyzro_ml_apply_delta_patch.argtypes = [
            c.c_char_p,
            c.c_char_p,
            c.c_char_p,
            c.c_char_p,
            c.POINTER(c.c_void_p),
            c.POINTER(c.c_size_t),
        ]
        lib.nyzro_ml_apply_delta_patch.restype = c.c_int32

        lib.nyzro_ml_stream_open.argtypes = [
            c.c_char_p,
            c.c_char_p,
            c.c_uint32,
            c.POINTER(c.c_void_p),
        ]
        lib.nyzro_ml_stream_open.restype = c.c_int32

        lib.nyzro_ml_stream_close.argtypes = [c.c_void_p]
        lib.nyzro_ml_stream_close.restype = None

        lib.nyzro_ml_stream_tensor_count.argtypes = [c.c_void_p]
        lib.nyzro_ml_stream_tensor_count.restype = c.c_int64

        lib.nyzro_ml_stream_manifest_json.argtypes = [
            c.c_void_p,
            c.POINTER(c.c_void_p),
            c.POINTER(c.c_size_t),
        ]
        lib.nyzro_ml_stream_manifest_json.restype = c.c_int32

        lib.nyzro_ml_stream_read_tensor_bytes.argtypes = [
            c.c_void_p,
            c.c_char_p,
            c.POINTER(c.c_void_p),
            c.POINTER(c.c_size_t),
        ]
        lib.nyzro_ml_stream_read_tensor_bytes.restype = c.c_int32

        lib.nyzro_ml_stream_read_tensor_f32.argtypes = [
            c.c_void_p,
            c.c_char_p,
            c.POINTER(c.c_float),
            c.c_size_t,
            c.POINTER(c.c_size_t),
        ]
        lib.nyzro_ml_stream_read_tensor_f32.restype = c.c_int32

    def _check(self, rc: int) -> None:
        if rc != 0:
            raw = self._lib.nyzro_last_error()
            msg = raw.decode("utf-8", errors="replace") if raw else "unknown error"
            raise NyzroMlError(rc, msg)

    def _take_json(self, ptr: ctypes.c_void_p, length: ctypes.c_size_t) -> Any:
        try:
            raw = ctypes.string_at(ptr.value, length.value)
            return json.loads(raw.decode("utf-8"))
        finally:
            if ptr.value:
                self._lib.nyzro_free_buffer(ptr, length)

    def pack_model(
        self,
        src_model: str | os.PathLike[str],
        dst_nzo: str | os.PathLike[str],
        mode: int = ML_MODE_AUTO,
        vram_budget_mb: int = 0,
        password: Optional[str] = None,
        recovery_percent: int = 3,
    ) -> dict[str, Any]:
        """Packs ANY supported AI model (.safetensors, sharded folder/.index.json, .gguf, .onnx) into .nzo."""
        return self.pack_safetensors(
            src_model,
            dst_nzo,
            mode=mode,
            vram_budget_mb=vram_budget_mb,
            password=password,
            recovery_percent=recovery_percent,
        )

    def open_model(
        self,
        model_path: str | os.PathLike[str],
        mode: int = ML_MODE_AUTO,
        vram_budget_mb: int = 0,
    ) -> "NyzroMlModel":
        """Loads ANY supported AI model (.safetensors, sharded folder/.index.json, .gguf, .onnx) into GPU VRAM."""
        return self.open_safetensors(model_path, mode=mode, vram_budget_mb=vram_budget_mb)

    def pack_safetensors(
        self,
        src_safetensors: str | os.PathLike[str],
        dst_nzo: str | os.PathLike[str],
        mode: int = ML_MODE_AUTO,
        vram_budget_mb: int = 0,
        password: Optional[str] = None,
        recovery_percent: int = 3,
    ) -> dict[str, Any]:
        out_ptr = ctypes.c_void_p()
        out_len = ctypes.c_size_t()
        pw = password.encode("utf-8") if password else None
        rc = self._lib.nyzro_ml_pack_safetensors(
            str(src_safetensors).encode("utf-8"),
            str(dst_nzo).encode("utf-8"),
            mode,
            vram_budget_mb,
            pw,
            recovery_percent,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        self._check(rc)
        return self._take_json(out_ptr, out_len)

    def inspect(
        self,
        input_path: str | os.PathLike[str],
        mode: int = ML_MODE_AUTO,
        vram_budget_mb: int = 0,
        password: Optional[str] = None,
    ) -> dict[str, Any]:
        out_ptr = ctypes.c_void_p()
        out_len = ctypes.c_size_t()
        pw = password.encode("utf-8") if password else None
        rc = self._lib.nyzro_ml_inspect_json(
            str(input_path).encode("utf-8"),
            mode,
            vram_budget_mb,
            pw,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        self._check(rc)
        return self._take_json(out_ptr, out_len)

    def open_nzo(
        self, nzo_path: str | os.PathLike[str], password: Optional[str] = None
    ) -> "NyzroMlModel":
        handle = ctypes.c_void_p()
        pw = password.encode("utf-8") if password else None
        rc = self._lib.nyzro_ml_open_nzo(
            str(nzo_path).encode("utf-8"), pw, ctypes.byref(handle)
        )
        self._check(rc)
        return NyzroMlModel(self, handle)

    def open_safetensors(
        self,
        st_path: str | os.PathLike[str],
        mode: int = ML_MODE_AUTO,
        vram_budget_mb: int = 0,
    ) -> "NyzroMlModel":
        handle = ctypes.c_void_p()
        rc = self._lib.nyzro_ml_open_safetensors(
            str(st_path).encode("utf-8"), mode, vram_budget_mb, ctypes.byref(handle)
        )
        self._check(rc)
        return NyzroMlModel(self, handle)

    def create_delta_patch(
        self,
        old_nzo: str | os.PathLike[str],
        new_nzo: str | os.PathLike[str],
        out_patch: str | os.PathLike[str],
        password: Optional[str] = None,
    ) -> dict[str, Any]:
        """Creates a tensor-aware AI/ML delta patch (.nyzdelta) between two .nzo model archives."""
        out_ptr = ctypes.c_void_p()
        out_len = ctypes.c_size_t()
        pw = password.encode("utf-8") if password else None
        rc = self._lib.nyzro_ml_create_delta_patch(
            str(old_nzo).encode("utf-8"),
            str(new_nzo).encode("utf-8"),
            str(out_patch).encode("utf-8"),
            pw,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        self._check(rc)
        return self._take_json(out_ptr, out_len)

    def apply_delta_patch(
        self,
        old_nzo: str | os.PathLike[str],
        patch_path: str | os.PathLike[str],
        out_new_nzo: str | os.PathLike[str],
        password: Optional[str] = None,
    ) -> dict[str, Any]:
        """Applies a .nyzdelta patch to old_nzo and writes the updated out_new_nzo model archive."""
        out_ptr = ctypes.c_void_p()
        out_len = ctypes.c_size_t()
        pw = password.encode("utf-8") if password else None
        rc = self._lib.nyzro_ml_apply_delta_patch(
            str(old_nzo).encode("utf-8"),
            str(patch_path).encode("utf-8"),
            str(out_new_nzo).encode("utf-8"),
            pw,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        self._check(rc)
        return self._take_json(out_ptr, out_len)

    def open_stream(
        self,
        nzo_path: str | os.PathLike[str],
        password: Optional[str] = None,
        cache_mb: int = 64,
    ) -> "NyzroMlStream":
        """Opens a .nzo AI/ML archive for Zero-Disk per-tensor streaming (CPU + GPU agnostic)."""
        handle = ctypes.c_void_p()
        pw = password.encode("utf-8") if password else None
        rc = self._lib.nyzro_ml_stream_open(
            str(nzo_path).encode("utf-8"), pw, cache_mb, ctypes.byref(handle)
        )
        self._check(rc)
        return NyzroMlStream(self, handle)


class NyzroMlStream:
    """Zero-Disk per-tensor streaming reader for .nzo AI/ML archives (no temp extraction)."""

    def __init__(self, sdk: NyzroMlLibrary, handle: ctypes.c_void_p):
        self._sdk = sdk
        self._handle = handle

    def __enter__(self) -> "NyzroMlStream":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def close(self) -> None:
        if self._handle and self._handle.value:
            self._sdk._lib.nyzro_ml_stream_close(self._handle)
            self._handle = ctypes.c_void_p()

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass

    def tensor_count(self) -> int:
        rc = self._sdk._lib.nyzro_ml_stream_tensor_count(self._handle)
        if rc < 0:
            self._sdk._check(int(rc))
        return int(rc)

    def manifest(self) -> dict[str, Any]:
        out_ptr = ctypes.c_void_p()
        out_len = ctypes.c_size_t()
        rc = self._sdk._lib.nyzro_ml_stream_manifest_json(
            self._handle, ctypes.byref(out_ptr), ctypes.byref(out_len)
        )
        self._sdk._check(rc)
        return self._sdk._take_json(out_ptr, out_len)

    def read_tensor_bytes(self, tensor_name: str) -> bytes:
        out_ptr = ctypes.c_void_p()
        out_len = ctypes.c_size_t()
        rc = self._sdk._lib.nyzro_ml_stream_read_tensor_bytes(
            self._handle,
            tensor_name.encode("utf-8"),
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        self._sdk._check(rc)
        try:
            return ctypes.string_at(out_ptr.value, out_len.value) if out_ptr.value else b""
        finally:
            if out_ptr.value:
                self._sdk._lib.nyzro_free_buffer(out_ptr, out_len)

    def read_tensor_f32(self, tensor_name: str, num_elems: int) -> list[float]:
        buf = (ctypes.c_float * num_elems)()
        written = ctypes.c_size_t()
        rc = self._sdk._lib.nyzro_ml_stream_read_tensor_f32(
            self._handle,
            tensor_name.encode("utf-8"),
            buf,
            num_elems,
            ctypes.byref(written),
        )
        self._sdk._check(rc)
        return list(buf[: written.value])


class NyzroMlModel:
    """Live compressed GPU VRAM model handle backed by Nyzro Vulkan/Metal/DX12 compute shaders."""

    def __init__(self, sdk: NyzroMlLibrary, handle: ctypes.c_void_p):
        self._sdk = sdk
        self._handle = handle
        self._shapes: dict[str, list[int]] = {}

    def __enter__(self) -> "NyzroMlModel":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def close(self) -> None:
        if self._handle and self._handle.value:
            self._sdk._lib.nyzro_ml_close(self._handle)
            self._handle = ctypes.c_void_p()

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass

    def stats(self) -> dict[str, Any]:
        out_ptr = ctypes.c_void_p()
        out_len = ctypes.c_size_t()
        rc = self._sdk._lib.nyzro_ml_stats_json(
            self._handle, ctypes.byref(out_ptr), ctypes.byref(out_len)
        )
        self._sdk._check(rc)
        return self._sdk._take_json(out_ptr, out_len)

    def manifest(self) -> dict[str, Any]:
        out_ptr = ctypes.c_void_p()
        out_len = ctypes.c_size_t()
        rc = self._sdk._lib.nyzro_ml_manifest_json(
            self._handle, ctypes.byref(out_ptr), ctypes.byref(out_len)
        )
        self._sdk._check(rc)
        m = self._sdk._take_json(out_ptr, out_len)
        self._shapes = {t["name"]: t["shape"] for t in m.get("tensors", [])}
        return m

    def tensor_shape(self, tensor_name: str) -> list[int]:
        if not self._shapes:
            self.manifest()
        if tensor_name not in self._shapes:
            raise KeyError(f"Tensor '{tensor_name}' not found in loaded Nyzro ML model")
        return self._shapes[tensor_name]

    def gemv_f32(self, tensor_name: str, x: list[float] | tuple[float, ...]) -> list[float]:
        shape = self.tensor_shape(tensor_name)
        rows = shape[0]
        cols = 1
        for d in shape[1:]:
            cols *= d
        if len(x) != cols:
            raise ValueError(f"Expected input length {cols}, got {len(x)}")
        x_arr = (ctypes.c_float * cols)(*x)
        y_arr = (ctypes.c_float * rows)()
        rc = self._sdk._lib.nyzro_ml_gemv_f32(
            self._handle,
            tensor_name.encode("utf-8"),
            x_arr,
            cols,
            y_arr,
            rows,
        )
        self._sdk._check(rc)
        return list(y_arr)

    def decompress_bf16_buffer(self, tensor_name: str) -> tuple[bytearray, int, tuple[int, int]]:
        """Decompresses a tensor into a raw contiguous BF16 buffer (zero per-element Python ints)."""
        shape = self.tensor_shape(tensor_name)
        rows = shape[0] if len(shape) >= 1 else 0
        cols = shape[1] if len(shape) >= 2 else 1
        total = 1
        for d in shape:
            total *= d
        buf = bytearray(total * 2)
        if total == 0:
            return (buf, 0, (rows, cols))
        dst = (ctypes.c_uint16 * total).from_buffer(buf)
        written = ctypes.c_size_t()
        rc = self._sdk._lib.nyzro_ml_decompress_bf16(
            self._handle,
            tensor_name.encode("utf-8"),
            dst,
            total,
            ctypes.byref(written),
        )
        self._sdk._check(rc)
        return (buf, int(written.value), (rows, cols))

    def decompress_bf16(self, tensor_name: str) -> list[int]:
        buf, count, _ = self.decompress_bf16_buffer(tensor_name)
        if count == 0:
            return []
        return memoryview(buf)[: count * 2].cast("H").tolist()


def create_torch_linear_module(ml_model: NyzroMlModel, tensor_name: str, bias=None):
    """
    Optional PyTorch / ComfyUI / HuggingFace drop-in replacement for `torch.nn.Linear`.
    - Batch = 1: executes directly on compressed VRAM via Nyzro Fused GEMV.
    - Batch > 1: unpacks on-GPU into a temporary BF16 scratch tensor and runs native `F.linear`.
    """
    import torch
    import torch.nn as nn
    import torch.nn.functional as F

    shape = ml_model.tensor_shape(tensor_name)
    out_features, in_features = shape[0], shape[1]

    class NyzroCompressedLinear(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.in_features = in_features
            self.out_features = out_features
            self.tensor_name = tensor_name
            if bias is not None:
                self.register_buffer("bias", bias.detach().clone())
            else:
                self.bias = None

        def forward(self, x: torch.Tensor) -> torch.Tensor:
            orig_shape = x.shape
            x2d = x.reshape(-1, self.in_features)
            if x2d.shape[0] == 1:
                y_list = ml_model.gemv_f32(
                    self.tensor_name, x2d[0].detach().to(torch.float32).cpu().tolist()
                )
                y = torch.tensor(y_list, dtype=x.dtype, device=x.device).reshape(
                    *orig_shape[:-1], self.out_features
                )
                if self.bias is not None:
                    y = y + self.bias.to(dtype=y.dtype, device=y.device)
                return y
            buf, count, (rows, cols) = ml_model.decompress_bf16_buffer(self.tensor_name)
            if count == 0:
                w = torch.empty((rows, cols), dtype=x.dtype, device=x.device)
            else:
                w = (
                    torch.frombuffer(memoryview(buf)[: count * 2], dtype=torch.bfloat16)
                    .reshape(rows, cols)
                    .to(dtype=x.dtype, device=x.device)
                )
            b = self.bias.to(dtype=x.dtype, device=x.device) if self.bias is not None else None
            return F.linear(x, w, b)

    return NyzroCompressedLinear()
