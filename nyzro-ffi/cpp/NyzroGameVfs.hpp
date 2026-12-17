/*
 * Nyzro Developer & Game Engine SDK — C++17/20 RAII Wrapper (Unreal Engine / Custom C++ Engines)
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Licensor: NYEO Digital - Inh. Nico Eichhorn, Umlaenderwiek links 61, 26871 Papenburg, Germany
 * Contact & Commercial Licensing: info@nyeo.eu
 *
 * PROPRIETARY COMMERCIAL SDK LICENSE (see LICENSE_SDK_COMMERCIAL.md):
 * Free strictly for local developer evaluation and prototyping ONLY (zero redistribution).
 * Shipping, bundling, or running nyzro_sdk.dll / libnyzro_sdk.so in any video game, commercial
 * application, AI/ML production pipeline, or enterprise server requires a paid Nyzro Commercial SDK License.
 */
#pragma once

#include "nyzro_sdk.h"

#include <cstddef>
#include <cstdint>
#include <functional>
#include <limits>
#include <mutex>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

#if defined(__has_include)
#  if __has_include(<span>) && (__cplusplus >= 202002L || (defined(_MSVC_LANG) && _MSVC_LANG >= 202002L))
#    include <span>
#    define NYZRO_CPP_HAS_SPAN 1
#  endif
#endif

#ifndef NYZRO_CPP_HAS_SPAN
#  define NYZRO_CPP_HAS_SPAN 0
#endif

namespace nyzro {

enum class Profile : uint32_t {
    TurboGpu = NYZRO_PROFILE_TURBO_GPU,
    Smart    = NYZRO_PROFILE_SMART,
    Ultra    = NYZRO_PROFILE_ULTRA,
    GameVfs  = NYZRO_PROFILE_GAME_VFS,
};

class NyzroException final : public std::runtime_error {
public:
    NyzroException(int32_t code, std::string detail_json, const std::string& msg)
        : std::runtime_error(msg), code_(code), detail_json_(std::move(detail_json)) {}

    int32_t error_code() const noexcept { return code_; }
    const std::string& detail_json() const noexcept { return detail_json_; }

private:
    int32_t code_;
    std::string detail_json_;
};

using ProgressCallback = std::function<void(const char* event_json)>;
using LogCallback = std::function<void(uint32_t level, const char* message)>;

namespace detail {

inline std::string fetch_last_error_json() {
    const char* raw = ::nyzro_last_error();
    return raw ? std::string(raw) : std::string();
}

[[noreturn]] inline void throw_nyzro_error(int32_t rc, const char* context) {
    std::string detail = fetch_last_error_json();
    std::string msg = std::string(context) + " (code " + std::to_string(rc) + ")";
    if (!detail.empty()) {
        msg += ": " + detail;
    }
    throw NyzroException(rc, std::move(detail), msg);
}

class FfiBufferGuard final {
public:
    FfiBufferGuard() noexcept = default;
    ~FfiBufferGuard() noexcept {
        if (ptr_ != nullptr) {
            ::nyzro_free_buffer(ptr_, len_);
        }
    }

    FfiBufferGuard(const FfiBufferGuard&) = delete;
    FfiBufferGuard& operator=(const FfiBufferGuard&) = delete;

    uint8_t** ptr_addr() noexcept { return &ptr_; }
    size_t* len_addr() noexcept { return &len_; }
    const uint8_t* data() const noexcept { return ptr_; }
    size_t size() const noexcept { return len_; }

    std::string to_string() const {
        if (ptr_ == nullptr || len_ == 0) {
            return std::string();
        }
        return std::string(reinterpret_cast<const char*>(ptr_), len_);
    }

    std::vector<uint8_t> to_vector() const {
        if (ptr_ == nullptr || len_ == 0) {
            return std::vector<uint8_t>();
        }
        return std::vector<uint8_t>(ptr_, ptr_ + len_);
    }

private:
    uint8_t* ptr_ = nullptr;
    size_t len_ = 0;
};

template <typename ProbeFn>
inline std::string read_probe_string(ProbeFn&& fn, const char* context) {
    const int32_t needed = fn(nullptr, 0);
    if (needed < 0) {
        throw_nyzro_error(needed, context);
    }
    if (needed == 0) {
        return std::string();
    }
    std::string out(static_cast<size_t>(needed) + 1, '\0');
    const int32_t written = fn(reinterpret_cast<uint8_t*>(&out[0]), out.size());
    if (written < 0) {
        throw_nyzro_error(written, context);
    }
    out.resize(static_cast<size_t>(written));
    return out;
}

inline void progress_trampoline(const char* event_json, void* user_data) noexcept {
    if (user_data == nullptr || event_json == nullptr) {
        return;
    }
    try {
        const auto* cb = static_cast<const ProgressCallback*>(user_data);
        if (*cb) {
            (*cb)(event_json);
        }
    } catch (...) {
        // Never unwind C++ exceptions across extern "C" FFI boundary
    }
}

inline void log_trampoline(uint32_t level, const char* message, void* user_data) noexcept {
    if (user_data == nullptr || message == nullptr) {
        return;
    }
    try {
        const auto* cb = static_cast<const LogCallback*>(user_data);
        if (*cb) {
            (*cb)(level, message);
        }
    } catch (...) {
    }
}

} // namespace detail

class NyzroLicense final {
public:
    static int32_t shutdown_all() noexcept {
        return ::nyzro_shutdown_all();
    }

