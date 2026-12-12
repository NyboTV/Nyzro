# Nyzro Zero-Disk VFS & Serverless .nyzd Delta Patcher for Ren'Py
# Copyright (c) 2026 NYEO Digital - Inh. Nico Eichhorn. All Rights Reserved.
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

    nyzro_vfs = NyzroRenpyManager()
