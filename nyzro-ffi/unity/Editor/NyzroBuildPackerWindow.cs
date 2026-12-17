/*
 * Nyzro Unity Editor — One-Click Game VFS Packer & Delta Patch Builder Window
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Contact & Commercial Licensing: info@nyeo.eu
 */

#if UNITY_EDITOR
using System;
using System.IO;
using System.Threading;
using UnityEditor;
using UnityEngine;

namespace Nyeo.Nyzro.Editor
{
    public sealed class NyzroBuildPackerWindow : EditorWindow
    {
        private string _bundleOutputDir = "Assets/NyzroSourceAssets";
        private BuildTarget _bundleTarget = BuildTarget.StandaloneWindows64;
        private Vector2 _scrollPos;
        private string _sourceFolder = "Assets/NyzroSourceAssets";
        private string _outputArchive = "Assets/StreamingAssets/game_assets.nzo";
        private NyzroPackPreset _packPreset = NyzroPackPreset.Release;
        private bool _showAdvancedPack;
        private int _overrideLevel = 0;
        private int _solidBlockMb = 0;
        private bool _deterministicPack = true;
        private string _excludeGlobsText = "*.meta,*.nzo";
        private string _packPassword = "";
        private bool _encryptHeaders = false;
        private string _oldArchivePath = "";
        private string _newArchivePath = "";
        private string _outDeltaPatchPath = "Builds/patch.nyzd";
        private string _appId = "com.studio.mygame";
        private string _fromVersion = "1.0.0";
        private string _manifestVersion = "1.0.1";
        private string _manifestBaseUrl = "https://example.com/releases/";
        private string _manifestPrivateKey = "";
        private string _manifestOutPath = "Builds/nyzro-manifest.json";
        private string _statusMessage = "Ready. Supports 30-day free local evaluation without a license key.";

        private readonly object _jobLock = new object();
        private bool _isRunning;
        private string _jobLabel = "";
        private string _liveProgressText = "Starting...";
        private float _liveProgressRatio;
        private NyzroJobControl _activeControl;
        private string _pendingCompletionMessage;
        private bool _refreshAssetsOnDone;

        [MenuItem("Tools/Nyzro/Game VFS Packer & Delta Builder")]
        public static void ShowWindow()
        {
            GetWindow<NyzroBuildPackerWindow>("Nyzro Game VFS");
        }

        private void OnEnable()
        {
            _bundleTarget = EditorUserBuildSettings.activeBuildTarget;
        }

        private void OnDisable()
        {
            EditorApplication.update -= PollBackgroundJob;
            if (_isRunning)
            {
                EditorUtility.ClearProgressBar();
            }
            CancelActiveJob();
        }