    static void set_log_callback(LogCallback cb) {
        static std::mutex s_cb_mutex;
        static LogCallback s_cb;
        std::lock_guard<std::mutex> lock(s_cb_mutex);
        s_cb = std::move(cb);
        const int32_t rc = s_cb
            ? ::nyzro_set_log_callback(&detail::log_trampoline, &s_cb)
            : ::nyzro_set_log_callback(nullptr, nullptr);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_set_log_callback failed");
        }
    }
    static std::string sdk_version() {
        const char* ver = ::nyzro_sdk_version();
        return ver ? std::string(ver) : std::string();
    }

    static void set_license_key(const std::string& key) {
        const int32_t rc = ::nyzro_sdk_set_license_key(key.empty() ? nullptr : key.c_str());
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_sdk_set_license_key failed");
        }
    }

    static void set_license_key(const char* key) {
        if (!key || !*key) {
            clear_license_key();
            return;
        }
        const int32_t rc = ::nyzro_sdk_set_license_key(key);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_sdk_set_license_key failed");
        }
    }

    static void clear_license_key() {
        const int32_t rc = ::nyzro_sdk_set_license_key(nullptr);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_sdk_set_license_key(NULL) failed");
        }
    }

    static void set_app_id(const std::string& app_id) {
        const int32_t rc = ::nyzro_sdk_set_app_id(app_id.empty() ? nullptr : app_id.c_str());
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_sdk_set_app_id failed");
        }
    }

    static void set_app_id(const char* app_id) {
        if (!app_id || !*app_id) {
            clear_app_id();
            return;
        }
        const int32_t rc = ::nyzro_sdk_set_app_id(app_id);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_sdk_set_app_id failed");
        }
    }

    static void clear_app_id() {
        const int32_t rc = ::nyzro_sdk_set_app_id(nullptr);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_sdk_set_app_id(NULL) failed");
        }
    }

    static std::string status_json() {
        return detail::read_probe_string(
            [](uint8_t* buf, size_t cap) { return ::nyzro_sdk_license_status_json(buf, cap); },
            "nyzro_sdk_license_status_json failed"
        );
    }
};

class NyzroJobControl final {
public:
    NyzroJobControl()
        : handle_(::nyzro_job_control_create()) {
        if (handle_ == nullptr) {
            throw NyzroException(NYZRO_ERR_INTERNAL_PANIC, std::string(), "nyzro_job_control_create returned NULL");
        }
    }

    ~NyzroJobControl() noexcept { reset(); }

    NyzroJobControl(const NyzroJobControl&) = delete;
    NyzroJobControl& operator=(const NyzroJobControl&) = delete;

    NyzroJobControl(NyzroJobControl&& other) noexcept
        : handle_(std::exchange(other.handle_, nullptr)) {}

    NyzroJobControl& operator=(NyzroJobControl&& other) noexcept {
        if (this != &other) {
            reset();
            handle_ = std::exchange(other.handle_, nullptr);
        }
        return *this;
    }

    void reset() noexcept {
        if (handle_ != nullptr) {
            ::nyzro_job_control_destroy(handle_);
            handle_ = nullptr;
        }
    }

    void cancel() const noexcept {
        if (handle_ != nullptr) {
            ::nyzro_job_control_cancel(handle_);
        }
    }

    void set_paused(bool paused) const noexcept {
        if (handle_ != nullptr) {
            ::nyzro_job_control_set_paused(handle_, paused ? 1u : 0u);
        }
    }

    void set_resources(
        uint32_t window_mb,
        uint64_t max_ram_mb,
        uint32_t threads,
        bool high_priority
    ) const noexcept {
        if (handle_ != nullptr) {
            ::nyzro_job_control_set_resources(
                handle_,
                window_mb,
                max_ram_mb,
                threads,
                high_priority ? 1u : 0u
            );
        }
    }

    const ::NyzroJobControl* raw_handle() const noexcept { return handle_; }

private:
    ::NyzroJobControl* handle_ = nullptr;
};

class NyzroBufferCodec final {
public:
    static std::string detect_gpu_json() {
        return detail::read_probe_string(
            [](uint8_t* buf, size_t cap) { return ::nyzro_detect_gpu_json(buf, cap); },
            "nyzro_detect_gpu_json failed"
        );
    }

    static std::vector<uint8_t> compress(
        const uint8_t* src,
        size_t len,
        const std::string& name_hint = "buffer.bin",
        Profile profile = Profile::Ultra,
        bool use_gpu = true
    ) {
        detail::FfiBufferGuard guard;
        const int32_t rc = ::nyzro_compress_buffer(
            name_hint.empty() ? nullptr : name_hint.c_str(),
            src,
            len,
            static_cast<uint32_t>(profile),
            use_gpu ? 1u : 0u,
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_compress_buffer failed");
        }
        return guard.to_vector();
    }

    static std::vector<uint8_t> decompress(
        const uint8_t* src,
        size_t len,
        bool use_gpu = true
    ) {
        detail::FfiBufferGuard guard;
        const int32_t rc = ::nyzro_decompress_buffer(
            src,
            len,
            use_gpu ? 1u : 0u,
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_decompress_buffer failed");
        }
        return guard.to_vector();
    }

