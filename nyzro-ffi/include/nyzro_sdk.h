/*
 * Nyzro Developer & Game Engine SDK — C / C++ Header (nyzro_sdk.dll / libnyzro_sdk.so)
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Licensor: NYEO Digital - Inh. Nico Eichhorn, Umlaenderwiek links 61, 26871 Papenburg, Germany
 * Contact & Commercial Licensing: info@nyeo.eu
 *
 * PROPRIETARY COMMERCIAL SDK LICENSE (see LICENSE_SDK_COMMERCIAL.md):
 * Free strictly for local developer evaluation and prototyping ONLY (zero redistribution).
 * Shipping, bundling, or running nyzro_sdk.dll / libnyzro_sdk.so in any video game, commercial
 * application, AI/ML production pipeline, or enterprise server requires a paid Nyzro Commercial SDK License.
 */
#ifndef NYZRO_SDK_H
#define NYZRO_SDK_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Compression Profiles */
#define NYZRO_PROFILE_TURBO_GPU 0u
#define NYZRO_PROFILE_SMART     1u
#define NYZRO_PROFILE_ULTRA     2u
#define NYZRO_PROFILE_GAME_VFS  3u

/* Canonical FFI return / error codes */
#define NYZRO_OK                         0
#define NYZRO_ERR_INVALID_ARG           (-1)
#define NYZRO_ERR_INVALID_JSON          (-1)
#define NYZRO_ERR_IO_ERROR              (-1)
#define NYZRO_ERR_INVALID_HANDLE        (-2)
#define NYZRO_ERR_BUSY                  (-3)
#define NYZRO_ERR_BUFFER_TOO_SMALL      (-4)
#define NYZRO_ERR_NOT_A_NYZRO_ARCHIVE   (-10)
#define NYZRO_ERR_UNSUPPORTED_FLAGS     (-11)
#define NYZRO_ERR_ARCHIVE_TRUNCATED     (-12)
#define NYZRO_ERR_MANIFEST_CORRUPT      (-13)
#define NYZRO_ERR_PASSWORD_REQUIRED     (-14)
#define NYZRO_ERR_AUTHENTICATION_FAILED (-15)
#define NYZRO_ERR_BLOCK_CHECKSUM        (-16)
#define NYZRO_ERR_FEC_INSUFFICIENT      (-17)
#define NYZRO_ERR_PATH_TRAVERSAL        (-18)
#define NYZRO_ERR_SYMLINK_ESCAPE        (-19)
#define NYZRO_ERR_ZIP_BOMB              (-20)
#define NYZRO_ERR_DUPLICATE_ENTRY_PATH  (-21)
#define NYZRO_ERR_TARGET_EXISTS         (-22)
#define NYZRO_ERR_OPERATION_CANCELLED   (-23)
#define NYZRO_ERR_ENTRY_NOT_FOUND       (-24)
#define NYZRO_ERR_TOOL_NOT_FOUND        (-25)
#define NYZRO_ERR_ARCHIVE_CORRUPT       (-26)
#define NYZRO_ERR_INTERNAL_PANIC        (-99)

typedef void (*NyzroProgressCallback)(const char* event_json, void* user_data);
typedef void (*NyzroLogCallback)(uint32_t level, const char* message, void* user_data);

typedef struct NyzroAllocator {
    void* (*alloc_fn)(size_t size, size_t align, void* user_data);
    void* (*realloc_fn)(void* ptr, size_t old_size, size_t new_size, size_t align, void* user_data);
    void (*free_fn)(void* ptr, size_t size, size_t align, void* user_data);
    void* user_data;
} NyzroAllocator;

typedef struct NyzroArchiveHandle NyzroArchiveHandle;
typedef struct NyzroJobControl NyzroJobControl;
typedef struct NyzroVfsReaderHandle NyzroVfsReaderHandle;
typedef struct NyzroMountStackHandle NyzroMountStackHandle;

typedef struct NyzroVfsStats {
    uint32_t struct_size;
    uint32_t active_decodes;
    uint64_t cache_hits;
    uint64_t cache_misses;
    uint64_t bytes_read_total;
    uint64_t bytes_decoded_cold;
    uint64_t prefetch_queued;
    uint64_t prefetch_completed;
    uint64_t prefetch_dropped;
    uint32_t max_concurrent_decodes;
    uint32_t max_throughput_mb_s;
    uint32_t allow_gpu;
    uint32_t oversized_solid_block_warning;
} NyzroVfsStats;

#ifdef __cplusplus
static_assert(sizeof(NyzroVfsStats) == 80, "NyzroVfsStats ABI size mismatch");
#elif defined(__STDC_VERSION__) && __STDC_VERSION__ >= 201112L
_Static_assert(sizeof(NyzroVfsStats) == 80, "NyzroVfsStats ABI size mismatch");
#endif

/* --- Core Info, Diagnostics & Offline Commercial Licensing --- */

const char* nyzro_sdk_version(void);
const char* nyzro_last_error(void);
int32_t nyzro_set_log_callback(NyzroLogCallback cb, void* user_data);
/* Enable structured SDK debug logging (redacts NYZLIC-* keys and user home paths).
 * Also configurable via NYZRO_SDK_DEBUG=1 and NYZRO_SDK_DEBUG_LOG=<path>. */