        private void OnGUI()
        {
            _scrollPos = EditorGUILayout.BeginScrollView(_scrollPos);

            GUILayout.Label("0. (Optional) Build Uncompressed AssetBundles", EditorStyles.boldLabel);
            _bundleOutputDir = EditorGUILayout.TextField("Bundle Output Dir", _bundleOutputDir);
            _bundleTarget = (BuildTarget)EditorGUILayout.EnumPopup("Target Platform", _bundleTarget);

            GUI.enabled = !_isRunning;
            if (GUILayout.Button("Build Uncompressed AssetBundles (for .nzo)"))
            {
                BuildUncompressedBundles();
            }

            EditorGUILayout.Space(12);
            GUILayout.Label("1. Pack Game Assets -> StreamingAssets/.nzo (GameVfs)", EditorStyles.boldLabel);
            _sourceFolder = EditorGUILayout.TextField("Source Folder", _sourceFolder);
            _outputArchive = EditorGUILayout.TextField("Output .nzo Path", _outputArchive);
            _packPreset = (NyzroPackPreset)EditorGUILayout.EnumPopup("Pack Preset", _packPreset);

            _showAdvancedPack = EditorGUILayout.Foldout(_showAdvancedPack, "Advanced Pack Options", true);
            if (_showAdvancedPack)
            {
                EditorGUI.indentLevel++;
                _overrideLevel = EditorGUILayout.IntSlider("Level (0 = Preset Default)", _overrideLevel, 0, 22);
                _solidBlockMb = EditorGUILayout.IntSlider("Solid Block MiB (0 = 2 MiB)", _solidBlockMb, 0, 16);
                _deterministicPack = EditorGUILayout.Toggle("Deterministic Build", _deterministicPack);
                _excludeGlobsText = EditorGUILayout.TextField("Exclude Globs", _excludeGlobsText);
                _packPassword = EditorGUILayout.PasswordField("Optional AES-256 Password", _packPassword);
                if (!string.IsNullOrEmpty(_packPassword))
                {
                    _encryptHeaders = EditorGUILayout.Toggle("Encrypt Manifest Headers", _encryptHeaders);
                    EditorGUILayout.HelpBox(
                        "Note: Password encryption deters casual asset ripping, but the runtime decryption key ships inside your game build.",
                        MessageType.Info
                    );
                }
                else
                {
                    _encryptHeaders = false;
                }
                EditorGUI.indentLevel--;
            }

            if (GUILayout.Button("Pack to .nzo (" + _packPreset + " Preset)"))
            {
                StartPackJob();
            }

            EditorGUILayout.Space(12);
            GUILayout.Label("2. Build Binary Delta Patch (.nyzd)", EditorStyles.boldLabel);
            _oldArchivePath = EditorGUILayout.TextField("Old Build .nzo", _oldArchivePath);
            _newArchivePath = EditorGUILayout.TextField("New Build .nzo", _newArchivePath);
            _outDeltaPatchPath = EditorGUILayout.TextField("Output Patch .nyzd", _outDeltaPatchPath);

            if (GUILayout.Button("Create Binary Delta Patch (.nyzd)"))
            {
                StartCreatePatchJob();
            }

            EditorGUILayout.Space(12);
            GUILayout.Label("3. Auto-Updater Signed Manifest Builder", EditorStyles.boldLabel);
            _appId = EditorGUILayout.TextField("App ID", _appId);
            _fromVersion = EditorGUILayout.TextField("Base/From Version", _fromVersion);
            _manifestVersion = EditorGUILayout.TextField("Target Version", _manifestVersion);
            _manifestBaseUrl = EditorGUILayout.TextField("Base Download URL", _manifestBaseUrl);
            _manifestPrivateKey = EditorGUILayout.TextField("Ed25519 Private Key", _manifestPrivateKey);
            _manifestOutPath = EditorGUILayout.TextField("Output Manifest JSON", _manifestOutPath);

            EditorGUILayout.BeginHorizontal();
            if (GUILayout.Button("Generate Ed25519 Keypair"))
            {
                string kp = NyzroUpdater.KeygenJson();
                _statusMessage = "Generated Ed25519 keypair (save securely):\n" + kp;
            }
            if (GUILayout.Button("Build Signed Manifest JSON"))
            {
                BuildSignedManifest();
            }
            EditorGUILayout.EndHorizontal();

            GUI.enabled = true;

            if (_isRunning && GUILayout.Button("Cancel Active Job"))
            {
                CancelActiveJob();
            }

            EditorGUILayout.Space(12);
            EditorGUILayout.HelpBox(_statusMessage, MessageType.Info);
            EditorGUILayout.EndScrollView();
        }

        private void BuildUncompressedBundles()
        {
            string[] names = AssetDatabase.GetAllAssetBundleNames();
            if (names == null || names.Length == 0)
            {
                _statusMessage = "No AssetBundle labels assigned in project. Assign an AssetBundle name to your scene/asset prefabs in the Inspector footer first, then click again.";
                return;
            }

            string absDir = Path.GetFullPath(_bundleOutputDir);
            Directory.CreateDirectory(absDir);
            AssetBundleManifest manifest = BuildPipeline.BuildAssetBundles(
                absDir,
                BuildAssetBundleOptions.UncompressedAssetBundle | BuildAssetBundleOptions.StrictMode,
                _bundleTarget
            );
            if (manifest == null)
            {
                _statusMessage = "AssetBundle build failed or was cancelled. Check the Unity Console for details.";
                return;
            }

            _sourceFolder = _bundleOutputDir;
            long totalBytes = 0;
            int fileCount = 0;
            if (Directory.Exists(absDir))
            {
                foreach (string file in Directory.GetFiles(absDir, "*", SearchOption.AllDirectories))
                {
                    if (file.EndsWith(".meta", StringComparison.OrdinalIgnoreCase)) continue;
                    totalBytes += new FileInfo(file).Length;
                    fileCount++;
                }
            }
            AssetDatabase.Refresh();
            _statusMessage = string.Format(
                System.Globalization.CultureInfo.InvariantCulture,
                "Built {0} bundle artifact(s) ({1:N2} MiB uncompressed) into {2}. Step 1 Source Folder updated.",
                fileCount,
                totalBytes / (1024.0 * 1024.0),
                _bundleOutputDir
            );
        }

