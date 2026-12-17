/*
 * Nyzro Unity UPM Runtime — Zero-Disk VFS Host & MonoBehaviour Manager
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Contact & Commercial Licensing: info@nyeo.eu
 */

using System;
using System.Collections.Generic;
using System.IO;
using System.Text;

#if UNITY_2019_1_OR_NEWER
using UnityEngine;
#endif

namespace Nyeo.Nyzro
{
    /// <summary>
    /// 3-tier game-packaging compression presets balancing iteration speed vs build size.
    /// </summary>
    public enum NyzroPackPreset
    {
        /// <summary>Fast local dev iteration (Zstd L3, ~7-8x faster packing, instant boot).</summary>
        Dev = 0,
        /// <summary>Balanced CI/nightly preset (Zstd L9, ~4x faster packing, strong density).</summary>
        Balanced = 1,
        /// <summary>Maximum shipping release density (GameVfs multi-coder race L19, best size + highest VFS speed).</summary>
        Release = 2,
    }

    /// <summary>
    /// Full options for NyzroVfsHost.PackGameAssets with 3-tier presets and advanced overrides.
    /// </summary>
    public sealed class NyzroPackOptions
    {
        public NyzroPackPreset Preset = NyzroPackPreset.Release;
        public int? CompressionLevel = null;
        public int? SolidBlockMb = null;
        public bool UseGpu = false;
        public string VerifyMode = "full";
        public bool Deterministic = true;
        public string Password = null;
        public bool EncryptHeaders = false;
        public string[] ExcludeGlobs = new[] { "*.meta", "*.nzo" };
    }

    /// <summary>
    /// Thread-safe multi-archive Zero-Disk VFS host usable both in Unity and standalone .NET tools.
    /// Keeps mounted .nzo archives open for lock-free concurrent streaming without extracting files to disk.
    /// </summary>
    public sealed class NyzroVfsHost : IDisposable
    {
        private readonly object _gate = new object();
        private readonly Dictionary<string, NyzroArchiveMount> _mounts =
            new Dictionary<string, NyzroArchiveMount>(StringComparer.OrdinalIgnoreCase);
        private bool _disposed;

        public static string SdkVersion()
        {
            return NyzroLicense.SdkVersion();
        }

        public static void ConfigureLicense(string licenseKeyOrNull)
        {
            NyzroLicense.SetLicenseKey(licenseKeyOrNull);
        }

        public static void ConfigureAppId(string appIdOrNull)
        {
            NyzroLicense.SetAppId(appIdOrNull);
        }

        public static NyzroMountStack CreateMountStack()
        {
            return new NyzroMountStack();
        }

        public NyzroArchiveMount MountArchive(
            string mountKey,
            string archivePath,
            string password = null,
            bool useGpu = false,
            uint cacheMb = 128
        )
        {
            if (string.IsNullOrEmpty(mountKey)) throw new ArgumentException("mountKey must not be empty", "mountKey");
            if (string.IsNullOrEmpty(archivePath)) throw new ArgumentException("archivePath must not be empty", "archivePath");

            EnsureNotDisposed();
            NyzroArchiveMount mount = NyzroArchiveMount.Mount(archivePath, password, useGpu, cacheMb);
            lock (_gate)
            {
                if (_disposed)
                {
                    mount.Dispose();
                    throw new ObjectDisposedException("NyzroVfsHost");
                }
                NyzroArchiveMount previous;
                if (_mounts.TryGetValue(mountKey, out previous))
                {
                    previous.Dispose();
                }
                _mounts[mountKey] = mount;
            }
            return mount;
        }

        public NyzroArchiveMount GetMount(string mountKey)
        {
            EnsureNotDisposed();
            lock (_gate)
            {
                NyzroArchiveMount mount;
                if (_mounts.TryGetValue(mountKey, out mount))
                {
                    return mount;
                }
            }
            throw new KeyNotFoundException("Nyzro VFS mount not found: " + mountKey);
        }

        public bool Unmount(string mountKey)
        {
            NyzroArchiveMount removed = null;
            lock (_gate)
            {
                if (_mounts.TryGetValue(mountKey, out removed))
                {
                    _mounts.Remove(mountKey);
                }
            }
            if (removed != null)
            {
                removed.Dispose();
                return true;
            }
            return false;
        }

