# Nyzro Zero-Disk VFS & Serverless .nyzd Delta Patcher for Ren'Py
# Copyright (c) 2026 Nyeo. All Rights Reserved.
# Contact & Commercial Licensing: info@nyeo.eu

init -50 python:
    import json
    import os
    import sys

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
            arch_dirs = ["android-arm64", "linux-x64", "linux-arm64", "linux"]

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

    class NyzroRenpyManager(object):
        """Lazy loader and Zero-Disk .nzo + serverless .nyzd patch helper for Ren'Py games."""

        def __init__(self):
            self._sdk = None
            self._mounts = {}
            self.last_status = "Ready to check for updates."

        def sdk(self, license_key=None):
            if self._sdk is None:
                py_dir = _nyzro_find_sdk_python_dir()
                if py_dir and py_dir not in sys.path:
                    sys.path.insert(0, py_dir)
                import nyzro_sdk
                lib_path = _nyzro_find_native_lib()
                self._sdk = nyzro_sdk.NyzroSDK(dll_path=lib_path)
                if license_key:
                    self._sdk.set_license_key(license_key)
            return self._sdk

        def mount(self, name, archive_path, cache_mb=64, password=None, use_gpu=False):
            self.unmount(name)
            sdk = self.sdk()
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
            return mount

        def get_mount(self, name):
            if name not in self._mounts:
                raise KeyError("Nyzro mount not active: %s" % (name,))
            return self._mounts[name]

        def read_entry(self, mount_name, rel_path):
            return self.get_mount(mount_name).read(rel_path)

        def read_range(self, mount_name, rel_path, offset, length):
            return self.get_mount(mount_name).read_range(rel_path, offset, length)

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
                self.mount(remount_key, out_nzo or base_nzo, password=password)
            return report

        def unmount(self, name):
            mount = self._mounts.pop(name, None)
            if mount is not None:
                mount.close()

        def unmount_all(self):
            for key in list(self._mounts.keys()):
                self.unmount(key)

        def register_loader(self, mount_name, strip_prefix=""):
            """
            Hooks Ren'Py's `renpy.loader` so standard images/audio/scripts packed inside
            `mount_name` resolve transparently without extracting files to disk.
            """
            import io
            try:
                import renpy.loader as rloader
            except Exception:
                return False

            if getattr(self, "_loader_installed", False):
                self._loader_mounts.append((mount_name, strip_prefix.strip("/")))
                return True

            self._loader_mounts = [(mount_name, strip_prefix.strip("/"))]
            orig_load_core = rloader.load_core
            orig_loadable = rloader.loadable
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

            def _nyzro_load_core(name, *args, **kwargs):
                m, cand = _resolve_mount_path(name)
                if m is not None:
                    return io.BytesIO(m.read(cand))
                return orig_load_core(name, *args, **kwargs)

            def _nyzro_loadable(name, **kwargs):
                m, _ = _resolve_mount_path(name)
                if m is not None:
                    return True
                return orig_loadable(name, **kwargs)

            rloader.load_core = _nyzro_load_core
            rloader.loadable = _nyzro_loadable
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
                self.mount(remount_key, target_archive, password=password)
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
                self.mount(remount_key, target_archive, password=password)
            return rep

    nyzro_vfs = NyzroRenpyManager()

    def _nyzro_run_screen_update(manifest_url, current_version, target_archive, public_key_b64="", remount_key="main"):
        nyzro_vfs.last_status = "Checking & updating..."
        nyzro_vfs.apply_update_safe(
            manifest_url,
            current_version,
            target_archive,
            public_key_b64=public_key_b64 or None,
            remount_key=remount_key,
        )
        try:
            renpy.restart_interaction()
        except Exception:
            pass

screen nyzro_updater(manifest_url, current_version, target_archive, public_key_b64="", remount_key="main"):
    frame:
        xalign 0.5
        yalign 0.5
        padding (28, 24)
        vbox:
            spacing 14
            text "Game Update (.nyzd)" size 28 bold True
            text "[nyzro_vfs.last_status]" size 18
            hbox:
                spacing 12
                textbutton "Check & Update":
                    action Function(_nyzro_run_screen_update, manifest_url, current_version, target_archive, public_key_b64, remount_key)
                textbutton "Close" action Hide("nyzro_updater")