        private void CancelActiveJob()
        {
            lock (_jobLock)
            {
                if (_activeControl != null)
                {
                    _activeControl.Cancel();
                }
            }
        }

        private void StartPackJob()
        {
            string absSrc = Path.GetFullPath(_sourceFolder);
            string absOut = Path.GetFullPath(_outputArchive);
            string outDir = Path.GetDirectoryName(absOut);
            if (!string.IsNullOrEmpty(outDir))
            {
                Directory.CreateDirectory(outDir);
            }

            NyzroPackPreset chosenPreset = _packPreset;
            int chosenLevel = _overrideLevel;
            int chosenBlockMb = _solidBlockMb;
            bool chosenDeterministic = _deterministicPack;
            string[] chosenExcludes = (_excludeGlobsText ?? "*.meta,*.nzo")
                .Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries);
            for (int i = 0; i < chosenExcludes.Length; i++)
            {
                chosenExcludes[i] = chosenExcludes[i].Trim();
            }
            string chosenPassword = string.IsNullOrEmpty(_packPassword) ? null : _packPassword;
            bool chosenEncryptHeaders = !string.IsNullOrEmpty(chosenPassword) && _encryptHeaders;

            NyzroPackOptions packOpts = new NyzroPackOptions
            {
                Preset = chosenPreset,
                CompressionLevel = chosenLevel > 0 ? (int?)chosenLevel : null,
                SolidBlockMb = chosenBlockMb > 0 ? (int?)chosenBlockMb : null,
                UseGpu = false,
                VerifyMode = "full",
                Deterministic = chosenDeterministic,
                Password = chosenPassword,
                EncryptHeaders = chosenEncryptHeaders,
                ExcludeGlobs = chosenExcludes.Length > 0 ? chosenExcludes : new[] { "*.meta", "*.nzo" },
            };

            LaunchBackgroundJob("Packing .nzo (" + chosenPreset + ")", true, delegate(NyzroJobControl ctrl)
            {
                string reportJson = NyzroVfsHost.PackGameAssets(
                    absSrc,
                    absOut,
                    packOpts,
                    control: ctrl,
                    onProgress: UpdateLiveProgress
                );
                long packedBytes = File.Exists(absOut) ? new FileInfo(absOut).Length : 0;
                double origBytes = ExtractJsonDouble(reportJson, "total_original_bytes");
                double savedPct = ExtractJsonDouble(reportJson, "space_saved_percent");
                double elapsedMs = ExtractJsonDouble(reportJson, "elapsed_ms");
                double blocks = ExtractJsonDouble(reportJson, "blocks_written");
                if (origBytes > 0)
                {
                    return string.Format(
                        System.Globalization.CultureInfo.InvariantCulture,
                        "Packed {0:N2} MiB -> {1:N2} MiB ({2:F2}% saved, {3:F0} blocks) in {4:F2}s\nOutput: {5}",
                        origBytes / (1024.0 * 1024.0),
                        packedBytes / (1024.0 * 1024.0),
                        savedPct,
                        blocks,
                        elapsedMs / 1000.0,
                        absOut
                    );
                }
                return string.Format(
                    System.Globalization.CultureInfo.InvariantCulture,
                    "Packed {0:N2} MiB -> {1}",
                    packedBytes / (1024.0 * 1024.0),
                    absOut
                );
            });
        }