    static std::string profile_json(
        const uint8_t* src,
        size_t len,
        const std::string& name_hint = std::string(),
        bool use_gpu = true
    ) {
        detail::FfiBufferGuard guard;
        const int32_t rc = ::nyzro_profile_buffer_json(
            name_hint.empty() ? nullptr : name_hint.c_str(),
            src,
            len,
            use_gpu ? 1u : 0u,
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_profile_buffer_json failed");
        }
        return guard.to_string();
    }

#if NYZRO_CPP_HAS_SPAN
    static std::vector<uint8_t> compress(
        std::span<const uint8_t> src,
        const std::string& name_hint = "buffer.bin",
        Profile profile = Profile::Ultra,
        bool use_gpu = true
    ) {
        return compress(src.data(), src.size(), name_hint, profile, use_gpu);
    }

    static std::vector<uint8_t> decompress(
        std::span<const uint8_t> src,
        bool use_gpu = true
    ) {
        return decompress(src.data(), src.size(), use_gpu);
    }

    static std::string profile_json(
        std::span<const uint8_t> src,
        const std::string& name_hint = std::string(),
        bool use_gpu = true
    ) {
        return profile_json(src.data(), src.size(), name_hint, use_gpu);
    }
#endif
};

class NyzroArchiver final {
public:
    static std::string pack(
        const std::string& inputs_json_array,
        const std::string& output_nyz,
        const std::string& options_json = std::string(),
        const NyzroJobControl* control = nullptr,
        const ProgressCallback& on_progress = ProgressCallback()
    ) {
        detail::FfiBufferGuard guard;
        const NyzroProgressCallback cb = on_progress ? &detail::progress_trampoline : nullptr;
        void* ud = on_progress ? const_cast<ProgressCallback*>(&on_progress) : nullptr;
        const int32_t rc = ::nyzro_pack_controlled(
            inputs_json_array.c_str(),
            output_nyz.c_str(),
            options_json.empty() ? nullptr : options_json.c_str(),
            control ? control->raw_handle() : nullptr,
            cb,
            ud,
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_pack_controlled failed");
        }
        return guard.to_string();
    }

    static std::string unpack(
        const std::string& archive_nyz,
        const std::string& output_dir,
        const std::string& options_json = std::string(),
        const NyzroJobControl* control = nullptr,
        const ProgressCallback& on_progress = ProgressCallback()
    ) {
        detail::FfiBufferGuard guard;
        const NyzroProgressCallback cb = on_progress ? &detail::progress_trampoline : nullptr;
        void* ud = on_progress ? const_cast<ProgressCallback*>(&on_progress) : nullptr;
        const int32_t rc = ::nyzro_unpack_controlled(
            archive_nyz.c_str(),
            output_dir.c_str(),
            options_json.empty() ? nullptr : options_json.c_str(),
            control ? control->raw_handle() : nullptr,
            cb,
            ud,
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_unpack_controlled failed");
        }
        return guard.to_string();
    }

    static std::string verify(
        const std::string& archive_nyz,
        bool repair = false,
        const std::string& password = std::string(),
        bool use_gpu = true,
        const NyzroJobControl* control = nullptr,
        const ProgressCallback& on_progress = ProgressCallback()
    ) {
        detail::FfiBufferGuard guard;
        const NyzroProgressCallback cb = on_progress ? &detail::progress_trampoline : nullptr;
        void* ud = on_progress ? const_cast<ProgressCallback*>(&on_progress) : nullptr;
        const int32_t rc = ::nyzro_verify_controlled(
            archive_nyz.c_str(),
            repair ? 1u : 0u,
            password.empty() ? nullptr : password.c_str(),
            use_gpu ? 1u : 0u,
            control ? control->raw_handle() : nullptr,
            cb,
            ud,
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_verify_controlled failed");
        }
        return guard.to_string();
    }

    static std::string inspect(
        const std::string& archive_nyz,
        const std::string& password = std::string()
    ) {
        detail::FfiBufferGuard guard;
        const int32_t rc = ::nyzro_inspect_json(
            archive_nyz.c_str(),
            password.empty() ? nullptr : password.c_str(),
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_inspect_json failed");
        }
        return guard.to_string();
    }

    static std::string convert(
        const std::string& source_archive,
        const std::string& output_nyz,
        const std::string& options_json = std::string(),
        const NyzroJobControl* control = nullptr,
        const ProgressCallback& on_progress = ProgressCallback()
    ) {
        detail::FfiBufferGuard guard;
        const NyzroProgressCallback cb = on_progress ? &detail::progress_trampoline : nullptr;
        void* ud = on_progress ? const_cast<ProgressCallback*>(&on_progress) : nullptr;
        const int32_t rc = ::nyzro_convert_controlled(
            source_archive.c_str(),
            output_nyz.c_str(),
            options_json.empty() ? nullptr : options_json.c_str(),
            control ? control->raw_handle() : nullptr,
            cb,
            ud,
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_convert_controlled failed");
        }
        return guard.to_string();
    }

