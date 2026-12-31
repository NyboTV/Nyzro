/*
 * Nyzro Unity Auto-Updater Component (Zero-Disk Game VFS & Delta Patch SDK)
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Contact & Commercial Licensing: info@nyeo.eu
 */

using System;
using System.Collections.Concurrent;
using System.Threading;
using UnityEngine;
using UnityEngine.Events;

namespace Nyeo.Nyzro
{
    [Serializable]
    public sealed class NyzroStringEvent : UnityEvent<string> { }

    /// <summary>
    /// Drop-in Unity MonoBehaviour for automatic .nyzd/.nzo updates:
    /// checks online JSON/HTTPS manifests (with optional Ed25519 signature verification),
    /// downloads resumable delta chains with live progress, or applies offline .nyzd patches.
    /// </summary>
    public sealed class NyzroAutoUpdater : MonoBehaviour
    {
        [Header("Update Manifest Settings")]
        public string manifestUrl = "https://example.com/updates/nyzro-manifest.json";
        public string currentVersion = "1.0.0";
        public string ed25519PublicKeyBase64 = "";
        public string targetArchivePath = "";
        public string defaultSeedRelativePath = "game_assets.nzo";
        public string vfsMountKey = NyzroVfsManager.DefaultMountKey;
        public string archivePassword = "";

        [Header("Lifecycle Events (Dispatched on Main Thread)")]
        public NyzroStringEvent onCheckCompleted = new NyzroStringEvent();
        public NyzroStringEvent onProgressJson = new NyzroStringEvent();
        public NyzroStringEvent onUpdateCompleted = new NyzroStringEvent();
        public NyzroStringEvent onUpdateFailed = new NyzroStringEvent();

        private readonly ConcurrentQueue<Action> _mainQueue = new ConcurrentQueue<Action>();
        private NyzroJobControl _activeControl;
        private volatile bool _isBusy;

        public bool IsBusy => _isBusy;

        private void Update()
        {
            while (_mainQueue.TryDequeue(out Action act))
            {
                act();
            }
        }

        private void OnDestroy()
        {
            Cancel();
        }

        public void Cancel()
        {
            if (_activeControl != null)
            {
                _activeControl.Cancel();
            }
        }

        public void SetPaused(bool paused)
        {
            if (_activeControl != null)
            {
                _activeControl.SetPaused(paused);
            }
        }

        public void CheckForUpdateAsync()
        {
            if (_isBusy) return;
            _isBusy = true;
            string src = manifestUrl;
            string ver = currentVersion;
            string pk = ed25519PublicKeyBase64;

            ThreadPool.QueueUserWorkItem(_ =>
            {
                try
                {
                    string opts = BuildCheckJson(src, ver, pk);
                    string planJson = NyzroUpdater.CheckJson(opts);
                    _mainQueue.Enqueue(() =>
                    {
                        _isBusy = false;
                        onCheckCompleted.Invoke(planJson);
                    });
                }
                catch (Exception ex)
                {
                    string err = ex.Message;
                    _mainQueue.Enqueue(() =>
                    {
                        _isBusy = false;
                        onUpdateFailed.Invoke(err);
                    });
                }
            });
        }

        public void ApplyUpdateAsync()
        {
            if (_isBusy) return;
            _isBusy = true;
            string src = manifestUrl;
            string ver = currentVersion;
            string target = ResolveTargetArchivePath();
            EnsureSeedArchiveCopied(target);
            string pk = ed25519PublicKeyBase64;
            string pwd = archivePassword;
            string mountKey = vfsMountKey;
            NyzroVfsManager mgr = NyzroVfsManager.Instance;
            int cacheMb = mgr != null ? Mathf.Max(8, mgr.streamCacheMb) : 128;
            bool wasMounted = false;
            if (mgr != null && mgr.Host != null && !string.IsNullOrEmpty(mountKey))
            {
                wasMounted = mgr.Host.Unmount(mountKey);
            }
            var ctrl = new NyzroJobControl();
            _activeControl = ctrl;

            ThreadPool.QueueUserWorkItem(_ =>
            {
                try
                {
                    string opts = BuildApplyJson(src, ver, target, pk, pwd);
                    string reportJson = NyzroUpdater.Apply(
                        opts,
                        ctrl,
                        evJson => _mainQueue.Enqueue(() => onProgressJson.Invoke(evJson))
                    );
                    _mainQueue.Enqueue(() =>
                    {
                        RemountIfNeeded(mgr, wasMounted, mountKey, target, pwd, cacheMb);
                        CleanupControl(ctrl);
                        _isBusy = false;
                        onUpdateCompleted.Invoke(reportJson);
                    });
                }
                catch (Exception ex)
                {
                    string err = ex.Message;
                    _mainQueue.Enqueue(() =>
                    {
                        RemountIfNeeded(mgr, wasMounted, mountKey, target, pwd, cacheMb);
                        CleanupControl(ctrl);
                        _isBusy = false;
                        onUpdateFailed.Invoke(err);
                    });
                }
            });
        }