        private void StartCreatePatchJob()
        {
            string absOld = Path.GetFullPath(_oldArchivePath);
            string absNew = Path.GetFullPath(_newArchivePath);
            string absPatch = Path.GetFullPath(_outDeltaPatchPath);
            string outDir = Path.GetDirectoryName(absPatch);
            if (!string.IsNullOrEmpty(outDir))
            {
                Directory.CreateDirectory(outDir);
            }

            string chosenPassword = string.IsNullOrEmpty(_packPassword) ? null : _packPassword;
            LaunchBackgroundJob("Creating .nyzd Binary Delta Patch", false, delegate(NyzroJobControl ctrl)
            {
                string reportJson = NyzroVfsHost.CreateDeltaPatch(
                    absOld,
                    absNew,
                    absPatch,
                    password: chosenPassword,
                    control: ctrl,
                    onProgress: UpdateLiveProgress
                );
                long patchBytes = File.Exists(absPatch) ? new FileInfo(absPatch).Length : 0;
                double targetBytes = ExtractJsonDouble(reportJson, "total_target_bytes");
                double reusedBytes = ExtractJsonDouble(reportJson, "reused_bytes");
                double elapsedMs = ExtractJsonDouble(reportJson, "elapsed_ms");
                if (targetBytes > 0)
                {
                    double savedPct = 100.0 * (1.0 - (patchBytes / targetBytes));
                    return string.Format(
                        System.Globalization.CultureInfo.InvariantCulture,
                        "Created .nyzd delta patch: {0:N2} MiB ({1:F2}% smaller, {2:N2} MiB reused) in {3:F2}s\nOutput: {4}",
                        patchBytes / (1024.0 * 1024.0),
                        savedPct,
                        reusedBytes / (1024.0 * 1024.0),
                        elapsedMs / 1000.0,
                        absPatch
                    );
                }
                return string.Format(
                    System.Globalization.CultureInfo.InvariantCulture,
                    "Created .nyzd delta patch ({0:N2} MiB): {1}",
                    patchBytes / (1024.0 * 1024.0),
                    absPatch
                );
            });
        }

        private void BuildSignedManifest()
        {
            try
            {
                string fullFile = Path.GetFullPath(string.IsNullOrEmpty(_newArchivePath) ? _outputArchive : _newArchivePath);
                string baseUrl = _manifestBaseUrl.EndsWith("/") ? _manifestBaseUrl : (_manifestBaseUrl + "/");
                string fullUrl = baseUrl + Path.GetFileName(fullFile);
                string Esc(string v) => (v ?? "").Replace("\\", "\\\\").Replace("\"", "\\\"");
                string deltasPart = "[]";
                if (File.Exists(_outDeltaPatchPath))
                {
                    string patchFull = Path.GetFullPath(_outDeltaPatchPath);
                    deltasPart = string.Format(
                        "[{{\"from_version\":\"{0}\",\"to_version\":\"{1}\",\"url\":\"{2}\",\"file_path\":\"{3}\",\"target_file_path\":\"{4}\"}}]",
                        Esc(_fromVersion),
                        Esc(_manifestVersion),
                        Esc(baseUrl + Path.GetFileName(patchFull)),
                        Esc(patchFull),
                        Esc(fullFile)
                    );
                }
                string pkField = string.IsNullOrWhiteSpace(_manifestPrivateKey)
                    ? ""
                    : string.Format(",\"private_key_b64\":\"{0}\"", Esc(_manifestPrivateKey.Trim()));
                string req = string.Format(
                    "{{\"app_id\":\"{0}\",\"latest_version\":\"{1}\",\"full_archive\":{{\"url\":\"{2}\",\"file_path\":\"{3}\"}},\"deltas\":{4}{5}}}",
                    Esc(_appId),
                    Esc(_manifestVersion),
                    Esc(fullUrl),
                    Esc(fullFile),
                    deltasPart,
                    pkField
                );
                string manifestJson = NyzroUpdater.BuildManifestJson(req);
                string outAbs = Path.GetFullPath(_manifestOutPath);
                string outDir = Path.GetDirectoryName(outAbs);
                if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
                File.WriteAllText(outAbs, manifestJson);
                _statusMessage = "Manifest written to " + outAbs;
            }
            catch (Exception ex)
            {
                _statusMessage = "Manifest build failed: " + ex.Message;
            }
        }

        private void UpdateLiveProgress(string jsonLine)
        {
            if (string.IsNullOrEmpty(jsonLine)) return;

            string phase = ExtractJsonString(jsonLine, "phase");
            string item = ExtractJsonString(jsonLine, "current_item");
            double done = ExtractJsonDouble(jsonLine, "bytes_processed");
            double total = ExtractJsonDouble(jsonLine, "bytes_total");
            double pct = ExtractJsonDouble(jsonLine, "progress_percent");
            if (pct < 0) pct = ExtractJsonDouble(jsonLine, "percent");

            float ratio = 0f;
            if (pct >= 0)
            {
                ratio = Mathf.Clamp01((float)(pct / 100.0));
            }
            else if (total > 0 && done >= 0)
            {
                ratio = Mathf.Clamp01((float)(done / total));
            }

            string pctLabel = (ratio * 100f).ToString("F1", System.Globalization.CultureInfo.InvariantCulture) + "%";
            string shortItem = string.IsNullOrEmpty(item) ? string.Empty : Path.GetFileName(item.Replace('\\', '/'));
            string formatted = string.IsNullOrEmpty(phase) ? pctLabel : (phase + " · " + pctLabel);
            if (!string.IsNullOrEmpty(shortItem))
            {
                formatted += " · " + shortItem;
            }
            else if (total > 0 && done >= 0)
            {
                formatted += string.Format(
                    System.Globalization.CultureInfo.InvariantCulture,
                    " ({0:F1} / {1:F1} MiB)",
                    done / (1024.0 * 1024.0),
                    total / (1024.0 * 1024.0)
                );
            }

            lock (_jobLock)
            {
                _liveProgressRatio = ratio;
                _liveProgressText = formatted;
            }
        }