    static std::string create_delta_patch(
        const std::string& old_nyz,
        const std::string& new_nyz,
        const std::string& patch_out_nyzd,
        const std::string& options_json = std::string(),
        const NyzroJobControl* control = nullptr,
        const ProgressCallback& on_progress = ProgressCallback()
    ) {
        detail::FfiBufferGuard guard;
        const NyzroProgressCallback cb = on_progress ? &detail::progress_trampoline : nullptr;
        void* ud = on_progress ? const_cast<ProgressCallback*>(&on_progress) : nullptr;
        const int32_t rc = ::nyzro_create_delta_patch_controlled(
            old_nyz.c_str(),
            new_nyz.c_str(),
            patch_out_nyzd.c_str(),
            options_json.empty() ? nullptr : options_json.c_str(),
            control ? control->raw_handle() : nullptr,
            cb,
            ud,
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_create_delta_patch_controlled failed");
        }
        return guard.to_string();
    }

    static std::string apply_delta_patch(
        const std::string& old_nyz,
        const std::string& patch_nyzd,
        const std::string& output_new_nyz,
        const std::string& options_json = std::string(),
        const NyzroJobControl* control = nullptr,
        const ProgressCallback& on_progress = ProgressCallback()
    ) {
        detail::FfiBufferGuard guard;
        const NyzroProgressCallback cb = on_progress ? &detail::progress_trampoline : nullptr;
        void* ud = on_progress ? const_cast<ProgressCallback*>(&on_progress) : nullptr;
        const int32_t rc = ::nyzro_apply_delta_patch_controlled(
            old_nyz.c_str(),
            patch_nyzd.c_str(),
            output_new_nyz.c_str(),
            options_json.empty() ? nullptr : options_json.c_str(),
            control ? control->raw_handle() : nullptr,
            cb,
            ud,
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_apply_delta_patch_controlled failed");
        }
        return guard.to_string();
    }
};

class NyzroAutoUpdater final {
public:
    static std::string keygen_json() {
        detail::FfiBufferGuard guard;
        const int32_t rc = ::nyzro_updater_keygen_json(guard.ptr_addr(), guard.len_addr());
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_updater_keygen_json failed");
        }
        return guard.to_string();
    }

    static std::string build_manifest_json(const std::string& request_json) {
        detail::FfiBufferGuard guard;
        const int32_t rc = ::nyzro_updater_build_manifest_json(
            request_json.c_str(),
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_updater_build_manifest_json failed");
        }
        return guard.to_string();
    }

    static std::string check_json(const std::string& options_json) {
        detail::FfiBufferGuard guard;
        const int32_t rc = ::nyzro_updater_check_json(
            options_json.c_str(),
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_updater_check_json failed");
        }
        return guard.to_string();
    }

    static std::string apply(
        const std::string& options_json,
        const NyzroJobControl* control = nullptr,
        const ProgressCallback& on_progress = ProgressCallback()
    ) {
        detail::FfiBufferGuard guard;
        const NyzroProgressCallback cb = on_progress ? &detail::progress_trampoline : nullptr;
        void* ud = on_progress ? const_cast<ProgressCallback*>(&on_progress) : nullptr;
        const int32_t rc = ::nyzro_updater_apply(
            options_json.c_str(),
            control ? control->raw_handle() : nullptr,
            cb,
            ud,
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_updater_apply failed");
        }
        return guard.to_string();
    }

    static std::string apply_local_patch(
        const std::string& options_json,
        const NyzroJobControl* control = nullptr
    ) {
        detail::FfiBufferGuard guard;
        const int32_t rc = ::nyzro_updater_apply_local_patch(
            options_json.c_str(),
            control ? control->raw_handle() : nullptr,
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_updater_apply_local_patch failed");
        }
        return guard.to_string();
    }
};

class NyzroArchiveMount final {
public:
    NyzroArchiveMount() noexcept = default;
    ~NyzroArchiveMount() noexcept { reset(); }

    NyzroArchiveMount(const NyzroArchiveMount&) = delete;
    NyzroArchiveMount& operator=(const NyzroArchiveMount&) = delete;

    NyzroArchiveMount(NyzroArchiveMount&& other) noexcept
        : handle_(std::exchange(other.handle_, nullptr)) {}

    NyzroArchiveMount& operator=(NyzroArchiveMount&& other) noexcept {
        if (this != &other) {
            reset();
            handle_ = std::exchange(other.handle_, nullptr);
        }
        return *this;
    }

    static NyzroArchiveMount mount(
        const std::string& archive_nzo,
        const std::string& password = std::string(),
        bool use_gpu = false,
        uint32_t cache_mb = 64
    ) {
        NyzroArchiveHandle* h = nullptr;
        const char* pw = password.empty() ? nullptr : password.c_str();
        const int32_t rc = ::nyzro_mount_archive(
            archive_nzo.c_str(),
            pw,
            use_gpu ? 1u : 0u,
            cache_mb,
            &h
        );
        if (rc != NYZRO_OK || h == nullptr) {
            detail::throw_nyzro_error(rc, "nyzro_mount_archive failed");
        }
        return NyzroArchiveMount(h);
    }

    static NyzroArchiveMount mount_url(
        const std::string& url,
        const std::string& password = std::string(),
        uint32_t cache_mb = 64
    ) {
        NyzroArchiveHandle* h = nullptr;
        const char* pw = password.empty() ? nullptr : password.c_str();
        const int32_t rc = ::nyzro_mount_archive_url(url.c_str(), pw, cache_mb, &h);
        if (rc != NYZRO_OK || h == nullptr) {
            detail::throw_nyzro_error(rc, "nyzro_mount_archive_url failed");
        }
        return NyzroArchiveMount(h);
    }

