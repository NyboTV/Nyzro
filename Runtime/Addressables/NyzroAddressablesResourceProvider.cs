/*
 * Nyzro Unity UPM Runtime — Unity Addressables IResourceProvider Integration
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Contact & Commercial Licensing: info@nyeo.eu
 *
 * Drop-in ResourceProviderBase adapter for Unity Addressables (com.unity.addressables >= 1.18.0).
 * Resolves `nyzro://<mountKey>/<entryPath>` locations directly from a mounted `.nzo` archive
 * with zero intermediate disk extraction.
 */

using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.IO;
using Nyeo.Nyzro;

#if UNITY_2019_1_OR_NEWER && NYZRO_UNITY_ADDRESSABLES
using UnityEngine;
using UnityEngine.ResourceManagement.ResourceLocations;
using UnityEngine.ResourceManagement.ResourceProviders;
#endif

namespace Nyeo.Nyzro.Addressables
{
    /// <summary>
    /// Parsed `nyzro://<mountKey>/<entryPath>` Addressables location.
    /// Usable in both Unity and standalone .NET unit tests.
    /// </summary>
    public readonly struct NyzroLocationUri
    {
        public const string SchemePrefix = "nyzro://";

        public string MountKey { get; }
        public string EntryPath { get; }

        public NyzroLocationUri(string mountKey, string entryPath)
        {
            MountKey = mountKey;
            EntryPath = entryPath;
        }

        public static bool TryParse(string internalId, out NyzroLocationUri parsed)
        {
            parsed = default;
            if (string.IsNullOrEmpty(internalId))
                return false;
            if (!internalId.StartsWith(SchemePrefix, StringComparison.OrdinalIgnoreCase))
                return false;

            string rest = internalId.Substring(SchemePrefix.Length).TrimStart('/', '\\');
            int slash = rest.IndexOfAny(new[] { '/', '\\' });
            if (slash <= 0 || slash >= rest.Length - 1)
                return false;

            string mountKey = rest.Substring(0, slash).Trim();
            string entryPath = rest.Substring(slash + 1).Replace('\\', '/').TrimStart('/');
            if (string.IsNullOrEmpty(mountKey) || string.IsNullOrEmpty(entryPath))
                return false;

            parsed = new NyzroLocationUri(mountKey, entryPath);
            return true;
        }
    }

    /// <summary>
    /// Thread-safe registry connecting mounted <see cref="NyzroArchiveMount"/> instances to
    /// <see cref="NyzroAddressablesResourceProvider"/>.
    /// </summary>
    public static class NyzroAddressablesRegistry
    {
        private static readonly object Gate = new object();
        private static readonly Dictionary<string, NyzroArchiveMount> Mounts =
            new Dictionary<string, NyzroArchiveMount>(StringComparer.OrdinalIgnoreCase);

        public static void RegisterMount(string mountKey, NyzroArchiveMount mount)
        {
            if (string.IsNullOrEmpty(mountKey))
                throw new ArgumentException("mountKey must not be empty", nameof(mountKey));
            if (mount == null)
                throw new ArgumentNullException(nameof(mount));
            lock (Gate)
            {
                Mounts[mountKey] = mount;
            }
        }

        public static bool UnregisterMount(string mountKey)
        {
            if (string.IsNullOrEmpty(mountKey))
                return false;
            lock (Gate)
            {
                return Mounts.Remove(mountKey);
            }
        }

        public static bool TryResolve(string internalId, out NyzroArchiveMount mount, out string entryPath)
        {
            mount = null;
            entryPath = null;
            if (!NyzroLocationUri.TryParse(internalId, out NyzroLocationUri uri))
                return false;

            lock (Gate)
            {
                if (Mounts.TryGetValue(uri.MountKey, out mount) && mount != null)
                {
                    entryPath = uri.EntryPath;
                    return true;
                }
            }
            return false;
        }

        public static byte[] ReadBytes(string internalId)
        {
            if (!TryResolve(internalId, out NyzroArchiveMount mount, out string entryPath))
                throw new FileNotFoundException("Nyzro Addressables location could not be resolved: " + internalId);
            return mount.Read(entryPath);
        }
    }

#if UNITY_2019_1_OR_NEWER && NYZRO_UNITY_ADDRESSABLES
    /// <summary>
    /// Unity Addressables <see cref="IAssetBundleResource"/> backed by a streaming <see cref="UnityBundleStreamHandle"/>.
    /// Disposes the underlying <see cref="NyzroEntryStream"/> automatically when Addressables releases the bundle.
    /// </summary>
    internal sealed class NyzroAssetBundleResource : IAssetBundleResource, IDisposable
    {
        private UnityBundleStreamHandle _handle;

        public NyzroAssetBundleResource(UnityBundleStreamHandle handle)
        {
            _handle = handle ?? throw new ArgumentNullException(nameof(handle));
        }

        public AssetBundle GetAssetBundle()
        {
            return _handle != null ? _handle.Bundle : null;
        }

        public void Dispose()
        {
            if (_handle != null)
            {
                _handle.Dispose();
                _handle = null;
            }
        }
    }