int32_t nyzro_sdk_set_debug(uint32_t enabled, const char* log_file_path_or_null);
/* Install a custom thread-safe C/C++ heap allocator (MUST be called before the first SDK allocation;
 * callback function pointers must remain valid for the full lifetime of the library including process exit). */
int32_t nyzro_set_allocator(const NyzroAllocator* alloc_or_null);
int32_t nyzro_allocator_stats_json(uint8_t* out_buf, size_t out_cap);

int32_t nyzro_sdk_set_license_key(const char* key);
int32_t nyzro_sdk_set_app_id(const char* app_id);
int32_t nyzro_sdk_license_status_json(uint8_t* out_buf, size_t out_cap);
int32_t nyzro_detect_gpu_json(uint8_t* out_buf, size_t out_cap);

void nyzro_free_buffer(uint8_t* ptr, size_t len);

/* --- In-Memory Buffer / Tensor Compression & Profiling (NYZB) --- */

int32_t nyzro_compress_buffer(
    const char* name_hint,
    const uint8_t* src_ptr,
    size_t src_len,
    uint32_t profile_code,
    uint32_t use_gpu,
    uint8_t** out_ptr,
    size_t* out_len
);

int32_t nyzro_decompress_buffer(
    const uint8_t* src_ptr,
    size_t src_len,
    uint32_t use_gpu,
    uint8_t** out_ptr,
    size_t* out_len
);

int32_t nyzro_profile_buffer_json(
    const char* name_hint,
    const uint8_t* src_ptr,
    size_t src_len,
    uint32_t use_gpu,
    uint8_t** out_ptr,
    size_t* out_len
);

/* --- Simple Archive Operations (.nzo) --- */

int32_t nyzro_pack_path(
    const char* input_path,
    const char* output_nzo,
    uint32_t profile_code,
    uint32_t use_gpu
);

int32_t nyzro_unpack_path(
    const char* archive_nzo,
    const char* output_dir,
    uint32_t use_gpu
);

int32_t nyzro_verify_path(
    const char* archive_nzo,
    uint32_t use_gpu
);

int32_t nyzro_inspect_json(
    const char* archive_nzo,
    const char* password,
    uint8_t** out_ptr,
    size_t* out_len
);

/* --- Extended & Controlled Archive Operations --- */