    static NyzroArchiveMount mount_async_nvme(
        const std::string& archive_nzo,
        const std::string& password = std::string(),
        bool use_gpu = false,
        uint32_t cache_mb = 64
    ) {
        NyzroArchiveHandle* h = nullptr;
        const char* pw = password.empty() ? nullptr : password.c_str();
        const int32_t rc = ::nyzro_mount_archive_async_nvme(
            archive_nzo.c_str(),
            pw,
            use_gpu ? 1u : 0u,
            cache_mb,
            &h
        );
        if (rc != NYZRO_OK || h == nullptr) {
            detail::throw_nyzro_error(rc, "nyzro_mount_archive_async_nvme failed");
        }
        return NyzroArchiveMount(h);
    }

    void start_load_order_recording() const {
        ensure_open();
        const int32_t rc = ::nyzro_vfs_start_load_order_recording(handle_);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_start_load_order_recording failed");
        }
    }

    void stop_load_order_recording() const {
        ensure_open();
        const int32_t rc = ::nyzro_vfs_stop_load_order_recording(handle_);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_stop_load_order_recording failed");
        }
    }

    size_t export_load_order_file(const std::string& dst_path) const {
        ensure_open();
        size_t count = 0;
        const int32_t rc = ::nyzro_vfs_export_load_order_file(handle_, dst_path.c_str(), &count);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_export_load_order_file failed");
        }
        return count;
    }

    class AsyncRead final {
    public:
        AsyncRead() noexcept = default;
        ~AsyncRead() noexcept { reset(); }
        AsyncRead(const AsyncRead&) = delete;
        AsyncRead& operator=(const AsyncRead&) = delete;
        AsyncRead(AsyncRead&& other) noexcept
            : handle_(std::exchange(other.handle_, nullptr)) {}
        AsyncRead& operator=(AsyncRead&& other) noexcept {
            if (this != &other) {
                reset();
                handle_ = std::exchange(other.handle_, nullptr);
            }
            return *this;
        }

        void reset() noexcept {
            if (handle_ != nullptr) {
                ::nyzro_vfs_async_free(handle_);
                handle_ = nullptr;
            }
        }

        int32_t poll() const {
            if (handle_ == nullptr) return -2;
            return ::nyzro_vfs_async_poll(handle_);
        }

        void cancel() const {
            if (handle_ != nullptr) {
                ::nyzro_vfs_async_cancel(handle_);
            }
        }

        std::vector<uint8_t> wait() const {
            if (handle_ == nullptr) {
                throw NyzroException(NYZRO_ERR_INVALID_ARG, std::string(), "AsyncRead handle is null");
            }
            detail::FfiBufferGuard guard;
            const int32_t rc = ::nyzro_vfs_async_wait(handle_, guard.ptr_addr(), guard.len_addr());
            if (rc != NYZRO_OK) {
                detail::throw_nyzro_error(rc, "nyzro_vfs_async_wait failed");
            }
            return guard.to_vector();
        }

    private:
        friend class NyzroArchiveMount;
        explicit AsyncRead(NyzroVfsAsyncReadHandle* h) noexcept : handle_(h) {}
        NyzroVfsAsyncReadHandle* handle_ = nullptr;
    };

    AsyncRead read_range_async(
        const std::string& rel_path,
        uint64_t offset,
        size_t length,
        NyzroVfsAsyncCallback on_complete = nullptr,
        void* user_data = nullptr
    ) const {
        ensure_open();
        NyzroVfsAsyncReadHandle* h = nullptr;
        const int32_t rc = ::nyzro_vfs_read_range_async(
            handle_,
            rel_path.c_str(),
            offset,
            length,
            on_complete,
            user_data,
            &h
        );
        if (rc != NYZRO_OK || h == nullptr) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_read_range_async failed");
        }
        return AsyncRead(h);
    }

    AsyncRead read_entry_async(
        const std::string& rel_path,
        NyzroVfsAsyncCallback on_complete = nullptr,
        void* user_data = nullptr
    ) const {
        ensure_open();
        NyzroVfsAsyncReadHandle* h = nullptr;
        const int32_t rc = ::nyzro_vfs_read_entry_async(
            handle_,
            rel_path.c_str(),
            on_complete,
            user_data,
            &h
        );
        if (rc != NYZRO_OK || h == nullptr) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_read_entry_async failed");
        }
        return AsyncRead(h);
    }

    void reset() noexcept {
        if (handle_ != nullptr) {
            ::nyzro_unmount_archive(handle_);
            handle_ = nullptr;
        }
    }

    bool unmount_with_timeout(uint32_t timeout_ms) {
        if (handle_ == nullptr) {
            return true;
        }
        NyzroArchiveHandle* h = std::exchange(handle_, nullptr);
        const int32_t rc = ::nyzro_unmount_archive_ex(h, timeout_ms);
        if (rc == NYZRO_OK) {
            return true;
        }
        if (rc == NYZRO_ERR_BUSY) {
            return false;
        }
        detail::throw_nyzro_error(rc, "nyzro_unmount_archive_ex failed");
    }

    bool is_open() const noexcept { return handle_ != nullptr; }
    NyzroArchiveHandle* raw_handle() const noexcept { return handle_; }

    /// Dynamically adjust runtime VFS resource limits (`0` = unlimited).
    void set_budget(
        uint32_t max_concurrent_decodes,
        uint32_t max_throughput_mb_s,
        bool allow_gpu,
        bool throttle_foreground_reads = false
    ) const {
        ensure_open();
        const int32_t rc = ::nyzro_vfs_set_budget_ex(
            handle_,
            max_concurrent_decodes,
            max_throughput_mb_s,
            allow_gpu ? 1u : 0u,
            throttle_foreground_reads ? 1u : 0u
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_set_budget_ex failed");
        }
    }

    void set_gameplay_safe_budget() const { set_budget(2u, 200u, false, false); }
    void set_unlimited_budget(bool allow_gpu = false) const { set_budget(0u, 0u, allow_gpu, false); }

    void get_budget(
        uint32_t& out_max_concurrent_decodes,
        uint32_t& out_max_throughput_mb_s,
        bool& out_allow_gpu
    ) const {
        ensure_open();
        uint32_t gpu_flag = 0;
        const int32_t rc = ::nyzro_vfs_get_budget(
            handle_,
            &out_max_concurrent_decodes,
            &out_max_throughput_mb_s,
            &gpu_flag
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_get_budget failed");
        }
        out_allow_gpu = (gpu_flag != 0u);
    }

    void get_budget_ex(
        uint32_t& out_max_concurrent_decodes,
        uint32_t& out_max_throughput_mb_s,
        bool& out_allow_gpu,
        bool& out_throttle_foreground_reads
    ) const {
        ensure_open();
        uint32_t gpu_flag = 0;
        uint32_t fg_flag = 0;
        const int32_t rc = ::nyzro_vfs_get_budget_ex(
            handle_,
            &out_max_concurrent_decodes,
            &out_max_throughput_mb_s,
            &gpu_flag,
            &fg_flag
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_get_budget_ex failed");
        }
        out_allow_gpu = (gpu_flag != 0u);
        out_throttle_foreground_reads = (fg_flag != 0u);
    }

    bool warmup_gpu() const {
        ensure_open();
        uint32_t ready = 0;
        const int32_t rc = ::nyzro_vfs_warmup_gpu(handle_, &ready);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_warmup_gpu failed");
        }
        return ready != 0u;
    }

    void prefetch_clear() const {
        ensure_open();
        const int32_t rc = ::nyzro_vfs_prefetch_clear(handle_);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_prefetch_clear failed");
        }
    }

    void set_verify_on_read(bool enabled) const {
        ensure_open();
        const int32_t rc = ::nyzro_vfs_set_verify_on_read(handle_, enabled ? 1u : 0u);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_set_verify_on_read failed");
        }
    }

    NyzroVfsStats get_stats() const {
        ensure_open();
        NyzroVfsStats st{};
        st.struct_size = static_cast<uint32_t>(sizeof(NyzroVfsStats));
        const int32_t rc = ::nyzro_vfs_get_stats(handle_, &st);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_get_stats failed");
        }
        return st;
    }

    class NyzroVfsReader final {
    public:
        NyzroVfsReader() noexcept = default;
        ~NyzroVfsReader() noexcept { close(); }

        NyzroVfsReader(const NyzroVfsReader&) = delete;
        NyzroVfsReader& operator=(const NyzroVfsReader&) = delete;

        NyzroVfsReader(NyzroVfsReader&& other) noexcept
            : reader_(std::exchange(other.reader_, nullptr)), total_size_(other.total_size_) {}

        NyzroVfsReader& operator=(NyzroVfsReader&& other) noexcept {
            if (this != &other) {
                close();
                reader_ = std::exchange(other.reader_, nullptr);
                total_size_ = other.total_size_;
            }
            return *this;
        }

        void close() noexcept {
            if (reader_ != nullptr) {
                ::nyzro_vfs_reader_close(reader_);
                reader_ = nullptr;
            }
        }

        uint64_t total_size() const noexcept { return total_size_; }

        size_t read_chunk(uint8_t* dst, size_t dst_cap) {
            if (reader_ == nullptr) {
                throw NyzroException(NYZRO_ERR_INVALID_HANDLE, std::string(), "NyzroVfsReader is closed");
            }
            size_t got = 0;
            const int32_t rc = ::nyzro_vfs_reader_read(reader_, dst, dst_cap, &got);
            if (rc != NYZRO_OK) {
                detail::throw_nyzro_error(rc, "nyzro_vfs_reader_read failed");
            }
            return got;
        }

    private:
        friend class NyzroArchiveMount;
        NyzroVfsReader(::NyzroVfsReaderHandle* r, uint64_t sz) noexcept : reader_(r), total_size_(sz) {}
        ::NyzroVfsReaderHandle* reader_ = nullptr;
        uint64_t total_size_ = 0;
    };

    NyzroVfsReader open_reader(const std::string& rel_path) const {
        ensure_open();
        ::NyzroVfsReaderHandle* r = nullptr;
        uint64_t total_sz = 0;
        const int32_t rc = ::nyzro_vfs_open_reader(handle_, rel_path.c_str(), &r, &total_sz);
        if (rc != NYZRO_OK || r == nullptr) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_open_reader failed");
        }
        return NyzroVfsReader(r, total_sz);
    }

    size_t prefetch_json(const std::string& paths_json_array) const {
        ensure_open();
        size_t queued = 0;
        const int32_t rc = ::nyzro_vfs_prefetch_json(handle_, paths_json_array.c_str(), &queued);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_prefetch_json failed");
        }
        return queued;
    }

    std::string stats_json() const {
        ensure_open();
        detail::FfiBufferGuard guard;
        const int32_t rc = ::nyzro_vfs_stats_json(handle_, guard.ptr_addr(), guard.len_addr());
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_stats_json failed");
        }
        return guard.to_string();
    }

    size_t entry_count() const {
        ensure_open();
        size_t count = 0;
        const int32_t rc = ::nyzro_vfs_entry_count(handle_, &count);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_entry_count failed");
        }
        return count;
    }

    std::string entry_path_at(size_t index) const {
        ensure_open();
        return detail::read_probe_string(
            [this, index](uint8_t* buf, size_t cap) {
                return ::nyzro_vfs_entry_path_at(handle_, index, buf, cap);
            },
            "nyzro_vfs_entry_path_at failed"
        );
    }

    std::string list_dir(const std::string& dir_prefix = std::string()) const {
        ensure_open();
        detail::FfiBufferGuard guard;
        const int32_t rc = ::nyzro_vfs_list_dir_json(
            handle_,
            dir_prefix.empty() ? nullptr : dir_prefix.c_str(),
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_list_dir_json failed");
        }
        return guard.to_string();
    }

    bool contains(const std::string& rel_path) const {
        ensure_open();
        uint64_t size = 0;
        const int32_t rc = ::nyzro_vfs_get_entry_size(handle_, rel_path.c_str(), &size);
        if (rc == NYZRO_OK) {
            return true;
        }
        if (rc == NYZRO_ERR_ENTRY_NOT_FOUND) {
            return false;
        }
        detail::throw_nyzro_error(rc, "nyzro_vfs_get_entry_size failed");
    }

    uint64_t entry_size(const std::string& rel_path) const {
        ensure_open();
        uint64_t size = 0;
        const int32_t rc = ::nyzro_vfs_get_entry_size(handle_, rel_path.c_str(), &size);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_get_entry_size failed");
        }
        return size;
    }

    std::string entry_info_json(const std::string& rel_path) const {
        ensure_open();
        detail::FfiBufferGuard guard;
        const int32_t rc = ::nyzro_vfs_entry_info_json(
            handle_,
            rel_path.c_str(),
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_entry_info_json failed");
        }
        return guard.to_string();
    }

    size_t read_into(const std::string& rel_path, uint8_t* dst, size_t dst_cap) const {
        ensure_open();
        size_t written = 0;
        const int32_t rc = ::nyzro_vfs_read_entry(
            handle_,
            rel_path.c_str(),
            dst,
            dst_cap,
            &written
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_read_entry failed");
        }
        return written;
    }

    size_t read_range(
        const std::string& rel_path,
        uint64_t offset,
        size_t length,
        uint8_t* dst,
        size_t dst_cap
    ) const {
        ensure_open();
        size_t written = 0;
        const int32_t rc = ::nyzro_vfs_read_range(
            handle_,
            rel_path.c_str(),
            offset,
            length,
            dst,
            dst_cap,
            &written
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_vfs_read_range failed");
        }
        return written;
    }

    std::vector<uint8_t> read_range(
        const std::string& rel_path,
        uint64_t offset,
        size_t length
    ) const {
        std::vector<uint8_t> out(length);
        const size_t written = read_range(
            rel_path,
            offset,
            length,
            out.empty() ? nullptr : out.data(),
            out.size()
        );
        out.resize(written);
        return out;
    }

