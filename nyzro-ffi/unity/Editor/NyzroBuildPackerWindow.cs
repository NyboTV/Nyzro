/*
 * Nyzro Unity Editor — One-Click Game VFS Packer & Delta Patch Builder Window
 * Copyright (c) 2026 NYEO Digital - Inh. Nico Eichhorn. All Rights Reserved.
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
        private string _sourceFolder = "Assets/NyzroSourceAssets";
        private string _outputArchive = "Assets/StreamingAssets/game_assets.nzo";
        private string _oldArchivePath = "";
        private string _newArchivePath = "";
        private string _outDeltaPatchPath = "Builds/patch.nyzd";
        private string _statusMessage = "Ready. Supports 30-day free local evaluation without a license key.";

        private readonly object _jobLock = new object();
        private bool _isRunning;
        private string _jobLabel = "";
        private string _liveProgressText = "Starting...";
        private NyzroJobControl _activeControl;
        private string _pendingCompletionMessage;
        private bool _refreshAssetsOnDone;

        [MenuItem("Tools/Nyzro/Game VFS Packer & Delta Builder")]
        public static void ShowWindow()
        {
            GetWindow<NyzroBuildPackerWindow>("Nyzro Game VFS");
        }

        private void OnDisable()
        {
            EditorApplication.update -= PollBackgroundJob;
            CancelActiveJob();
        }

        private void OnGUI()
        {
            GUILayout.Label("1. Pack Game Assets -> StreamingAssets/.nzo (GameVfs)", EditorStyles.boldLabel);
            _sourceFolder = EditorGUILayout.TextField("Source Folder", _sourceFolder);
            _outputArchive = EditorGUILayout.TextField("Output .nzo Path", _outputArchive);

            GUI.enabled = !_isRunning;
            if (GUILayout.Button("Pack to .nzo (GameVfs Profile)"))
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
            GUI.enabled = true;

            if (_isRunning && GUILayout.Button("Cancel Active Job"))
            {
                CancelActiveJob();
            }

            EditorGUILayout.Space(12);
            EditorGUILayout.HelpBox(_statusMessage, MessageType.Info);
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

            LaunchBackgroundJob("Packing .nzo (GameVfs)", true, delegate(NyzroJobControl ctrl)
            {
                string reportJson = NyzroVfsHost.PackGameAssets(
                    absSrc,
                    absOut,
                    useGpu: false,
                    verifyMode: "full",
                    control: ctrl,
                    onProgress: UpdateLiveProgress
                );
                long packedBytes = File.Exists(absOut) ? new FileInfo(absOut).Length : 0;
                return string.Format(
                    "Packed {0:N2} MiB -> {1}\n{2}",
                    packedBytes / (1024.0 * 1024.0),
                    absOut,
                    reportJson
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

            LaunchBackgroundJob("Creating .nyzd Binary Delta Patch", false, delegate(NyzroJobControl ctrl)
            {
                string reportJson = NyzroVfsHost.CreateDeltaPatch(
                    absOld,
                    absNew,
                    absPatch,
                    password: null,
                    control: ctrl,
                    onProgress: UpdateLiveProgress
                );
                long patchBytes = File.Exists(absPatch) ? new FileInfo(absPatch).Length : 0;
                return string.Format(
                    "Created .nyzd delta patch ({0:N2} MiB): {1}\n{2}",
                    patchBytes / (1024.0 * 1024.0),
                    absPatch,
                    reportJson
                );
            });
        }

        private void UpdateLiveProgress(string jsonLine)
        {
            lock (_jobLock)
            {
                if (!string.IsNullOrEmpty(jsonLine))
                {
                    _liveProgressText = jsonLine;
                }
            }
        }

        private void LaunchBackgroundJob(string label, bool refreshAssets, Func<NyzroJobControl, string> work)
        {
            lock (_jobLock)
            {
                if (_isRunning) return;
                _isRunning = true;
                _jobLabel = label;
                _liveProgressText = "Running...";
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
            string doneMsg;
            bool shouldRefresh;

            lock (_jobLock)
            {
                running = _isRunning;
                label = _jobLabel;
                progressText = _liveProgressText;
                doneMsg = _pendingCompletionMessage;
                shouldRefresh = _refreshAssetsOnDone;
            }

            if (running)
            {
                bool cancelled = EditorUtility.DisplayCancelableProgressBar(label, progressText, 0.5f);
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