        private static string ExtractJsonString(string json, string key)
        {
            string marker = "\"" + key + "\":\"";
            int idx = json.IndexOf(marker, StringComparison.Ordinal);
            if (idx < 0) return string.Empty;
            int start = idx + marker.Length;
            int end = start;
            while (end < json.Length)
            {
                if (json[end] == '"')
                {
                    int slashCount = 0;
                    int p = end - 1;
                    while (p >= start && json[p] == '\\')
                    {
                        slashCount++;
                        p--;
                    }
                    if ((slashCount % 2) == 0)
                    {
                        break;
                    }
                }
                end++;
            }
            return end > start ? json.Substring(start, end - start).Replace("\\\\", "\\") : string.Empty;
        }

        private static double ExtractJsonDouble(string json, string key)
        {
            string marker = "\"" + key + "\":";
            int idx = json.IndexOf(marker, StringComparison.Ordinal);
            if (idx < 0) return -1.0;
            int start = idx + marker.Length;
            while (start < json.Length && char.IsWhiteSpace(json[start])) start++;
            int end = start;
            while (end < json.Length && (char.IsDigit(json[end]) || json[end] == '.' || json[end] == '-' || json[end] == 'e' || json[end] == 'E' || json[end] == '+'))
            {
                end++;
            }
            if (end <= start) return -1.0;
            double val;
            return double.TryParse(
                json.Substring(start, end - start),
                System.Globalization.NumberStyles.Float,
                System.Globalization.CultureInfo.InvariantCulture,
                out val
            ) ? val : -1.0;
        }

        private void LaunchBackgroundJob(string label, bool refreshAssets, Func<NyzroJobControl, string> work)
        {
            lock (_jobLock)
            {
                if (_isRunning) return;
                _isRunning = true;
                _jobLabel = label;
                _liveProgressText = "Starting...";
                _liveProgressRatio = 0f;
                _pendingCompletionMessage = null;
                _refreshAssetsOnDone = refreshAssets;
                _activeControl = new NyzroJobControl();
            }

            NyzroJobControl ctrl = _activeControl;
            EditorApplication.update += PollBackgroundJob;
            ThreadPool.QueueUserWorkItem(delegate(object _state)
            {
                string resultMsg;
                try
                {
                    resultMsg = work(ctrl);
                }
                catch (Exception ex)
                {
                    resultMsg = label + " failed: " + ex.Message;
                }
                lock (_jobLock)
                {
                    if (_activeControl != null)
                    {
                        _activeControl.Dispose();
                        _activeControl = null;
                    }
                    _pendingCompletionMessage = resultMsg;
                    _isRunning = false;
                }
            });
        }

        private void PollBackgroundJob()
        {
            bool running;
            string label;
            string progressText;
            float progressRatio;
            string doneMsg;
            bool shouldRefresh;

            lock (_jobLock)
            {
                running = _isRunning;
                label = _jobLabel;
                progressText = _liveProgressText;
                progressRatio = _liveProgressRatio;
                doneMsg = _pendingCompletionMessage;
                shouldRefresh = _refreshAssetsOnDone;
            }

            if (running)
            {
                bool cancelled = EditorUtility.DisplayCancelableProgressBar(label, progressText, Mathf.Clamp01(progressRatio));
                if (cancelled)
                {
                    CancelActiveJob();
                }
                Repaint();
                return;
            }

            EditorApplication.update -= PollBackgroundJob;
            EditorUtility.ClearProgressBar();
            if (doneMsg != null)
            {
                _statusMessage = doneMsg;
                if (shouldRefresh)
                {
                    AssetDatabase.Refresh();
                }
            }
            Repaint();
        }
    }
}
#endif
