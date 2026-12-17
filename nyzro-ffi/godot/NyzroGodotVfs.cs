/*
 * Nyzro Zero-Disk VFS & Serverless .nyzd Delta Patcher for Godot 4 (.NET / C#)
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Contact & Commercial Licensing: info@nyeo.eu
 */

using System;
using System.Collections.Generic;
using System.IO;
using Godot;

namespace Nyeo.Nyzro.Godot
{
    /// <summary>
    /// Autoload / scene Node hosting mounted Nyzro .nzo VFS packs and applying
    /// serverless .nyzd binary delta patches in Godot 4 (.NET).
    /// Zero temp-folder unpacking; gameplay-safe default throttling prevents frame spikes.
    /// </summary>
    public partial class NyzroGodotVfs : Node
    {
        private readonly object _lock = new object();
        private readonly Dictionary<string, NyzroArchiveMount> _mounts =
            new Dictionary<string, NyzroArchiveMount>(StringComparer.OrdinalIgnoreCase);

        [Export]
        public string CommercialLicenseKey = string.Empty;

        [Export]
        public string AppId = string.Empty;

        [Export]
        public uint DefaultCacheMb = 128;

        [Export]
        public uint MaxConcurrentDecodes = 2;

        [Export]
        public uint MaxThroughputMbPerSec = 200;

        [Export]
        public bool AllowGpu = false;

        /// <summary>
        /// When true, ReadEntryBytesWithFallback checks Godot's native res:// / user:// files
        /// (including external .pck / mod overrides) before falling back to mounted .nzo packs.
        /// </summary>
        [Export]
        public bool FallbackMode = false;

        public override void _EnterTree()
        {
            if (!string.IsNullOrWhiteSpace(AppId))
            {
                NyzroLicense.SetAppId(AppId.Trim());
            }
            if (!string.IsNullOrWhiteSpace(CommercialLicenseKey))
            {
                NyzroLicense.SetLicenseKey(CommercialLicenseKey.Trim());
            }
        }

        public static void SetAppId(string appId) => NyzroLicense.SetAppId(appId);
        public static string SdkVersion() => NyzroLicense.SdkVersion();

        public NyzroArchiveMount MountPack(
            string mountKey,
            string godotOrOsPath,
            string password = null,
            uint cacheMb = 0
        )
        {
            if (string.IsNullOrEmpty(mountKey))
                throw new ArgumentException("mountKey must not be empty", nameof(mountKey));

            string osPath = ProjectSettings.GlobalizePath(godotOrOsPath);
            uint effectiveCache = cacheMb > 0 ? cacheMb : DefaultCacheMb;
            NyzroArchiveMount mount = NyzroArchiveMount.Mount(osPath, password, AllowGpu, effectiveCache);
            mount.SetResourceBudget(MaxConcurrentDecodes, MaxThroughputMbPerSec, AllowGpu, false);

            lock (_lock)
            {
                if (_mounts.TryGetValue(mountKey, out NyzroArchiveMount existing))
                {
                    existing.Dispose();
                }
                _mounts[mountKey] = mount;
            }
            return mount;
        }

        public NyzroArchiveMount GetMount(string mountKey)
        {
            lock (_lock)
            {
                if (_mounts.TryGetValue(mountKey, out NyzroArchiveMount mount))
                {
                    return mount;
                }
            }
            throw new KeyNotFoundException($"Nyzro VFS mount not found: {mountKey}");
        }

        public bool UnmountPack(string mountKey)
        {
            NyzroArchiveMount removed = null;
            lock (_lock)
            {
                if (_mounts.TryGetValue(mountKey, out removed))
                {
                    _mounts.Remove(mountKey);
                }
            }
            removed?.Dispose();
            return removed != null;
        }

        public bool ContainsEntry(string mountKey, string relPath) =>
            GetMount(mountKey).Contains(relPath);

        public byte[] ReadEntryBytes(string mountKey, string relPath) =>
            GetMount(mountKey).Read(relPath);

        public byte[] ReadEntryBytesWithFallback(
            string mountKey,
            string relPath,
            string nativeGodotPath = null,
            bool? fallbackModeOverride = null
        )
        {
            bool useFallback = fallbackModeOverride ?? FallbackMode;
            if (useFallback)
            {
                string probePath = string.IsNullOrEmpty(nativeGodotPath)
                    ? "res://" + relPath.Replace('\\', '/').TrimStart('/')
                    : nativeGodotPath;
                if (global::Godot.FileAccess.FileExists(probePath))
                {
                    return global::Godot.FileAccess.GetFileAsBytes(probePath);
                }
            }
            return GetMount(mountKey).Read(relPath);
        }

        public byte[] ReadEntryRange(string mountKey, string relPath, ulong offset, int length) =>
            GetMount(mountKey).ReadRange(relPath, offset, length);

        public string ListDirJson(string mountKey, string dirPrefix = null) =>
            GetMount(mountKey).ListDirJson(dirPrefix);

        public void ConfigureBudget(
            string mountKey,
            uint maxConcurrentDecodes,
            uint maxThroughputMbPerSec,
            bool allowGpu = false,
            bool throttleForegroundReads = false
        )
        {
            GetMount(mountKey).SetResourceBudget(
                maxConcurrentDecodes,
                maxThroughputMbPerSec,
                allowGpu,
                throttleForegroundReads
            );
        }