int32_t nyzro_pack_ex(
    const char* inputs_json_array,
    const char* output_nzo,
    const char* options_json,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_unpack_ex(
    const char* archive_nzo,
    const char* output_dir,
    const char* options_json,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_verify_ex(
    const char* archive_nzo,
    uint32_t repair,
    const char* password,
    uint32_t use_gpu,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_convert_to_nzo(
    const char* source_archive,
    const char* output_nzo,
    const char* options_json,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

/* Legacy ABI compatibility alias for nyzro_convert_to_nzo */
int32_t nyzro_convert_to_nyz(
    const char* source_archive,
    const char* output_nzo,
    const char* options_json,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

/* --- Live Job Control (Cancel / Pause / Dynamic Resource Throttling) --- */

NyzroJobControl* nyzro_job_control_create(void);
void nyzro_job_control_cancel(const NyzroJobControl* ctrl);
void nyzro_job_control_set_paused(const NyzroJobControl* ctrl, uint32_t paused);
void nyzro_job_control_set_resources(
    const NyzroJobControl* ctrl,
    uint32_t window_mb,
    uint64_t max_ram_mb,
    uint32_t threads,
    uint32_t high_priority
);
void nyzro_job_control_destroy(NyzroJobControl* ctrl);

int32_t nyzro_pack_controlled(
    const char* inputs_json_array,
    const char* output_nzo,
    const char* options_json,
    const NyzroJobControl* ctrl,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_unpack_controlled(
    const char* archive_nzo,
    const char* output_dir,
    const char* options_json,
    const NyzroJobControl* ctrl,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_verify_controlled(
    const char* archive_nzo,
    uint32_t repair,
    const char* password,
    uint32_t use_gpu,
    const NyzroJobControl* ctrl,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_convert_controlled(
    const char* source_archive,
    const char* output_nzo,
    const char* options_json,
    const NyzroJobControl* ctrl,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

/* --- Launcher & Live-Service Binary Delta Patching (.nyzd / NYZD) --- */

int32_t nyzro_create_delta_patch(
    const char* old_nzo,
    const char* new_nzo,
    const char* patch_out_nyzd,
    const char* options_json,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_create_delta_patch_controlled(
    const char* old_nzo,
    const char* new_nzo,
    const char* patch_out_nyzd,
    const char* options_json,
    const NyzroJobControl* ctrl,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_apply_delta_patch(
    const char* old_nzo,
    const char* patch_nyzd,
    const char* output_new_nzo,
    const char* options_json,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_apply_delta_patch_controlled(
    const char* old_nzo,
    const char* patch_nyzd,
    const char* output_new_nzo,
    const char* options_json,
    const NyzroJobControl* ctrl,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

/* --- Game-Engine Zero-Disk VFS Mount & Range Streaming --- */

int32_t nyzro_mount_archive(
    const char* archive_nzo,
    const char* password,
    uint32_t use_gpu,
    uint32_t cache_mb,
    NyzroArchiveHandle** out_handle
);

void nyzro_unmount_archive(NyzroArchiveHandle* handle);
void nyzro_mount_close(NyzroArchiveHandle* handle);
int32_t nyzro_unmount_archive_ex(NyzroArchiveHandle* handle, uint32_t timeout_ms);
int32_t nyzro_shutdown_all(void);

int32_t nyzro_vfs_entry_count(
    const NyzroArchiveHandle* handle,
    size_t* out_count
);

int32_t nyzro_vfs_entry_path_at(
    const NyzroArchiveHandle* handle,
    size_t index,
    uint8_t* out_buf,
    size_t out_cap
);

int32_t nyzro_vfs_list_dir_json(
    const NyzroArchiveHandle* handle,
    const char* dir_prefix,
    uint8_t** out_ptr,
    size_t* out_len
);

int32_t nyzro_vfs_entry_info_json(
    const NyzroArchiveHandle* handle,
    const char* rel_path,
    uint8_t** out_ptr,
    size_t* out_len
);

int32_t nyzro_vfs_get_entry_size(
    const NyzroArchiveHandle* handle,
    const char* rel_path,
    uint64_t* out_size
);

int32_t nyzro_vfs_entry_size(
    const NyzroArchiveHandle* handle,
    const char* rel_path,
    uint64_t* out_size
);

int32_t nyzro_vfs_read_entry(
    NyzroArchiveHandle* handle,
    const char* rel_path,
    uint8_t* caller_dst_buf,
    size_t dst_cap,
    size_t* out_written
);

int32_t nyzro_vfs_read_range(
    NyzroArchiveHandle* handle,
    const char* rel_path,
    uint64_t offset,
    size_t length,
    uint8_t* caller_dst_buf,
    size_t dst_cap,
    size_t* out_written
);

/* Dynamically tune live VFS runtime limits at any time (0 = unlimited). */
int32_t nyzro_vfs_set_budget(
    NyzroArchiveHandle* handle,
    uint32_t max_concurrent_decodes,
    uint32_t max_throughput_mb_s,
    uint32_t allow_gpu
);

int32_t nyzro_vfs_get_budget(
    const NyzroArchiveHandle* handle,
    uint32_t* out_max_concurrent_decodes,
    uint32_t* out_max_throughput_mb_s,
    uint32_t* out_allow_gpu
);

int32_t nyzro_vfs_prefetch_json(
    NyzroArchiveHandle* handle,
    const char* paths_json_array,
    size_t* out_queued
);

int32_t nyzro_vfs_stats_json(
    const NyzroArchiveHandle* handle,
    uint8_t** out_ptr,
    size_t* out_len
);

int32_t nyzro_vfs_set_budget_ex(
    NyzroArchiveHandle* handle,
    uint32_t max_concurrent_decodes,
    uint32_t max_throughput_mb_s,
    uint32_t allow_gpu,
    uint32_t throttle_foreground_reads
);

int32_t nyzro_vfs_get_budget_ex(
    const NyzroArchiveHandle* handle,
    uint32_t* out_max_concurrent_decodes,
    uint32_t* out_max_throughput_mb_s,
    uint32_t* out_allow_gpu,
    uint32_t* out_throttle_foreground_reads
);

int32_t nyzro_vfs_get_stats(
    const NyzroArchiveHandle* handle,
    NyzroVfsStats* out_stats
);

int32_t nyzro_vfs_warmup_gpu(
    const NyzroArchiveHandle* handle,
    uint32_t* out_ready
);

int32_t nyzro_vfs_prefetch_clear(NyzroArchiveHandle* handle);

int32_t nyzro_vfs_set_verify_on_read(
    NyzroArchiveHandle* handle,
    uint32_t enabled
);

int32_t nyzro_vfs_open_reader(
    NyzroArchiveHandle* handle,
    const char* rel_path,
    NyzroVfsReaderHandle** out_reader,
    uint64_t* out_total_size
);

int32_t nyzro_vfs_reader_read(
    NyzroVfsReaderHandle* reader,
    uint8_t* dst,
    size_t dst_cap,
    size_t* out_read
);

void nyzro_vfs_reader_close(NyzroVfsReaderHandle* reader);

/* --- Universal Auto-Updater & Signed Manifest Engine (Online / BYO / Offline) --- */

int32_t nyzro_updater_keygen_json(
    uint8_t** out_ptr,
    size_t* out_len
);

int32_t nyzro_updater_build_manifest_json(
    const char* request_json,
    uint8_t** out_ptr,
    size_t* out_len
);

int32_t nyzro_updater_check_json(
    const char* options_json,
    uint8_t** out_ptr,
    size_t* out_len
);

int32_t nyzro_updater_apply(
    const char* options_json,
    const NyzroJobControl* ctrl,
    NyzroProgressCallback cb,
    void* user_data,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_updater_apply_local_patch(
    const char* options_json,
    const NyzroJobControl* ctrl,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

/* --- Priority-Ordered Multi-Pack Overlay VFS (Base + DLC + Patch + Mod Stack) --- */

/** Creates a priority-ordered overlay stack (higher priority wins for duplicate paths). */
int32_t nyzro_stack_create(NyzroMountStackHandle** out_stack);

/** Destroys a mount stack and gracefully drains all mounted layers (2s timeout per mount). */
void nyzro_stack_destroy(NyzroMountStackHandle* stack);

/** Opens `archive_nzo` and mounts/replaces `mount_key` at `priority` (higher wins). */
int32_t nyzro_stack_add_mount(
    NyzroMountStackHandle* stack,
    const char* mount_key,
    const char* archive_nzo,
    const char* password,
    int32_t priority,
    uint32_t use_gpu,
    uint32_t cache_mb
);

/** Mounts a local filesystem directory (`dir_path`, e.g. `mods/` or `override/`) as a priority layer in `stack` (strict traversal/symlink-escape blocking). */
int32_t nyzro_stack_add_directory(
    NyzroMountStackHandle* stack,
    const char* mount_key,
    const char* dir_path,
    int32_t priority
);

/** Unmounts and removes `mount_key` from `stack` (-24 / ENTRY_NOT_FOUND if absent). */
int32_t nyzro_stack_remove_mount(
    NyzroMountStackHandle* stack,
    const char* mount_key
);

/** Sets `*out_exists = 1` if `rel_path` exists in any layer of `stack`, else `0`. */
int32_t nyzro_stack_contains(
    const NyzroMountStackHandle* stack,
    const char* rel_path,
    uint32_t* out_exists
);

/** Writes the uncompressed byte size of the winning layer's `rel_path` into `*out_size`. */
int32_t nyzro_stack_get_entry_size(
    const NyzroMountStackHandle* stack,
    const char* rel_path,
    uint64_t* out_size
);

/** Reads the winning layer's `rel_path` directly into `caller_dst_buf` with zero temp files. */
int32_t nyzro_stack_read_entry(
    const NyzroMountStackHandle* stack,
    const char* rel_path,
    uint8_t* caller_dst_buf,
    size_t dst_cap,
    size_t* out_written
);

/** Reads `[offset .. offset + length)` of the winning layer's `rel_path` into `caller_dst_buf`. */
int32_t nyzro_stack_read_range(
    const NyzroMountStackHandle* stack,
    const char* rel_path,
    uint64_t offset,
    size_t length,
    uint8_t* caller_dst_buf,
    size_t dst_cap,
    size_t* out_written
);

/** Returns deduplicated merged directory children JSON (`[{"name","path","kind","size","mount_key","priority"}, ...]`). */
int32_t nyzro_stack_list_dir_json(
    const NyzroMountStackHandle* stack,
    const char* dir_prefix,
    uint8_t** out_ptr,
    size_t* out_len
);

/* --- Cross-Platform AI/ML In-VRAM Compression & Zero-Disk GPU Streaming (NYML v1) --- */

typedef struct NyzroMlModelHandle NyzroMlModelHandle;

/* Compression modes: 0=Auto, 1=Fast/Lossless (bit-exact, ~-30% VRAM), 2=Balanced/SmartE8M4 (~-40..45%), 3=Hybrid, 4=SmartE8M3 (linear), 5=Max/MaxCompact (full-model E8M3 + Zstd L19, ~-54..58% VRAM) */
/* Packs ANY supported AI model (.safetensors, multi-shard folder/.index.json, .gguf, .onnx) into .nzo */
int32_t nyzro_ml_pack_model(
    const char* src_model_path,
    const char* dst_nzo,
    uint32_t mode,
    uint32_t vram_budget_mb,
    const char* password,
    uint8_t recovery_percent,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_ml_pack_safetensors(
    const char* src_safetensors,
    const char* dst_nzo,
    uint32_t mode,
    uint32_t vram_budget_mb,
    const char* password,
    uint8_t recovery_percent,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_ml_inspect_json(
    const char* input_path,
    uint32_t mode,
    uint32_t vram_budget_mb,
    const char* password,
    uint8_t** out_json_ptr,
    size_t* out_json_len
);

int32_t nyzro_ml_open_nzo(
    const char* nzo_path,
    const char* password,
    NyzroMlModelHandle** out_handle
);

int32_t nyzro_ml_open_model(
    const char* model_path,
    uint32_t mode,
    uint32_t vram_budget_mb,
    NyzroMlModelHandle** out_handle
);

int32_t nyzro_ml_open_safetensors(
    const char* st_path,
    uint32_t mode,
    uint32_t vram_budget_mb,
    NyzroMlModelHandle** out_handle
);

void nyzro_ml_close(NyzroMlModelHandle* handle);

int32_t nyzro_ml_stats_json(
    const NyzroMlModelHandle* handle,
    uint8_t** out_json_ptr,
    size_t* out_json_len
);

int32_t nyzro_ml_manifest_json(
    const NyzroMlModelHandle* handle,
    uint8_t** out_json_ptr,
    size_t* out_json_len
);

int32_t nyzro_ml_gemv_f32(
    const NyzroMlModelHandle* handle,
    const char* tensor_name,
    const float* x_in,
    size_t cols,
    float* y_out,
    size_t rows
);

int32_t nyzro_ml_decompress_bf16(
    const NyzroMlModelHandle* handle,
    const char* tensor_name,
    uint16_t* dst_bf16,
    size_t dst_elems,
    size_t* out_written
);

/* --- Load-Order Asset Profiling (#2), Remote HTTP-Range VFS (#9) & Async NVMe Streaming (#10) --- */

typedef struct NyzroVfsAsyncReadHandle NyzroVfsAsyncReadHandle;

typedef void (*NyzroVfsAsyncCallback)(int32_t status, size_t bytes_read, void* user_data);

int32_t nyzro_vfs_start_load_order_recording(const NyzroArchiveHandle* handle);
int32_t nyzro_vfs_stop_load_order_recording(const NyzroArchiveHandle* handle);
int32_t nyzro_vfs_export_load_order_file(
    const NyzroArchiveHandle* handle,
    const char* dst_path,
    size_t* out_count
);

int32_t nyzro_mount_archive_url(
    const char* url,
    const char* password,
    uint32_t cache_mb,
    NyzroArchiveHandle** out_handle
);

int32_t nyzro_mount_archive_async_nvme(
    const char* archive_nzo,
    const char* password,
    uint32_t use_gpu,
    uint32_t cache_mb,
    NyzroArchiveHandle** out_handle
);

int32_t nyzro_vfs_read_range_async(
    const NyzroArchiveHandle* handle,
    const char* rel_path,
    uint64_t offset,
    size_t len,
    NyzroVfsAsyncCallback on_complete,
    void* user_data,
    NyzroVfsAsyncReadHandle** out_async_handle
);

int32_t nyzro_vfs_read_entry_async(
    const NyzroArchiveHandle* handle,
    const char* rel_path,
    NyzroVfsAsyncCallback on_complete,
    void* user_data,
    NyzroVfsAsyncReadHandle** out_async_handle
);

/* Poll state: 0=Pending, 1=Completed, 2=Failed, 3=Cancelled, <0=Error */
int32_t nyzro_vfs_async_poll(const NyzroVfsAsyncReadHandle* async_handle);
int32_t nyzro_vfs_async_wait(
    const NyzroVfsAsyncReadHandle* async_handle,
    uint8_t** out_ptr,
    size_t* out_len
);
int32_t nyzro_vfs_async_cancel(const NyzroVfsAsyncReadHandle* async_handle);
void nyzro_vfs_async_free(NyzroVfsAsyncReadHandle* async_handle);

/* --- AI/ML Model Delta Patching & Zero-Disk Tensor Streaming (#8) --- */

typedef struct NyzroMlStreamHandle NyzroMlStreamHandle;

int32_t nyzro_ml_create_delta_patch(
    const char* old_nzo,
    const char* new_nzo,
    const char* out_patch,
    const char* password,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_ml_apply_delta_patch(
    const char* old_nzo,
    const char* patch_path,
    const char* out_new_nzo,
    const char* password,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

int32_t nyzro_ml_stream_open(
    const char* nzo_path,
    const char* password,
    uint32_t cache_mb,
    NyzroMlStreamHandle** out_handle
);

void nyzro_ml_stream_close(NyzroMlStreamHandle* handle);

int64_t nyzro_ml_stream_tensor_count(const NyzroMlStreamHandle* handle);

int32_t nyzro_ml_stream_manifest_json(
    const NyzroMlStreamHandle* handle,
    uint8_t** out_json_ptr,
    size_t* out_json_len
);

int32_t nyzro_ml_stream_read_tensor_bytes(
    const NyzroMlStreamHandle* handle,
    const char* tensor_name,
    uint8_t** out_ptr,
    size_t* out_len
);

int32_t nyzro_ml_stream_read_tensor_f32(
    const NyzroMlStreamHandle* handle,
    const char* tensor_name,
    float* dst_f32,
    size_t dst_elems,
    size_t* out_written
);

/* --- Patent-Free GPU-Decoded Cutscene Video Codec (NyzVid / NVDC v1) --- */

typedef struct NyzroVideoHandle NyzroVideoHandle;

int32_t nyzro_vid_open(
    const uint8_t* data,
    size_t data_len,
    uint32_t use_gpu,
    NyzroVideoHandle** out_handle
);

int32_t nyzro_vid_get_info(
    const NyzroVideoHandle* handle,
    uint32_t* out_width,
    uint32_t* out_height,
    uint32_t* out_frame_count,
    uint32_t* out_fps_num,
    uint32_t* out_fps_den,
    uint32_t* out_flags
);

int32_t nyzro_vid_get_audio_info(
    const NyzroVideoHandle* handle,
    uint32_t* out_sample_rate,
    uint32_t* out_channels
);

/* Returns 0 on decoded frame, 1 at EOF, <0 on error. */
int32_t nyzro_vid_decode_next_rgba(
    NyzroVideoHandle* handle,
    uint8_t* out_rgba,
    size_t out_rgba_cap,
    uint32_t* out_frame_index,
    uint32_t* out_used_gpu
);

/* Returns 0 on decoded frame, 1 at EOF, <0 on error. Free *out_pcm_i16 via nyzro_vid_free_pcm_i16. */
int32_t nyzro_vid_decode_next_rgba_audio(
    NyzroVideoHandle* handle,
    uint8_t* out_rgba,
    size_t out_rgba_cap,
    uint32_t* out_frame_index,
    uint32_t* out_used_gpu,
    int16_t** out_pcm_i16,
    size_t* out_pcm_samples
);

void nyzro_vid_free_pcm_i16(int16_t* ptr, size_t len);

int32_t nyzro_vid_seek(
    NyzroVideoHandle* handle,
    uint32_t target_frame
);

/* Seeks by millisecond timestamp, clamping to the last valid frame (SDK-16). */
int32_t nyzro_vid_seek_ms(
    NyzroVideoHandle* handle,
    uint64_t target_ms
);

void nyzro_vid_close(NyzroVideoHandle* handle);

typedef struct NyzroVideoEncoderHandle NyzroVideoEncoderHandle;

int32_t nyzro_vid_encode_open(
    uint32_t width,
    uint32_t height,
    uint32_t fps_num,
    uint32_t fps_den,
    uint32_t has_alpha,
    uint8_t quality,
    uint32_t gop_size,
    NyzroVideoEncoderHandle** out_handle
);

int32_t nyzro_vid_encode_open_ex(
    uint32_t width,
    uint32_t height,
    uint32_t fps_num,
    uint32_t fps_den,
    uint32_t has_alpha,
    uint32_t audio_sample_rate,
    uint32_t audio_channels,
    uint8_t quality,
    uint32_t gop_size,
    NyzroVideoEncoderHandle** out_handle
);

int32_t nyzro_vid_encode_push_rgba(
    NyzroVideoEncoderHandle* handle,
    const uint8_t* rgba,
    size_t rgba_len
);

int32_t nyzro_vid_encode_push_rgba_audio(
    NyzroVideoEncoderHandle* handle,
    const uint8_t* rgba,
    size_t rgba_len,
    const int16_t* pcm_i16,
    size_t pcm_samples
);

int32_t nyzro_vid_encode_finish(
    NyzroVideoEncoderHandle* handle,
    uint8_t** out_data,
    size_t* out_len
);

void nyzro_vid_free_bytes(uint8_t* ptr, size_t len);

void nyzro_vid_encode_close(NyzroVideoEncoderHandle* handle);

/* --- Trained Zstd Dictionary & Low-Latency Packet Codec (SDK-01 / SDK-04) --- */

/* Free *out_dict_ptr via nyzro_free_buffer(*out_dict_ptr, *out_dict_len). */
int32_t nyzro_dict_train(
    const uint8_t* const* sample_ptrs,
    const size_t* sample_lens,
    size_t sample_count,
    size_t max_dict_bytes,
    uint8_t** out_dict_ptr,
    size_t* out_dict_len
);

/* Free *out_ptr via nyzro_free_buffer(*out_ptr, *out_len). */
int32_t nyzro_dict_compress(
    const uint8_t* src_ptr,
    size_t src_len,
    const uint8_t* dict_ptr,
    size_t dict_len,
    int32_t level,
    uint8_t** out_ptr,
    size_t* out_len
);

/* Free *out_ptr via nyzro_free_buffer(*out_ptr, *out_len). */
int32_t nyzro_dict_decompress(
    const uint8_t* src_ptr,
    size_t src_len,
    const uint8_t* dict_ptr,
    size_t dict_len,
    size_t max_out_bytes,
    uint8_t** out_ptr,
    size_t* out_len
);

/* --- Structured Columnar / Template Buffer Codec (SDK-25, NYZT frame) --- */

/* Free *out_ptr via nyzro_free_buffer(*out_ptr, *out_len). */
int32_t nyzro_table_pack(
    const char* format_hint,
    const uint8_t* src_ptr,
    size_t src_len,
    int32_t level,
    uint8_t** out_ptr,
    size_t* out_len
);

/* Free *out_ptr via nyzro_free_buffer(*out_ptr, *out_len). */
int32_t nyzro_table_unpack(
    const uint8_t* src_ptr,
    size_t src_len,
    size_t max_out_bytes,
    uint8_t** out_ptr,
    size_t* out_len
);

/* --- In-Memory Savegame Delta Snapshots (SDK-12, NYZS frame) --- */

/* Free *out_ptr via nyzro_free_buffer(*out_ptr, *out_len). */
int32_t nyzro_save_diff(
    const uint8_t* base_ptr,
    size_t base_len,
    const uint8_t* new_ptr,
    size_t new_len,
    int32_t level,
    uint8_t** out_ptr,
    size_t* out_len
);

/* Free *out_ptr via nyzro_free_buffer(*out_ptr, *out_len). */
int32_t nyzro_save_apply(
    const uint8_t* base_ptr,
    size_t base_len,
    const uint8_t* patch_ptr,
    size_t patch_len,
    size_t max_out_bytes,
    uint8_t** out_ptr,
    size_t* out_len
);

/* --- Lossless Image Transcoder (SDK-20, NYZI frame: PNG/BMP/TGA/DDS) --- */

/* Free *out_ptr via nyzro_free_buffer(*out_ptr, *out_len). */
int32_t nyzro_img_pack_lossless(
    const uint8_t* src_ptr,
    size_t src_len,
    int32_t level,
    uint8_t** out_ptr,
    size_t* out_len
);

/* Free *out_ptr via nyzro_free_buffer(*out_ptr, *out_len). */
int32_t nyzro_img_unpack_lossless(
    const uint8_t* src_ptr,
    size_t src_len,
    size_t max_out_bytes,
    uint8_t** out_ptr,
    size_t* out_len
);

/* --- Multi-Volume Recovery Volumes (.rev) (SDK-23, Reed-Solomon GF(2^8)) --- */

int32_t nyzro_rev_create(
    const char* path_cstr,
    uint32_t parity_count,
    uint8_t* out_json_buf,
    size_t out_json_cap
);

int32_t nyzro_rev_repair(
    const char* path_cstr,
    uint8_t* out_json_buf,
    size_t out_json_cap
);

/* --- In-Memory Archive Builder (SDK-11) & SFX Builder (APP-03) --- */

typedef struct NyzroMemEntry {
    const char* rel_path;
    const uint8_t* data_ptr;
    size_t data_len;
} NyzroMemEntry;

/* Packs in-memory buffers into a complete .nzo archive in memory.
 * Free *out_ptr via nyzro_free_buffer(*out_ptr, *out_len). */
int32_t nyzro_pack_mem(
    const NyzroMemEntry* entries,
    size_t entry_count,
    uint32_t profile_code,
    uint32_t use_gpu,
    uint8_t** out_ptr,
    size_t* out_len
);

/* Builds a standalone self-extracting executable from a nyzro-unpack stub and .nzo archive. */
int32_t nyzro_sfx_build(
    const char* stub_path,
    const char* archive_path,
    const char* output_path,
    uint8_t* out_json_buf,
    size_t out_json_cap
);

/* --- Shader / PSO Pipeline Cache Compressor (SDK-22, NYSH frame) --- */

/* Free *out_ptr via nyzro_free_buffer(*out_ptr, *out_len). */
int32_t nyzro_shader_pack(
    const uint8_t* src_ptr,
    size_t src_len,
    int32_t level,
    uint8_t** out_ptr,
    size_t* out_len
);

/* Free *out_ptr via nyzro_free_buffer(*out_ptr, *out_len). */
int32_t nyzro_shader_unpack(
    const uint8_t* src_ptr,
    size_t src_len,
    size_t max_out_bytes,
    uint8_t** out_ptr,
    size_t* out_len
);

/* --- In-Place Atomic Archive Update (APP-04) --- */

int32_t nyzro_archive_update(
    const char* archive_path,
    const char* add_path_or_null,
    const char* delete_rel_path_or_null,
    uint32_t profile_code,
    uint8_t* out_json_buf,
    size_t out_json_cap
);

/* --- Journaled Time-Travel Snapshots (SDK-24 / APP-24) --- */

int32_t nyzro_journal_commit(
    const char* archive_path,
    const char* input_dir,
    const char* message_or_null,
    uint32_t profile_code,
    uint8_t* out_json_buf,
    size_t out_json_cap
);

int32_t nyzro_journal_log(
    const char* archive_path,
    uint8_t* out_json_buf,
    size_t out_json_cap
);

/* Pass rev = 0 to restore the latest revision. */
int32_t nyzro_journal_restore(
    const char* archive_path,
    uint64_t rev,
    const char* output_dir,
    uint8_t* out_json_buf,
    size_t out_json_cap
);

/* --- Ed25519 Content Signing & Verification (SDK-09) --- */

int32_t nyzro_ed25519_keygen(
    uint8_t* out_secret_32,
    uint8_t* out_public_32
);

int32_t nyzro_ed25519_sign(
    const uint8_t* secret_32,
    const uint8_t* data_ptr,
    size_t data_len,
    uint8_t* out_sig_64
);

/* Returns NYZRO_OK (0) when valid, NYZRO_ERR_AUTHENTICATION_FAILED (-15) on mismatch. */
int32_t nyzro_ed25519_verify(
    const uint8_t* public_32,
    const uint8_t* data_ptr,
    size_t data_len,
    const uint8_t* sig_64
);

/* --- Ephemeral Custom Key-Provider Callback (SDK-10) --- */

typedef int32_t (*NyzroKeyProviderCallback)(
    const char* archive_path,
    uint8_t* out_key_buf,
    size_t out_key_cap,
    size_t* out_key_len,
    void* user_data
);

/* Returns a NyzroArchiveHandle* (unmount via nyzro_unmount_archive), or NULL on error. */
void* nyzro_vfs_open_with_key_provider(
    const char* archive_path,
    NyzroKeyProviderCallback key_cb,
    void* user_data,
    uint32_t use_gpu,
    uint32_t cache_mb
);

/* --- Frame-Budget Preloader & Priority Prefetch Queue (SDK-05 / SDK-06) --- */

int32_t nyzro_vfs_prefetch_priority(
    NyzroArchiveHandle* handle,
    const char* rel_path,
    uint32_t priority_score
);

int32_t nyzro_vfs_cancel_prefetch(
    NyzroArchiveHandle* handle,
    const char* rel_path
);

/* Returns count of entries warmed during this tick (>= 0), or negative error code. */
int32_t nyzro_vfs_tick(
    NyzroArchiveHandle* handle,
    uint32_t budget_us
);

/* --- Opt-In Oodle-Style BCn Texture RDO (SDK-02) --- */

/* Smooths BC1/BC3/BC4/BC5 DDS endpoints (lambda: 0=exact, 1..=4=stronger).
 * Free *out_ptr via nyzro_free_buffer(*out_ptr, *out_len). */
int32_t nyzro_tex_rdo_bc(
    const uint8_t* dds_ptr,
    size_t dds_len,
    uint32_t lambda,
    uint8_t** out_ptr,
    size_t* out_len
);

/* --- Fast CI Build Cache Key (SDK-18) --- */

/* Writes a 64-char SHA-256 hex digest (+ NUL) derived from SDK version, profile_code,
 * file length, mtime, and first/last 64 KiB sample windows.
 * Pass out_hex_buf = NULL or out_hex_cap = 0 to probe required length (64; alloc 65). */
int32_t nyzro_build_cache_key(
    const char* path_cstr,
    uint32_t profile_code,
    uint8_t* out_hex_buf,
    size_t out_hex_cap
);

/* --- Wwise / FMOD Audio Bank Header Inspector (SDK-21) --- */

/* Writes JSON metadata for BKHD/AKPK/FSB5/RIFF-embedded FSB5 banks (+ NUL).
 * Pass out_json_buf = NULL or out_json_cap = 0 to probe required length. */
int32_t nyzro_audio_bank_inspect_json(
    const char* path_cstr,
    uint8_t* out_json_buf,
    size_t out_json_cap
);

/* --- OpenTelemetry OTLP JSON VFS Metrics (SDK-19) --- */

/* Writes OTLP resourceMetrics JSON (+ NUL). Pass NULL/0 to probe required length. */
int32_t nyzro_vfs_otel_metrics_json(
    const NyzroArchiveHandle* handle,
    const char* service_name_cstr,
    uint8_t* out_json_buf,
    size_t out_json_cap
);

/* --- Console / Custom Platform IO Hooks (SDK-14) --- */

typedef struct NyzroPlatformIo {
    uint32_t struct_size;
    uint32_t flags;
    void* user_data;
    int32_t (*pread_cb)(
        const char* path_cstr,
        uint64_t offset,
        uint8_t* dst_buf,
        size_t len,
        size_t* out_read,
        void* user_data
    );
    int32_t (*file_size_cb)(
        const char* path_cstr,
        uint64_t* out_size,
        void* user_data
    );
} NyzroPlatformIo;

int32_t nyzro_set_platform_io(const NyzroPlatformIo* io);
int32_t nyzro_reset_platform_io(void);
int32_t nyzro_platform_io_active(void);
int32_t nyzro_platform_pread(
    const char* path_cstr,
    uint64_t offset,
    uint8_t* dst_buf,
    size_t len,
    size_t* out_read
);

/* --- DirectStorage Bridge Probe & Staging Range Reader (SDK-03) --- */

/* Writes DirectStorage capability JSON (+ NUL). Pass NULL/0 to probe required length. */
int32_t nyzro_directstorage_probe_json(
    uint8_t* out_json_buf,
    size_t out_json_cap
);

int32_t nyzro_directstorage_read_range(
    NyzroArchiveHandle* handle,
    const char* rel_path,
    uint64_t offset,
    size_t len,
    uint8_t* dst_buf,
    size_t dst_cap,
    size_t* out_written
);

/* --- Shared-Cache Multi-Handle VFS Mount (SDK-26) --- */

int32_t nyzro_vfs_mount_shared(
    const char* archive_nzo,
    const char* password,
    uint32_t use_gpu,
    uint32_t cache_mb,
    NyzroArchiveHandle** out_handle
);

int32_t nyzro_vfs_shared_refcount(const NyzroArchiveHandle* handle);

/* --- NyzVid Hardware Encoder Probe (SDK-17) --- */

/* Writes NVENC/AMF/QSV availability JSON (+ NUL). Pass NULL/0 to probe required length. */
int32_t nyzro_vid_hw_encoders_json(
    uint8_t* out_json_buf,
    size_t out_json_cap
);

/* --- In-Memory Archive Reader C-ABI (SDK-13) --- */

/* Lists entries of an in-memory .nzo buffer as JSON (+ NUL). Pass NULL/0 to probe length. */
int32_t nyzro_mem_archive_list_json(
    const uint8_t* nzo_ptr,
    size_t nzo_len,
    uint8_t* out_json_buf,
    size_t out_json_cap
);

/* Extracts one entry from an in-memory .nzo buffer. Free *out_ptr via nyzro_free_buffer. */
int32_t nyzro_mem_archive_extract_entry(
    const uint8_t* nzo_ptr,
    size_t nzo_len,
    const char* rel_path,
    uint8_t** out_ptr,
    size_t* out_len
);

#ifdef __cplusplus
}
#endif

#endif /* NYZRO_SDK_H */
