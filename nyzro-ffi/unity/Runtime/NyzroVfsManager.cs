/*
 * Nyzro Unity UPM Runtime — Zero-Disk VFS Host & MonoBehaviour Manager
 * Copyright (c) 2026 NYEO Digital - Inh. Nico Eichhorn. All Rights Reserved.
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
            string inputsJson = "[\"" + EscapeJsonString(sourceDirectoryOrFile) + "\"]";
            string optionsJson =
                "{\"profile\":\"game-vfs\",\"use_gpu\":" + (useGpu ? "true" : "false") +
                ",\"verify_mode\":\"" + EscapeJsonString(verifyMode ?? "full") + "\"" +
                ",\"exclude_globs\":[\"*.meta\",\"*.nzo\"]}";
            return NyzroArchiver.Pack(inputsJson, outputNzoPath, optionsJson, control, onProgress);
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
            if (File.Exists(staged))
            {
                return staged;
            }
            return Path.Combine(Application.streamingAssetsPath, defaultArchiveRelativePath);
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
        private System.Collections.IEnumerator StageAndroidStreamingAssetAndMountCoroutine(string relPath)
        {
            string dstPath = Path.Combine(Application.persistentDataPath, relPath);
            if (!File.Exists(dstPath))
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