        /// <summary>
        /// Applies a compact serverless .nyzd delta patch onto an installed base .nzo archive.
        /// If outputPath is empty, replaces basePath atomically after SHA-256 verification.
        /// </summary>
        public string ApplyDeltaPatch(
            string basePath,
            string patchNyzdPath,
            string outputPath = null,
            string password = null,
            string remountKey = null
        )
        {
            if (!string.IsNullOrEmpty(remountKey))
            {
                UnmountPack(remountKey);
            }

            string osBase = ProjectSettings.GlobalizePath(basePath);
            string osPatch = ProjectSettings.GlobalizePath(patchNyzdPath);
            string osOut = string.IsNullOrWhiteSpace(outputPath)
                ? osBase
                : ProjectSettings.GlobalizePath(outputPath);

            bool inPlace = string.Equals(Path.GetFullPath(osBase), Path.GetFullPath(osOut), StringComparison.OrdinalIgnoreCase);
            string stagedOut = inPlace ? osBase + ".patching.tmp" : osOut;
            if (File.Exists(stagedOut))
            {
                File.Delete(stagedOut);
            }

            string optsJson = string.IsNullOrEmpty(password)
                ? null
                : "{\"password\":" + System.Text.Json.JsonSerializer.Serialize(password) + "}";

            string reportJson = NyzroArchiver.ApplyDeltaPatch(osBase, osPatch, stagedOut, optsJson);
            if (inPlace)
            {
                File.Move(stagedOut, osBase, overwrite: true);
            }

            if (!string.IsNullOrEmpty(remountKey))
            {
                MountPack(remountKey, osBase, password, DefaultCacheMb);
            }

            return reportJson;
        }

        [Signal]
        public delegate void UpdateCheckCompletedEventHandler(string planJson);

        [Signal]
        public delegate void UpdateProgressEventHandler(string progressJson);

        [Signal]
        public delegate void UpdateCompletedEventHandler(string reportJson);

        [Signal]
        public delegate void UpdateFailedEventHandler(string errorMessage);

        public string CheckForUpdate(string manifestUrlOrPath, string currentVersion, string publicKeyB64 = null)
        {
            string resolvedSource = !string.IsNullOrEmpty(manifestUrlOrPath)
                && (manifestUrlOrPath.StartsWith("http://", StringComparison.OrdinalIgnoreCase)
                    || manifestUrlOrPath.StartsWith("https://", StringComparison.OrdinalIgnoreCase)
                    || manifestUrlOrPath.TrimStart().StartsWith("{"))
                ? manifestUrlOrPath
                : ProjectSettings.GlobalizePath(manifestUrlOrPath);
            string opts = System.Text.Json.JsonSerializer.Serialize(new
            {
                manifest_source = resolvedSource,
                current_version = currentVersion,
                public_key_b64 = string.IsNullOrWhiteSpace(publicKeyB64) ? null : publicKeyB64,
            });
            string plan = NyzroUpdater.CheckJson(opts);
            CallDeferred(MethodName.EmitSignal, SignalName.UpdateCheckCompleted, plan);
            return plan;
        }

        public void ApplyUpdateAsync(
            string manifestUrlOrPath,
            string currentVersion,
            string targetArchivePath,
            string publicKeyB64 = null,
            string password = null,
            string remountKey = null
        )
        {
            string osTarget = ProjectSettings.GlobalizePath(targetArchivePath);
            string osManifest = manifestUrlOrPath.StartsWith("http", StringComparison.OrdinalIgnoreCase)
                || manifestUrlOrPath.TrimStart().StartsWith("{")
                ? manifestUrlOrPath
                : ProjectSettings.GlobalizePath(manifestUrlOrPath);

            System.Threading.ThreadPool.QueueUserWorkItem(_ =>
            {
                try
                {
                    if (!string.IsNullOrEmpty(remountKey))
                    {
                        UnmountPack(remountKey);
                    }
                    string opts = System.Text.Json.JsonSerializer.Serialize(new
                    {
                        manifest_source = osManifest,
                        current_version = currentVersion,
                        target_archive = osTarget,
                        public_key_b64 = string.IsNullOrWhiteSpace(publicKeyB64) ? null : publicKeyB64,
                        password = string.IsNullOrWhiteSpace(password) ? null : password,
                    });
                    string rep = NyzroUpdater.Apply(
                        opts,
                        null,
                        ev => CallDeferred(MethodName.EmitSignal, SignalName.UpdateProgress, ev)
                    );
                    if (!string.IsNullOrEmpty(remountKey))
                    {
                        MountPack(remountKey, osTarget, password, DefaultCacheMb);
                    }
                    CallDeferred(MethodName.EmitSignal, SignalName.UpdateCompleted, rep);
                }
                catch (Exception ex)
                {
                    CallDeferred(MethodName.EmitSignal, SignalName.UpdateFailed, ex.Message);
                }
            });
        }

        public string ApplyLocalPatch(string targetArchivePath, string patchPathOrDir, string password = null, string remountKey = null)
        {
            if (!string.IsNullOrEmpty(remountKey))
            {
                UnmountPack(remountKey);
            }
            string osTarget = ProjectSettings.GlobalizePath(targetArchivePath);
            string osPatch = ProjectSettings.GlobalizePath(patchPathOrDir);
            string opts = System.Text.Json.JsonSerializer.Serialize(new
            {
                target_archive = osTarget,
                patch_path = osPatch,
                password = string.IsNullOrWhiteSpace(password) ? null : password,
            });
            string rep = NyzroUpdater.ApplyLocalPatch(opts);
            if (!string.IsNullOrEmpty(remountKey))
            {
                MountPack(remountKey, osTarget, password, DefaultCacheMb);
            }
            return rep;
        }

        public override void _ExitTree()
        {
            lock (_lock)
            {
                foreach (NyzroArchiveMount mount in _mounts.Values)
                {
                    mount.Dispose();
                }
                _mounts.Clear();
            }
            NyzroLicense.ShutdownAll();
        }
    }
}
