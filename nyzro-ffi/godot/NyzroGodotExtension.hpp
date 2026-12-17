/*
 * Nyzro Godot 4 C++17 GDExtension Bridge Header
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Contact & Commercial Licensing: info@nyeo.eu
 *
 * Wraps nyzro::NyzroArchiveMount and nyzro::NyzroArchiver (.nyzd delta patching)
 * for direct GDScript / C++ access via godot-cpp.
 */
#pragma once

#include "NyzroGameVfs.hpp"

#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/packed_byte_array.hpp>
#include <godot_cpp/variant/packed_string_array.hpp>
#include <godot_cpp/variant/string.hpp>

#include <cstring>
#include <mutex>
#include <unordered_map>

namespace godot {

class NyzroVfsClient : public RefCounted {
    GDCLASS(NyzroVfsClient, RefCounted)

protected:
    static void _bind_methods() {
        ClassDB::bind_method(D_METHOD("sdk_version"), &NyzroVfsClient::sdk_version);
        ClassDB::bind_method(D_METHOD("set_license_key", "key"), &NyzroVfsClient::set_license_key);
        ClassDB::bind_method(D_METHOD("set_app_id", "app_id"), &NyzroVfsClient::set_app_id);
        ClassDB::bind_method(
            D_METHOD("mount_archive", "mount_key", "archive_path", "password", "cache_mb", "use_gpu"),
            &NyzroVfsClient::mount_archive,
            DEFVAL(String()),
            DEFVAL(128),
            DEFVAL(false)
        );
        ClassDB::bind_method(D_METHOD("unmount_archive", "mount_key"), &NyzroVfsClient::unmount_archive);
        ClassDB::bind_method(D_METHOD("contains_entry", "mount_key", "rel_path"), &NyzroVfsClient::contains_entry);
        ClassDB::bind_method(D_METHOD("read_entry", "mount_key", "rel_path"), &NyzroVfsClient::read_entry);
        ClassDB::bind_method(
            D_METHOD("read_range", "mount_key", "rel_path", "offset", "length"),
            &NyzroVfsClient::read_range
        );
        ClassDB::bind_method(
            D_METHOD("list_dir_json", "mount_key", "dir_prefix"),
            &NyzroVfsClient::list_dir_json,
            DEFVAL(String())
        );
        ClassDB::bind_method(
            D_METHOD("set_budget", "mount_key", "max_concurrent_decodes", "max_throughput_mb_s", "allow_gpu"),
            &NyzroVfsClient::set_budget,
            DEFVAL(false)
        );
        ClassDB::bind_static_method(
            "NyzroVfsClient",
            D_METHOD("apply_delta_patch", "old_nzo", "patch_nyzd", "output_new_nzo", "options_json"),
            &NyzroVfsClient::apply_delta_patch,
            DEFVAL(String())
        );
        ClassDB::bind_static_method(
            "NyzroVfsClient",
            D_METHOD("updater_keygen_json"),
            &NyzroVfsClient::updater_keygen_json
        );
        ClassDB::bind_static_method(
            "NyzroVfsClient",
            D_METHOD("updater_build_manifest_json", "request_json"),
            &NyzroVfsClient::updater_build_manifest_json
        );
        ClassDB::bind_static_method(
            "NyzroVfsClient",
            D_METHOD("updater_check_json", "options_json"),
            &NyzroVfsClient::updater_check_json
        );
        ClassDB::bind_static_method(
            "NyzroVfsClient",
            D_METHOD("updater_apply_json", "options_json"),
            &NyzroVfsClient::updater_apply_json
        );
        ClassDB::bind_static_method(
            "NyzroVfsClient",
            D_METHOD("updater_apply_local_patch_json", "options_json"),
            &NyzroVfsClient::updater_apply_local_patch_json
        );
    }

public:
    String sdk_version() const {
        return String(nyzro::NyzroLicense::sdk_version().c_str());
    }

    void set_license_key(const String& key) {
        try {
            if (key.is_empty()) {
                nyzro::NyzroLicense::clear_license_key();
            } else {
                nyzro::NyzroLicense::set_license_key(key.utf8().get_data());
            }
        } catch (const std::exception&) {
        }
    }

    void set_app_id(const String& app_id) {
        try {
            if (app_id.is_empty()) {
                nyzro::NyzroLicense::clear_app_id();
            } else {
                nyzro::NyzroLicense::set_app_id(app_id.utf8().get_data());
            }
        } catch (const std::exception&) {
        }
    }

    bool mount_archive(
        const String& mount_key,
        const String& archive_path,
        const String& password = String(),
        int64_t cache_mb = 128,
        bool use_gpu = false
    ) {
        try {
            std::lock_guard<std::mutex> lock(mutex_);
            const std::string key = mount_key.utf8().get_data();
            const std::string path = archive_path.utf8().get_data();
            const std::string pw = password.utf8().get_data();
            auto mount = nyzro::NyzroArchiveMount::mount(
                path,
                pw,
                use_gpu,
                static_cast<uint32_t>(cache_mb > 0 ? cache_mb : 128)
            );
            mount.set_gameplay_safe_budget();
            mounts_[key] = std::move(mount);
            return true;
        } catch (const std::exception&) {
            return false;
        }
    }

    void unmount_archive(const String& mount_key) {
        try {
            std::lock_guard<std::mutex> lock(mutex_);
            mounts_.erase(mount_key.utf8().get_data());
        } catch (const std::exception&) {
        }
    }