        public bool EntryExists(string mountKey, string relPath)
        {
            return GetMount(mountKey).Contains(relPath);
        }

        public NyzroEntryStream OpenStream(string mountKey, string relPath, int bufferSize = 65536)
        {
            return GetMount(mountKey).OpenStream(relPath, bufferSize);
        }

        public byte[] ReadAllBytes(string mountKey, string relPath)
        {
            return GetMount(mountKey).Read(relPath);
        }

        /// <summary>
        /// Hybrid Mod/DLC-friendly read: when `fallbackMode` is true and `overrideDirectory` contains
        /// `relPath` (with strict traversal protection), loads the loose filesystem file first and
        /// falls back to the mounted `.nzo` archive otherwise.
        /// </summary>
        public byte[] ReadAllBytesWithFallback(
            string mountKey,
            string relPath,
            string overrideDirectory = null,
            bool fallbackMode = false
        )
        {
            if (fallbackMode && !string.IsNullOrEmpty(overrideDirectory))
            {
                string safe = TryResolveSafeOverridePath(overrideDirectory, relPath);
                if (safe != null && File.Exists(safe))
                {
                    return File.ReadAllBytes(safe);
                }
            }
            return GetMount(mountKey).Read(relPath);
        }

        private static string TryResolveSafeOverridePath(string rootDir, string relPath)
        {
            if (string.IsNullOrEmpty(relPath) || relPath.IndexOf('\0') >= 0) return null;
            string norm = relPath.Replace('\\', '/').TrimStart('/');
            if (norm.Length == 0 || norm.Contains("..") || norm.Contains(":")) return null;
            string rootFull = Path.GetFullPath(rootDir);
            if (!rootFull.EndsWith(Path.DirectorySeparatorChar.ToString()))
            {
                rootFull += Path.DirectorySeparatorChar;
            }
            string cand = Path.GetFullPath(Path.Combine(rootFull, norm));
            return cand.StartsWith(rootFull, StringComparison.OrdinalIgnoreCase) ? cand : null;
        }

        public string ListDirectoryJson(string mountKey, string dirPrefix = null)
        {
            return GetMount(mountKey).ListDirJson(dirPrefix);
        }

        public void SetResourceBudget(
            string mountKey,
            uint maxConcurrentDecodes = 0,
            uint maxThroughputMbPerSec = 0,
            bool allowGpu = false,
            bool throttleForegroundReads = false
        )
        {
            GetMount(mountKey).SetResourceBudget(maxConcurrentDecodes, maxThroughputMbPerSec, allowGpu, throttleForegroundReads);
        }

        public void SetAllMountsResourceBudget(
            uint maxConcurrentDecodes = 0,
            uint maxThroughputMbPerSec = 0,
            bool allowGpu = false,
            bool throttleForegroundReads = false
        )
        {
            EnsureNotDisposed();
            List<NyzroArchiveMount> mounts;
            lock (_gate)
            {
                mounts = new List<NyzroArchiveMount>(_mounts.Values);
            }
            foreach (var mount in mounts)
            {
                mount.SetResourceBudget(maxConcurrentDecodes, maxThroughputMbPerSec, allowGpu, throttleForegroundReads);
            }
        }

        public void WarmupAllGpus()
        {
            EnsureNotDisposed();
            List<NyzroArchiveMount> mounts;
            lock (_gate)
            {
                mounts = new List<NyzroArchiveMount>(_mounts.Values);
            }
            foreach (var mount in mounts)
            {
                mount.WarmupGpu();
            }
        }

        public ulong Prefetch(string mountKey, IEnumerable<string> relPaths)
        {
            return GetMount(mountKey).Prefetch(relPaths);
        }

        public string GetStatsJson(string mountKey)
        {
            return GetMount(mountKey).GetStatsJson();
        }

        public static string PackGameAssets(
            string sourceDirectoryOrFile,
            string outputNzoPath,
            bool useGpu = false,
            string verifyMode = "full",
            NyzroJobControl control = null,
            Action<string> onProgress = null
        )
        {
            return PackGameAssets(
                sourceDirectoryOrFile,
                outputNzoPath,
                new NyzroPackOptions
                {
                    Preset = NyzroPackPreset.Release,
                    UseGpu = useGpu,
                    VerifyMode = verifyMode ?? "full",
                    Deterministic = false,
                },
                control,
                onProgress
            );
        }

