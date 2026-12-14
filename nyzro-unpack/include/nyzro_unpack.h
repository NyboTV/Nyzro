/*
 * Nyzro Free Unpacker & Rescuer C-ABI (nyzro_unpack.h)
 * Copyright (c) 2026 Nyeo (Nico Eichhorn) — https://nyeo.eu
 *
 * Royalty-free for personal and commercial integration to LIST, EXTRACT, VERIFY,
 * and REPAIR native .nzo archives (all generations: VTX1, VTX2, NYZ2+).
 * See LICENSE_UNPACK.md for full terms.
 */

#ifndef NYZRO_UNPACK_H
#define NYZRO_UNPACK_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#if defined(_WIN32) && defined(NYZRO_UNPACK_SHARED)
#define NYZRO_UNPACK_API __declspec(dllimport)
#else
#define NYZRO_UNPACK_API
#endif

/* Return codes */
#define NYZRO_UNPACK_OK              0
#define NYZRO_UNPACK_ERR_INVALID_ARG -1
#define NYZRO_UNPACK_ERR_AUTH        -2
#define NYZRO_UNPACK_ERR_CORRUPT     -3
#define NYZRO_UNPACK_ERR_IO          -4
#define NYZRO_UNPACK_ERR_PANIC       -99

/**
 * Writes the library SemVer string (e.g. "0.2.4") into out_buf (NUL-terminated).
 * Returns the full string length (excluding NUL). Pass NULL / 0 to query length.
 */
NYZRO_UNPACK_API int32_t nyzro_unpack_version(char* out_buf, size_t cap);

/**
 * Writes the last thread-local human-readable error message into out_buf.
 */
NYZRO_UNPACK_API int32_t nyzro_unpack_last_error(char* out_buf, size_t cap);

/**
 * Writes the last thread-local machine error code (e.g. "AUTHENTICATION_FAILED") into out_buf.
 */
NYZRO_UNPACK_API int32_t nyzro_unpack_last_error_code(char* out_buf, size_t cap);

/**
 * Frees a JSON output buffer allocated by nyzro_unpack_list_json / extract / verify.
 */
NYZRO_UNPACK_API void nyzro_unpack_free_buffer(uint8_t* ptr, size_t len);

/**
 * Inspects a native .nzo archive and allocates a UTF-8 JSON manifest view.
 * password_or_null may be NULL for unencrypted headers.
 * out_json_ptr / out_json_len may be NULL if only validating readability.
 */
NYZRO_UNPACK_API int32_t nyzro_unpack_list_json(
    const char* archive_path,
    const char* password_or_null,
    uint8_t** out_json_ptr,
    size_t* out_json_len
);

/**
 * Extracts a native .nzo archive (including split .nzo.001 volumes and automatic
 * Reed-Solomon self-healing) into output_dir.
 *
 * options_json_or_null may be NULL or a UTF-8 JSON object:
 *   {
 *     "password": "optional-password",
 *     "filter_globs": ["*.txt", "assets/**"],
 *     "smart_extract": false,
 *     "overwrite": "overwrite" | "skip" | "rename" | "error",
 *     "threads": 0,
 *     "restore_metadata": false,
 *     "allow_symlinks": false
 *   }
 */
NYZRO_UNPACK_API int32_t nyzro_unpack_extract(
    const char* archive_path,
    const char* output_dir,
    const char* options_json_or_null,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

/**
 * Verifies SHA-256 stream & file integrity of a native .nzo archive.
 * When repair_flag != 0, automatically repairs damaged Reed-Solomon recovery shards in-place.
 */
NYZRO_UNPACK_API int32_t nyzro_unpack_verify(
    const char* archive_path,
    uint32_t repair_flag,
    const char* password_or_null,
    uint8_t** out_report_json_ptr,
    size_t* out_report_json_len
);

#ifdef __cplusplus
}
#endif

#endif /* NYZRO_UNPACK_H */