    /// <summary>
    /// Drop-in Unity Addressables <see cref="ResourceProviderBase"/> that streams AssetBundles,
    /// raw binary payloads (`byte[]`), and UTF-8 `TextAsset` data directly out of mounted `.nzo` archives
    /// via `nyzro://<mountKey>/<entryPath>` locations with zero disk extraction.
    /// </summary>
    [DisplayName("Nyzro VFS Resource Provider")]
    public class NyzroAddressablesResourceProvider : ResourceProviderBase
    {
        private static readonly object DirectBundlesGate = new object();
        private static readonly Dictionary<int, UnityBundleStreamHandle> DirectBundleStreams =
            new Dictionary<int, UnityBundleStreamHandle>();

        public override bool CanProvide(Type t, IResourceLocation location)
        {
            if (location == null || !NyzroLocationUri.TryParse(location.InternalId, out _))
                return false;

            return t == typeof(IAssetBundleResource)
                || t == typeof(AssetBundle)
                || t == typeof(byte[])
                || t == typeof(string)
                || t == typeof(TextAsset);
        }

        public override void Provide(ProvideHandle provideHandle)
        {
            string internalId = provideHandle.Location != null ? provideHandle.Location.InternalId : null;
            if (!NyzroAddressablesRegistry.TryResolve(internalId, out NyzroArchiveMount mount, out string entryPath))
            {
                provideHandle.Complete<object>(
                    null,
                    false,
                    new FileNotFoundException("Nyzro mount not registered for Addressables location: " + internalId)
                );
                return;
            }

            try
            {
                Type requested = provideHandle.Type;
                if (requested == typeof(IAssetBundleResource) || requested == typeof(AssetBundle))
                {
                    ProvideBundleAsync(provideHandle, mount, entryPath, requested == typeof(AssetBundle));
                    return;
                }

                byte[] raw = mount.Read(entryPath);
                if (requested == typeof(byte[]))
                {
                    provideHandle.Complete(raw, true, null);
                }
                else if (requested == typeof(string))
                {
                    provideHandle.Complete(System.Text.Encoding.UTF8.GetString(raw), true, null);
                }
                else if (requested == typeof(TextAsset))
                {
                    provideHandle.Complete(new TextAsset(System.Text.Encoding.UTF8.GetString(raw)), true, null);
                }
                else
                {
                    provideHandle.Complete<object>(
                        null,
                        false,
                        new NotSupportedException("Unsupported Nyzro Addressables resource type: " + requested.FullName)
                    );
                }
            }
            catch (Exception ex)
            {
                provideHandle.Complete<object>(null, false, ex);
            }
        }

        private static void ProvideBundleAsync(
            ProvideHandle provideHandle,
            NyzroArchiveMount mount,
            string entryPath,
            bool completeAsRawBundle
        )
        {
            NyzroEntryStream stream;
            AssetBundleCreateRequest req = NyzroAssetBundleLoader.LoadBundleAsync(mount, entryPath, out stream);
            int finished = 0;

            void CompleteOnce()
            {
                if (System.Threading.Interlocked.Exchange(ref finished, 1) != 0)
                    return;

                try
                {
                    AssetBundle bundle = req.assetBundle;
                    if (bundle == null)
                    {
                        stream.Dispose();
                        provideHandle.Complete<object>(
                            null,
                            false,
                            new IOException("AssetBundle.LoadFromStreamAsync produced null bundle for entry: " + entryPath)
                        );
                        return;
                    }

                    UnityBundleStreamHandle handle = NyzroAssetBundleLoader.BindLoadedBundle(stream, bundle);
                    if (completeAsRawBundle)
                    {
                        lock (DirectBundlesGate)
                        {
                            DirectBundleStreams[bundle.GetInstanceID()] = handle;
                        }
                        provideHandle.Complete(bundle, true, null);
                    }
                    else
                    {
                        var resource = new NyzroAssetBundleResource(handle);
                        provideHandle.Complete<IAssetBundleResource>(resource, true, null);
                    }
                }
                catch (Exception ex)
                {
                    stream.Dispose();
                    provideHandle.Complete<object>(null, false, ex);
                }
            }

            provideHandle.SetProgressCallback(() => req.isDone ? 1.0f : req.progress);
            provideHandle.SetWaitForCompletionCallback(() =>
            {
                // Accessing req.assetBundle forces Unity to finish the stream load synchronously when requested.
                var _ = req.assetBundle;
                CompleteOnce();
                return true;
            });

            if (req.isDone)
            {
                CompleteOnce();
            }
            else
            {
                req.completed += _ => CompleteOnce();
            }
        }

        public override void Release(IResourceLocation location, object asset)
        {
            if (asset is NyzroAssetBundleResource bundleRes)
            {
                bundleRes.Dispose();
            }
            else if (asset is AssetBundle bundle)
            {
                UnityBundleStreamHandle tracked = null;
                int id = bundle.GetInstanceID();
                lock (DirectBundlesGate)
                {
                    if (DirectBundleStreams.TryGetValue(id, out tracked))
                    {
                        DirectBundleStreams.Remove(id);
                    }
                }
                if (tracked != null)
                {
                    tracked.Dispose();
                }
                else
                {
                    bundle.Unload(false);
                }
            }
            base.Release(location, asset);
        }
    }
#endif
}
