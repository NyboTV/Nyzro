"""
Nyzro Developer & Game Engine SDK — Python Wrapper (ctypes binding to nyzro_sdk.dll / libnyzro_sdk.so)
Copyright (c) 2026 Nyeo. All Rights Reserved.
Licensor: NYEO Digital - Inh. Nico Eichhorn, Umlaenderwiek links 61, 26871 Papenburg, Germany
Contact & Commercial Licensing: info@nyeo.eu

PROPRIETARY COMMERCIAL SDK LICENSE (see LICENSE_SDK_COMMERCIAL.md):
Free strictly for local developer evaluation and prototyping ONLY (zero redistribution).
Shipping, bundling, or running nyzro_sdk.dll / libnyzro_sdk.so in any video game, commercial
application, AI/ML production pipeline, or enterprise server requires a paid Nyzro Commercial SDK License.

Provides lossless GPU/CPU buffer, AI tensor, unknown-data profiling, .nzo archive operations,
zero-disk VFS range streaming (RawIOBase), .nyzd delta patching, live job control, and offline
Ed25519 license management.
"""

from __future__ import annotations

import ctypes
import io
import json
import os
import sys
import threading
from pathlib import Path
from typing import Any, Callable, Optional, Sequence, Union

PROFILE_TURBO_GPU = 0
PROFILE_SMART = 1
PROFILE_ULTRA = 2
PROFILE_GAME_VFS = 3

ERR_INVALID_ARG = -1
ERR_INVALID_JSON = -1
ERR_IO_ERROR = -1
ERR_INVALID_HANDLE = -2
ERR_BUSY = -3
ERR_BUFFER_TOO_SMALL = -4
ERR_NOT_A_NYZRO_ARCHIVE = -10
ERR_UNSUPPORTED_ARCHIVE_FLAGS = -11
ERR_ARCHIVE_TRUNCATED = -12
ERR_MANIFEST_CORRUPT = -13
ERR_PASSWORD_REQUIRED = -14
ERR_AUTHENTICATION_FAILED = -15
ERR_BLOCK_CHECKSUM_MISMATCH = -16
ERR_FEC_INSUFFICIENT_PARITY = -17
ERR_PATH_TRAVERSAL_BLOCKED = -18
ERR_SYMLINK_ESCAPE_BLOCKED = -19
ERR_ZIP_BOMB_DETECTED = -20
ERR_DUPLICATE_ENTRY_PATH = -21
ERR_TARGET_EXISTS = -22
ERR_OPERATION_CANCELLED = -23
ERR_ENTRY_NOT_FOUND = -24
ERR_TOOL_NOT_FOUND = -25
ERR_ARCHIVE_CORRUPT = -26
ERR_INTERNAL_PANIC = -99

OVERWRITE_OVERWRITE = "overwrite"
OVERWRITE_SKIP = "skip"
OVERWRITE_RENAME = "rename"
OVERWRITE_ASK = "ask"
OVERWRITE_ERROR = "error"

NYZRO_PROGRESS_CB = ctypes.CFUNCTYPE(None, ctypes.c_char_p, ctypes.c_void_p)
NYZRO_LOG_CB = ctypes.CFUNCTYPE(None, ctypes.c_uint32, ctypes.c_char_p, ctypes.c_void_p)


class NyzroVfsStats(ctypes.Structure):
    _fields_ = [
        ("struct_size", ctypes.c_uint32),
        ("active_decodes", ctypes.c_uint32),
        ("cache_hits", ctypes.c_uint64),
        ("cache_misses", ctypes.c_uint64),
        ("bytes_read_total", ctypes.c_uint64),
        ("bytes_decoded_cold", ctypes.c_uint64),
        ("prefetch_queued", ctypes.c_uint64),
        ("prefetch_completed", ctypes.c_uint64),
        ("prefetch_dropped", ctypes.c_uint64),
        ("max_concurrent_decodes", ctypes.c_uint32),
        ("max_throughput_mb_s", ctypes.c_uint32),
        ("allow_gpu", ctypes.c_uint32),
        ("oversized_solid_block_warning", ctypes.c_uint32),
    ]


class NyzroError(RuntimeError):
    """Structured exception raised when a Nyzro C-ABI call returns a non-zero status."""

    def __init__(
        self,
        message: str,
        *,
        code: str = "UNKNOWN_ERROR",
        exit_code: int = -1,
        detail: str = "",
    ) -> None:
        super().__init__(message)
        self.code = code
        self.exit_code = exit_code
        self.detail = detail or message


def _default_lib_names() -> list[str]:
    if sys.platform.startswith("win"):
        return ["nyzro_sdk.dll"]
    if sys.platform == "darwin":
        return ["libnyzro_sdk.dylib", "nyzro_sdk.dylib"]
    return ["libnyzro_sdk.so", "nyzro_sdk.so"]


def _resolve_library_path(dll_path: Optional[Union[str, os.PathLike[str]]]) -> str:
    if dll_path is not None:
        p = os.fspath(dll_path)
        if not os.path.exists(p):
            raise FileNotFoundError(f"Could not find Nyzro SDK library at {p}")
        return p

    env_p = os.environ.get("NYZRO_SDK_LIB")
    if env_p and os.path.exists(env_p):
        return env_p

    here = Path(__file__).resolve().parent
    names = _default_lib_names()
    search_dirs = [
        here,
        here / "nyzro_sdk_native",
        here.parent / "bin" / "win-x64",
        here.parent / "bin" / "linux-x64",
        here.parent / "bin" / "linux-arm64",
        here.parent / "bin" / "macos-arm64",
        here.parent / "bin" / "macos-x64",
        here.parent / "bin" / "android-arm64",
        here.parents[1] / "target" / "release",
        here.parents[1] / "target" / "debug",
    ]
    for d in search_dirs:
        for name in names:
            cand = d / name
            if cand.exists():
                return str(cand)
    raise FileNotFoundError(f"Could not locate {names[0]} in SDK or target directories")


class NyzroJobControl:
    """Thread-safe cancellation, pause/resume, and live resource throttle handle."""

    def __init__(self, sdk: "NyzroSDK") -> None:
        self._sdk = sdk
        self._handle: ctypes.c_void_p = ctypes.c_void_p(sdk._lib.nyzro_job_control_create())
        if not self._handle.value:
            raise NyzroError("nyzro_job_control_create returned NULL", code="INTERNAL_PANIC", exit_code=-99)

    def __enter__(self) -> "NyzroJobControl":
        return self

    def __exit__(self, _exc_type: Any, _exc: Any, _tb: Any) -> None:
        self.close()

    def close(self) -> None:
        if getattr(self, "_handle", None) and self._handle.value:
            self._sdk._lib.nyzro_job_control_destroy(self._handle)
            self._handle = ctypes.c_void_p()

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass

    @property
    def raw_handle(self) -> ctypes.c_void_p:
        if not self._handle.value:
            raise NyzroError("NyzroJobControl is closed", code="INVALID_ARG", exit_code=-1)
        return self._handle

    def cancel(self) -> None:
        self._sdk._lib.nyzro_job_control_cancel(self.raw_handle)

    def set_paused(self, paused: bool) -> None:
        self._sdk._lib.nyzro_job_control_set_paused(self.raw_handle, 1 if paused else 0)

    def set_resources(
        self,
        *,
        window_mb: int = 0,
        max_ram_mb: int = 0,
        threads: int = 0,
        high_priority: bool = False,
    ) -> None:
        self._sdk._lib.nyzro_job_control_set_resources(
            self.raw_handle,
            int(window_mb),
            int(max_ram_mb),
            int(threads),
            1 if high_priority else 0,
        )