#if NYZRO_CPP_HAS_SPAN
    size_t read_into(const std::string& rel_path, std::span<uint8_t> dst) const {
        return read_into(rel_path, dst.data(), dst.size());
    }

    size_t read_range(
        const std::string& rel_path,
        uint64_t offset,
        std::span<uint8_t> dst
    ) const {
        return read_range(rel_path, offset, dst.size(), dst.data(), dst.size());
    }
#endif

    std::vector<uint8_t> read(const std::string& rel_path) const {
        const uint64_t sz = entry_size(rel_path);
        if (sz > static_cast<uint64_t>((std::numeric_limits<size_t>::max)())) {
            throw NyzroException(NYZRO_ERR_ZIP_BOMB, std::string(), "Entry exceeds size_t");
        }
        std::vector<uint8_t> out(static_cast<size_t>(sz));
        if (out.empty()) {
            const size_t written = read_into(rel_path, nullptr, 0);
            out.resize(written);
            return out;
        }
        const size_t written = read_into(rel_path, out.data(), out.size());
        out.resize(written);
        return out;
    }

private:
    explicit NyzroArchiveMount(NyzroArchiveHandle* h) noexcept : handle_(h) {}

    void ensure_open() const {
        if (handle_ == nullptr) {
            throw NyzroException(NYZRO_ERR_INVALID_ARG, std::string(), "NyzroArchiveMount is closed");
        }
    }

    NyzroArchiveHandle* handle_ = nullptr;
};