        public static string PackGameAssets(
            string sourceDirectoryOrFile,
            string outputNzoPath,
            NyzroPackOptions options,
            NyzroJobControl control = null,
            Action<string> onProgress = null
        )
        {
            NyzroPackOptions opts = options ?? new NyzroPackOptions();
            string profileName;
            switch (opts.Preset)
            {
                case NyzroPackPreset.Dev:
                    profileName = "game-vfs-fast";
                    break;
                case NyzroPackPreset.Balanced:
                    profileName = "game-vfs-balanced";
                    break;
                default:
                    profileName = "game-vfs";
                    break;
            }

            string inputsJson = "[\"" + EscapeJsonString(sourceDirectoryOrFile) + "\"]";
            var sb = new StringBuilder();
            sb.Append("{\"profile\":\"").Append(profileName).Append('"');
            sb.Append(",\"use_gpu\":").Append(opts.UseGpu ? "true" : "false");
            sb.Append(",\"verify_mode\":\"").Append(EscapeJsonString(string.IsNullOrEmpty(opts.VerifyMode) ? "full" : opts.VerifyMode)).Append('"');
            sb.Append(",\"deterministic\":").Append(opts.Deterministic ? "true" : "false");

            if (opts.CompressionLevel.HasValue)
            {
                int lvl = opts.CompressionLevel.Value;
                if (lvl < 1) lvl = 1;
                if (lvl > 22) lvl = 22;
                sb.Append(",\"compression_level\":").Append(lvl);
            }
            if (opts.SolidBlockMb.HasValue && opts.SolidBlockMb.Value > 0)
            {
                int mb = opts.SolidBlockMb.Value;
                if (mb > 2048) mb = 2048;
                sb.Append(",\"solid_block_mb\":").Append(mb);
            }
            if (!string.IsNullOrEmpty(opts.Password))
            {
                sb.Append(",\"password\":\"").Append(EscapeJsonString(opts.Password)).Append('"');
                if (opts.EncryptHeaders)
                {
                    sb.Append(",\"encrypt_headers\":true");
                }
            }

            string[] globs = (opts.ExcludeGlobs != null && opts.ExcludeGlobs.Length > 0)
                ? opts.ExcludeGlobs
                : new[] { "*.meta", "*.nzo" };
            sb.Append(",\"exclude_globs\":[");
            bool firstGlob = true;
            foreach (string g in globs)
            {
                if (string.IsNullOrWhiteSpace(g)) continue;
                if (!firstGlob) sb.Append(',');
                firstGlob = false;
                sb.Append('"').Append(EscapeJsonString(g.Trim())).Append('"');
            }
            sb.Append("]}");

            return NyzroArchiver.Pack(inputsJson, outputNzoPath, sb.ToString(), control, onProgress);
        }

        public static string CreateDeltaPatch(
            string oldNzoPath,
            string newNzoPath,
            string outNyzdPath,
            string password = null,
            NyzroJobControl control = null,
            Action<string> onProgress = null
        )
        {
            string optionsJson = string.IsNullOrEmpty(password)
                ? null
                : "{\"password\":\"" + EscapeJsonString(password) + "\"}";
            return NyzroArchiver.CreateDeltaPatch(oldNzoPath, newNzoPath, outNyzdPath, optionsJson, control, onProgress);
        }

        public static string ApplyDeltaPatch(
            string oldNzoPath,
            string patchNyzdPath,
            string outNewNzoPath,
            string password = null,
            NyzroJobControl control = null,
            Action<string> onProgress = null
        )
        {
            string optionsJson = string.IsNullOrEmpty(password)
                ? null
                : "{\"password\":\"" + EscapeJsonString(password) + "\"}";
            return NyzroArchiver.ApplyDeltaPatch(oldNzoPath, patchNyzdPath, outNewNzoPath, optionsJson, control, onProgress);
        }

        private static string EscapeJsonString(string raw)
        {
            if (raw == null) return string.Empty;
            var sb = new StringBuilder(raw.Length + 8);
            foreach (char c in raw)
            {
                switch (c)
                {
                    case '\\': sb.Append("\\\\"); break;
                    case '"': sb.Append("\\\""); break;
                    case '\n': sb.Append("\\n"); break;
                    case '\r': sb.Append("\\r"); break;
                    case '\t': sb.Append("\\t"); break;
                    default: sb.Append(c); break;
                }
            }
            return sb.ToString();
        }

