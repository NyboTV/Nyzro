# Nyzro Zero-Disk VFS & Serverless .nyzd Delta Patcher for Ren'Py (8.x / Python 3)
# Copyright (c) 2026 Nyeo. All Rights Reserved.
# Contact & Commercial Licensing: info@nyeo.eu

init -50 python:
    import io
    import json
    import os
    import sys
    import threading

    def _nyzro_find_sdk_python_dir():
        candidates = [
            os.path.join(config.gamedir, "nyzro"),
            os.path.join(config.gamedir, "python"),
            os.path.join(config.basedir, "nyzro"),
        ]
        for cand in candidates:
            if os.path.isfile(os.path.join(cand, "nyzro_sdk.py")):
                return cand
        return None

    def _nyzro_find_native_lib():
        plat = sys.platform
        if plat.startswith("win"):
            names = ["nyzro_sdk.dll"]
            arch_dirs = ["win-x64", "x86_64", "windows"]
        elif plat == "darwin":
            names = ["libnyzro_sdk.dylib", "nyzro_sdk.dylib"]
            arch_dirs = ["macos-arm64", "macos-x64", "macos"]
        else:
            names = ["libnyzro_sdk.so", "nyzro_sdk.so"]
            arch_dirs = ["android-arm64", "android-armv7", "linux-x64", "linux-arm64", "linux"]

        search_roots = [
            os.path.join(config.gamedir, "libs"),
            os.path.join(config.gamedir, "nyzro"),
            os.path.join(config.basedir, "libs"),
            config.gamedir,
            config.basedir,
        ]
        for root in search_roots:
            for name in names:
                direct = os.path.join(root, name)
                if os.path.isfile(direct):
                    return direct
            for ad in arch_dirs:
                for name in names:
                    nested = os.path.join(root, ad, name)
                    if os.path.isfile(nested):
                        return nested
        return None

    def _nyzro_collect_mount_files(mount, strip_prefix=""):
        """Recursively enumerates normalized relative file paths from a NyzroVfsMount."""
        pref = strip_prefix.replace("\\", "/").strip("/")
        out = []

        # Fast path: iterate indexed entries directly when entry_count / entry_path_at exist
        if hasattr(mount, "entry_count") and hasattr(mount, "entry_path_at"):
            try:
                count = int(mount.entry_count())
                for idx in range(count):
                    raw = mount.entry_path_at(idx)
                    if not raw:
                        continue
                    norm = raw.replace("\\", "/").lstrip("/")
                    if not norm or norm.endswith("/"):
                        continue
                    if pref:
                        pref_slash = pref + "/"
                        if not norm.startswith(pref_slash):
                            continue
                        rel = norm[len(pref_slash):]
                    else:
                        rel = norm
                    if rel:
                        out.append(rel)
                return out
            except Exception:
                out = []

        # Fallback path: recursive list_dir traversal
        queue = [pref]
        seen_dirs = set()
        while queue:
            cur = queue.pop(0)
            if cur in seen_dirs:
                continue
            seen_dirs.add(cur)
            try:
                items = mount.list_dir(cur)
            except Exception:
                continue
            for item in items or []:
                if isinstance(item, dict):
                    path = (item.get("path") or item.get("name") or "").replace("\\", "/").lstrip("/")
                    is_dir = bool(item.get("is_dir")) or path.endswith("/")
                else:
                    path = str(item).replace("\\", "/").lstrip("/")
                    is_dir = path.endswith("/")
                if not path:
                    continue
                if is_dir:
                    queue.append(path.rstrip("/"))
                else:
                    if pref:
                        pref_slash = pref + "/"
                        if path.startswith(pref_slash):
                            out.append(path[len(pref_slash):])
                    else:
                        out.append(path)
        return out

    class NyzroRenpyManager(object):
        """
        Zero-Disk .nzo VFS & serverless .nyzd delta patch helper for Ren'Py 8.x.
        Designed with crash-safe graceful fallback: if the native SDK library or
        archive is missing/unsupported on a platform (e.g. Android APK using .rpa),
        Ren'Py continues running cleanly with its standard file/.rpa loader.
        """

        DEFAULT_STREAM_THRESHOLD_BYTES = 1024 * 1024  # Stream entries >= 1 MiB via open_stream()

        def __init__(self):
            self._sdk = None
            self._mounts = {}
            self._mount_file_index = {}
            self._loader_mounts = []
            self._loader_installed = False
            self._fallback_mode = False
            self._stream_threshold = self.DEFAULT_STREAM_THRESHOLD_BYTES
            self._update_lock = threading.Lock()
            self.available = True
            self.last_error = None
            self.is_updating = False
            self.progress_percent = 0
            self.last_status = "Ready to check for updates."

        def _record_fallback(self, context, exc):
            self.available = False
            self.last_error = "%s: %s" % (context, exc)
            try:
                sys.stderr.write("[Nyzro Ren'Py] Graceful fallback active (%s)\n" % (self.last_error,))
            except Exception:
                pass
            return None

        def set_app_id(self, app_id=None, safe=False):
            try:
                sdk = self.sdk(safe=safe)
                if sdk is None:
                    return False
                sdk.set_app_id(app_id)
                return True
            except Exception as exc:
                if safe:
                    self._record_fallback("App ID binding failed", exc)
                    return False
                raise

        def sdk(self, license_key=None, app_id=None, safe=False):
            if self._sdk is None:
                try:
                    py_dir = _nyzro_find_sdk_python_dir()
                    if py_dir and py_dir not in sys.path:
                        sys.path.insert(0, py_dir)
                    import nyzro_sdk
                    lib_path = _nyzro_find_native_lib()
                    self._sdk = nyzro_sdk.NyzroSDK(dll_path=lib_path)
                    if app_id is not None:
                        self._sdk.set_app_id(app_id)
                    if license_key:
                        self._sdk.set_license_key(license_key)
                    self.available = True
                    self.last_error = None
                except Exception as exc:
                    if safe:
                        return self._record_fallback("SDK load failed", exc)
                    raise
            else:
                try:
                    if app_id is not None:
                        self._sdk.set_app_id(app_id)
                    if license_key:
                        self._sdk.set_license_key(license_key)
                except Exception as exc:
                    if safe:
                        return self._record_fallback("License activation failed", exc)
                    raise
            return self._sdk

        def mount(self, name, archive_path, cache_mb=64, password=None, use_gpu=False, safe=True):
            """
            Mounts a .nzo pack. When safe=True (default), missing archives or
            unsupported platforms return None and leave Ren'Py's standard loader intact.
            """
            self.unmount(name)
            if safe and (not archive_path or not os.path.isfile(archive_path)):
                self.last_error = "Archive not found (using standard Ren'Py assets): %s" % (archive_path,)
                return None
            try:
                sdk = self.sdk(safe=safe)
                if sdk is None:
                    return None
                mount = sdk.mount(
                    archive_path,
                    password=password,
                    use_gpu=use_gpu,
                    cache_mb=int(cache_mb),
                )
                mount.set_budget(
                    max_concurrent_decodes=2,
                    max_throughput_mb_s=200,
                    allow_gpu=bool(use_gpu),
                )
                self._mounts[name] = mount
                self._mount_file_index.pop(name, None)
                return mount
            except Exception as exc:
                if safe:
                    return self._record_fallback("Mount '%s' failed" % (name,), exc)
                raise

        def get_mount(self, name):
            if name not in self._mounts:
                raise KeyError("Nyzro mount not active: %s" % (name,))
            return self._mounts[name]

        def set_debug(self, enabled=True, log_path=None):
            """Enables or disables Nyzro SDK debug logging to a shareable redacted .log file."""
            sdk = self.sdk(safe=True)
            if sdk is None or not hasattr(sdk, "set_debug"):
                return False
            try:
                sdk.set_debug(bool(enabled), log_path=log_path)
                return True
            except Exception as exc:
                self._record_fallback("set_debug failed", exc)
                return False

        def is_mounted(self, name):
            return name in self._mounts

        def read_entry(self, mount_name, rel_path):
            return self.get_mount(mount_name).read(rel_path)

        def read_range(self, mount_name, rel_path, offset, length):
            return self.get_mount(mount_name).read_range(rel_path, offset, length)

        def open_stream(self, mount_name, rel_path):
            return self.get_mount(mount_name).open_stream(rel_path)

        def list_entries(self, mount_name, dir_prefix=None):
            return self.get_mount(mount_name).list_dir(dir_prefix or "")

        def apply_delta_patch(self, base_nzo, patch_nyzd, out_nzo=None, password=None, remount_key=None):
            """
            Applies a compact serverless .nyzd delta patch onto an installed base .nzo archive.
            If out_nzo is omitted, writes a temporary file and atomically replaces base_nzo.
            """
            if remount_key:
                self.unmount(remount_key)
            sdk = self.sdk()
            in_place = out_nzo is None or os.path.abspath(out_nzo) == os.path.abspath(base_nzo)
            stage_out = (base_nzo + ".patching.tmp") if in_place else out_nzo
            if os.path.isfile(stage_out):
                os.remove(stage_out)
            report = sdk.apply_delta_patch(
                base_nzo,
                patch_nyzd,
                stage_out,
                password=password,
            )
            if in_place:
                os.replace(stage_out, base_nzo)
            if remount_key:
                self.mount(remount_key, out_nzo or base_nzo, password=password, safe=False)
            return report

        def unmount(self, name):
            mount = self._mounts.pop(name, None)
            self._mount_file_index.pop(name, None)
            if mount is not None:
                try:
                    mount.close()
                except Exception:
                    pass

        def unmount_all(self):
            for key in list(self._mounts.keys()):
                self.unmount(key)

        def register_loader(
            self,
            mount_name,
            strip_prefix="",
            stream_threshold_bytes=None,
            fallback_mode=False,
        ):
            """
            Hooks Ren'Py's `renpy.loader` (`load_core`, `loadable`, and `listdirfiles`)
            so images/audio/movies/scripts inside `mount_name` work transparently with
            Ren'Py auto-discovery (`images/`, `renpy.list_files()`) and zero-disk streaming.

            When `fallback_mode=True`, Ren'Py's native files and external `.rpa`/DLC/mod
            archives are checked FIRST and override identical paths inside `.nzo` packs;
            `.nzo` serves everything not overridden. Default is `False` (backwards-compatible).
            Gracefully returns False if `mount_name` is not active.
            """
            if mount_name not in self._mounts:
                return False

            if stream_threshold_bytes is not None:
                self._stream_threshold = max(0, int(stream_threshold_bytes))
            self._fallback_mode = bool(fallback_mode)

            try:
                import renpy.loader as rloader
            except Exception as exc:
                self._record_fallback("renpy.loader import failed", exc)
                return False

            norm_prefix = strip_prefix.replace("\\", "/").strip("/")
            # Replace existing registration for same mount_name if re-mounted
            self._loader_mounts = [
                (m, p) for (m, p) in self._loader_mounts if m != mount_name
            ]
            self._loader_mounts.append((mount_name, norm_prefix))
            self._mount_file_index[mount_name] = _nyzro_collect_mount_files(
                self._mounts[mount_name], norm_prefix
            )

            if self._loader_installed:
                return True

            orig_load_core = rloader.load_core
            orig_loadable = rloader.loadable
            orig_listdirfiles = getattr(rloader, "listdirfiles", None)
            mgr = self

            def _resolve_mount_path(rel_name):
                norm = rel_name.replace("\\", "/").lstrip("/")
                for mname, pref in reversed(mgr._loader_mounts):
                    candidate = (pref + "/" + norm) if pref else norm
                    try:
                        m = mgr.get_mount(mname)
                        if m.contains(candidate):
                            return m, candidate
                    except Exception:
                        pass
                return None, None

            def _open_vfs_handle(mount, cand):
                sz = 0
                try:
                    sz = int(mount.entry_size(cand))
                except Exception:
                    sz = 0
                if sz >= mgr._stream_threshold and hasattr(mount, "open_stream"):
                    raw_stream = mount.open_stream(cand)
                    return io.BufferedReader(raw_stream, buffer_size=262144)
                return io.BytesIO(mount.read(cand))

            def _nyzro_load_core(name, *args, **kwargs):
                if mgr._fallback_mode:
                    try:
                        if orig_loadable(name):
                            return orig_load_core(name, *args, **kwargs)
                    except Exception:
                        pass
                m, cand = _resolve_mount_path(name)
                if m is not None:
                    try:
                        return _open_vfs_handle(m, cand)
                    except Exception as exc:
                        mgr._record_fallback("VFS read fallback for '%s'" % (name,), exc)
                return orig_load_core(name, *args, **kwargs)

            def _nyzro_loadable(name, **kwargs):
                if mgr._fallback_mode:
                    if orig_loadable(name, **kwargs):
                        return True
                    m, _ = _resolve_mount_path(name)
                    return m is not None
                m, _ = _resolve_mount_path(name)
                if m is not None:
                    return True
                return orig_loadable(name, **kwargs)

            def _nyzro_listdirfiles(common=True):
                base_list = list(orig_listdirfiles(common=common)) if orig_listdirfiles else []
                seen = set()
                for entry in base_list:
                    try:
                        seen.add(entry[1].replace("\\", "/").lstrip("/"))
                    except Exception:
                        pass
                for mname, pref in mgr._loader_mounts:
                    if mname not in mgr._mounts:
                        continue
                    files = mgr._mount_file_index.get(mname)
                    if files is None:
                        files = _nyzro_collect_mount_files(mgr._mounts[mname], pref)
                        mgr._mount_file_index[mname] = files
                    for rel in files:
                        if rel not in seen:
                            seen.add(rel)
                            base_list.append((None, rel))
                return base_list

            rloader.load_core = _nyzro_load_core
            rloader.loadable = _nyzro_loadable
            if orig_listdirfiles is not None:
                rloader.listdirfiles = _nyzro_listdirfiles
            self._loader_installed = True
            return True

        def check_update(self, manifest_source, current_version, public_key_b64=None):
            return self.sdk().updater_check(
                manifest_source,
                current_version,
                public_key_b64=public_key_b64,
            )

        def apply_update(self, manifest_source, current_version, target_archive, public_key_b64=None, password=None, remount_key=None, on_progress=None):
            if remount_key:
                self.unmount(remount_key)
            rep = self.sdk().updater_apply(
                manifest_source,
                current_version,
                target_archive,
                public_key_b64=public_key_b64,
                password=password,
                on_progress=on_progress,
            )
            if remount_key:
                self.mount(remount_key, target_archive, password=password, safe=True)
                self.register_loader(remount_key)
            return rep

        def apply_update_safe(self, manifest_source, current_version, target_archive, public_key_b64=None, password=None, remount_key=None, on_progress=None):
            """
            Exception-safe wrapper around apply_update returning (ok, message)
            so Ren'Py UI screens can render clear errors without unhandled tracebacks.
            """
            try:
                rep = self.apply_update(
                    manifest_source,
                    current_version,
                    target_archive,
                    public_key_b64=public_key_b64,
                    password=password,
                    remount_key=remount_key,
                    on_progress=on_progress,
                )
                if isinstance(rep, dict):
                    msg = "Update applied cleanly (%d bytes reused)." % int(rep.get("reused_bytes", 0))
                else:
                    msg = "Update check/apply finished."
                self.last_status = msg
                return True, msg
            except Exception as exc:
                err = "Update failed: %s" % (exc,)
                self.last_status = err
                return False, err

        def apply_local_patch(self, target_archive, patch_path_or_dir, password=None, remount_key=None):
            if remount_key:
                self.unmount(remount_key)
            rep = self.sdk().updater_apply_local_patch(
                target_archive,
                patch_path_or_dir,
                password=password,
            )
            if remount_key:
                self.mount(remount_key, target_archive, password=password, safe=True)
                self.register_loader(remount_key)
            return rep

    nyzro_vfs = NyzroRenpyManager()

    def _nyzro_run_screen_update(manifest_url, current_version, target_archive, public_key_b64="", remount_key="main"):
        if nyzro_vfs.is_updating:
            return
        nyzro_vfs.is_updating = True
        nyzro_vfs.progress_percent = 0
        nyzro_vfs.last_status = "Checking for updates..."

        def _worker():
            def _on_prog(ev):
                try:
                    if isinstance(ev, dict):
                        total = float(ev.get("bytes_total") or 0)
                        done = float(ev.get("bytes_done") or 0)
                        if total > 0:
                            pct = int((done / total) * 100.0)
                        else:
                            pct = int(ev.get("percent", 0))
                        phase = str(ev.get("phase") or ev.get("stage") or "updating")
                    else:
                        pct = 0
                        phase = "updating"
                    nyzro_vfs.progress_percent = max(0, min(100, pct))
                    nyzro_vfs.last_status = "Updating (%s): %d%%" % (phase, nyzro_vfs.progress_percent)
                    renpy.restart_interaction()
                except Exception:
                    pass

            try:
                nyzro_vfs.apply_update_safe(
                    manifest_url,
                    current_version,
                    target_archive,
                    public_key_b64=public_key_b64 or None,
                    remount_key=remount_key,
                    on_progress=_on_prog,
                )
                nyzro_vfs.progress_percent = 100
            finally:
                nyzro_vfs.is_updating = False
                try:
                    renpy.restart_interaction()
                except Exception:
                    pass

        t = threading.Thread(target=_worker, name="nyzro-updater", daemon=True)
        t.start()

screen nyzro_updater(manifest_url, current_version, target_archive, public_key_b64="", remount_key="main"):
    frame:
        xalign 0.5
        yalign 0.5
        padding (28, 24)
        vbox:
            spacing 14
            text "Game Update (.nyzd)" size 28 bold True
            text "[nyzro_vfs.last_status]" size 18
            if nyzro_vfs.is_updating:
                bar value nyzro_vfs.progress_percent range 100 xsize 420
            hbox:
                spacing 12
                textbutton "Check & Update":
                    sensitive (not nyzro_vfs.is_updating)
                    action Function(_nyzro_run_screen_update, manifest_url, current_version, target_archive, public_key_b64, remount_key)
                textbutton "Close":
                    sensitive (not nyzro_vfs.is_updating)
                    action Hide("nyzro_updater")