class NyzroMountStack final {
public:
    static NyzroMountStack create() {
        NyzroMountStackHandle* handle = nullptr;
        const int32_t rc = ::nyzro_stack_create(&handle);
        if (rc != NYZRO_OK || handle == nullptr) {
            detail::throw_nyzro_error(rc, "nyzro_stack_create failed");
        }
        return NyzroMountStack(handle);
    }

    NyzroMountStack() = default;
    ~NyzroMountStack() noexcept { close(); }

    NyzroMountStack(const NyzroMountStack&) = delete;
    NyzroMountStack& operator=(const NyzroMountStack&) = delete;

    NyzroMountStack(NyzroMountStack&& other) noexcept
        : handle_(std::exchange(other.handle_, nullptr)) {}

    NyzroMountStack& operator=(NyzroMountStack&& other) noexcept {
        if (this != &other) {
            close();
            handle_ = std::exchange(other.handle_, nullptr);
        }
        return *this;
    }

    void close() noexcept {
        if (handle_ != nullptr) {
            ::nyzro_stack_destroy(handle_);
            handle_ = nullptr;
        }
    }

    bool is_open() const noexcept { return handle_ != nullptr; }

    void add_mount(
        const std::string& mount_key,
        const std::string& archive_path,
        int32_t priority = 0,
        const std::string& password = std::string(),
        bool use_gpu = false,
        uint32_t cache_mb = 64
    ) {
        ensure_open();
        const int32_t rc = ::nyzro_stack_add_mount(
            handle_,
            mount_key.c_str(),
            archive_path.c_str(),
            password.empty() ? nullptr : password.c_str(),
            priority,
            use_gpu ? 1u : 0u,
            cache_mb
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_stack_add_mount failed");
        }
    }

