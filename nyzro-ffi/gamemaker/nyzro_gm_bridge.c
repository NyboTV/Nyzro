/*
 * Nyzro GameMaker Native Extension C Glue
 * Adapts GameMaker's double / const char* / void* buffer ABI to nyzro_sdk.h.
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 */
#include "nyzro_sdk.h"
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#define GM_EXPORT __declspec(dllexport)
#else
#define GM_EXPORT __attribute__((visibility("default")))
#endif

#if defined(_MSC_VER)
#define GM_TLS __declspec(thread)
#elif defined(__STDC_VERSION__) && __STDC_VERSION__ >= 201112L
#define GM_TLS _Thread_local
#elif defined(__GNUC__) || defined(__clang__)
#define GM_TLS __thread
#else
#define GM_TLS
#endif

static GM_TLS char* g_gm_tls_buf = NULL;
static GM_TLS size_t g_gm_tls_cap = 0;

static const char* gm_copy_owned(uint8_t* ptr, size_t len) {
    if (!ptr) return "";
    size_t need = len + 1;
    if (need > g_gm_tls_cap) {
        size_t new_cap = g_gm_tls_cap ? g_gm_tls_cap : 65536;
        while (new_cap < need) new_cap *= 2;
        char* grown = (char*)realloc(g_gm_tls_buf, new_cap);
        if (grown) {
            g_gm_tls_buf = grown;
            g_gm_tls_cap = new_cap;
        }
    }
    if (g_gm_tls_buf && g_gm_tls_cap > 0) {
        size_t n = len < g_gm_tls_cap - 1 ? len : g_gm_tls_cap - 1;
        memcpy(g_gm_tls_buf, ptr, n);
        g_gm_tls_buf[n] = '\0';
        nyzro_free_buffer(ptr, len);
        return g_gm_tls_buf;
    }
    nyzro_free_buffer(ptr, len);
    return "";
}

GM_EXPORT const char* gm_nyzro_version(void) {
    return nyzro_sdk_version();
}

GM_EXPORT const char* gm_nyzro_last_error(void) {
    return nyzro_last_error();
}

GM_EXPORT double gm_nyzro_set_license_key(const char* key) {
    return (double)nyzro_sdk_set_license_key((key && key[0]) ? key : NULL);
}

GM_EXPORT double gm_nyzro_set_app_id(const char* app_id) {
    return (double)nyzro_sdk_set_app_id((app_id && app_id[0]) ? app_id : NULL);
}

GM_EXPORT double gm_nyzro_mount_archive(const char* path, const char* password, double cache_mb) {
    NyzroArchiveHandle* h = NULL;
    const char* pwd = (password && password[0]) ? password : NULL;
    if (nyzro_mount_archive(path, pwd, 0, (uint32_t)cache_mb, &h) != NYZRO_OK || !h) {
        return 0.0;
    }
    nyzro_vfs_set_budget_ex(h, 2, 200, 0, 0);
    return (double)(uintptr_t)h;
}

GM_EXPORT double gm_nyzro_unmount_archive(double handle_num) {
    NyzroArchiveHandle* h = (NyzroArchiveHandle*)(uintptr_t)handle_num;
    return (double)nyzro_unmount_archive_ex(h, 2000);
}

GM_EXPORT const char* gm_nyzro_list_dir(double handle_num, const char* prefix) {
    NyzroArchiveHandle* h = (NyzroArchiveHandle*)(uintptr_t)handle_num;
    uint8_t* ptr = NULL;
    size_t len = 0;
    if (nyzro_vfs_list_dir_json(h, (prefix && prefix[0]) ? prefix : NULL, &ptr, &len) != NYZRO_OK) {
        return "[]";
    }
    return gm_copy_owned(ptr, len);
}

GM_EXPORT double gm_nyzro_entry_size(double handle_num, const char* rel_path) {
    NyzroArchiveHandle* h = (NyzroArchiveHandle*)(uintptr_t)handle_num;
    uint64_t sz = 0;
    if (nyzro_vfs_get_entry_size(h, rel_path, &sz) != NYZRO_OK) {
        return -1.0;
    }
    return (double)sz;
}

GM_EXPORT double gm_nyzro_read_entry_buffer(double handle_num, const char* rel_path, void* dst_buf, double dst_cap) {
    NyzroArchiveHandle* h = (NyzroArchiveHandle*)(uintptr_t)handle_num;
    size_t written = 0;
    int32_t rc = nyzro_vfs_read_entry(h, rel_path, (uint8_t*)dst_buf, (size_t)dst_cap, &written);
    return rc == NYZRO_OK ? (double)written : (double)rc;
}

GM_EXPORT const char* gm_nyzro_updater_check(const char* options_json) {
    uint8_t* ptr = NULL;
    size_t len = 0;
    if (nyzro_updater_check_json(options_json, &ptr, &len) != NYZRO_OK) {
        return nyzro_last_error();
    }
    return gm_copy_owned(ptr, len);
}

GM_EXPORT const char* gm_nyzro_updater_apply(const char* options_json) {
    uint8_t* ptr = NULL;
    size_t len = 0;
    if (nyzro_updater_apply(options_json, NULL, NULL, NULL, &ptr, &len) != NYZRO_OK) {
        return nyzro_last_error();
    }
    return gm_copy_owned(ptr, len);
}

GM_EXPORT const char* gm_nyzro_updater_apply_local(const char* options_json) {
    uint8_t* ptr = NULL;
    size_t len = 0;
    if (nyzro_updater_apply_local_patch(options_json, NULL, &ptr, &len) != NYZRO_OK) {
        return nyzro_last_error();
    }
    return gm_copy_owned(ptr, len);
}