        private void EnsureNotDisposed()
        {
            if (_disposed) throw new ObjectDisposedException("NyzroVfsHost");
        }

        public void Dispose()
        {
            List<NyzroArchiveMount> toDispose;
            lock (_gate)
            {
                if (_disposed) return;
                _disposed = true;
                toDispose = new List<NyzroArchiveMount>(_mounts.Values);
                _mounts.Clear();
            }
            foreach (var mount in toDispose)
            {
                try { mount.Dispose(); } catch { }
            }
        }
    }

#if UNITY_2019_1_OR_NEWER
    /// <summary>
    /// Drop-in Unity MonoBehaviour mounting StreamingAssets .nzo bundles on Awake and unmounting on OnDestroy.
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class NyzroVfsManager : MonoBehaviour
    {
        [Header("Nyzro Zero-Disk VFS")]
        [Tooltip("Relative path inside Application.streamingAssetsPath (e.g. game_assets.nzo) or absolute path.")]
        public string defaultArchiveRelativePath = "game_assets.nzo";

        [Tooltip("Per-mount decoded stream cache budget in MiB.")]
        [Range(8, 1024)]
        public int streamCacheMb = 128;

        [Tooltip("Optional password if the .nzo payload/headers are AES-256-GCM encrypted.")]
        public string archivePassword = "";

        [Tooltip("Optional offline NYZLIC-1 license key. Leave empty during 30-day local evaluation.")]
        [TextArea(1, 3)]
        public string offlineLicenseKey = "";

        [Tooltip("Optional application identifier validated against app_id-bound NYZLIC-1 license keys.")]
        public string appId = "";

        public bool dontDestroyOnLoad = true;

        public static NyzroVfsManager Instance { get; private set; }
        public NyzroVfsHost Host { get; private set; }
        public const string DefaultMountKey = "default";

        private void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Destroy(gameObject);
                return;
            }
            Instance = this;
            if (dontDestroyOnLoad)
            {
                DontDestroyOnLoad(gameObject);
            }

            if (!string.IsNullOrEmpty(appId))
            {
                NyzroVfsHost.ConfigureAppId(appId.Trim());
            }

            if (!string.IsNullOrEmpty(offlineLicenseKey))
            {
                NyzroVfsHost.ConfigureLicense(offlineLicenseKey.Trim());
            }
            else
            {
                string envKey = Environment.GetEnvironmentVariable("NYZRO_SDK_LICENSE_KEY");
                if (!string.IsNullOrEmpty(envKey))
                {
                    NyzroVfsHost.ConfigureLicense(envKey.Trim());
                }
            }

            Host = new NyzroVfsHost();
            if (!string.IsNullOrEmpty(defaultArchiveRelativePath))
            {
                string fullPath = ResolveDefaultArchivePath();
                if (!string.IsNullOrEmpty(fullPath) && File.Exists(fullPath))
                {
                    if (mountAsynchronously)
                    {
                        StartCoroutine(MountDefaultArchiveCoroutine(fullPath));
                    }
                    else
                    {
                        MountResolvedPath(fullPath);
                    }
                }
                else
                {
#if UNITY_ANDROID && !UNITY_EDITOR
                    StartCoroutine(StageAndroidStreamingAssetAndMountCoroutine(defaultArchiveRelativePath));
#else
                    Debug.LogWarning("[Nyzro] StreamingAssets archive not found: " + (fullPath ?? defaultArchiveRelativePath));
#endif
                }
            }
        }

        [Tooltip("Mount default archive via background thread coroutine instead of blocking Awake().")]
        public bool mountAsynchronously = false;

        public bool IsDefaultMounted
        {
            get
            {
                if (Host == null) return false;
                try { return Host.GetMount(DefaultMountKey) != null; }
                catch { return false; }
            }
        }

        private string ResolveDefaultArchivePath()
        {
            if (Path.IsPathRooted(defaultArchiveRelativePath))
            {
                return defaultArchiveRelativePath;
            }
            string staged = Path.Combine(Application.persistentDataPath, defaultArchiveRelativePath);
#if UNITY_ANDROID && !UNITY_EDITOR
            if (IsAndroidStagedCurrent(staged))
            {
                return staged;
            }
            return string.Empty;
#else
            if (File.Exists(staged))
            {
                return staged;
            }
            return Path.Combine(Application.streamingAssetsPath, defaultArchiveRelativePath);
#endif
        }

        private void MountResolvedPath(string fullPath)
        {
            Host.MountArchive(
                DefaultMountKey,
                fullPath,
                string.IsNullOrEmpty(archivePassword) ? null : archivePassword,
                useGpu: false,
                cacheMb: (uint)Mathf.Max(8, streamCacheMb)
            );
        }

        private System.Collections.IEnumerator MountDefaultArchiveCoroutine(string fullPath)
        {
            System.Threading.Tasks.Task task = System.Threading.Tasks.Task.Run(() => MountResolvedPath(fullPath));
            while (!task.IsCompleted)
            {
                yield return null;
            }
            if (task.IsFaulted && task.Exception != null)
            {
                Debug.LogError("[Nyzro] Async VFS mount failed: " + task.Exception.GetBaseException().Message);
            }
        }