    void add_directory(
        const std::string& mount_key,
        const std::string& dir_path,
        int32_t priority = 0
    ) {
        ensure_open();
        const int32_t rc = ::nyzro_stack_add_directory(
            handle_,
            mount_key.c_str(),
            dir_path.c_str(),
            priority
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_stack_add_directory failed");
        }
    }

    bool remove_mount(const std::string& mount_key) {
        ensure_open();
        const int32_t rc = ::nyzro_stack_remove_mount(handle_, mount_key.c_str());
        if (rc == NYZRO_OK) {
            return true;
        }
        if (rc == NYZRO_ERR_ENTRY_NOT_FOUND) {
            return false;
        }
        detail::throw_nyzro_error(rc, "nyzro_stack_remove_mount failed");
    }

    bool contains(const std::string& rel_path) const {
        ensure_open();
        uint32_t exists = 0;
        const int32_t rc = ::nyzro_stack_contains(handle_, rel_path.c_str(), &exists);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_stack_contains failed");
        }
        return exists != 0;
    }

    uint64_t entry_size(const std::string& rel_path) const {
        ensure_open();
        uint64_t size = 0;
        const int32_t rc = ::nyzro_stack_get_entry_size(handle_, rel_path.c_str(), &size);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_stack_get_entry_size failed");
        }
        return size;
    }

    size_t read_into(const std::string& rel_path, uint8_t* dst, size_t dst_cap) const {
        ensure_open();
        size_t written = 0;
        const int32_t rc = ::nyzro_stack_read_entry(handle_, rel_path.c_str(), dst, dst_cap, &written);
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_stack_read_entry failed");
        }
        return written;
    }

    size_t read_range(
        const std::string& rel_path,
        uint64_t offset,
        size_t length,
        uint8_t* dst,
        size_t dst_cap
    ) const {
        ensure_open();
        size_t written = 0;
        const int32_t rc = ::nyzro_stack_read_range(
            handle_,
            rel_path.c_str(),
            offset,
            length,
            dst,
            dst_cap,
            &written
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_stack_read_range failed");
        }
        return written;
    }

    std::vector<uint8_t> read_range(
        const std::string& rel_path,
        uint64_t offset,
        size_t length
    ) const {
        std::vector<uint8_t> out(length);
        const size_t written = read_range(
            rel_path,
            offset,
            length,
            out.empty() ? nullptr : out.data(),
            out.size()
        );
        out.resize(written);
        return out;
    }

    std::vector<uint8_t> read(const std::string& rel_path) const {
        const uint64_t sz = entry_size(rel_path);
        if (sz > static_cast<uint64_t>((std::numeric_limits<size_t>::max)())) {
            throw NyzroException(NYZRO_ERR_ZIP_BOMB, std::string(), "Entry exceeds size_t");
        }
        std::vector<uint8_t> out(static_cast<size_t>(sz));
        if (out.empty()) {
            const size_t written = read_into(rel_path, nullptr, 0);
            out.resize(written);
            return out;
        }
        const size_t written = read_into(rel_path, out.data(), out.size());
        out.resize(written);
        return out;
    }

    std::string list_dir(const std::string& dir_prefix = std::string()) const {
        ensure_open();
        detail::FfiBufferGuard guard;
        const int32_t rc = ::nyzro_stack_list_dir_json(
            handle_,
            dir_prefix.empty() ? nullptr : dir_prefix.c_str(),
            guard.ptr_addr(),
            guard.len_addr()
        );
        if (rc != NYZRO_OK) {
            detail::throw_nyzro_error(rc, "nyzro_stack_list_dir_json failed");
        }
        return guard.to_string();
    }

private:
    explicit NyzroMountStack(NyzroMountStackHandle* h) noexcept : handle_(h) {}

    void ensure_open() const {
        if (handle_ == nullptr) {
            throw NyzroException(NYZRO_ERR_INVALID_ARG, std::string(), "NyzroMountStack is closed");
        }
    }

    NyzroMountStackHandle* handle_ = nullptr;
};

} // namespace nyzro
