/// Nyzro GameMaker GML Wrapper Scripts
/// Requires Extension functions imported from nyzro_gm_bridge (.dll / .so / .dylib).

function nyzro_gm_version() {
    return gm_nyzro_version();
}

function nyzro_gm_set_license(license_key) {
    return gm_nyzro_set_license_key(license_key);
}

function nyzro_gm_set_app_id(app_id) {
    return gm_nyzro_set_app_id(app_id);
}

function nyzro_gm_mount(archive_path, cache_mb, password) {
    if (is_undefined(cache_mb)) cache_mb = 128;
    if (is_undefined(password)) password = "";
    return gm_nyzro_mount_archive(archive_path, password, cache_mb);
}

function nyzro_gm_unmount(mount_handle) {
    return gm_nyzro_unmount_archive(mount_handle);
}

function nyzro_gm_list_dir(mount_handle, prefix) {
    if (is_undefined(prefix)) prefix = "";
    return gm_nyzro_list_dir(mount_handle, prefix);
}

function nyzro_gm_entry_size(mount_handle, rel_path) {
    return gm_nyzro_entry_size(mount_handle, rel_path);
}

function nyzro_gm_read_entry(mount_handle, rel_path, dst_buffer_ptr, dst_cap) {
    return gm_nyzro_read_entry_buffer(mount_handle, rel_path, dst_buffer_ptr, dst_cap);
}

function nyzro_gm_updater_check(manifest_url_or_json, current_version, public_key_b64) {
    var req = {
        manifest_source: manifest_url_or_json,
        current_version: current_version
    };
    if (!is_undefined(public_key_b64) && public_key_b64 != "") {
        req.public_key_b64 = public_key_b64;
    }
    return gm_nyzro_updater_check(json_stringify(req));
}

function nyzro_gm_updater_apply(manifest_url_or_json, current_version, target_archive, public_key_b64, password) {
    var req = {
        manifest_source: manifest_url_or_json,
        current_version: current_version,
        target_archive: target_archive
    };
    if (!is_undefined(public_key_b64) && public_key_b64 != "") req.public_key_b64 = public_key_b64;
    if (!is_undefined(password) && password != "") req.password = password;
    return gm_nyzro_updater_apply(json_stringify(req));
}

function nyzro_gm_updater_apply_local(target_archive, patch_path_or_dir, password) {
    var req = {
        target_archive: target_archive,
        patch_path: patch_path_or_dir
    };
    if (!is_undefined(password) && password != "") req.password = password;
    return gm_nyzro_updater_apply_local(json_stringify(req));
}