#if UNITY_ANDROID && !UNITY_EDITOR
        private static string AndroidVersionMarkerPath(string dstPath)
        {
            return dstPath + ".appver";
        }

        private static bool IsAndroidStagedCurrent(string dstPath)
        {
            if (!File.Exists(dstPath))
            {
                return false;
            }
            string marker = AndroidVersionMarkerPath(dstPath);
            if (!File.Exists(marker))
            {
                return false;
            }
            try
            {
                return string.Equals(
                    File.ReadAllText(marker).Trim(),
                    (Application.version ?? string.Empty).Trim(),
                    StringComparison.Ordinal
                );
            }
            catch
            {
                return false;
            }
        }

        private System.Collections.IEnumerator StageAndroidStreamingAssetAndMountCoroutine(string relPath)
        {
            string dstPath = Path.Combine(Application.persistentDataPath, relPath);
            if (!IsAndroidStagedCurrent(dstPath))
            {
                string srcUri = Application.streamingAssetsPath.TrimEnd('/') + "/" + relPath.TrimStart('/');
                using (var req = UnityEngine.Networking.UnityWebRequest.Get(srcUri))
                {
                    yield return req.SendWebRequest();
                    if (req.result != UnityEngine.Networking.UnityWebRequest.Result.Success)
                    {
                        Debug.LogWarning("[Nyzro] Android StreamingAssets copy failed (" + srcUri + "): " + req.error);
                        yield break;
                    }
                    byte[] payload = req.downloadHandler.data;
                    try
                    {
                        string root = Path.GetPathRoot(dstPath);
                        if (!string.IsNullOrEmpty(root))
                        {
                            var di = new DriveInfo(root);
                            if (di.AvailableFreeSpace < (long)payload.Length + (8L * 1024L * 1024L))
                            {
                                Debug.LogError("[Nyzro] Insufficient persistentDataPath disk space for " + relPath);
                                yield break;
                            }
                        }
                    }
                    catch { }
                    string parent = Path.GetDirectoryName(dstPath);
                    if (!string.IsNullOrEmpty(parent)) Directory.CreateDirectory(parent);
                    string tmp = dstPath + ".tmp";
                    File.WriteAllBytes(tmp, payload);
                    if (File.Exists(dstPath)) File.Delete(dstPath);
                    File.Move(tmp, dstPath);
                    File.WriteAllText(AndroidVersionMarkerPath(dstPath), Application.version ?? string.Empty);
                }
            }
            MountResolvedPath(dstPath);
        }
#endif

        public NyzroArchiveMount DefaultMount
        {
            get { return Host.GetMount(DefaultMountKey); }
        }

        public void SetResourceBudget(
            uint maxConcurrentDecodes = 0,
            uint maxThroughputMbPerSec = 0,
            bool allowGpu = false,
            bool throttleForegroundReads = false
        )
        {
            if (Host != null)
            {
                Host.SetAllMountsResourceBudget(maxConcurrentDecodes, maxThroughputMbPerSec, allowGpu, throttleForegroundReads);
            }
        }

        private void OnApplicationQuit()
        {
            CleanupAllMounts();
            try { NyzroLicense.ShutdownAll(); } catch { }
        }

        private void OnDestroy()
        {
            CleanupAllMounts();
            if (Instance == this)
            {
                Instance = null;
            }
        }

        private void CleanupAllMounts()
        {
            if (Host != null)
            {
                Host.Dispose();
                Host = null;
            }
        }
    }
#endif
}