class NyzroSDK:
    def __init__(self, dll_path: Optional[Union[str, os.PathLike[str]]] = None) -> None:
        resolved = _resolve_library_path(dll_path)
        self._lib = ctypes.CDLL(resolved)

        # --- Core & License symbols ---
        self._lib.nyzro_sdk_version.argtypes = []
        self._lib.nyzro_sdk_version.restype = ctypes.c_char_p

        self._lib.nyzro_last_error.argtypes = []
        self._lib.nyzro_last_error.restype = ctypes.c_char_p

        self._lib.nyzro_sdk_set_license_key.argtypes = [ctypes.c_char_p]
        self._lib.nyzro_sdk_set_license_key.restype = ctypes.c_int32

        self._lib.nyzro_sdk_set_app_id.argtypes = [ctypes.c_char_p]
        self._lib.nyzro_sdk_set_app_id.restype = ctypes.c_int32

        if hasattr(self._lib, "nyzro_sdk_set_debug"):
            self._lib.nyzro_sdk_set_debug.argtypes = [ctypes.c_uint32, ctypes.c_char_p]
            self._lib.nyzro_sdk_set_debug.restype = ctypes.c_int32

        if hasattr(self._lib, "nyzro_allocator_stats_json"):
            self._lib.nyzro_allocator_stats_json.argtypes = [
                ctypes.POINTER(ctypes.c_uint8),
                ctypes.c_size_t,
            ]
            self._lib.nyzro_allocator_stats_json.restype = ctypes.c_int32

        self._lib.nyzro_sdk_license_status_json.argtypes = [
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t,
        ]
        self._lib.nyzro_sdk_license_status_json.restype = ctypes.c_int32

        self._lib.nyzro_detect_gpu_json.argtypes = [
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t,
        ]
        self._lib.nyzro_detect_gpu_json.restype = ctypes.c_int32

        self._lib.nyzro_free_buffer.argtypes = [
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t,
        ]
        self._lib.nyzro_free_buffer.restype = None

        # --- Buffer / Tensor Codec ---
        self._lib.nyzro_compress_buffer.argtypes = [
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_compress_buffer.restype = ctypes.c_int32

        self._lib.nyzro_decompress_buffer.argtypes = [
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t,
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_decompress_buffer.restype = ctypes.c_int32

        self._lib.nyzro_profile_buffer_json.argtypes = [
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t,
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_profile_buffer_json.restype = ctypes.c_int32

        # --- Simple Archive APIs ---
        self._lib.nyzro_pack_path.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_uint32,
            ctypes.c_uint32,
        ]
        self._lib.nyzro_pack_path.restype = ctypes.c_int32

        self._lib.nyzro_unpack_path.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_uint32,
        ]
        self._lib.nyzro_unpack_path.restype = ctypes.c_int32

        self._lib.nyzro_verify_path.argtypes = [ctypes.c_char_p, ctypes.c_uint32]
        self._lib.nyzro_verify_path.restype = ctypes.c_int32

        self._lib.nyzro_inspect_json.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_inspect_json.restype = ctypes.c_int32

        # --- Extended & Controlled Archive APIs ---
        self._lib.nyzro_pack_ex.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            NYZRO_PROGRESS_CB,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_pack_ex.restype = ctypes.c_int32

        self._lib.nyzro_pack_controlled.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_void_p,
            NYZRO_PROGRESS_CB,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_pack_controlled.restype = ctypes.c_int32

        self._lib.nyzro_unpack_ex.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            NYZRO_PROGRESS_CB,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_unpack_ex.restype = ctypes.c_int32

        self._lib.nyzro_unpack_controlled.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_void_p,
            NYZRO_PROGRESS_CB,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_unpack_controlled.restype = ctypes.c_int32

        self._lib.nyzro_verify_ex.argtypes = [
            ctypes.c_char_p,
            ctypes.c_uint32,
            ctypes.c_char_p,
            ctypes.c_uint32,
            NYZRO_PROGRESS_CB,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_verify_ex.restype = ctypes.c_int32

        self._lib.nyzro_verify_controlled.argtypes = [
            ctypes.c_char_p,
            ctypes.c_uint32,
            ctypes.c_char_p,
            ctypes.c_uint32,
            ctypes.c_void_p,
            NYZRO_PROGRESS_CB,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_verify_controlled.restype = ctypes.c_int32

        if hasattr(self._lib, "nyzro_convert_to_nzo"):
            self._lib.nyzro_convert_to_nzo.argtypes = [
                ctypes.c_char_p,
                ctypes.c_char_p,
                ctypes.c_char_p,
                NYZRO_PROGRESS_CB,
                ctypes.c_void_p,
                ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
                ctypes.POINTER(ctypes.c_size_t),
            ]
            self._lib.nyzro_convert_to_nzo.restype = ctypes.c_int32

        self._lib.nyzro_convert_to_nyz.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            NYZRO_PROGRESS_CB,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_convert_to_nyz.restype = ctypes.c_int32

        self._lib.nyzro_convert_controlled.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_void_p,
            NYZRO_PROGRESS_CB,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_convert_controlled.restype = ctypes.c_int32

        # --- Job Control ---
        self._lib.nyzro_job_control_create.argtypes = []
        self._lib.nyzro_job_control_create.restype = ctypes.c_void_p

        self._lib.nyzro_job_control_cancel.argtypes = [ctypes.c_void_p]
        self._lib.nyzro_job_control_cancel.restype = None

        self._lib.nyzro_job_control_set_paused.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        self._lib.nyzro_job_control_set_paused.restype = None

        self._lib.nyzro_job_control_set_resources.argtypes = [
            ctypes.c_void_p,
            ctypes.c_uint32,
            ctypes.c_uint64,
            ctypes.c_uint32,
            ctypes.c_uint32,
        ]
        self._lib.nyzro_job_control_set_resources.restype = None

        self._lib.nyzro_job_control_destroy.argtypes = [ctypes.c_void_p]
        self._lib.nyzro_job_control_destroy.restype = None

        # --- Delta Patching ---
        self._lib.nyzro_create_delta_patch_controlled.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_void_p,
            NYZRO_PROGRESS_CB,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_create_delta_patch_controlled.restype = ctypes.c_int32

        self._lib.nyzro_apply_delta_patch_controlled.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_void_p,
            NYZRO_PROGRESS_CB,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_apply_delta_patch_controlled.restype = ctypes.c_int32

        # --- Zero-Disk VFS Mount & Range Streaming ---
        self._lib.nyzro_mount_archive.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_void_p),
        ]
        self._lib.nyzro_mount_archive.restype = ctypes.c_int32

        self._lib.nyzro_unmount_archive.argtypes = [ctypes.c_void_p]
        self._lib.nyzro_unmount_archive.restype = None

        self._lib.nyzro_vfs_entry_count.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_vfs_entry_count.restype = ctypes.c_int32

        self._lib.nyzro_vfs_entry_path_at.argtypes = [
            ctypes.c_void_p,
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t,
        ]
        self._lib.nyzro_vfs_entry_path_at.restype = ctypes.c_int32

        self._lib.nyzro_vfs_list_dir_json.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_vfs_list_dir_json.restype = ctypes.c_int32

        self._lib.nyzro_vfs_entry_info_json.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_vfs_entry_info_json.restype = ctypes.c_int32

        self._lib.nyzro_vfs_get_entry_size.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.c_uint64),
        ]
        self._lib.nyzro_vfs_get_entry_size.restype = ctypes.c_int32

        self._lib.nyzro_vfs_read_entry.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_vfs_read_entry.restype = ctypes.c_int32

        self._lib.nyzro_vfs_read_range.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.c_uint64,
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_vfs_read_range.restype = ctypes.c_int32

        self._lib.nyzro_vfs_set_budget.argtypes = [
            ctypes.c_void_p,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_uint32,
        ]
        self._lib.nyzro_vfs_set_budget.restype = ctypes.c_int32

        self._lib.nyzro_vfs_get_budget.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_uint32),
        ]
        self._lib.nyzro_vfs_get_budget.restype = ctypes.c_int32

        self._lib.nyzro_vfs_prefetch_json.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_vfs_prefetch_json.restype = ctypes.c_int32

        self._lib.nyzro_vfs_stats_json.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_vfs_stats_json.restype = ctypes.c_int32

        self._lib.nyzro_set_log_callback.argtypes = [NYZRO_LOG_CB, ctypes.c_void_p]
        self._lib.nyzro_set_log_callback.restype = ctypes.c_int32

        self._lib.nyzro_unmount_archive_ex.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        self._lib.nyzro_unmount_archive_ex.restype = ctypes.c_int32

        self._lib.nyzro_shutdown_all.argtypes = []
        self._lib.nyzro_shutdown_all.restype = ctypes.c_int32

        self._lib.nyzro_vfs_set_budget_ex.argtypes = [
            ctypes.c_void_p,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.c_uint32,
        ]
        self._lib.nyzro_vfs_set_budget_ex.restype = ctypes.c_int32

        self._lib.nyzro_vfs_get_budget_ex.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_uint32),
            ctypes.POINTER(ctypes.c_uint32),
        ]
        self._lib.nyzro_vfs_get_budget_ex.restype = ctypes.c_int32

        self._lib.nyzro_vfs_get_stats.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(NyzroVfsStats),
        ]
        self._lib.nyzro_vfs_get_stats.restype = ctypes.c_int32

        self._lib.nyzro_vfs_warmup_gpu.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_uint32),
        ]
        self._lib.nyzro_vfs_warmup_gpu.restype = ctypes.c_int32

        self._lib.nyzro_vfs_prefetch_clear.argtypes = [ctypes.c_void_p]
        self._lib.nyzro_vfs_prefetch_clear.restype = ctypes.c_int32

        self._lib.nyzro_vfs_set_verify_on_read.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        self._lib.nyzro_vfs_set_verify_on_read.restype = ctypes.c_int32

        self._lib.nyzro_vfs_open_reader.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.c_void_p),
            ctypes.POINTER(ctypes.c_uint64),
        ]
        self._lib.nyzro_vfs_open_reader.restype = ctypes.c_int32

        self._lib.nyzro_vfs_reader_read.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_vfs_reader_read.restype = ctypes.c_int32

        self._lib.nyzro_vfs_reader_close.argtypes = [ctypes.c_void_p]
        self._lib.nyzro_vfs_reader_close.restype = None

        self._lib.nyzro_updater_keygen_json.argtypes = [
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_updater_keygen_json.restype = ctypes.c_int32

        self._lib.nyzro_updater_build_manifest_json.argtypes = [
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_updater_build_manifest_json.restype = ctypes.c_int32

        self._lib.nyzro_updater_check_json.argtypes = [
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_updater_check_json.restype = ctypes.c_int32

        # --- Multi-Pack Overlay MountStack ---
        self._lib.nyzro_stack_create.argtypes = [ctypes.POINTER(ctypes.c_void_p)]
        self._lib.nyzro_stack_create.restype = ctypes.c_int32

        self._lib.nyzro_stack_destroy.argtypes = [ctypes.c_void_p]
        self._lib.nyzro_stack_destroy.restype = None

        self._lib.nyzro_stack_add_mount.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_int32,
            ctypes.c_uint32,
            ctypes.c_uint32,
        ]
        self._lib.nyzro_stack_add_mount.restype = ctypes.c_int32

        self._lib.nyzro_stack_add_directory.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_int32,
        ]
        self._lib.nyzro_stack_add_directory.restype = ctypes.c_int32

        self._lib.nyzro_stack_remove_mount.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        self._lib.nyzro_stack_remove_mount.restype = ctypes.c_int32

        self._lib.nyzro_stack_contains.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.c_uint32),
        ]
        self._lib.nyzro_stack_contains.restype = ctypes.c_int32

        self._lib.nyzro_stack_get_entry_size.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.c_uint64),
        ]
        self._lib.nyzro_stack_get_entry_size.restype = ctypes.c_int32

        self._lib.nyzro_stack_read_entry.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_stack_read_entry.restype = ctypes.c_int32

        self._lib.nyzro_stack_read_range.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.c_uint64,
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_stack_read_range.restype = ctypes.c_int32

        self._lib.nyzro_stack_list_dir_json.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_stack_list_dir_json.restype = ctypes.c_int32

        self._lib.nyzro_updater_apply.argtypes = [
            ctypes.c_char_p,
            ctypes.c_void_p,
            NYZRO_PROGRESS_CB,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_updater_apply.restype = ctypes.c_int32

        self._lib.nyzro_updater_apply_local_patch.argtypes = [
            ctypes.c_char_p,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.POINTER(ctypes.c_size_t),
        ]
        self._lib.nyzro_updater_apply_local_patch.restype = ctypes.c_int32

        self._log_cb_ref: Any = None

    def last_error(self) -> str:
        raw = self._lib.nyzro_last_error()
        if not raw:
            return ""
        return raw.decode("utf-8", errors="replace")

    def last_error_dict(self) -> dict[str, Any]:
        raw = self.last_error().strip()
        if not raw:
            return {}
        try:
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, dict) else {"code": "UNKNOWN_ERROR", "detail": raw}
        except json.JSONDecodeError:
            return {"code": "UNKNOWN_ERROR", "detail": raw}

    def _raise_error(self, rc: int, fallback: str) -> None:
        info = self.last_error_dict()
        code = str(info.get("code") or "UNKNOWN_ERROR")
        detail = str(info.get("detail") or fallback)
        raise NyzroError(f"{fallback} [{code}, code {rc}]: {detail}", code=code, exit_code=rc, detail=detail)

    @staticmethod
    def _wrap_progress(
        on_progress: Optional[Callable[[dict[str, Any]], None]],
    ) -> Any:
        if on_progress is None:
            return NYZRO_PROGRESS_CB(0)

        @NYZRO_PROGRESS_CB
        def _trampoline(event_json: Optional[bytes], _user_data: Any) -> None:
            if not event_json:
                return
            try:
                ev = json.loads(event_json.decode("utf-8", errors="replace"))
            except Exception:
                return
            on_progress(ev)

        return _trampoline

    def _read_probe_str(self, probe_fn: Callable[[Any, int], int], context: str) -> str:
        needed = probe_fn(None, 0)
        if needed < 0:
            self._raise_error(needed, context)
        if needed == 0:
            return ""
        buf = (ctypes.c_uint8 * (needed + 1))()
        written = probe_fn(buf, len(buf))
        if written < 0:
            self._raise_error(written, context)
        return bytes(buf[:written]).decode("utf-8")

    def _consume_json(self, out_ptr: Any, out_len: Any) -> Any:
        try:
            return json.loads(ctypes.string_at(out_ptr, out_len.value).decode("utf-8"))
        finally:
            self._lib.nyzro_free_buffer(out_ptr, out_len.value)

    def version(self) -> str:
        return self._lib.nyzro_sdk_version().decode("utf-8")

    def set_log_callback(self, callback: Optional[Callable[[int, str], None]]) -> None:
        if callback is None:
            self._log_cb_ref = None
            rc = self._lib.nyzro_set_log_callback(NYZRO_LOG_CB(0), None)
        else:
            @NYZRO_LOG_CB
            def _trampoline(level: int, msg_ptr: Optional[bytes], _ud: Any) -> None:
                if not msg_ptr:
                    return
                try:
                    callback(int(level), msg_ptr.decode("utf-8", errors="replace"))
                except Exception:
                    pass

            self._log_cb_ref = _trampoline
            rc = self._lib.nyzro_set_log_callback(_trampoline, None)
        if rc != 0:
            self._raise_error(rc, "nyzro_set_log_callback failed")

    def shutdown_all(self) -> int:
        rc = self._lib.nyzro_shutdown_all()
        if rc != 0 and rc != ERR_BUSY:
            self._raise_error(rc, "nyzro_shutdown_all failed")
        return rc

    def set_license_key(self, key: Optional[str]) -> None:
        raw = key.encode("utf-8") if key is not None else None
        rc = self._lib.nyzro_sdk_set_license_key(raw)
        if rc != 0:
            self._raise_error(rc, "nyzro_sdk_set_license_key failed")

    def set_app_id(self, app_id: Optional[str]) -> None:
        raw = app_id.encode("utf-8") if app_id is not None else None
        rc = self._lib.nyzro_sdk_set_app_id(raw)
        if rc != 0:
            self._raise_error(rc, "nyzro_sdk_set_app_id failed")

    def set_debug(self, enabled: bool = True, log_path: Optional[Union[str, Path]] = None) -> None:
        if not hasattr(self._lib, "nyzro_sdk_set_debug"):
            return
        raw = str(log_path).encode("utf-8") if log_path is not None else None
        rc = self._lib.nyzro_sdk_set_debug(1 if enabled else 0, raw)
        if rc != 0:
            self._raise_error(rc, "nyzro_sdk_set_debug failed")

    def allocator_stats(self) -> dict[str, Any]:
        if not hasattr(self._lib, "nyzro_allocator_stats_json"):
            return {"custom_active": False}
        return json.loads(
            self._read_probe_str(
                lambda p, c: self._lib.nyzro_allocator_stats_json(p, c),
                "nyzro_allocator_stats_json failed",
            )
        )

    def create_mount_stack(self) -> "NyzroMountStack":
        return NyzroMountStack(self)

    def license_status(self) -> dict[str, Any]:
        return json.loads(
            self._read_probe_str(
                lambda p, c: self._lib.nyzro_sdk_license_status_json(p, c),
                "nyzro_sdk_license_status_json failed",
            )
        )

    def detect_gpu(self) -> dict[str, Any]:
        return json.loads(
            self._read_probe_str(
                lambda p, c: self._lib.nyzro_detect_gpu_json(p, c),
                "nyzro_detect_gpu_json failed",
            )
        )

    def create_job_control(self) -> NyzroJobControl:
        return NyzroJobControl(self)

    def compress_bytes(
        self,
        data: bytes,
        name_hint: str = "tensor.bf16",
        profile: int = PROFILE_ULTRA,
        use_gpu: bool = True,
    ) -> bytes:
        arr = (ctypes.c_uint8 * len(data)).from_buffer_copy(data) if len(data) > 0 else None
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        rc = self._lib.nyzro_compress_buffer(
            name_hint.encode("utf-8") if name_hint is not None else None,
            arr,
            len(data),
            profile,
            1 if use_gpu else 0,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK compression failed")
        try:
            return ctypes.string_at(out_ptr, out_len.value)
        finally:
            self._lib.nyzro_free_buffer(out_ptr, out_len.value)

    def decompress_bytes(self, compressed: bytes, use_gpu: bool = True) -> bytes:
        arr = (ctypes.c_uint8 * len(compressed)).from_buffer_copy(compressed) if len(compressed) > 0 else None
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        rc = self._lib.nyzro_decompress_buffer(
            arr,
            len(compressed),
            1 if use_gpu else 0,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK decompression or SHA-256 check failed")
        try:
            return ctypes.string_at(out_ptr, out_len.value)
        finally:
            self._lib.nyzro_free_buffer(out_ptr, out_len.value)

    def profile_buffer(
        self,
        data: bytes,
        name_hint: Optional[str] = None,
        use_gpu: bool = True,
    ) -> dict[str, Any]:
        arr = (ctypes.c_uint8 * len(data)).from_buffer_copy(data) if len(data) > 0 else None
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        rc = self._lib.nyzro_profile_buffer_json(
            name_hint.encode("utf-8") if name_hint is not None else None,
            arr,
            len(data),
            1 if use_gpu else 0,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK profile_buffer failed")
        return self._consume_json(out_ptr, out_len)

    def pack(
        self,
        input_path: Union[str, os.PathLike[str]],
        output_nzo: Union[str, os.PathLike[str]],
        profile: int = PROFILE_ULTRA,
        use_gpu: bool = True,
    ) -> None:
        rc = self._lib.nyzro_pack_path(
            os.fspath(input_path).encode("utf-8"),
            os.fspath(output_nzo).encode("utf-8"),
            profile,
            1 if use_gpu else 0,
        )
        if rc != 0:
            self._raise_error(rc, "Nyzro SDK pack failed")

    def unpack(
        self,
        archive_nzo: Union[str, os.PathLike[str]],
        output_dir: Union[str, os.PathLike[str]],
        use_gpu: bool = True,
    ) -> None:
        rc = self._lib.nyzro_unpack_path(
            os.fspath(archive_nzo).encode("utf-8"),
            os.fspath(output_dir).encode("utf-8"),
            1 if use_gpu else 0,
        )
        if rc != 0:
            self._raise_error(rc, "Nyzro SDK unpack/SHA-256 verification failed")

    def verify(
        self,
        archive_nzo: Union[str, os.PathLike[str]],
        use_gpu: bool = True,
    ) -> bool:
        return (
            self._lib.nyzro_verify_path(
                os.fspath(archive_nzo).encode("utf-8"),
                1 if use_gpu else 0,
            )
            == 0
        )

    def inspect(
        self,
        archive_nzo: Union[str, os.PathLike[str]],
        password: Optional[str] = None,
    ) -> dict[str, Any]:
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        rc = self._lib.nyzro_inspect_json(
            os.fspath(archive_nzo).encode("utf-8"),
            password.encode("utf-8") if password is not None else None,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK inspect failed")
        return self._consume_json(out_ptr, out_len)

    def pack_ex(
        self,
        inputs: Union[Sequence[Union[str, os.PathLike[str]]], str, os.PathLike[str]],
        output_nzo: Union[str, os.PathLike[str]],
        *,
        profile: str = "ultra",
        compression_level: Optional[int] = None,
        deterministic: bool = False,
        use_gpu: bool = True,
        password: Optional[str] = None,
        encrypt_headers: bool = False,
        recovery_percent: int = 0,
        solid_block_mb: Optional[int] = None,
        threads: int = 0,
        exclude: Optional[Sequence[str]] = None,
        exclude_junk: bool = False,
        preserve_metadata: bool = False,
        verify_streams_on_write: bool = True,
        stream_window_mb: Optional[int] = None,
        max_ram_budget_mb: Optional[int] = None,
        high_priority_mode: bool = False,
        job_control: Optional[NyzroJobControl] = None,
        on_progress: Optional[Callable[[dict[str, Any]], None]] = None,
    ) -> dict[str, Any]:
        if isinstance(inputs, (str, os.PathLike)):
            input_list = [os.fspath(inputs)]
        else:
            input_list = [os.fspath(p) for p in inputs]

        opts: dict[str, Any] = {
            "profile": profile,
            "use_gpu": bool(use_gpu),
            "verify_streams_on_write": bool(verify_streams_on_write),
            "encrypt_headers": bool(encrypt_headers),
            "recovery_percent": int(recovery_percent),
            "threads": int(threads),
            "exclude_globs": list(exclude) if exclude else [],
            "exclude_junk": bool(exclude_junk),
            "preserve_metadata": bool(preserve_metadata),
            "high_priority_mode": bool(high_priority_mode),
            "deterministic": bool(deterministic),
        }
        if compression_level is not None:
            opts["compression_level"] = int(compression_level)
        if password is not None:
            opts["password"] = password
        if solid_block_mb is not None:
            opts["solid_block_mb"] = int(solid_block_mb)
        if stream_window_mb is not None:
            opts["stream_window_mb"] = int(stream_window_mb)
        if max_ram_budget_mb is not None:
            opts["max_ram_budget_mb"] = int(max_ram_budget_mb)

        cb_ref = self._wrap_progress(on_progress)
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        ctrl_ptr = job_control.raw_handle if job_control is not None else ctypes.c_void_p()
        rc = self._lib.nyzro_pack_controlled(
            json.dumps(input_list).encode("utf-8"),
            os.fspath(output_nzo).encode("utf-8"),
            json.dumps(opts).encode("utf-8"),
            ctrl_ptr,
            cb_ref,
            None,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK pack_ex failed")
        return self._consume_json(out_ptr, out_len)

    def unpack_ex(
        self,
        archive_nzo: Union[str, os.PathLike[str]],
        output_dir: Union[str, os.PathLike[str]],
        *,
        use_gpu: bool = True,
        password: Optional[str] = None,
        files: Optional[Sequence[str]] = None,
        smart_extract: bool = False,
        overwrite: str = OVERWRITE_OVERWRITE,
        preserve_metadata: bool = False,
        allow_symlinks: bool = False,
        max_expansion_ratio: int = 100,
        threads: int = 0,
        job_control: Optional[NyzroJobControl] = None,
        on_progress: Optional[Callable[[dict[str, Any]], None]] = None,
    ) -> dict[str, Any]:
        opts: dict[str, Any] = {
            "use_gpu": bool(use_gpu),
            "filter_globs": list(files) if files else [],
            "smart_extract": bool(smart_extract),
            "overwrite": overwrite,
            "preserve_metadata": bool(preserve_metadata),
            "allow_symlinks": bool(allow_symlinks),
            "max_expansion_ratio": int(max_expansion_ratio),
            "threads": int(threads),
        }
        if password is not None:
            opts["password"] = password

        cb_ref = self._wrap_progress(on_progress)
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        ctrl_ptr = job_control.raw_handle if job_control is not None else ctypes.c_void_p()
        rc = self._lib.nyzro_unpack_controlled(
            os.fspath(archive_nzo).encode("utf-8"),
            os.fspath(output_dir).encode("utf-8"),
            json.dumps(opts).encode("utf-8"),
            ctrl_ptr,
            cb_ref,
            None,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK unpack_ex failed")
        return self._consume_json(out_ptr, out_len)

    def verify_ex(
        self,
        archive_nzo: Union[str, os.PathLike[str]],
        *,
        repair: bool = False,
        password: Optional[str] = None,
        use_gpu: bool = True,
        job_control: Optional[NyzroJobControl] = None,
        on_progress: Optional[Callable[[dict[str, Any]], None]] = None,
    ) -> dict[str, Any]:
        cb_ref = self._wrap_progress(on_progress)
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        ctrl_ptr = job_control.raw_handle if job_control is not None else ctypes.c_void_p()
        rc = self._lib.nyzro_verify_controlled(
            os.fspath(archive_nzo).encode("utf-8"),
            1 if repair else 0,
            password.encode("utf-8") if password is not None else None,
            1 if use_gpu else 0,
            ctrl_ptr,
            cb_ref,
            None,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK verify_ex failed")
        return self._consume_json(out_ptr, out_len)

    def convert_to_nzo(
        self,
        source_archive: Union[str, os.PathLike[str]],
        output_nzo: Union[str, os.PathLike[str]],
        *,
        profile: str = "ultra",
        use_gpu: bool = True,
        source_password: Optional[str] = None,
        password: Optional[str] = None,
        encrypt_headers: bool = False,
        recovery_percent: int = 0,
        solid_block_mb: Optional[int] = None,
        threads: int = 0,
        max_expansion_ratio: int = 100,
        preserve_metadata: bool = False,
        verify_streams_on_write: bool = True,
        stream_window_mb: Optional[int] = None,
        max_ram_budget_mb: Optional[int] = None,
        high_priority_mode: bool = False,
        job_control: Optional[NyzroJobControl] = None,
        on_progress: Optional[Callable[[dict[str, Any]], None]] = None,
    ) -> dict[str, Any]:
        opts: dict[str, Any] = {
            "profile": profile,
            "use_gpu": bool(use_gpu),
            "verify_streams_on_write": bool(verify_streams_on_write),
            "encrypt_headers": bool(encrypt_headers),
            "recovery_percent": int(recovery_percent),
            "threads": int(threads),
            "max_expansion_ratio": int(max_expansion_ratio),
            "preserve_metadata": bool(preserve_metadata),
            "high_priority_mode": bool(high_priority_mode),
        }
        if source_password is not None:
            opts["source_password"] = source_password
        if password is not None:
            opts["password"] = password
        if solid_block_mb is not None:
            opts["solid_block_mb"] = int(solid_block_mb)
        if stream_window_mb is not None:
            opts["stream_window_mb"] = int(stream_window_mb)
        if max_ram_budget_mb is not None:
            opts["max_ram_budget_mb"] = int(max_ram_budget_mb)

        cb_ref = self._wrap_progress(on_progress)
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        ctrl_ptr = job_control.raw_handle if job_control is not None else ctypes.c_void_p()
        rc = self._lib.nyzro_convert_controlled(
            os.fspath(source_archive).encode("utf-8"),
            os.fspath(output_nzo).encode("utf-8"),
            json.dumps(opts).encode("utf-8"),
            ctrl_ptr,
            cb_ref,
            None,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK convert_to_nzo failed")
        return self._consume_json(out_ptr, out_len)

    def convert_to_nyz(
        self,
        source_archive: Union[str, os.PathLike[str]],
        output_nyz: Union[str, os.PathLike[str]],
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Legacy alias for convert_to_nzo."""
        return self.convert_to_nzo(source_archive, output_nyz, **kwargs)

    def create_delta_patch(
        self,
        old_nzo: Union[str, os.PathLike[str]],
        new_nzo: Union[str, os.PathLike[str]],
        patch_out_nyzd: Union[str, os.PathLike[str]],
        *,
        password: Optional[str] = None,
        job_control: Optional[NyzroJobControl] = None,
        on_progress: Optional[Callable[[dict[str, Any]], None]] = None,
    ) -> dict[str, Any]:
        opts: dict[str, Any] = {}
        if password is not None:
            opts["password"] = password
        cb_ref = self._wrap_progress(on_progress)
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        ctrl_ptr = job_control.raw_handle if job_control is not None else ctypes.c_void_p()
        rc = self._lib.nyzro_create_delta_patch_controlled(
            os.fspath(old_nzo).encode("utf-8"),
            os.fspath(new_nzo).encode("utf-8"),
            os.fspath(patch_out_nyzd).encode("utf-8"),
            json.dumps(opts).encode("utf-8") if opts else None,
            ctrl_ptr,
            cb_ref,
            None,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK create_delta_patch failed")
        return self._consume_json(out_ptr, out_len)

    def apply_delta_patch(
        self,
        old_nzo: Union[str, os.PathLike[str]],
        patch_nyzd: Union[str, os.PathLike[str]],
        output_new_nzo: Union[str, os.PathLike[str]],
        *,
        password: Optional[str] = None,
        job_control: Optional[NyzroJobControl] = None,
        on_progress: Optional[Callable[[dict[str, Any]], None]] = None,
    ) -> dict[str, Any]:
        opts: dict[str, Any] = {}
        if password is not None:
            opts["password"] = password
        cb_ref = self._wrap_progress(on_progress)
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        ctrl_ptr = job_control.raw_handle if job_control is not None else ctypes.c_void_p()
        rc = self._lib.nyzro_apply_delta_patch_controlled(
            os.fspath(old_nzo).encode("utf-8"),
            os.fspath(patch_nyzd).encode("utf-8"),
            os.fspath(output_new_nzo).encode("utf-8"),
            json.dumps(opts).encode("utf-8") if opts else None,
            ctrl_ptr,
            cb_ref,
            None,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK apply_delta_patch failed")
        return self._consume_json(out_ptr, out_len)

    def updater_keygen(self) -> dict[str, str]:
        """Generate an Ed25519 keypair (`public_key_b64`, `private_key_b64`) for update manifests."""
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        rc = self._lib.nyzro_updater_keygen_json(ctypes.byref(out_ptr), ctypes.byref(out_len))
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK updater_keygen failed")
        return self._consume_json(out_ptr, out_len)

    def updater_build_manifest(self, request: dict[str, Any]) -> dict[str, Any]:
        """Build and optionally Ed25519-sign a `NyzroUpdateManifest` JSON payload."""
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        rc = self._lib.nyzro_updater_build_manifest_json(
            json.dumps(request).encode("utf-8"),
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK updater_build_manifest failed")
        return self._consume_json(out_ptr, out_len)

    def updater_check(
        self,
        manifest_source: str,
        current_version: str,
        *,
        public_key_b64: Optional[str] = None,
    ) -> dict[str, Any]:
        """Inspect manifest (HTTP/HTTPS URL, file path, or raw JSON) and plan cheapest delta/chain/full update."""
        opts: dict[str, Any] = {
            "manifest_source": manifest_source,
            "current_version": current_version,
        }
        if public_key_b64:
            opts["public_key_b64"] = public_key_b64
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        rc = self._lib.nyzro_updater_check_json(
            json.dumps(opts).encode("utf-8"),
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK updater_check failed")
        return self._consume_json(out_ptr, out_len)

    def updater_apply(
        self,
        manifest_source: str,
        current_version: str,
        target_archive: Union[str, os.PathLike[str]],
        *,
        public_key_b64: Optional[str] = None,
        password: Optional[str] = None,
        staging_dir: Optional[Union[str, os.PathLike[str]]] = None,
        on_progress: Optional[Callable[[dict[str, Any]], None]] = None,
        job_control: Optional[NyzroJobControl] = None,
    ) -> dict[str, Any]:
        """Download (resumable HTTP Range), SHA-256 verify, patch, and atomically swap update with rollback."""
        opts: dict[str, Any] = {
            "manifest_source": manifest_source,
            "current_version": current_version,
            "target_archive": os.fspath(target_archive),
        }
        if public_key_b64:
            opts["public_key_b64"] = public_key_b64
        if password:
            opts["password"] = password
        if staging_dir is not None:
            opts["staging_dir"] = os.fspath(staging_dir)
        cb_ref = self._wrap_progress(on_progress)
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        ctrl_ptr = job_control.raw_handle if job_control is not None else ctypes.c_void_p()
        rc = self._lib.nyzro_updater_apply(
            json.dumps(opts).encode("utf-8"),
            ctrl_ptr,
            cb_ref,
            None,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK updater_apply failed")
        return self._consume_json(out_ptr, out_len)

    def updater_apply_local_patch(
        self,
        target_archive: Union[str, os.PathLike[str]],
        patch_path: Union[str, os.PathLike[str]],
        *,
        expected_patch_sha256: Optional[str] = None,
        expected_target_sha256: Optional[str] = None,
        password: Optional[str] = None,
        job_control: Optional[NyzroJobControl] = None,
    ) -> dict[str, Any]:
        """Apply an offline .nyzd patch file (or directory) atomically with rollback protection."""
        opts: dict[str, Any] = {
            "target_archive": os.fspath(target_archive),
            "patch_path": os.fspath(patch_path),
        }
        if expected_patch_sha256:
            opts["expected_patch_sha256"] = expected_patch_sha256
        if expected_target_sha256:
            opts["expected_target_sha256"] = expected_target_sha256
        if password:
            opts["password"] = password
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        ctrl_ptr = job_control.raw_handle if job_control is not None else ctypes.c_void_p()
        rc = self._lib.nyzro_updater_apply_local_patch(
            json.dumps(opts).encode("utf-8"),
            ctrl_ptr,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._raise_error(rc, "Nyzro SDK updater_apply_local_patch failed")
        return self._consume_json(out_ptr, out_len)

    def mount(
        self,
        archive_nzo: Union[str, os.PathLike[str]],
        *,
        password: Optional[str] = None,
        use_gpu: bool = False,
        cache_mb: int = 64,
    ) -> "NyzroVfsMount":
        return NyzroVfsMount(
            self,
            archive_nzo,
            password=password,
            use_gpu=use_gpu,
            cache_mb=cache_mb,
        )


class NyzroEntryStream(io.RawIOBase):
    """
    Seekable read-only io.RawIOBase stream backed by nyzro_vfs_read_range.
    Compatible with torch.load(), safetensors, numpy.load(), and zipfile/tarfile readers.
    """

    def __init__(self, mount: "NyzroVfsMount", rel_path: str) -> None:
        super().__init__()
        self._mount = mount
        self._rel_path = rel_path
        self._size = mount.entry_size(rel_path)
        self._pos = 0

    @property
    def size(self) -> int:
        return self._size

    def readable(self) -> bool:
        return not self.closed

    def seekable(self) -> bool:
        return not self.closed

    def writable(self) -> bool:
        return False

    def tell(self) -> int:
        if self.closed:
            raise ValueError("I/O operation on closed file")
        return self._pos

    def seek(self, offset: int, whence: int = io.SEEK_SET) -> int:
        if self.closed:
            raise ValueError("I/O operation on closed file")
        if whence == io.SEEK_SET:
            target = offset
        elif whence == io.SEEK_CUR:
            target = self._pos + offset
        elif whence == io.SEEK_END:
            target = self._size + offset
        else:
            raise ValueError(f"Unsupported whence: {whence}")
        if target < 0:
            raise OSError("Negative seek position")
        self._pos = target
        return self._pos

    def readinto(self, b: Any) -> int:
        if self.closed:
            raise ValueError("I/O operation on closed file")
        mv = memoryview(b).cast("B")
        n = len(mv)
        if n == 0 or self._pos >= self._size:
            return 0
        chunk = self._mount.read_range(self._rel_path, self._pos, n)
        read_len = len(chunk)
        mv[:read_len] = chunk
        self._pos += read_len
        return read_len

    def read(self, size: Optional[int] = -1) -> bytes:
        if self.closed:
            raise ValueError("I/O operation on closed file")
        if self._pos >= self._size:
            return b""
        if size is None or size < 0:
            to_read = self._size - self._pos
        else:
            to_read = min(int(size), self._size - self._pos)
        if to_read <= 0:
            return b""
        data = self._mount.read_range(self._rel_path, self._pos, to_read)
        self._pos += len(data)
        return data


class NyzroVfsReader:
    """Chunked sequential VFS entry reader backed by nyzro_vfs_open_reader."""

    def __init__(self, sdk: NyzroSDK, handle: ctypes.c_void_p, total_size: int) -> None:
        self._sdk = sdk
        self._handle = handle
        self._total_size = int(total_size)
        self._lock = threading.Lock()

    @property
    def total_size(self) -> int:
        return self._total_size

    def __enter__(self) -> "NyzroVfsReader":
        return self

    def __exit__(self, _exc_type: Any, _exc: Any, _tb: Any) -> None:
        self.close()

    def close(self) -> None:
        with self._lock:
            h = getattr(self, "_handle", None)
            if h and h.value:
                self._sdk._lib.nyzro_vfs_reader_close(h)
                self._handle = ctypes.c_void_p()

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass

    def read_chunk(self, max_bytes: int = 65536) -> bytes:
        with self._lock:
            if not self._handle or not self._handle.value:
                raise NyzroError("NyzroVfsReader is closed", code="INVALID_HANDLE", exit_code=ERR_INVALID_HANDLE)
            if max_bytes <= 0:
                return b""
            buf = bytearray(max_bytes)
            arr_t = ctypes.c_uint8 * max_bytes
            ptr = arr_t.from_buffer(buf)
            got = ctypes.c_size_t(0)
            rc = self._sdk._lib.nyzro_vfs_reader_read(self._handle, ptr, max_bytes, ctypes.byref(got))
            if rc != 0:
                self._sdk._raise_error(rc, "nyzro_vfs_reader_read failed")
            return bytes(buf[: int(got.value)])


class NyzroVfsMount:
    """Context-managed zero-disk VFS mount for .nzo (and legacy .nyz / .vtx) archives."""

    def __init__(
        self,
        sdk: NyzroSDK,
        archive_nzo: Union[str, os.PathLike[str]],
        *,
        password: Optional[str] = None,
        use_gpu: bool = False,
        cache_mb: int = 64,
    ) -> None:
        self._sdk = sdk
        self._handle = ctypes.c_void_p()
        self._close_lock = threading.Lock()
        rc = sdk._lib.nyzro_mount_archive(
            os.fspath(archive_nzo).encode("utf-8"),
            password.encode("utf-8") if password is not None else None,
            1 if use_gpu else 0,
            int(cache_mb),
            ctypes.byref(self._handle),
        )
        if rc != 0 or not self._handle:
            sdk._raise_error(rc, "Nyzro SDK mount failed")

    def __enter__(self) -> "NyzroVfsMount":
        return self

    def __exit__(self, _exc_type: Any, _exc: Any, _tb: Any) -> None:
        self.close()

    def close(self, timeout_ms: Optional[int] = None) -> int:
        with self._close_lock:
            if getattr(self, "_handle", None) and self._handle.value:
                h = self._handle
                self._handle = ctypes.c_void_p()
                if timeout_ms is None:
                    self._sdk._lib.nyzro_unmount_archive(h)
                    return 0
                rc = self._sdk._lib.nyzro_unmount_archive_ex(h, int(timeout_ms))
                if rc != 0 and rc != ERR_BUSY:
                    self._sdk._raise_error(rc, "nyzro_unmount_archive_ex failed")
                return rc
            return 0

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass

    def _ensure_open(self) -> None:
        if not self._handle or not self._handle.value:
            raise NyzroError("NyzroVfsMount is closed", code="INVALID_ARG", exit_code=-1)

    def entry_count(self) -> int:
        self._ensure_open()
        out_count = ctypes.c_size_t(0)
        rc = self._sdk._lib.nyzro_vfs_entry_count(self._handle, ctypes.byref(out_count))
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_vfs_entry_count failed")
        return int(out_count.value)

    def entry_path_at(self, index: int) -> str:
        self._ensure_open()
        return self._sdk._read_probe_str(
            lambda p, c: self._sdk._lib.nyzro_vfs_entry_path_at(self._handle, int(index), p, c),
            "nyzro_vfs_entry_path_at failed",
        )

    def list_dir(self, dir_prefix: str = "") -> list[Any]:
        self._ensure_open()
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        rc = self._sdk._lib.nyzro_vfs_list_dir_json(
            self._handle,
            dir_prefix.encode("utf-8") if dir_prefix else None,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._sdk._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._sdk._raise_error(rc, "nyzro_vfs_list_dir_json failed")
        return self._sdk._consume_json(out_ptr, out_len)

    def entry_size(self, rel_path: str) -> int:
        self._ensure_open()
        out_size = ctypes.c_uint64(0)
        rc = self._sdk._lib.nyzro_vfs_get_entry_size(
            self._handle, rel_path.encode("utf-8"), ctypes.byref(out_size)
        )
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_vfs_get_entry_size failed")
        return int(out_size.value)

    def contains(self, rel_path: str) -> bool:
        try:
            self.entry_size(rel_path)
            return True
        except NyzroError as exc:
            if exc.exit_code == ERR_ENTRY_NOT_FOUND:
                return False
            raise

    def entry_info(self, rel_path: str) -> dict[str, Any]:
        self._ensure_open()
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        rc = self._sdk._lib.nyzro_vfs_entry_info_json(
            self._handle,
            rel_path.encode("utf-8"),
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._sdk._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._sdk._raise_error(rc, "nyzro_vfs_entry_info_json failed")
        return self._sdk._consume_json(out_ptr, out_len)

    def read_into(self, rel_path: str, dst_buffer: bytearray) -> int:
        self._ensure_open()
        cap = len(dst_buffer)
        written = ctypes.c_size_t(0)
        if cap == 0:
            ptr = None
        else:
            arr_t = ctypes.c_uint8 * cap
            ptr = arr_t.from_buffer(dst_buffer)
        rc = self._sdk._lib.nyzro_vfs_read_entry(
            self._handle,
            rel_path.encode("utf-8"),
            ptr,
            cap,
            ctypes.byref(written),
        )
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_vfs_read_entry failed")
        return int(written.value)

    def read_range(self, rel_path: str, offset: int, length: int) -> bytes:
        self._ensure_open()
        if offset < 0 or length < 0:
            raise ValueError("offset and length must be non-negative")
        written = ctypes.c_size_t(0)
        if length == 0:
            rc = self._sdk._lib.nyzro_vfs_read_range(
                self._handle,
                rel_path.encode("utf-8"),
                int(offset),
                0,
                None,
                0,
                ctypes.byref(written),
            )
            if rc != 0:
                self._sdk._raise_error(rc, "nyzro_vfs_read_range failed")
            return b""
        buf = bytearray(length)
        arr_t = ctypes.c_uint8 * length
        ptr = arr_t.from_buffer(buf)
        rc = self._sdk._lib.nyzro_vfs_read_range(
            self._handle,
            rel_path.encode("utf-8"),
            int(offset),
            length,
            ptr,
            length,
            ctypes.byref(written),
        )
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_vfs_read_range failed")
        return bytes(buf[: int(written.value)])

    def read(self, rel_path: str) -> bytes:
        sz = self.entry_size(rel_path)
        if sz == 0:
            buf = bytearray()
            self.read_into(rel_path, buf)
            return b""
        buf = bytearray(sz)
        n = self.read_into(rel_path, buf)
        return bytes(buf[:n])

    def open_stream(self, rel_path: str) -> NyzroEntryStream:
        self._ensure_open()
        return NyzroEntryStream(self, rel_path)

    def open_reader(self, rel_path: str) -> NyzroVfsReader:
        """Open a sequential chunked VFS reader without buffering the whole entry in RAM."""
        self._ensure_open()
        reader_h = ctypes.c_void_p()
        total_sz = ctypes.c_uint64(0)
        rc = self._sdk._lib.nyzro_vfs_open_reader(
            self._handle,
            rel_path.encode("utf-8"),
            ctypes.byref(reader_h),
            ctypes.byref(total_sz),
        )
        if rc != 0 or not reader_h.value:
            self._sdk._raise_error(rc, "nyzro_vfs_open_reader failed")
        return NyzroVfsReader(self._sdk, reader_h, int(total_sz.value))

    def set_budget(
        self,
        *,
        max_concurrent_decodes: int = 0,
        max_throughput_mb_s: int = 0,
        allow_gpu: bool = False,
        throttle_foreground_reads: bool = False,
    ) -> None:
        """Dynamically configure runtime VFS throttling & GPU policy (0 = unlimited)."""
        self._ensure_open()
        rc = self._sdk._lib.nyzro_vfs_set_budget_ex(
            self._handle,
            int(max_concurrent_decodes),
            int(max_throughput_mb_s),
            1 if allow_gpu else 0,
            1 if throttle_foreground_reads else 0,
        )
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_vfs_set_budget_ex failed")

    def get_budget(self) -> dict[str, Any]:
        """Return currently active runtime VFS resource budget."""
        self._ensure_open()
        c_decodes = ctypes.c_uint32(0)
        c_mb_s = ctypes.c_uint32(0)
        c_gpu = ctypes.c_uint32(0)
        c_fg = ctypes.c_uint32(0)
        rc = self._sdk._lib.nyzro_vfs_get_budget_ex(
            self._handle,
            ctypes.byref(c_decodes),
            ctypes.byref(c_mb_s),
            ctypes.byref(c_gpu),
            ctypes.byref(c_fg),
        )
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_vfs_get_budget_ex failed")
        return {
            "max_concurrent_decodes": int(c_decodes.value),
            "max_throughput_mb_s": int(c_mb_s.value),
            "allow_gpu": bool(c_gpu.value),
            "throttle_foreground_reads": bool(c_fg.value),
        }

    def warmup_gpu(self) -> bool:
        self._ensure_open()
        ready = ctypes.c_uint32(0)
        rc = self._sdk._lib.nyzro_vfs_warmup_gpu(self._handle, ctypes.byref(ready))
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_vfs_warmup_gpu failed")
        return bool(ready.value)

    def prefetch_clear(self) -> None:
        self._ensure_open()
        rc = self._sdk._lib.nyzro_vfs_prefetch_clear(self._handle)
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_vfs_prefetch_clear failed")

    def set_verify_on_read(self, enabled: bool) -> None:
        self._ensure_open()
        rc = self._sdk._lib.nyzro_vfs_set_verify_on_read(self._handle, 1 if enabled else 0)
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_vfs_set_verify_on_read failed")

    def get_stats(self) -> dict[str, Any]:
        """Return binary runtime telemetry snapshot without JSON allocation."""
        self._ensure_open()
        st = NyzroVfsStats()
        st.struct_size = ctypes.sizeof(NyzroVfsStats)
        rc = self._sdk._lib.nyzro_vfs_get_stats(self._handle, ctypes.byref(st))
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_vfs_get_stats failed")
        return {
            "struct_size": int(st.struct_size),
            "active_decodes": int(st.active_decodes),
            "cache_hits": int(st.cache_hits),
            "cache_misses": int(st.cache_misses),
            "bytes_read_total": int(st.bytes_read_total),
            "bytes_decoded_cold": int(st.bytes_decoded_cold),
            "prefetch_queued": int(st.prefetch_queued),
            "prefetch_completed": int(st.prefetch_completed),
            "prefetch_dropped": int(st.prefetch_dropped),
            "max_concurrent_decodes": int(st.max_concurrent_decodes),
            "max_throughput_mb_s": int(st.max_throughput_mb_s),
            "allow_gpu": bool(st.allow_gpu),
            "oversized_solid_block_warning": bool(st.oversized_solid_block_warning),
        }

    def prefetch(self, rel_paths: list[str]) -> int:
        """Asynchronously pre-warm streams for the given archive entry paths."""
        self._ensure_open()
        queued = ctypes.c_size_t(0)
        payload = json.dumps(list(rel_paths)).encode("utf-8")
        rc = self._sdk._lib.nyzro_vfs_prefetch_json(
            self._handle,
            payload,
            ctypes.byref(queued),
        )
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_vfs_prefetch_json failed")
        return int(queued.value)

    def stats(self) -> dict[str, Any]:
        """Return live VFS cache, decode, bandwidth, and prefetch telemetry."""
        self._ensure_open()
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        rc = self._sdk._lib.nyzro_vfs_stats_json(
            self._handle,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._sdk._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._sdk._raise_error(rc, "nyzro_vfs_stats_json failed")
        return self._sdk._consume_json(out_ptr, out_len)


class NyzroMountStack:
    """Context-managed priority-ordered multi-pack VFS overlay stack (Base + DLC + Mod layering)."""

    def __init__(self, sdk: NyzroSDK) -> None:
        self._sdk = sdk
        self._handle = ctypes.c_void_p()
        self._close_lock = threading.Lock()
        rc = sdk._lib.nyzro_stack_create(ctypes.byref(self._handle))
        if rc != 0 or not self._handle:
            sdk._raise_error(rc, "nyzro_stack_create failed")

    def __enter__(self) -> "NyzroMountStack":
        return self

    def __exit__(self, _exc_type: Any, _exc: Any, _tb: Any) -> None:
        self.close()

    def close(self) -> None:
        with self._close_lock:
            h = getattr(self, "_handle", None)
            if h and h.value:
                self._handle = ctypes.c_void_p()
                self._sdk._lib.nyzro_stack_destroy(h)

    def __del__(self) -> None:
        try:
            self.close()
        except Exception:
            pass

    def _ensure_open(self) -> None:
        if not self._handle or not self._handle.value:
            raise NyzroError("NyzroMountStack is closed", code="INVALID_ARG", exit_code=-1)

    def add_mount(
        self,
        mount_key: str,
        archive_nzo: Union[str, os.PathLike[str]],
        *,
        priority: int = 0,
        password: Optional[str] = None,
        use_gpu: bool = False,
        cache_mb: int = 64,
    ) -> None:
        self._ensure_open()
        rc = self._sdk._lib.nyzro_stack_add_mount(
            self._handle,
            mount_key.encode("utf-8"),
            os.fspath(archive_nzo).encode("utf-8"),
            password.encode("utf-8") if password is not None else None,
            int(priority),
            1 if use_gpu else 0,
            int(cache_mb),
        )
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_stack_add_mount failed")

    def add_directory(
        self,
        mount_key: str,
        dir_path: Union[str, os.PathLike[str]],
        *,
        priority: int = 100,
    ) -> None:
        self._ensure_open()
        rc = self._sdk._lib.nyzro_stack_add_directory(
            self._handle,
            mount_key.encode("utf-8"),
            os.fspath(dir_path).encode("utf-8"),
            int(priority),
        )
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_stack_add_directory failed")

    def remove_mount(self, mount_key: str) -> bool:
        self._ensure_open()
        rc = self._sdk._lib.nyzro_stack_remove_mount(self._handle, mount_key.encode("utf-8"))
        if rc == 0:
            return True
        if rc == ERR_ENTRY_NOT_FOUND:
            return False
        self._sdk._raise_error(rc, "nyzro_stack_remove_mount failed")
        return False

    def contains(self, rel_path: str) -> bool:
        self._ensure_open()
        exists = ctypes.c_uint32(0)
        rc = self._sdk._lib.nyzro_stack_contains(
            self._handle,
            rel_path.encode("utf-8"),
            ctypes.byref(exists),
        )
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_stack_contains failed")
        return bool(exists.value)

    def entry_size(self, rel_path: str) -> int:
        self._ensure_open()
        out_size = ctypes.c_uint64(0)
        rc = self._sdk._lib.nyzro_stack_get_entry_size(
            self._handle,
            rel_path.encode("utf-8"),
            ctypes.byref(out_size),
        )
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_stack_get_entry_size failed")
        return int(out_size.value)

    def read(self, rel_path: str) -> bytes:
        self._ensure_open()
        sz = self.entry_size(rel_path)
        written = ctypes.c_size_t(0)
        if sz == 0:
            rc = self._sdk._lib.nyzro_stack_read_entry(
                self._handle,
                rel_path.encode("utf-8"),
                None,
                0,
                ctypes.byref(written),
            )
            if rc != 0:
                self._sdk._raise_error(rc, "nyzro_stack_read_entry failed")
            return b""
        buf = bytearray(sz)
        arr_t = ctypes.c_uint8 * sz
        ptr = arr_t.from_buffer(buf)
        rc = self._sdk._lib.nyzro_stack_read_entry(
            self._handle,
            rel_path.encode("utf-8"),
            ptr,
            sz,
            ctypes.byref(written),
        )
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_stack_read_entry failed")
        return bytes(buf[: int(written.value)])

    def read_range(self, rel_path: str, offset: int, length: int) -> bytes:
        self._ensure_open()
        if offset < 0 or length < 0:
            raise ValueError("offset and length must be non-negative")
        written = ctypes.c_size_t(0)
        if length == 0:
            rc = self._sdk._lib.nyzro_stack_read_range(
                self._handle,
                rel_path.encode("utf-8"),
                int(offset),
                0,
                None,
                0,
                ctypes.byref(written),
            )
            if rc != 0:
                self._sdk._raise_error(rc, "nyzro_stack_read_range failed")
            return b""
        buf = bytearray(length)
        arr_t = ctypes.c_uint8 * length
        ptr = arr_t.from_buffer(buf)
        rc = self._sdk._lib.nyzro_stack_read_range(
            self._handle,
            rel_path.encode("utf-8"),
            int(offset),
            length,
            ptr,
            length,
            ctypes.byref(written),
        )
        if rc != 0:
            self._sdk._raise_error(rc, "nyzro_stack_read_range failed")
        return bytes(buf[: int(written.value)])

    def list_dir(self, dir_prefix: str = "") -> list[Any]:
        self._ensure_open()
        out_ptr = ctypes.POINTER(ctypes.c_uint8)()
        out_len = ctypes.c_size_t(0)
        rc = self._sdk._lib.nyzro_stack_list_dir_json(
            self._handle,
            dir_prefix.encode("utf-8") if dir_prefix else None,
            ctypes.byref(out_ptr),
            ctypes.byref(out_len),
        )
        if rc != 0:
            if out_ptr:
                self._sdk._lib.nyzro_free_buffer(out_ptr, out_len.value)
            self._sdk._raise_error(rc, "nyzro_stack_list_dir_json failed")
        return self._sdk._consume_json(out_ptr, out_len)