    bool contains_entry(const String& mount_key, const String& rel_path) const {
        try {
            std::lock_guard<std::mutex> lock(mutex_);
            auto it = mounts_.find(mount_key.utf8().get_data());
            if (it == mounts_.end()) return false;
            return it->second.contains(rel_path.utf8().get_data());
        } catch (const std::exception&) {
            return false;
        }
    }

    PackedByteArray read_entry(const String& mount_key, const String& rel_path) const {
        PackedByteArray out;
        try {
            std::lock_guard<std::mutex> lock(mutex_);
            auto it = mounts_.find(mount_key.utf8().get_data());
            if (it == mounts_.end()) return out;
            const auto bytes = it->second.read(rel_path.utf8().get_data());
            out.resize(static_cast<int64_t>(bytes.size()));
            if (!bytes.empty()) {
                std::memcpy(out.ptrw(), bytes.data(), bytes.size());
            }
        } catch (const std::exception&) {
            return PackedByteArray();
        }
        return out;
    }

    PackedByteArray read_range(
        const String& mount_key,
        const String& rel_path,
        uint64_t offset,
        int64_t length
    ) const {
        PackedByteArray out;
        try {
            std::lock_guard<std::mutex> lock(mutex_);
            auto it = mounts_.find(mount_key.utf8().get_data());
            if (it == mounts_.end() || length <= 0) return out;
            const auto bytes = it->second.read_range(
                rel_path.utf8().get_data(),
                offset,
                static_cast<size_t>(length)
            );
            out.resize(static_cast<int64_t>(bytes.size()));
            if (!bytes.empty()) {
                std::memcpy(out.ptrw(), bytes.data(), bytes.size());
            }
        } catch (const std::exception&) {
            return PackedByteArray();
        }
        return out;
    }

    String list_dir_json(const String& mount_key, const String& dir_prefix = String()) const {
        try {
            std::lock_guard<std::mutex> lock(mutex_);
            auto it = mounts_.find(mount_key.utf8().get_data());
            if (it == mounts_.end()) return String("[]");
            const std::string json = it->second.list_dir(dir_prefix.utf8().get_data());
            return String::utf8(json.c_str());
        } catch (const std::exception&) {
            return String("[]");
        }
    }

    void set_budget(
        const String& mount_key,
        int64_t max_concurrent_decodes,
        int64_t max_throughput_mb_s,
        bool allow_gpu = false
    ) {
        try {
            std::lock_guard<std::mutex> lock(mutex_);
            auto it = mounts_.find(mount_key.utf8().get_data());
            if (it == mounts_.end()) return;
            it->second.set_budget(
                static_cast<uint32_t>(max_concurrent_decodes > 0 ? max_concurrent_decodes : 0),
                static_cast<uint32_t>(max_throughput_mb_s > 0 ? max_throughput_mb_s : 0),
                allow_gpu,
                false
            );
        } catch (const std::exception&) {
        }
    }

    static String apply_delta_patch(
        const String& old_nzo,
        const String& patch_nyzd,
        const String& output_new_nzo,
        const String& options_json = String()
    ) {
        try {
            const std::string report = nyzro::NyzroArchiver::apply_delta_patch(
                old_nzo.utf8().get_data(),
                patch_nyzd.utf8().get_data(),
                output_new_nzo.utf8().get_data(),
                options_json.utf8().get_data()
            );
            return String::utf8(report.c_str());
        } catch (const std::exception& e) {
            return error_json_string(e.what());
        }
    }

    static String updater_keygen_json() {
        try {
            return String::utf8(nyzro::NyzroAutoUpdater::keygen_json().c_str());
        } catch (const std::exception& e) {
            return error_json_string(e.what());
        }
    }

    static String updater_build_manifest_json(const String& request_json) {
        try {
            return String::utf8(nyzro::NyzroAutoUpdater::build_manifest_json(request_json.utf8().get_data()).c_str());
        } catch (const std::exception& e) {
            return error_json_string(e.what());
        }
    }

    static String updater_check_json(const String& options_json) {
        try {
            return String::utf8(nyzro::NyzroAutoUpdater::check_json(options_json.utf8().get_data()).c_str());
        } catch (const std::exception& e) {
            return error_json_string(e.what());
        }
    }

    static String updater_apply_json(const String& options_json) {
        try {
            return String::utf8(nyzro::NyzroAutoUpdater::apply(options_json.utf8().get_data()).c_str());
        } catch (const std::exception& e) {
            return error_json_string(e.what());
        }
    }

    static String updater_apply_local_patch_json(const String& options_json) {
        try {
            return String::utf8(nyzro::NyzroAutoUpdater::apply_local_patch(options_json.utf8().get_data()).c_str());
        } catch (const std::exception& e) {
            return error_json_string(e.what());
        }
    }

private:
    static String error_json_string(const char* msg) {
        std::string out = "{\"error\":\"";
        if (msg) {
            for (const char* p = msg; *p; ++p) {
                if (*p == '\\') out += "\\\\";
                else if (*p == '"') out += "\\\"";
                else if (*p == '\n') out += "\\n";
                else if (*p == '\r') out += "\\r";
                else out += *p;
            }
        }
        out += "\"}";
        return String::utf8(out.c_str());
    }
    mutable std::mutex mutex_;
    std::unordered_map<std::string, nyzro::NyzroArchiveMount> mounts_;
};

} // namespace godot
