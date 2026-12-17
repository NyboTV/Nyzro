# Nyzro Godot 4 GDScript In-Game Auto-Updater UI Helper
# Copyright (c) 2026 Nyeo. All Rights Reserved.
# Attach to any Control holding optional ProgressBar / Label / Button children,
# and point `vfs_node_path` to your Autoload NyzroVfs node (C# or GDExtension).
extends Control

@export var vfs_node_path: NodePath = NodePath("/root/NyzroVfs")
@export var manifest_url: String = "https://example.com/updates/nyzro-manifest.json"
@export var current_version: String = "1.0.0"
@export var target_archive_path: String = "user://packs/game_assets.nzo"
@export var public_key_b64: String = ""
@export var remount_key: String = "main_pack"

@onready var status_label: Label = get_node_or_null("StatusLabel")
@onready var progress_bar: ProgressBar = get_node_or_null("ProgressBar")

func _ready() -> void:
	var vfs = get_node_or_null(vfs_node_path)
	if vfs == null:
		return
	if vfs.has_signal("UpdateProgress"):
		vfs.connect("UpdateProgress", Callable(self, "_on_update_progress"))
	if vfs.has_signal("UpdateCompleted"):
		vfs.connect("UpdateCompleted", Callable(self, "_on_update_completed"))
	if vfs.has_signal("UpdateFailed"):
		vfs.connect("UpdateFailed", Callable(self, "_on_update_failed"))

func check_and_apply() -> void:
	var vfs = get_node_or_null(vfs_node_path)
	if vfs == null:
		_set_status("NyzroVfs autoload node not found")
		return
	_set_status("Checking for updates...")
	var plan_raw: String = ""
	if vfs.has_method("CheckForUpdate"):
		plan_raw = vfs.CheckForUpdate(manifest_url, current_version, public_key_b64)
	elif vfs.has_method("updater_check_json"):
		var opts: Dictionary = {
			"manifest_source": manifest_url,
			"current_version": current_version,
		}
		if not public_key_b64.is_empty():
			opts["public_key_b64"] = public_key_b64
		plan_raw = vfs.updater_check_json(JSON.stringify(opts))
	else:
		_set_status("NyzroVfs node missing update check method")
		return
	var plan = JSON.parse_string(plan_raw)
	if typeof(plan) != TYPE_DICTIONARY or plan.has("error"):
		_set_status("Invalid update manifest response: " + str(plan))
		return
	if not bool(plan.get("update_available", false)):
		_set_status("Already up to date (" + current_version + ")")
		return
	var mb: float = float(plan.get("download_bytes", 0)) / 1048576.0
	_set_status("Downloading " + str(plan.get("strategy", "update")) + (" (%.2f MiB)..." % mb))
	if vfs.has_method("ApplyUpdateAsync"):
		vfs.ApplyUpdateAsync(manifest_url, current_version, target_archive_path, public_key_b64, "", remount_key)
	elif vfs.has_method("updater_apply_json"):
		var apply_opts: Dictionary = {
			"manifest_source": manifest_url,
			"current_version": current_version,
			"target_archive": ProjectSettings.globalize_path(target_archive_path),
		}
		if not public_key_b64.is_empty():
			apply_opts["public_key_b64"] = public_key_b64
		if vfs.has_method("unmount_archive") and not remount_key.is_empty():
			vfs.unmount_archive(remount_key)
		var rep_raw: String = vfs.updater_apply_json(JSON.stringify(apply_opts))
		if vfs.has_method("mount_archive") and not remount_key.is_empty():
			vfs.mount_archive(remount_key, apply_opts["target_archive"])
		var rep = JSON.parse_string(rep_raw)
		if typeof(rep) == TYPE_DICTIONARY and rep.has("error"):
			_on_update_failed(str(rep.get("error", "Unknown error")))
			return
		_on_update_completed(rep_raw)

func apply_offline_patch(patch_path_or_dir: String) -> void:
	var vfs = get_node_or_null(vfs_node_path)
	if vfs == null:
		return
	_set_status("Applying local .nyzd patch...")
	if vfs.has_method("ApplyLocalPatch"):
		vfs.ApplyLocalPatch(target_archive_path, patch_path_or_dir, "", remount_key)
	elif vfs.has_method("updater_apply_local_patch_json"):
		var abs_target: String = ProjectSettings.globalize_path(target_archive_path)
		if vfs.has_method("unmount_archive") and not remount_key.is_empty():
			vfs.unmount_archive(remount_key)
		var patch_raw: String = vfs.updater_apply_local_patch_json(JSON.stringify({
			"target_archive": abs_target,
			"patch_path": ProjectSettings.globalize_path(patch_path_or_dir),
		}))
		if vfs.has_method("mount_archive") and not remount_key.is_empty():
			vfs.mount_archive(remount_key, abs_target)
		var patch_rep = JSON.parse_string(patch_raw)
		if typeof(patch_rep) == TYPE_DICTIONARY and patch_rep.has("error"):
			_on_update_failed(str(patch_rep.get("error", "Local patch failed")))
			return
	_set_status("Local patch applied cleanly.")

func _on_update_progress(progress_json: String) -> void:
	var ev = JSON.parse_string(progress_json)
	if typeof(ev) != TYPE_DICTIONARY:
		return
	var done: float = float(ev.get("bytes_done", 0))
	var total: float = max(1.0, float(ev.get("bytes_total", 1)))
	if progress_bar != null:
		progress_bar.value = (done / total) * 100.0
	var spd: float = float(ev.get("speed_mb_s", 0.0))
	_set_status("%s (%.1f%% @ %.2f MiB/s)" % [str(ev.get("phase", "Updating")), (done / total) * 100.0, spd])

func _on_update_completed(report_json: String) -> void:
	if progress_bar != null:
		progress_bar.value = 100.0
	_set_status("Update complete! " + report_json)

func _on_update_failed(err: String) -> void:
	_set_status("Update failed: " + err)

func _set_status(msg: String) -> void:
	if status_label != null:
		status_label.text = msg