        public void ApplyLocalPatchAsync(string patchFileOrDirPath)
        {
            if (_isBusy) return;
            _isBusy = true;
            string target = ResolveTargetArchivePath();
            EnsureSeedArchiveCopied(target);
            string pwd = archivePassword;
            string mountKey = vfsMountKey;
            NyzroVfsManager mgr = NyzroVfsManager.Instance;
            int cacheMb = mgr != null ? Mathf.Max(8, mgr.streamCacheMb) : 128;
            bool wasMounted = false;
            if (mgr != null && mgr.Host != null && !string.IsNullOrEmpty(mountKey))
            {
                wasMounted = mgr.Host.Unmount(mountKey);
            }
            var ctrl = new NyzroJobControl();
            _activeControl = ctrl;

            ThreadPool.QueueUserWorkItem(_ =>
            {
                try
                {
                    string opts = BuildLocalPatchJson(target, patchFileOrDirPath, pwd);
                    string reportJson = NyzroUpdater.ApplyLocalPatch(opts, ctrl);
                    _mainQueue.Enqueue(() =>
                    {
                        RemountIfNeeded(mgr, wasMounted, mountKey, target, pwd, cacheMb);
                        CleanupControl(ctrl);
                        _isBusy = false;
                        onUpdateCompleted.Invoke(reportJson);
                    });
                }
                catch (Exception ex)
                {
                    string err = ex.Message;
                    _mainQueue.Enqueue(() =>
                    {
                        RemountIfNeeded(mgr, wasMounted, mountKey, target, pwd, cacheMb);
                        CleanupControl(ctrl);
                        _isBusy = false;
                        onUpdateFailed.Invoke(err);
                    });
                }
            });
        }

        private string ResolveTargetArchivePath()
        {
            if (!string.IsNullOrWhiteSpace(targetArchivePath))
            {
                return targetArchivePath;
            }
            string rel = string.IsNullOrWhiteSpace(defaultSeedRelativePath)
                ? "game_assets.nzo"
                : defaultSeedRelativePath;
            return System.IO.Path.Combine(Application.persistentDataPath, rel);
        }

        private void EnsureSeedArchiveCopied(string persistentTarget)
        {
            if (System.IO.File.Exists(persistentTarget))
            {
                return;
            }
            string rel = string.IsNullOrWhiteSpace(defaultSeedRelativePath)
                ? "game_assets.nzo"
                : defaultSeedRelativePath;
            string seedPath = System.IO.Path.Combine(Application.streamingAssetsPath, rel);
            if (!System.IO.File.Exists(seedPath))
            {
                return;
            }
            string parent = System.IO.Path.GetDirectoryName(persistentTarget);
            if (!string.IsNullOrEmpty(parent))
            {
                System.IO.Directory.CreateDirectory(parent);
            }
            System.IO.File.Copy(seedPath, persistentTarget, overwrite: false);
        }

        private static void RemountIfNeeded(
            NyzroVfsManager mgr,
            bool wasMounted,
            string mountKey,
            string target,
            string pwd,
            int cacheMb
        )
        {
            if (!wasMounted || mgr == null || mgr.Host == null || string.IsNullOrEmpty(mountKey))
            {
                return;
            }
            if (!System.IO.File.Exists(target))
            {
                return;
            }
            try
            {
                mgr.Host.MountArchive(
                    mountKey,
                    target,
                    string.IsNullOrEmpty(pwd) ? null : pwd,
                    useGpu: false,
                    cacheMb: (uint)cacheMb
                );
            }
            catch (Exception ex)
            {
                Debug.LogError("[Nyzro] Failed to remount updated archive: " + ex.Message);
            }
        }

        private void CleanupControl(NyzroJobControl ctrl)
        {
            if (ReferenceEquals(_activeControl, ctrl))
            {
                _activeControl = null;
            }
            ctrl.Dispose();
        }

        private static string EscapeJson(string s)
        {
            if (s == null) return "";
            return s.Replace("\\", "\\\\").Replace("\"", "\\\"").Replace("\n", "\\n").Replace("\r", "\\r");
        }

        private static string BuildCheckJson(string src, string ver, string pk)
        {
            if (string.IsNullOrWhiteSpace(pk))
            {
                return string.Format(
                    "{{\"manifest_source\":\"{0}\",\"current_version\":\"{1}\"}}",
                    EscapeJson(src),
                    EscapeJson(ver)
                );
            }
            return string.Format(
                "{{\"manifest_source\":\"{0}\",\"current_version\":\"{1}\",\"public_key_b64\":\"{2}\"}}",
                EscapeJson(src),
                EscapeJson(ver),
                EscapeJson(pk)
            );
        }

        private static string BuildApplyJson(string src, string ver, string target, string pk, string pwd)
        {
            var sb = new System.Text.StringBuilder();
            sb.Append("{\"manifest_source\":\"").Append(EscapeJson(src))
              .Append("\",\"current_version\":\"").Append(EscapeJson(ver))
              .Append("\",\"target_archive\":\"").Append(EscapeJson(target)).Append('"');
            if (!string.IsNullOrWhiteSpace(pk))
            {
                sb.Append(",\"public_key_b64\":\"").Append(EscapeJson(pk)).Append('"');
            }
            if (!string.IsNullOrWhiteSpace(pwd))
            {
                sb.Append(",\"password\":\"").Append(EscapeJson(pwd)).Append('"');
            }
            sb.Append('}');
            return sb.ToString();
        }

        private static string BuildLocalPatchJson(string target, string patchPath, string pwd)
        {
            var sb = new System.Text.StringBuilder();
            sb.Append("{\"target_archive\":\"").Append(EscapeJson(target))
              .Append("\",\"patch_path\":\"").Append(EscapeJson(patchPath)).Append('"');
            if (!string.IsNullOrWhiteSpace(pwd))
            {
                sb.Append(",\"password\":\"").Append(EscapeJson(pwd)).Append('"');
            }
            sb.Append('}');
            return sb.ToString();
        }
    }
}
