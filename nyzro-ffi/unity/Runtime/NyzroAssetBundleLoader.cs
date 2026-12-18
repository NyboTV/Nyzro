/*
 * Nyzro Unity UPM Runtime — Streaming AssetBundle & Raw Asset Loader
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Contact & Commercial Licensing: info@nyeo.eu
 */

using System;
using System.IO;

#if UNITY_2019_1_OR_NEWER
using UnityEngine;
#endif

namespace Nyeo.Nyzro
{
    /// <summary>
    /// Tracks an open NyzroEntryStream bound to a streamed AssetBundle or asset reader.
    /// Dispose when unloading or once synchronous loading completes.
    /// </summary>
    public sealed class UnityBundleStreamHandle : IDisposable
    {
        public NyzroEntryStream Stream { get; private set; }
#if UNITY_2019_1_OR_NEWER
        public AssetBundle Bundle { get; private set; }
#endif
        private bool _disposed;

        internal UnityBundleStreamHandle(NyzroEntryStream stream)
        {
            if (stream == null) throw new ArgumentNullException("stream");
            Stream = stream;
        }

#if UNITY_2019_1_OR_NEWER
        internal void AttachBundle(AssetBundle bundle)
        {
            Bundle = bundle;
        }
#endif

        public void Dispose()
        {
            if (_disposed) return;
            _disposed = true;
#if UNITY_2019_1_OR_NEWER
            if (Bundle != null)
            {
                Bundle.Unload(false);
                Bundle = null;
            }
#endif
            if (Stream != null)
            {
                Stream.Dispose();
                Stream = null;
            }
        }
    }

    /// <summary>
    /// High-level loader for Unity AssetBundles and binary game assets directly from a mounted .nzo archive.
    /// Works synchronously, asynchronously, or via zero-copy byte reads in pure .NET and Unity.
    /// </summary>
    public static class NyzroAssetBundleLoader
    {
        public static byte[] LoadBytes(NyzroArchiveMount mount, string relPath)
        {
            if (mount == null) throw new ArgumentNullException("mount");
            return mount.Read(relPath);
        }

        public static byte[] ReadHeader(NyzroArchiveMount mount, string relPath, int byteCount)
        {
            if (mount == null) throw new ArgumentNullException("mount");
            return mount.ReadRange(relPath, 0, Math.Max(0, byteCount));
        }

        public static UnityBundleStreamHandle OpenManagedStream(
            NyzroArchiveMount mount,
            string relPath,
            int bufferSize = 65536
        )
        {
            if (mount == null) throw new ArgumentNullException("mount");
            NyzroEntryStream stream = mount.OpenStream(relPath, bufferSize);
            return new UnityBundleStreamHandle(stream);
        }

#if UNITY_2019_1_OR_NEWER
        /// <summary>
        /// Loads a Unity AssetBundle directly from an active NyzroArchiveMount with zero intermediate disk extraction.
        /// Remember to dispose the returned handle when finished with the bundle.
        /// </summary>
        public static UnityBundleStreamHandle LoadBundle(NyzroArchiveMount mount, string relPath)
        {
            if (mount == null) throw new ArgumentNullException("mount");
            NyzroEntryStream stream = mount.OpenStream(relPath);
            var handle = new UnityBundleStreamHandle(stream);
            try
            {
                AssetBundle bundle = AssetBundle.LoadFromStream(stream);
                if (bundle == null)
                {
                    throw new IOException("AssetBundle.LoadFromStream returned null for entry: " + relPath);
                }
                handle.AttachBundle(bundle);
                return handle;
            }
            catch
            {
                handle.Dispose();
                throw;
            }
        }

        /// <summary>
        /// Starts asynchronous loading of a Unity AssetBundle from a NyzroEntryStream.
        /// Caller must keep <paramref name="streamOut"/> alive for the lifetime of the streamed bundle
        /// (use <see cref="BindLoadedBundle"/> once the request completes).
        /// </summary>
        public static AssetBundleCreateRequest LoadBundleAsync(
            NyzroArchiveMount mount,
            string relPath,
            out NyzroEntryStream streamOut
        )
        {
            if (mount == null) throw new ArgumentNullException("mount");
            NyzroEntryStream stream = mount.OpenStream(relPath);
            try
            {
                AssetBundleCreateRequest req = AssetBundle.LoadFromStreamAsync(stream);
                if (req == null)
                {
                    throw new IOException("AssetBundle.LoadFromStreamAsync returned null for entry: " + relPath);
                }
                streamOut = stream;
                return req;
            }
            catch
            {
                stream.Dispose();
                throw;
            }
        }

        /// <summary>
        /// Binds an open <see cref="NyzroEntryStream"/> and its asynchronously loaded <see cref="AssetBundle"/>
        /// into a single disposable <see cref="UnityBundleStreamHandle"/>.
        /// </summary>
        public static UnityBundleStreamHandle BindLoadedBundle(NyzroEntryStream stream, AssetBundle bundle)
        {
            if (stream == null) throw new ArgumentNullException("stream");
            if (bundle == null)
            {
                stream.Dispose();
                throw new ArgumentNullException("bundle");
            }
            var handle = new UnityBundleStreamHandle(stream);
            handle.AttachBundle(bundle);
            return handle;
        }
#endif
    }
}
