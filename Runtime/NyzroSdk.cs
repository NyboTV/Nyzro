/*
 * Nyzro Developer & Game Engine SDK — C# / .NET P/Invoke & Stream Wrapper (Unity / Godot .NET)
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Licensor: NYEO Digital - Inh. Nico Eichhorn, Umlaenderwiek links 61, 26871 Papenburg, Germany
 * Contact & Commercial Licensing: info@nyeo.eu
 *
 * PROPRIETARY COMMERCIAL SDK LICENSE (see LICENSE_SDK_COMMERCIAL.md):
 * Free strictly for local developer evaluation and prototyping ONLY (zero redistribution).
 * Shipping, bundling, or running nyzro_sdk.dll / libnyzro_sdk.so in any video game, commercial
 * application, AI/ML production pipeline, or enterprise server requires a paid Nyzro Commercial SDK License.
 */

using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32.SafeHandles;

namespace Nyeo.Nyzro
{
    public enum NyzroProfile : uint
    {
        TurboGpu = 0,
        Smart = 1,
        Ultra = 2,
        GameVfs = 3
    }

    public enum NyzroErrorCode
    {
        Ok = 0,
        InvalidArg = -1,
        InvalidHandle = -2,
        Busy = -3,
        BufferTooSmall = -4,
        NotANyzroArchive = -10,
        UnsupportedArchiveFlags = -11,
        ArchiveTruncated = -12,
        ManifestCorrupt = -13,
        PasswordRequired = -14,
        AuthenticationFailed = -15,
        BlockChecksumMismatch = -16,
        FecInsufficientParity = -17,
        PathTraversalBlocked = -18,
        SymlinkEscapeBlocked = -19,
        ZipBombDetected = -20,
        DuplicateEntryPath = -21,
        TargetExists = -22,
        OperationCancelled = -23,
        EntryNotFound = -24,
        ToolNotFound = -25,
        ArchiveCorrupt = -26,
        InternalPanic = -99
    }

    public sealed class NyzroException : Exception
    {
        public int ErrorCode { get; private set; }
        public string DetailJson { get; private set; }

        public NyzroException(int errorCode, string detailJson, string message)
            : base(message)
        {
            ErrorCode = errorCode;
            DetailJson = detailJson ?? string.Empty;
        }
    }

    internal sealed class NyzroArchiveSafeHandle : SafeHandleZeroOrMinusOneIsInvalid
    {
        private NyzroArchiveSafeHandle() : base(true) { }

        protected override bool ReleaseHandle()
        {
            NativeMethods.nyzro_unmount_archive(handle);
            return true;
        }
    }

    internal sealed class NyzroJobControlSafeHandle : SafeHandleZeroOrMinusOneIsInvalid
    {
        internal NyzroJobControlSafeHandle() : base(true) { }

        internal void SetRawHandle(IntPtr ptr)
        {
            SetHandle(ptr);
        }

        protected override bool ReleaseHandle()
        {
            NativeMethods.nyzro_job_control_destroy(handle);
            return true;
        }
    }

    [StructLayout(LayoutKind.Sequential)]
    public struct NyzroVfsStats
    {
        public uint StructSize;
        public uint ActiveDecodes;
        public ulong CacheHits;
        public ulong CacheMisses;
        public ulong BytesReadTotal;
        public ulong BytesDecodedCold;
        public ulong PrefetchQueued;
        public ulong PrefetchCompleted;
        public ulong PrefetchDropped;
        public uint MaxConcurrentDecodes;
        public uint MaxThroughputMbPerSec;
        public uint AllowGpu;
        public uint OversizedSolidBlockWarning;
    }

    internal sealed class NyzroVfsReaderSafeHandle : SafeHandleZeroOrMinusOneIsInvalid
    {
        private NyzroVfsReaderSafeHandle() : base(true) { }

        protected override bool ReleaseHandle()
        {
            NativeMethods.nyzro_vfs_reader_close(handle);
            return true;
        }
    }

    internal sealed class NyzroMountStackSafeHandle : SafeHandleZeroOrMinusOneIsInvalid
    {
        private NyzroMountStackSafeHandle() : base(true) { }

        protected override bool ReleaseHandle()
        {
            NativeMethods.nyzro_stack_destroy(handle);
            return true;
        }
    }

    internal static class NativeMethods
    {
#if (UNITY_IOS || UNITY_TVOS || UNITY_VISIONOS || __IOS__) && !UNITY_EDITOR
        private const string DllName = "__Internal";
#else
        private const string DllName = "nyzro_sdk";
#endif

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        internal delegate void NativeProgressCallback(IntPtr eventJsonPtr, IntPtr userData);

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        internal delegate void NativeLogCallback(uint level, IntPtr messagePtr, IntPtr userData);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern IntPtr nyzro_sdk_version();

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern IntPtr nyzro_last_error();

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_sdk_set_license_key(byte[] keyUtf8);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_sdk_set_app_id(byte[] appIdUtf8);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_sdk_set_debug(uint enabled, byte[] logFilePathUtf8);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_allocator_stats_json(IntPtr outBuf, UIntPtr outCap);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_sdk_license_status_json(IntPtr outBuf, UIntPtr outCap);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_detect_gpu_json(IntPtr outBuf, UIntPtr outCap);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern void nyzro_free_buffer(IntPtr ptr, UIntPtr len);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_compress_buffer(
            byte[] nameHintUtf8,
            IntPtr srcPtr,
            UIntPtr srcLen,
            uint profileCode,
            uint useGpu,
            out IntPtr outPtr,
            out UIntPtr outLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_decompress_buffer(
            IntPtr srcPtr,
            UIntPtr srcLen,
            uint useGpu,
            out IntPtr outPtr,
            out UIntPtr outLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_profile_buffer_json(
            byte[] nameHintUtf8,
            IntPtr srcPtr,
            UIntPtr srcLen,
            uint useGpu,
            out IntPtr outPtr,
            out UIntPtr outLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_pack_path(
            byte[] inputPathUtf8,
            byte[] outputNyzUtf8,
            uint profileCode,
            uint useGpu
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_unpack_path(
            byte[] archiveNyzUtf8,
            byte[] outputDirUtf8,
            uint useGpu
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_verify_path(
            byte[] archiveNyzUtf8,
            uint useGpu
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_inspect_json(
            byte[] archiveNyzUtf8,
            byte[] passwordUtf8,
            out IntPtr outPtr,
            out UIntPtr outLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern IntPtr nyzro_job_control_create();

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern void nyzro_job_control_cancel(NyzroJobControlSafeHandle ctrl);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern void nyzro_job_control_set_paused(NyzroJobControlSafeHandle ctrl, uint paused);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern void nyzro_job_control_set_resources(
            NyzroJobControlSafeHandle ctrl,
            uint windowMb,
            ulong maxRamMb,
            uint threads,
            uint highPriority
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern void nyzro_job_control_destroy(IntPtr ctrl);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_pack_controlled(
            byte[] inputsJsonArrayUtf8,
            byte[] outputNyzUtf8,
            byte[] optionsJsonUtf8,
            IntPtr ctrl,
            NativeProgressCallback callback,
            IntPtr userData,
            out IntPtr outReportJsonPtr,
            out UIntPtr outReportJsonLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_unpack_controlled(
            byte[] archiveNyzUtf8,
            byte[] outputDirUtf8,
            byte[] optionsJsonUtf8,
            IntPtr ctrl,
            NativeProgressCallback callback,
            IntPtr userData,
            out IntPtr outReportJsonPtr,
            out UIntPtr outReportJsonLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_verify_controlled(
            byte[] archiveNyzUtf8,
            uint repair,
            byte[] passwordUtf8,
            uint useGpu,
            IntPtr ctrl,
            NativeProgressCallback callback,
            IntPtr userData,
            out IntPtr outReportJsonPtr,
            out UIntPtr outReportJsonLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_convert_controlled(
            byte[] sourceArchiveUtf8,
            byte[] outputNyzUtf8,
            byte[] optionsJsonUtf8,
            IntPtr ctrl,
            NativeProgressCallback callback,
            IntPtr userData,
            out IntPtr outReportJsonPtr,
            out UIntPtr outReportJsonLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_create_delta_patch_controlled(
            byte[] oldNyzUtf8,
            byte[] newNyzUtf8,
            byte[] patchOutNyzdUtf8,
            byte[] optionsJsonUtf8,
            IntPtr ctrl,
            NativeProgressCallback callback,
            IntPtr userData,
            out IntPtr outReportJsonPtr,
            out UIntPtr outReportJsonLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_apply_delta_patch_controlled(
            byte[] oldNyzUtf8,
            byte[] patchNyzdUtf8,
            byte[] outputNewNyzUtf8,
            byte[] optionsJsonUtf8,
            IntPtr ctrl,
            NativeProgressCallback callback,
            IntPtr userData,
            out IntPtr outReportJsonPtr,
            out UIntPtr outReportJsonLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_mount_archive(
            byte[] archiveNyzUtf8,
            byte[] passwordUtf8,
            uint useGpu,
            uint cacheMb,
            out NyzroArchiveSafeHandle outHandle
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_mount_archive_url(
            byte[] urlUtf8,
            byte[] passwordUtf8,
            uint cacheMb,
            out NyzroArchiveSafeHandle outHandle
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_mount_archive_async_nvme(
            byte[] archiveNyzUtf8,
            byte[] passwordUtf8,
            uint useGpu,
            uint cacheMb,
            out NyzroArchiveSafeHandle outHandle
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_start_load_order_recording(
            NyzroArchiveSafeHandle handle
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_stop_load_order_recording(
            NyzroArchiveSafeHandle handle
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_export_load_order_file(
            NyzroArchiveSafeHandle handle,
            byte[] dstPathUtf8,
            out UIntPtr outCount
        );

        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        internal delegate void NativeAsyncReadCallback(int status, UIntPtr bytesRead, IntPtr userData);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_read_range_async(
            NyzroArchiveSafeHandle handle,
            byte[] relPathUtf8,
            ulong offset,
            UIntPtr length,
            NativeAsyncReadCallback onComplete,
            IntPtr userData,
            out IntPtr outAsyncHandle
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_read_entry_async(
            NyzroArchiveSafeHandle handle,
            byte[] relPathUtf8,
            NativeAsyncReadCallback onComplete,
            IntPtr userData,
            out IntPtr outAsyncHandle
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_async_poll(IntPtr asyncHandle);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_async_wait(
            IntPtr asyncHandle,
            out IntPtr outPtr,
            out UIntPtr outLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_async_cancel(IntPtr asyncHandle);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern void nyzro_vfs_async_free(IntPtr asyncHandle);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern void nyzro_unmount_archive(IntPtr handle);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_entry_count(
            NyzroArchiveSafeHandle handle,
            out UIntPtr outCount
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_entry_path_at(
            NyzroArchiveSafeHandle handle,
            UIntPtr index,
            IntPtr outBuf,
            UIntPtr outCap
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_list_dir_json(
            NyzroArchiveSafeHandle handle,
            byte[] dirPrefixUtf8,
            out IntPtr outPtr,
            out UIntPtr outLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_entry_info_json(
            NyzroArchiveSafeHandle handle,
            byte[] relPathUtf8,
            out IntPtr outPtr,
            out UIntPtr outLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_get_entry_size(
            NyzroArchiveSafeHandle handle,
            byte[] relPathUtf8,
            out ulong outSize
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_read_entry(
            NyzroArchiveSafeHandle handle,
            byte[] relPathUtf8,
            IntPtr callerDstBuf,
            UIntPtr dstCap,
            out UIntPtr outWritten
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_read_range(
            NyzroArchiveSafeHandle handle,
            byte[] relPathUtf8,
            ulong offset,
            UIntPtr length,
            IntPtr callerDstBuf,
            UIntPtr dstCap,
            out UIntPtr outWritten
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_set_budget(
            NyzroArchiveSafeHandle handle,
            uint maxConcurrentDecodes,
            uint maxThroughputMbPerSec,
            uint allowGpu
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_get_budget(
            NyzroArchiveSafeHandle handle,
            out uint outMaxConcurrentDecodes,
            out uint outMaxThroughputMbPerSec,
            out uint outAllowGpu
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_prefetch_json(
            NyzroArchiveSafeHandle handle,
            byte[] pathsJsonArrayUtf8,
            out UIntPtr outQueued
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_stats_json(
            NyzroArchiveSafeHandle handle,
            out IntPtr outPtr,
            out UIntPtr outLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_set_log_callback(NativeLogCallback cb, IntPtr userData);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_unmount_archive_ex(IntPtr handle, uint timeoutMs);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_shutdown_all();

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_set_budget_ex(
            NyzroArchiveSafeHandle handle,
            uint maxConcurrentDecodes,
            uint maxThroughputMbPerSec,
            uint allowGpu,
            uint throttleForegroundReads
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_get_budget_ex(
            NyzroArchiveSafeHandle handle,
            out uint outMaxConcurrentDecodes,
            out uint outMaxThroughputMbPerSec,
            out uint outAllowGpu,
            out uint outThrottleForegroundReads
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_get_stats(
            NyzroArchiveSafeHandle handle,
            ref NyzroVfsStats outStats
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_warmup_gpu(
            NyzroArchiveSafeHandle handle,
            out uint outReady
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_prefetch_clear(NyzroArchiveSafeHandle handle);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_set_verify_on_read(
            NyzroArchiveSafeHandle handle,
            uint enabled
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_open_reader(
            NyzroArchiveSafeHandle handle,
            byte[] relPathUtf8,
            out NyzroVfsReaderSafeHandle outReader,
            out ulong outTotalSize
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_vfs_reader_read(
            NyzroVfsReaderSafeHandle reader,
            IntPtr dst,
            UIntPtr dstCap,
            out UIntPtr outRead
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern void nyzro_vfs_reader_close(IntPtr reader);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_updater_keygen_json(
            out IntPtr outPtr,
            out UIntPtr outLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_updater_build_manifest_json(
            byte[] requestJson,
            out IntPtr outPtr,
            out UIntPtr outLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_updater_check_json(
            byte[] optionsJson,
            out IntPtr outPtr,
            out UIntPtr outLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_updater_apply(
            byte[] optionsJson,
            IntPtr ctrl,
            NativeProgressCallback cb,
            IntPtr userData,
            out IntPtr outReportPtr,
            out UIntPtr outReportLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_updater_apply_local_patch(
            byte[] optionsJson,
            IntPtr ctrl,
            out IntPtr outReportPtr,
            out UIntPtr outReportLen
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_stack_create(out NyzroMountStackSafeHandle outStack);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern void nyzro_stack_destroy(IntPtr stack);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_stack_add_mount(
            NyzroMountStackSafeHandle stack,
            byte[] mountKeyUtf8,
            byte[] archiveNzoUtf8,
            byte[] passwordUtf8,
            int priority,
            uint useGpu,
            uint cacheMb
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_stack_add_directory(
            NyzroMountStackSafeHandle stack,
            byte[] mountKeyUtf8,
            byte[] dirPathUtf8,
            int priority
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_stack_remove_mount(
            NyzroMountStackSafeHandle stack,
            byte[] mountKeyUtf8
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_stack_contains(
            NyzroMountStackSafeHandle stack,
            byte[] relPathUtf8,
            out uint outExists
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_stack_get_entry_size(
            NyzroMountStackSafeHandle stack,
            byte[] relPathUtf8,
            out ulong outSize
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_stack_read_entry(
            NyzroMountStackSafeHandle stack,
            byte[] relPathUtf8,
            IntPtr callerDstBuf,
            UIntPtr dstCap,
            out UIntPtr outWritten
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_stack_read_range(
            NyzroMountStackSafeHandle stack,
            byte[] relPathUtf8,
            ulong offset,
            UIntPtr length,
            IntPtr callerDstBuf,
            UIntPtr dstCap,
            out UIntPtr outWritten
        );

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        internal static extern int nyzro_stack_list_dir_json(
            NyzroMountStackSafeHandle stack,
            byte[] dirPrefixUtf8,
            out IntPtr outPtr,
            out UIntPtr outLen
        );
    }

    internal static class Utf8Native
    {
        internal static byte[] ToNullTerminatedUtf8(string value)
        {
            if (value == null)
            {
                return null;
            }
            int byteCount = Encoding.UTF8.GetByteCount(value);
            byte[] buf = new byte[byteCount + 1];
            Encoding.UTF8.GetBytes(value, 0, value.Length, buf, 0);
            buf[byteCount] = 0;
            return buf;
        }

        internal static string PtrToUtf8String(IntPtr ptr)
        {
            if (ptr == IntPtr.Zero)
            {
                return string.Empty;
            }
            int len = 0;
            while (Marshal.ReadByte(ptr, len) != 0)
            {
                len++;
            }
            if (len == 0)
            {
                return string.Empty;
            }
            byte[] buf = new byte[len];
            Marshal.Copy(ptr, buf, 0, len);
            return Encoding.UTF8.GetString(buf);
        }

        internal static string ConsumeAllocatedUtf8(IntPtr ptr, UIntPtr len)
        {
            if (ptr == IntPtr.Zero)
            {
                return string.Empty;
            }
            try
            {
                ulong ulen = len.ToUInt64();
                if (ulen == 0)
                {
                    return string.Empty;
                }
                int ilen = checked((int)ulen);
                byte[] buf = new byte[ilen];
                Marshal.Copy(ptr, buf, 0, ilen);
                return Encoding.UTF8.GetString(buf);
            }
            finally
            {
                NativeMethods.nyzro_free_buffer(ptr, len);
            }
        }

        internal static byte[] ConsumeAllocatedBytes(IntPtr ptr, UIntPtr len)
        {
            if (ptr == IntPtr.Zero)
            {
                return Array.Empty<byte>();
            }
            try
            {
                ulong ulen = len.ToUInt64();
                if (ulen == 0)
                {
                    return Array.Empty<byte>();
                }
                int ilen = checked((int)ulen);
                byte[] buf = new byte[ilen];
                Marshal.Copy(ptr, buf, 0, ilen);
                return buf;
            }
            finally
            {
                NativeMethods.nyzro_free_buffer(ptr, len);
            }
        }

        internal static NyzroException BuildException(int rc, string context)
        {
            string detail = PtrToUtf8String(NativeMethods.nyzro_last_error());
            string msg = string.IsNullOrEmpty(detail)
                ? string.Format("{0} (code {1})", context, rc)
                : string.Format("{0} (code {1}): {2}", context, rc, detail);
            return new NyzroException(rc, detail, msg);
        }

        internal static string ReadProbeString(Func<IntPtr, UIntPtr, int> probeFn, string context)
        {
            int needed = probeFn(IntPtr.Zero, UIntPtr.Zero);
            if (needed < 0)
            {
                throw BuildException(needed, context);
            }
            if (needed == 0)
            {
                return string.Empty;
            }
            byte[] buf = new byte[needed + 1];
            GCHandle pin = GCHandle.Alloc(buf, GCHandleType.Pinned);
            try
            {
                int written = probeFn(pin.AddrOfPinnedObject(), new UIntPtr((uint)buf.Length));
                if (written < 0)
                {
                    throw BuildException(written, context);
                }
                return Encoding.UTF8.GetString(buf, 0, written);
            }
            finally
            {
                pin.Free();
            }
        }

        internal sealed class ProgressCallbackScope : IDisposable
        {
            private readonly GCHandle _gcHandle;
            internal readonly NativeMethods.NativeProgressCallback Callback;
            internal readonly IntPtr UserData;

            internal ProgressCallbackScope(Action<string> onProgress)
            {
                if (onProgress == null)
                {
                    Callback = null;
                    UserData = IntPtr.Zero;
                    return;
                }
                _gcHandle = GCHandle.Alloc(onProgress);
                Callback = NativeProgressTrampolinePtr;
                UserData = GCHandle.ToIntPtr(_gcHandle);
            }

            public void Dispose()
            {
                if (_gcHandle.IsAllocated)
                {
                    _gcHandle.Free();
                }
            }
        }

        private static readonly NativeMethods.NativeProgressCallback NativeProgressTrampolinePtr =
            new NativeMethods.NativeProgressCallback(NativeProgressTrampoline);

        private static readonly NativeMethods.NativeLogCallback NativeLogTrampolinePtr =
            new NativeMethods.NativeLogCallback(NativeLogTrampoline);

        private static Action<uint, string> _managedLogHandler;
        private static readonly object _logLock = new object();

#if UNITY_2019_1_OR_NEWER
        [AOT.MonoPInvokeCallback(typeof(NativeMethods.NativeProgressCallback))]
#endif
        private static void NativeProgressTrampoline(IntPtr eventJsonPtr, IntPtr userData)
        {
            if (eventJsonPtr == IntPtr.Zero || userData == IntPtr.Zero)
            {
                return;
            }
            try
            {
                GCHandle handle = GCHandle.FromIntPtr(userData);
                Action<string> cb = handle.Target as Action<string>;
                if (cb != null)
                {
                    cb(PtrToUtf8String(eventJsonPtr));
                }
            }
            catch
            {
                // Never propagate managed exceptions back across native FFI boundary
            }
        }

#if UNITY_2019_1_OR_NEWER
        [AOT.MonoPInvokeCallback(typeof(NativeMethods.NativeLogCallback))]
#endif
        private static void NativeLogTrampoline(uint level, IntPtr messagePtr, IntPtr userData)
        {
            if (messagePtr == IntPtr.Zero) return;
            try
            {
                Action<uint, string> cb;
                lock (_logLock) { cb = _managedLogHandler; }
                if (cb != null)
                {
                    cb(level, PtrToUtf8String(messagePtr));
                }
            }
            catch
            {
            }
        }

        internal static void SetLogCallback(Action<uint, string> onLog)
        {
            lock (_logLock)
            {
                _managedLogHandler = onLog;
                int rc = NativeMethods.nyzro_set_log_callback(onLog != null ? NativeLogTrampolinePtr : null, IntPtr.Zero);
                if (rc != 0)
                {
                    throw BuildException(rc, "nyzro_set_log_callback failed");
                }
            }
        }
    }

    public static class NyzroLicense
    {
        public static void SetLogCallback(Action<uint, string> onLog)
        {
            Utf8Native.SetLogCallback(onLog);
        }

        public static void ShutdownAll()
        {
            int rc = NativeMethods.nyzro_shutdown_all();
            if (rc != 0 && rc != (int)NyzroErrorCode.Busy)
            {
                throw Utf8Native.BuildException(rc, "nyzro_shutdown_all failed");
            }
        }
        public static string SdkVersion()
        {
            return Utf8Native.PtrToUtf8String(NativeMethods.nyzro_sdk_version());
        }

        public static void SetLicenseKey(string key)
        {
            int rc = NativeMethods.nyzro_sdk_set_license_key(
                string.IsNullOrEmpty(key) ? null : Utf8Native.ToNullTerminatedUtf8(key)
            );
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_sdk_set_license_key failed");
            }
        }

        public static void ClearLicenseKey()
        {
            SetLicenseKey(null);
        }

        public static void SetAppId(string appId)
        {
            int rc = NativeMethods.nyzro_sdk_set_app_id(
                string.IsNullOrEmpty(appId) ? null : Utf8Native.ToNullTerminatedUtf8(appId)
            );
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_sdk_set_app_id failed");
            }
        }

        public static void ClearAppId()
        {
            SetAppId(null);
        }

        /// <summary>
        /// Enable or disable SDK diagnostics logging (redacts license keys and home paths).
        /// </summary>
        public static void SetDebug(bool enabled, string logFilePath = null)
        {
            int rc = NativeMethods.nyzro_sdk_set_debug(
                enabled ? 1u : 0u,
                string.IsNullOrEmpty(logFilePath) ? null : Utf8Native.ToNullTerminatedUtf8(logFilePath)
            );
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_sdk_set_debug failed");
            }
        }

        /// <summary>
        /// Returns JSON telemetry for the active memory allocator (custom vs system, call counts, live bytes).
        /// </summary>
        public static string GetAllocatorStatsJson()
        {
            return Utf8Native.ReadProbeString(
                (ptr, cap) => NativeMethods.nyzro_allocator_stats_json(ptr, cap),
                "nyzro_allocator_stats_json failed"
            );
        }

        public static string StatusJson()
        {
            return Utf8Native.ReadProbeString(
                (ptr, cap) => NativeMethods.nyzro_sdk_license_status_json(ptr, cap),
                "nyzro_sdk_license_status_json failed"
            );
        }
    }

    public sealed class NyzroJobControl : IDisposable
    {
        private NyzroJobControlSafeHandle _handle;
        private bool _disposed;

        public NyzroJobControl()
        {
            IntPtr raw = NativeMethods.nyzro_job_control_create();
            if (raw == IntPtr.Zero)
            {
                throw new NyzroException((int)NyzroErrorCode.InternalPanic, string.Empty, "nyzro_job_control_create returned NULL");
            }
            _handle = new NyzroJobControlSafeHandle();
            _handle.SetRawHandle(raw);
        }

        internal IntPtr DangerousHandlePtr
        {
            get
            {
                EnsureOpen();
                return _handle.DangerousGetHandle();
            }
        }

        public void Cancel()
        {
            EnsureOpen();
            NativeMethods.nyzro_job_control_cancel(_handle);
        }

        public void SetPaused(bool paused)
        {
            EnsureOpen();
            NativeMethods.nyzro_job_control_set_paused(_handle, paused ? 1u : 0u);
        }

        public void SetResources(uint windowMb, ulong maxRamMb, uint threads, bool highPriority)
        {
            EnsureOpen();
            NativeMethods.nyzro_job_control_set_resources(_handle, windowMb, maxRamMb, threads, highPriority ? 1u : 0u);
        }

        private void EnsureOpen()
        {
            if (_disposed || _handle == null || _handle.IsInvalid || _handle.IsClosed)
            {
                throw new ObjectDisposedException("NyzroJobControl");
            }
        }

        public void Dispose()
        {
            if (!_disposed)
            {
                _disposed = true;
                if (_handle != null && !_handle.IsInvalid)
                {
                    _handle.Dispose();
                }
            }
        }
    }

    public static class NyzroBufferCodec
    {
        public static string DetectGpuJson()
        {
            return Utf8Native.ReadProbeString(
                (ptr, cap) => NativeMethods.nyzro_detect_gpu_json(ptr, cap),
                "nyzro_detect_gpu_json failed"
            );
        }

        public static byte[] Compress(
            byte[] data,
            string nameHint = "buffer.bin",
            NyzroProfile profile = NyzroProfile.Ultra,
            bool useGpu = true
        )
        {
            if (data == null)
            {
                throw new ArgumentNullException("data");
            }
            IntPtr outPtr;
            UIntPtr outLen;
            GCHandle pin = data.Length > 0 ? GCHandle.Alloc(data, GCHandleType.Pinned) : default(GCHandle);
            try
            {
                IntPtr srcPtr = data.Length > 0 ? pin.AddrOfPinnedObject() : IntPtr.Zero;
                int rc = NativeMethods.nyzro_compress_buffer(
                    string.IsNullOrEmpty(nameHint) ? null : Utf8Native.ToNullTerminatedUtf8(nameHint),
                    srcPtr,
                    new UIntPtr((uint)data.Length),
                    (uint)profile,
                    useGpu ? 1u : 0u,
                    out outPtr,
                    out outLen
                );
                if (rc != 0)
                {
                    if (outPtr != IntPtr.Zero)
                    {
                        NativeMethods.nyzro_free_buffer(outPtr, outLen);
                    }
                    throw Utf8Native.BuildException(rc, "nyzro_compress_buffer failed");
                }
                return Utf8Native.ConsumeAllocatedBytes(outPtr, outLen);
            }
            finally
            {
                if (pin.IsAllocated)
                {
                    pin.Free();
                }
            }
        }

        public static byte[] Decompress(byte[] compressed, bool useGpu = true)
        {
            if (compressed == null)
            {
                throw new ArgumentNullException("compressed");
            }
            IntPtr outPtr;
            UIntPtr outLen;
            GCHandle pin = compressed.Length > 0 ? GCHandle.Alloc(compressed, GCHandleType.Pinned) : default(GCHandle);
            try
            {
                IntPtr srcPtr = compressed.Length > 0 ? pin.AddrOfPinnedObject() : IntPtr.Zero;
                int rc = NativeMethods.nyzro_decompress_buffer(
                    srcPtr,
                    new UIntPtr((uint)compressed.Length),
                    useGpu ? 1u : 0u,
                    out outPtr,
                    out outLen
                );
                if (rc != 0)
                {
                    if (outPtr != IntPtr.Zero)
                    {
                        NativeMethods.nyzro_free_buffer(outPtr, outLen);
                    }
                    throw Utf8Native.BuildException(rc, "nyzro_decompress_buffer failed");
                }
                return Utf8Native.ConsumeAllocatedBytes(outPtr, outLen);
            }
            finally
            {
                if (pin.IsAllocated)
                {
                    pin.Free();
                }
            }
        }

        public static string ProfileJson(byte[] data, string nameHint = null, bool useGpu = true)
        {
            if (data == null)
            {
                throw new ArgumentNullException("data");
            }
            IntPtr outPtr;
            UIntPtr outLen;
            GCHandle pin = data.Length > 0 ? GCHandle.Alloc(data, GCHandleType.Pinned) : default(GCHandle);
            try
            {
                IntPtr srcPtr = data.Length > 0 ? pin.AddrOfPinnedObject() : IntPtr.Zero;
                int rc = NativeMethods.nyzro_profile_buffer_json(
                    string.IsNullOrEmpty(nameHint) ? null : Utf8Native.ToNullTerminatedUtf8(nameHint),
                    srcPtr,
                    new UIntPtr((uint)data.Length),
                    useGpu ? 1u : 0u,
                    out outPtr,
                    out outLen
                );
                if (rc != 0)
                {
                    if (outPtr != IntPtr.Zero)
                    {
                        NativeMethods.nyzro_free_buffer(outPtr, outLen);
                    }
                    throw Utf8Native.BuildException(rc, "nyzro_profile_buffer_json failed");
                }
                return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
            }
            finally
            {
                if (pin.IsAllocated)
                {
                    pin.Free();
                }
            }
        }
    }

    public static class NyzroArchiver
    {
        public static string Pack(
            string inputsJsonArray,
            string outputNzo,
            string optionsJson = null,
            NyzroJobControl control = null,
            Action<string> onProgress = null
        )
        {
            if (string.IsNullOrEmpty(inputsJsonArray) || string.IsNullOrEmpty(outputNzo))
            {
                throw new ArgumentException("inputsJsonArray and outputNzo must be non-empty");
            }
            using (Utf8Native.ProgressCallbackScope progress = new Utf8Native.ProgressCallbackScope(onProgress))
            {
                IntPtr outPtr;
                UIntPtr outLen;
                int rc;
                try
                {
                    rc = NativeMethods.nyzro_pack_controlled(
                        Utf8Native.ToNullTerminatedUtf8(inputsJsonArray),
                        Utf8Native.ToNullTerminatedUtf8(outputNzo),
                        string.IsNullOrEmpty(optionsJson) ? null : Utf8Native.ToNullTerminatedUtf8(optionsJson),
                        control == null ? IntPtr.Zero : control.DangerousHandlePtr,
                        progress.Callback,
                        progress.UserData,
                        out outPtr,
                        out outLen
                    );
                }
                finally
                {
                    if (control != null) GC.KeepAlive(control);
                }
                if (rc != 0)
                {
                    if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                    throw Utf8Native.BuildException(rc, "nyzro_pack_controlled failed");
                }
                return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
            }
        }

        public static string Unpack(
            string archiveNzo,
            string outputDir,
            string optionsJson = null,
            NyzroJobControl control = null,
            Action<string> onProgress = null
        )
        {
            if (string.IsNullOrEmpty(archiveNzo) || string.IsNullOrEmpty(outputDir))
            {
                throw new ArgumentException("archiveNzo and outputDir must be non-empty");
            }
            using (Utf8Native.ProgressCallbackScope progress = new Utf8Native.ProgressCallbackScope(onProgress))
            {
                IntPtr outPtr;
                UIntPtr outLen;
                int rc;
                try
                {
                    rc = NativeMethods.nyzro_unpack_controlled(
                        Utf8Native.ToNullTerminatedUtf8(archiveNzo),
                        Utf8Native.ToNullTerminatedUtf8(outputDir),
                        string.IsNullOrEmpty(optionsJson) ? null : Utf8Native.ToNullTerminatedUtf8(optionsJson),
                        control == null ? IntPtr.Zero : control.DangerousHandlePtr,
                        progress.Callback,
                        progress.UserData,
                        out outPtr,
                        out outLen
                    );
                }
                finally
                {
                    if (control != null) GC.KeepAlive(control);
                }
                if (rc != 0)
                {
                    if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                    throw Utf8Native.BuildException(rc, "nyzro_unpack_controlled failed");
                }
                return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
            }
        }

        public static string Verify(
            string archiveNzo,
            bool repair = false,
            string password = null,
            bool useGpu = true,
            NyzroJobControl control = null,
            Action<string> onProgress = null
        )
        {
            if (string.IsNullOrEmpty(archiveNzo))
            {
                throw new ArgumentException("archiveNzo must be non-empty");
            }
            using (Utf8Native.ProgressCallbackScope progress = new Utf8Native.ProgressCallbackScope(onProgress))
            {
                IntPtr outPtr;
                UIntPtr outLen;
                int rc;
                try
                {
                    rc = NativeMethods.nyzro_verify_controlled(
                        Utf8Native.ToNullTerminatedUtf8(archiveNzo),
                        repair ? 1u : 0u,
                        string.IsNullOrEmpty(password) ? null : Utf8Native.ToNullTerminatedUtf8(password),
                        useGpu ? 1u : 0u,
                        control == null ? IntPtr.Zero : control.DangerousHandlePtr,
                        progress.Callback,
                        progress.UserData,
                        out outPtr,
                        out outLen
                    );
                }
                finally
                {
                    if (control != null) GC.KeepAlive(control);
                }
                if (rc != 0)
                {
                    if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                    throw Utf8Native.BuildException(rc, "nyzro_verify_controlled failed");
                }
                return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
            }
        }

        public static string InspectJson(string archiveNzo, string password = null)
        {
            if (string.IsNullOrEmpty(archiveNzo))
            {
                throw new ArgumentException("archiveNzo must be non-empty");
            }
            IntPtr outPtr;
            UIntPtr outLen;
            int rc = NativeMethods.nyzro_inspect_json(
                Utf8Native.ToNullTerminatedUtf8(archiveNzo),
                string.IsNullOrEmpty(password) ? null : Utf8Native.ToNullTerminatedUtf8(password),
                out outPtr,
                out outLen
            );
            if (rc != 0)
            {
                if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                throw Utf8Native.BuildException(rc, "nyzro_inspect_json failed");
            }
            return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
        }

        public static string ConvertToNzo(
            string sourceArchive,
            string outputNzo,
            string optionsJson = null,
            NyzroJobControl control = null,
            Action<string> onProgress = null
        )
        {
            if (string.IsNullOrEmpty(sourceArchive) || string.IsNullOrEmpty(outputNzo))
            {
                throw new ArgumentException("sourceArchive and outputNzo must be non-empty");
            }
            using (Utf8Native.ProgressCallbackScope progress = new Utf8Native.ProgressCallbackScope(onProgress))
            {
                IntPtr outPtr;
                UIntPtr outLen;
                int rc;
                try
                {
                    rc = NativeMethods.nyzro_convert_controlled(
                        Utf8Native.ToNullTerminatedUtf8(sourceArchive),
                        Utf8Native.ToNullTerminatedUtf8(outputNzo),
                        string.IsNullOrEmpty(optionsJson) ? null : Utf8Native.ToNullTerminatedUtf8(optionsJson),
                        control == null ? IntPtr.Zero : control.DangerousHandlePtr,
                        progress.Callback,
                        progress.UserData,
                        out outPtr,
                        out outLen
                    );
                }
                finally
                {
                    if (control != null) GC.KeepAlive(control);
                }
                if (rc != 0)
                {
                    if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                    throw Utf8Native.BuildException(rc, "nyzro_convert_controlled failed");
                }
                return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
            }
        }

        [Obsolete("Use ConvertToNzo instead.")]
        public static string ConvertToNyz(
            string sourceArchive,
            string outputNzo,
            string optionsJson = null,
            NyzroJobControl control = null,
            Action<string> onProgress = null
        )
        {
            return ConvertToNzo(sourceArchive, outputNzo, optionsJson, control, onProgress);
        }

        public static string CreateDeltaPatch(
            string oldNzo,
            string newNzo,
            string patchOutNyzd,
            string optionsJson = null,
            NyzroJobControl control = null,
            Action<string> onProgress = null
        )
        {
            if (string.IsNullOrEmpty(oldNzo) || string.IsNullOrEmpty(newNzo) || string.IsNullOrEmpty(patchOutNyzd))
            {
                throw new ArgumentException("oldNzo, newNzo, and patchOutNyzd must be non-empty");
            }
            using (Utf8Native.ProgressCallbackScope progress = new Utf8Native.ProgressCallbackScope(onProgress))
            {
                IntPtr outPtr;
                UIntPtr outLen;
                int rc;
                try
                {
                    rc = NativeMethods.nyzro_create_delta_patch_controlled(
                        Utf8Native.ToNullTerminatedUtf8(oldNzo),
                        Utf8Native.ToNullTerminatedUtf8(newNzo),
                        Utf8Native.ToNullTerminatedUtf8(patchOutNyzd),
                        string.IsNullOrEmpty(optionsJson) ? null : Utf8Native.ToNullTerminatedUtf8(optionsJson),
                        control == null ? IntPtr.Zero : control.DangerousHandlePtr,
                        progress.Callback,
                        progress.UserData,
                        out outPtr,
                        out outLen
                    );
                }
                finally
                {
                    if (control != null) GC.KeepAlive(control);
                }
                if (rc != 0)
                {
                    if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                    throw Utf8Native.BuildException(rc, "nyzro_create_delta_patch_controlled failed");
                }
                return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
            }
        }

        public static string ApplyDeltaPatch(
            string oldNzo,
            string patchNyzd,
            string outputNewNzo,
            string optionsJson = null,
            NyzroJobControl control = null,
            Action<string> onProgress = null
        )
        {
            if (string.IsNullOrEmpty(oldNzo) || string.IsNullOrEmpty(patchNyzd) || string.IsNullOrEmpty(outputNewNzo))
            {
                throw new ArgumentException("oldNzo, patchNyzd, and outputNewNzo must be non-empty");
            }
            using (Utf8Native.ProgressCallbackScope progress = new Utf8Native.ProgressCallbackScope(onProgress))
            {
                IntPtr outPtr;
                UIntPtr outLen;
                int rc;
                try
                {
                    rc = NativeMethods.nyzro_apply_delta_patch_controlled(
                        Utf8Native.ToNullTerminatedUtf8(oldNzo),
                        Utf8Native.ToNullTerminatedUtf8(patchNyzd),
                        Utf8Native.ToNullTerminatedUtf8(outputNewNzo),
                        string.IsNullOrEmpty(optionsJson) ? null : Utf8Native.ToNullTerminatedUtf8(optionsJson),
                        control == null ? IntPtr.Zero : control.DangerousHandlePtr,
                        progress.Callback,
                        progress.UserData,
                        out outPtr,
                        out outLen
                    );
                }
                finally
                {
                    if (control != null) GC.KeepAlive(control);
                }
                if (rc != 0)
                {
                    if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                    throw Utf8Native.BuildException(rc, "nyzro_apply_delta_patch_controlled failed");
                }
                return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
            }
        }
    }

    /// <summary>
    /// Universal auto-updater client: Ed25519 manifest keygen/builder, online check/planning
    /// (delta, multi-hop delta chain, or full fallback), resumable download + SHA-256/rollback-safe apply,
    /// and offline .nyzd drop-in patching.
    /// </summary>
    public static class NyzroUpdater
    {
        public static string KeygenJson()
        {
            IntPtr outPtr;
            UIntPtr outLen;
            int rc = NativeMethods.nyzro_updater_keygen_json(out outPtr, out outLen);
            if (rc != 0)
            {
                if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                throw Utf8Native.BuildException(rc, "nyzro_updater_keygen_json failed");
            }
            return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
        }

        public static string BuildManifestJson(string requestJson)
        {
            if (string.IsNullOrEmpty(requestJson))
            {
                throw new ArgumentException("requestJson must be non-empty", "requestJson");
            }
            IntPtr outPtr;
            UIntPtr outLen;
            int rc = NativeMethods.nyzro_updater_build_manifest_json(
                Utf8Native.ToNullTerminatedUtf8(requestJson),
                out outPtr,
                out outLen
            );
            if (rc != 0)
            {
                if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                throw Utf8Native.BuildException(rc, "nyzro_updater_build_manifest_json failed");
            }
            return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
        }

        public static string CheckJson(string optionsJson)
        {
            if (string.IsNullOrEmpty(optionsJson))
            {
                throw new ArgumentException("optionsJson must be non-empty", "optionsJson");
            }
            IntPtr outPtr;
            UIntPtr outLen;
            int rc = NativeMethods.nyzro_updater_check_json(
                Utf8Native.ToNullTerminatedUtf8(optionsJson),
                out outPtr,
                out outLen
            );
            if (rc != 0)
            {
                if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                throw Utf8Native.BuildException(rc, "nyzro_updater_check_json failed");
            }
            return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
        }

        public static string Apply(
            string optionsJson,
            NyzroJobControl control = null,
            Action<string> onProgress = null
        )
        {
            if (string.IsNullOrEmpty(optionsJson))
            {
                throw new ArgumentException("optionsJson must be non-empty", "optionsJson");
            }
            using (Utf8Native.ProgressCallbackScope progress = new Utf8Native.ProgressCallbackScope(onProgress))
            {
                IntPtr outPtr;
                UIntPtr outLen;
                int rc;
                try
                {
                    rc = NativeMethods.nyzro_updater_apply(
                        Utf8Native.ToNullTerminatedUtf8(optionsJson),
                        control == null ? IntPtr.Zero : control.DangerousHandlePtr,
                        progress.Callback,
                        progress.UserData,
                        out outPtr,
                        out outLen
                    );
                }
                finally
                {
                    if (control != null) GC.KeepAlive(control);
                }
                if (rc != 0)
                {
                    if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                    throw Utf8Native.BuildException(rc, "nyzro_updater_apply failed");
                }
                return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
            }
        }

        public static string ApplyLocalPatch(string optionsJson, NyzroJobControl control = null)
        {
            if (string.IsNullOrEmpty(optionsJson))
            {
                throw new ArgumentException("optionsJson must be non-empty", "optionsJson");
            }
            IntPtr outPtr;
            UIntPtr outLen;
            int rc;
            try
            {
                rc = NativeMethods.nyzro_updater_apply_local_patch(
                    Utf8Native.ToNullTerminatedUtf8(optionsJson),
                    control == null ? IntPtr.Zero : control.DangerousHandlePtr,
                    out outPtr,
                    out outLen
                );
            }
            finally
            {
                if (control != null) GC.KeepAlive(control);
            }
            if (rc != 0)
            {
                if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                throw Utf8Native.BuildException(rc, "nyzro_updater_apply_local_patch failed");
            }
            return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
        }
    }

    /// <summary>
    /// Seekable read-only System.IO.Stream backed by nyzro_vfs_read_range with a configurable read-ahead buffer.
    /// Ideal for Unity AssetBundle.LoadFromStream, Audio/Video streaming, and Godot .NET FileAccess wrappers.
    /// </summary>
    public sealed class NyzroEntryStream : Stream
    {
        private readonly NyzroArchiveMount _mount;
        private readonly string _relPath;
        private readonly long _length;
        private readonly byte[] _buffer;
        private long _position;
        private long _bufStart;
        private int _bufValid;
        private bool _disposed;

        internal NyzroEntryStream(NyzroArchiveMount mount, string relPath, int bufferSize = 65536)
        {
            if (mount == null) throw new ArgumentNullException("mount");
            if (string.IsNullOrEmpty(relPath)) throw new ArgumentException("relPath must be non-empty", "relPath");
            if (bufferSize <= 0) throw new ArgumentOutOfRangeException("bufferSize");

            _mount = mount;
            _relPath = relPath;
            ulong rawLen = mount.GetEntrySize(relPath);
            if (rawLen > (ulong)long.MaxValue)
            {
                throw new NyzroException((int)NyzroErrorCode.ZipBombDetected, string.Empty, "Entry size exceeds Int64.MaxValue");
            }
            _length = (long)rawLen;
            _buffer = new byte[bufferSize];
            _position = 0;
            _bufStart = 0;
            _bufValid = 0;
        }

        public override bool CanRead { get { return !_disposed; } }
        public override bool CanSeek { get { return !_disposed; } }
        public override bool CanWrite { get { return false; } }
        public override long Length
        {
            get
            {
                EnsureNotDisposed();
                return _length;
            }
        }

        public override long Position
        {
            get
            {
                EnsureNotDisposed();
                return _position;
            }
            set
            {
                Seek(value, SeekOrigin.Begin);
            }
        }

        public override void Flush() { }

        public override long Seek(long offset, SeekOrigin origin)
        {
            EnsureNotDisposed();
            long target;
            switch (origin)
            {
                case SeekOrigin.Begin:
                    target = offset;
                    break;
                case SeekOrigin.Current:
                    target = _position + offset;
                    break;
                case SeekOrigin.End:
                    target = _length + offset;
                    break;
                default:
                    throw new ArgumentOutOfRangeException("origin");
            }
            if (target < 0)
            {
                throw new IOException("Attempted to seek before start of NyzroEntryStream");
            }
            _position = target;
            return _position;
        }

        public override int Read(byte[] buffer, int offset, int count)
        {
            EnsureNotDisposed();
            if (buffer == null) throw new ArgumentNullException("buffer");
            if (offset < 0 || count < 0 || count > buffer.Length - offset)
            {
                throw new ArgumentOutOfRangeException("count");
            }
            if (count == 0 || _position >= _length)
            {
                return 0;
            }

            int totalCopied = 0;
            while (totalCopied < count && _position < _length)
            {
                if (_position >= _bufStart && _position < _bufStart + _bufValid)
                {
                    int bufOffset = (int)(_position - _bufStart);
                    int avail = _bufValid - bufOffset;
                    int toCopy = Math.Min(avail, count - totalCopied);
                    Buffer.BlockCopy(_buffer, bufOffset, buffer, offset + totalCopied, toCopy);
                    _position += toCopy;
                    totalCopied += toCopy;
                    continue;
                }

                // Bypass internal buffer for large direct reads
                if (count - totalCopied >= _buffer.Length)
                {
                    int directRead = _mount.ReadRange(_relPath, (ulong)_position, count - totalCopied, buffer, offset + totalCopied);
                    if (directRead <= 0)
                    {
                        break;
                    }
                    _position += directRead;
                    totalCopied += directRead;
                    break;
                }

                // Refill read-ahead buffer via nyzro_vfs_read_range
                _bufStart = _position;
                _bufValid = _mount.ReadRange(_relPath, (ulong)_bufStart, _buffer.Length, _buffer, 0);
                if (_bufValid <= 0)
                {
                    break;
                }
            }
            return totalCopied;
        }

        public override void SetLength(long value)
        {
            throw new NotSupportedException("NyzroEntryStream is read-only");
        }

        public override void Write(byte[] buffer, int offset, int count)
        {
            throw new NotSupportedException("NyzroEntryStream is read-only");
        }

        protected override void Dispose(bool disposing)
        {
            _disposed = true;
            _bufValid = 0;
            base.Dispose(disposing);
        }

        private void EnsureNotDisposed()
        {
            if (_disposed)
            {
                throw new ObjectDisposedException("NyzroEntryStream");
            }
        }
    }

    public sealed class NyzroArchiveMount : IDisposable
    {
        private NyzroArchiveSafeHandle _handle;
        private bool _disposed;

        private NyzroArchiveMount(NyzroArchiveSafeHandle handle)
        {
            _handle = handle;
        }

        public static string SdkVersion()
        {
            return NyzroLicense.SdkVersion();
        }

        public static NyzroArchiveMount Mount(
            string archiveNzo,
            string password = null,
            bool useGpu = false,
            uint cacheMb = 64
        )
        {
            if (string.IsNullOrEmpty(archiveNzo))
            {
                throw new ArgumentException("archiveNzo must not be null or empty", "archiveNzo");
            }
            NyzroArchiveSafeHandle handle;
            int rc = NativeMethods.nyzro_mount_archive(
                Utf8Native.ToNullTerminatedUtf8(archiveNzo),
                string.IsNullOrEmpty(password) ? null : Utf8Native.ToNullTerminatedUtf8(password),
                useGpu ? 1u : 0u,
                cacheMb,
                out handle
            );
            if (rc != 0 || handle == null || handle.IsInvalid)
            {
                if (handle != null)
                {
                    handle.Dispose();
                }
                throw Utf8Native.BuildException(rc, "nyzro_mount_archive failed");
            }
            return new NyzroArchiveMount(handle);
        }

        public static NyzroArchiveMount MountUrl(
            string url,
            string password = null,
            uint cacheMb = 64
        )
        {
            if (string.IsNullOrEmpty(url))
            {
                throw new ArgumentException("url must not be null or empty", "url");
            }
            NyzroArchiveSafeHandle handle;
            int rc = NativeMethods.nyzro_mount_archive_url(
                Utf8Native.ToNullTerminatedUtf8(url),
                string.IsNullOrEmpty(password) ? null : Utf8Native.ToNullTerminatedUtf8(password),
                cacheMb,
                out handle
            );
            if (rc != 0 || handle == null || handle.IsInvalid)
            {
                if (handle != null) handle.Dispose();
                throw Utf8Native.BuildException(rc, "nyzro_mount_archive_url failed");
            }
            return new NyzroArchiveMount(handle);
        }

        public static NyzroArchiveMount MountAsyncNvme(
            string archiveNzo,
            string password = null,
            bool useGpu = false,
            uint cacheMb = 64
        )
        {
            if (string.IsNullOrEmpty(archiveNzo))
            {
                throw new ArgumentException("archiveNzo must not be null or empty", "archiveNzo");
            }
            NyzroArchiveSafeHandle handle;
            int rc = NativeMethods.nyzro_mount_archive_async_nvme(
                Utf8Native.ToNullTerminatedUtf8(archiveNzo),
                string.IsNullOrEmpty(password) ? null : Utf8Native.ToNullTerminatedUtf8(password),
                useGpu ? 1u : 0u,
                cacheMb,
                out handle
            );
            if (rc != 0 || handle == null || handle.IsInvalid)
            {
                if (handle != null) handle.Dispose();
                throw Utf8Native.BuildException(rc, "nyzro_mount_archive_async_nvme failed");
            }
            return new NyzroArchiveMount(handle);
        }

        public void StartLoadOrderRecording()
        {
            EnsureOpen();
            int rc = NativeMethods.nyzro_vfs_start_load_order_recording(_handle);
            if (rc != 0) throw Utf8Native.BuildException(rc, "nyzro_vfs_start_load_order_recording failed");
        }

        public void StopLoadOrderRecording()
        {
            EnsureOpen();
            int rc = NativeMethods.nyzro_vfs_stop_load_order_recording(_handle);
            if (rc != 0) throw Utf8Native.BuildException(rc, "nyzro_vfs_stop_load_order_recording failed");
        }

        public ulong ExportLoadOrderFile(string dstPath)
        {
            EnsureOpen();
            if (string.IsNullOrEmpty(dstPath))
            {
                throw new ArgumentException("dstPath must not be null or empty", "dstPath");
            }
            UIntPtr count;
            int rc = NativeMethods.nyzro_vfs_export_load_order_file(
                _handle,
                Utf8Native.ToNullTerminatedUtf8(dstPath),
                out count
            );
            if (rc != 0) throw Utf8Native.BuildException(rc, "nyzro_vfs_export_load_order_file failed");
            return count.ToUInt64();
        }

        public NyzroAsyncReadHandle ReadRangeAsync(string relPath, ulong offset, ulong length)
        {
            EnsureOpen();
            IntPtr asyncHandle;
            int rc = NativeMethods.nyzro_vfs_read_range_async(
                _handle,
                Utf8Native.ToNullTerminatedUtf8(relPath),
                offset,
                new UIntPtr(length),
                null,
                IntPtr.Zero,
                out asyncHandle
            );
            if (rc != 0 || asyncHandle == IntPtr.Zero)
            {
                throw Utf8Native.BuildException(rc, "nyzro_vfs_read_range_async failed");
            }
            return new NyzroAsyncReadHandle(asyncHandle);
        }

        public NyzroAsyncReadHandle ReadEntryAsync(string relPath)
        {
            EnsureOpen();
            IntPtr asyncHandle;
            int rc = NativeMethods.nyzro_vfs_read_entry_async(
                _handle,
                Utf8Native.ToNullTerminatedUtf8(relPath),
                null,
                IntPtr.Zero,
                out asyncHandle
            );
            if (rc != 0 || asyncHandle == IntPtr.Zero)
            {
                throw Utf8Native.BuildException(rc, "nyzro_vfs_read_entry_async failed");
            }
            return new NyzroAsyncReadHandle(asyncHandle);
        }

        public ulong EntryCount
        {
            get
            {
                EnsureOpen();
                UIntPtr count;
                int rc = NativeMethods.nyzro_vfs_entry_count(_handle, out count);
                if (rc != 0)
                {
                    throw Utf8Native.BuildException(rc, "nyzro_vfs_entry_count failed");
                }
                return count.ToUInt64();
            }
        }

        public string EntryPathAt(ulong index)
        {
            EnsureOpen();
            return Utf8Native.ReadProbeString(
                (ptr, cap) => NativeMethods.nyzro_vfs_entry_path_at(_handle, new UIntPtr(index), ptr, cap),
                "nyzro_vfs_entry_path_at failed"
            );
        }

        public string ListDirJson(string dirPrefix = null)
        {
            EnsureOpen();
            IntPtr outPtr;
            UIntPtr outLen;
            int rc = NativeMethods.nyzro_vfs_list_dir_json(
                _handle,
                string.IsNullOrEmpty(dirPrefix) ? null : Utf8Native.ToNullTerminatedUtf8(dirPrefix),
                out outPtr,
                out outLen
            );
            if (rc != 0)
            {
                if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                throw Utf8Native.BuildException(rc, "nyzro_vfs_list_dir_json failed");
            }
            return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
        }

        public bool Contains(string relPath)
        {
            EnsureOpen();
            if (relPath == null) throw new ArgumentNullException("relPath");
            ulong size;
            int rc = NativeMethods.nyzro_vfs_get_entry_size(
                _handle,
                Utf8Native.ToNullTerminatedUtf8(relPath),
                out size
            );
            if (rc == 0) return true;
            if (rc == (int)NyzroErrorCode.EntryNotFound) return false;
            throw Utf8Native.BuildException(rc, "nyzro_vfs_get_entry_size failed");
        }

        public ulong GetEntrySize(string relPath)
        {
            EnsureOpen();
            if (relPath == null) throw new ArgumentNullException("relPath");
            ulong size;
            int rc = NativeMethods.nyzro_vfs_get_entry_size(
                _handle,
                Utf8Native.ToNullTerminatedUtf8(relPath),
                out size
            );
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_vfs_get_entry_size failed");
            }
            return size;
        }

        public string GetEntryInfoJson(string relPath)
        {
            EnsureOpen();
            if (relPath == null) throw new ArgumentNullException("relPath");
            IntPtr outPtr;
            UIntPtr outLen;
            int rc = NativeMethods.nyzro_vfs_entry_info_json(
                _handle,
                Utf8Native.ToNullTerminatedUtf8(relPath),
                out outPtr,
                out outLen
            );
            if (rc != 0)
            {
                if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                throw Utf8Native.BuildException(rc, "nyzro_vfs_entry_info_json failed");
            }
            return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
        }

        public ulong ReadInto(string relPath, IntPtr destinationBuffer, ulong capacity)
        {
            EnsureOpen();
            if (relPath == null) throw new ArgumentNullException("relPath");
            UIntPtr written;
            int rc = NativeMethods.nyzro_vfs_read_entry(
                _handle,
                Utf8Native.ToNullTerminatedUtf8(relPath),
                destinationBuffer,
                new UIntPtr(capacity),
                out written
            );
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_vfs_read_entry failed");
            }
            return written.ToUInt64();
        }

        public int ReadInto(string relPath, byte[] destination, int offset, int count)
        {
            EnsureOpen();
            if (relPath == null) throw new ArgumentNullException("relPath");
            if (destination == null && count > 0) throw new ArgumentNullException("destination");
            if (offset < 0 || count < 0 || (destination != null && count > destination.Length - offset))
            {
                throw new ArgumentOutOfRangeException("count");
            }
            if (count == 0)
            {
                ulong written0 = ReadInto(relPath, IntPtr.Zero, 0);
                return checked((int)written0);
            }
            GCHandle pin = GCHandle.Alloc(destination, GCHandleType.Pinned);
            try
            {
                IntPtr ptr = IntPtr.Add(pin.AddrOfPinnedObject(), offset);
                ulong written = ReadInto(relPath, ptr, (ulong)count);
                return checked((int)written);
            }
            finally
            {
                pin.Free();
            }
        }

        public ulong ReadRange(string relPath, ulong fileOffset, ulong length, IntPtr destinationBuffer, ulong capacity)
        {
            EnsureOpen();
            if (relPath == null) throw new ArgumentNullException("relPath");
            UIntPtr written;
            int rc = NativeMethods.nyzro_vfs_read_range(
                _handle,
                Utf8Native.ToNullTerminatedUtf8(relPath),
                fileOffset,
                new UIntPtr(length),
                destinationBuffer,
                new UIntPtr(capacity),
                out written
            );
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_vfs_read_range failed");
            }
            return written.ToUInt64();
        }

        public int ReadRange(string relPath, ulong fileOffset, int length, byte[] destination, int destinationOffset)
        {
            EnsureOpen();
            if (relPath == null) throw new ArgumentNullException("relPath");
            if (length < 0 || destinationOffset < 0) throw new ArgumentOutOfRangeException("length");
            if (destination == null && length > 0) throw new ArgumentNullException("destination");
            if (destination != null && length > destination.Length - destinationOffset)
            {
                throw new ArgumentOutOfRangeException("length");
            }
            if (length == 0)
            {
                ulong written0 = ReadRange(relPath, fileOffset, 0, IntPtr.Zero, 0);
                return checked((int)written0);
            }
            GCHandle pin = GCHandle.Alloc(destination, GCHandleType.Pinned);
            try
            {
                IntPtr ptr = IntPtr.Add(pin.AddrOfPinnedObject(), destinationOffset);
                ulong written = ReadRange(relPath, fileOffset, (ulong)length, ptr, (ulong)length);
                return checked((int)written);
            }
            finally
            {
                pin.Free();
            }
        }

        public byte[] ReadRange(string relPath, ulong fileOffset, int length)
        {
            if (length < 0) throw new ArgumentOutOfRangeException("length");
            if (length == 0)
            {
                ReadRange(relPath, fileOffset, 0, IntPtr.Zero, 0);
                return Array.Empty<byte>();
            }
            byte[] buf = new byte[length];
            int n = ReadRange(relPath, fileOffset, length, buf, 0);
            if (n != length)
            {
                Array.Resize(ref buf, n);
            }
            return buf;
        }

        public byte[] Read(string relPath)
        {
            ulong sz = GetEntrySize(relPath);
            int ilen = checked((int)sz);
            byte[] outBuf = new byte[ilen];
            if (ilen == 0)
            {
                ReadInto(relPath, IntPtr.Zero, 0);
                return outBuf;
            }
            int readLen = ReadInto(relPath, outBuf, 0, ilen);
            if (readLen != ilen)
            {
                Array.Resize(ref outBuf, readLen);
            }
            return outBuf;
        }

        /// <summary>
        /// Dynamically configures runtime VFS throttling &amp; GPU policy (<c>0</c> = unlimited).
        /// </summary>
        public void SetResourceBudget(
            uint maxConcurrentDecodes = 0,
            uint maxThroughputMbPerSec = 0,
            bool allowGpu = false,
            bool throttleForegroundReads = false
        )
        {
            EnsureOpen();
            int rc = NativeMethods.nyzro_vfs_set_budget_ex(
                _handle,
                maxConcurrentDecodes,
                maxThroughputMbPerSec,
                allowGpu ? 1u : 0u,
                throttleForegroundReads ? 1u : 0u
            );
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_vfs_set_budget_ex failed");
            }
        }

        public void SetGameplaySafeBudget()
        {
            SetResourceBudget(2u, 200u, false, false);
        }

        public void SetUnlimitedBudget(bool allowGpu = false)
        {
            SetResourceBudget(0u, 0u, allowGpu, false);
        }

        public bool WarmupGpu()
        {
            EnsureOpen();
            uint ready;
            int rc = NativeMethods.nyzro_vfs_warmup_gpu(_handle, out ready);
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_vfs_warmup_gpu failed");
            }
            return ready != 0u;
        }

        public void PrefetchClear()
        {
            EnsureOpen();
            int rc = NativeMethods.nyzro_vfs_prefetch_clear(_handle);
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_vfs_prefetch_clear failed");
            }
        }

        public void SetVerifyOnRead(bool enabled)
        {
            EnsureOpen();
            int rc = NativeMethods.nyzro_vfs_set_verify_on_read(_handle, enabled ? 1u : 0u);
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_vfs_set_verify_on_read failed");
            }
        }

        public NyzroVfsStats GetStats()
        {
            EnsureOpen();
            var st = new NyzroVfsStats { StructSize = (uint)Marshal.SizeOf(typeof(NyzroVfsStats)) };
            int rc = NativeMethods.nyzro_vfs_get_stats(_handle, ref st);
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_vfs_get_stats failed");
            }
            return st;
        }

        public NyzroVfsReader OpenReader(string relPath)
        {
            EnsureOpen();
            if (relPath == null) throw new ArgumentNullException("relPath");
            NyzroVfsReaderSafeHandle reader;
            ulong totalSize;
            int rc = NativeMethods.nyzro_vfs_open_reader(
                _handle,
                Utf8Native.ToNullTerminatedUtf8(relPath),
                out reader,
                out totalSize
            );
            if (rc != 0 || reader == null || reader.IsInvalid)
            {
                if (reader != null) reader.Dispose();
                throw Utf8Native.BuildException(rc, "nyzro_vfs_open_reader failed");
            }
            return new NyzroVfsReader(reader, totalSize);
        }

        public void GetResourceBudget(
            out uint maxConcurrentDecodes,
            out uint maxThroughputMbPerSec,
            out bool allowGpu
        )
        {
            EnsureOpen();
            uint gpuFlag;
            int rc = NativeMethods.nyzro_vfs_get_budget(
                _handle,
                out maxConcurrentDecodes,
                out maxThroughputMbPerSec,
                out gpuFlag
            );
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_vfs_get_budget failed");
            }
            allowGpu = gpuFlag != 0u;
        }

        public ulong PrefetchJson(string pathsJsonArray)
        {
            EnsureOpen();
            if (pathsJsonArray == null) throw new ArgumentNullException("pathsJsonArray");
            UIntPtr queued;
            int rc = NativeMethods.nyzro_vfs_prefetch_json(
                _handle,
                Utf8Native.ToNullTerminatedUtf8(pathsJsonArray),
                out queued
            );
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_vfs_prefetch_json failed");
            }
            return queued.ToUInt64();
        }

        public ulong Prefetch(IEnumerable<string> relPaths)
        {
            if (relPaths == null) throw new ArgumentNullException("relPaths");
            var sb = new StringBuilder();
            sb.Append('[');
            bool first = true;
            foreach (string p in relPaths)
            {
                if (p == null) continue;
                if (!first) sb.Append(',');
                first = false;
                sb.Append('"');
                foreach (char c in p)
                {
                    if (c == '\\') sb.Append("\\\\");
                    else if (c == '"') sb.Append("\\\"");
                    else if (c == '\b') sb.Append("\\b");
                    else if (c == '\f') sb.Append("\\f");
                    else if (c == '\n') sb.Append("\\n");
                    else if (c == '\r') sb.Append("\\r");
                    else if (c == '\t') sb.Append("\\t");
                    else if (c < 0x20) sb.AppendFormat("\\u{0:X4}", (int)c);
                    else sb.Append(c);
                }
                sb.Append('"');
            }
            sb.Append(']');
            return PrefetchJson(sb.ToString());
        }

        public string GetStatsJson()
        {
            EnsureOpen();
            IntPtr outPtr;
            UIntPtr outLen;
            int rc = NativeMethods.nyzro_vfs_stats_json(_handle, out outPtr, out outLen);
            if (rc != 0)
            {
                if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                throw Utf8Native.BuildException(rc, "nyzro_vfs_stats_json failed");
            }
            return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
        }

        public NyzroEntryStream OpenStream(string relPath, int bufferSize = 65536)
        {
            EnsureOpen();
            return new NyzroEntryStream(this, relPath, bufferSize);
        }

#if NETSTANDARD2_1_OR_GREATER || NETCOREAPP || NET5_0_OR_GREATER || (UNITY_2021_2_OR_NEWER && NET_STANDARD_2_1) || GODOT
        public int ReadInto(string relPath, Span<byte> destination)
        {
            EnsureOpen();
            if (destination.IsEmpty)
            {
                return checked((int)ReadInto(relPath, IntPtr.Zero, 0));
            }
            byte[] rented = System.Buffers.ArrayPool<byte>.Shared.Rent(destination.Length);
            try
            {
                int written = ReadInto(relPath, rented, 0, destination.Length);
                rented.AsSpan(0, written).CopyTo(destination);
                return written;
            }
            finally
            {
                System.Buffers.ArrayPool<byte>.Shared.Return(rented);
            }
        }
#endif

        private void EnsureOpen()
        {
            if (_disposed || _handle == null || _handle.IsInvalid || _handle.IsClosed)
            {
                throw new ObjectDisposedException("NyzroArchiveMount");
            }
        }

        public void Dispose()
        {
            if (!_disposed)
            {
                _disposed = true;
                if (_handle != null && !_handle.IsInvalid)
                {
                    _handle.Dispose();
                }
            }
        }
    }

    public sealed class NyzroVfsReader : IDisposable
    {
        private NyzroVfsReaderSafeHandle _handle;
        private bool _disposed;

        internal NyzroVfsReader(NyzroVfsReaderSafeHandle handle, ulong totalSize)
        {
            _handle = handle;
            TotalSize = totalSize;
        }

        public ulong TotalSize { get; private set; }

        public int ReadChunk(byte[] dst, int offset, int count)
        {
            if (_disposed || _handle == null || _handle.IsInvalid || _handle.IsClosed)
            {
                throw new ObjectDisposedException("NyzroVfsReader");
            }
            if (dst == null && count > 0) throw new ArgumentNullException("dst");
            if (offset < 0 || count < 0 || (dst != null && count > dst.Length - offset))
            {
                throw new ArgumentOutOfRangeException("count");
            }
            if (count == 0)
            {
                return 0;
            }
            GCHandle pin = GCHandle.Alloc(dst, GCHandleType.Pinned);
            try
            {
                IntPtr ptr = IntPtr.Add(pin.AddrOfPinnedObject(), offset);
                UIntPtr readLen;
                int rc = NativeMethods.nyzro_vfs_reader_read(_handle, ptr, new UIntPtr((uint)count), out readLen);
                if (rc != 0)
                {
                    throw Utf8Native.BuildException(rc, "nyzro_vfs_reader_read failed");
                }
                return checked((int)readLen.ToUInt64());
            }
            finally
            {
                pin.Free();
            }
        }

        public void Dispose()
        {
            if (!_disposed)
            {
                _disposed = true;
                if (_handle != null && !_handle.IsInvalid)
                {
                    _handle.Dispose();
                }
            }
        }
    }

    public sealed class NyzroMountStack : IDisposable
    {
        private NyzroMountStackSafeHandle _handle;
        private bool _disposed;

        public NyzroMountStack()
        {
            NyzroMountStackSafeHandle handle;
            int rc = NativeMethods.nyzro_stack_create(out handle);
            if (rc != 0 || handle == null || handle.IsInvalid)
            {
                throw Utf8Native.BuildException(rc, "nyzro_stack_create failed");
            }
            _handle = handle;
        }

        public void AddMount(
            string mountKey,
            string archivePath,
            int priority = 0,
            string password = null,
            bool useGpu = false,
            uint cacheMb = 64
        )
        {
            EnsureOpen();
            if (string.IsNullOrEmpty(mountKey)) throw new ArgumentException("mountKey must not be empty", "mountKey");
            if (string.IsNullOrEmpty(archivePath)) throw new ArgumentException("archivePath must not be empty", "archivePath");
            int rc = NativeMethods.nyzro_stack_add_mount(
                _handle,
                Utf8Native.ToNullTerminatedUtf8(mountKey),
                Utf8Native.ToNullTerminatedUtf8(archivePath),
                string.IsNullOrEmpty(password) ? null : Utf8Native.ToNullTerminatedUtf8(password),
                priority,
                useGpu ? 1u : 0u,
                cacheMb
            );
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_stack_add_mount failed");
            }
        }

        public void AddDirectory(
            string mountKey,
            string directoryPath,
            int priority = 100
        )
        {
            EnsureOpen();
            if (string.IsNullOrEmpty(mountKey)) throw new ArgumentException("mountKey must not be empty", "mountKey");
            if (string.IsNullOrEmpty(directoryPath)) throw new ArgumentException("directoryPath must not be empty", "directoryPath");
            int rc = NativeMethods.nyzro_stack_add_directory(
                _handle,
                Utf8Native.ToNullTerminatedUtf8(mountKey),
                Utf8Native.ToNullTerminatedUtf8(directoryPath),
                priority
            );
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_stack_add_directory failed");
            }
        }

        public bool RemoveMount(string mountKey)
        {
            EnsureOpen();
            if (string.IsNullOrEmpty(mountKey)) throw new ArgumentException("mountKey must not be empty", "mountKey");
            int rc = NativeMethods.nyzro_stack_remove_mount(_handle, Utf8Native.ToNullTerminatedUtf8(mountKey));
            if (rc == 0) return true;
            if (rc == (int)NyzroErrorCode.EntryNotFound) return false;
            throw Utf8Native.BuildException(rc, "nyzro_stack_remove_mount failed");
        }

        public bool Contains(string relPath)
        {
            EnsureOpen();
            if (relPath == null) throw new ArgumentNullException("relPath");
            uint exists;
            int rc = NativeMethods.nyzro_stack_contains(_handle, Utf8Native.ToNullTerminatedUtf8(relPath), out exists);
            if (rc != 0) throw Utf8Native.BuildException(rc, "nyzro_stack_contains failed");
            return exists != 0;
        }

        public ulong GetEntrySize(string relPath)
        {
            EnsureOpen();
            if (relPath == null) throw new ArgumentNullException("relPath");
            ulong size;
            int rc = NativeMethods.nyzro_stack_get_entry_size(_handle, Utf8Native.ToNullTerminatedUtf8(relPath), out size);
            if (rc != 0) throw Utf8Native.BuildException(rc, "nyzro_stack_get_entry_size failed");
            return size;
        }

        public ulong ReadInto(string relPath, IntPtr destinationBuffer, ulong capacity)
        {
            EnsureOpen();
            if (relPath == null) throw new ArgumentNullException("relPath");
            UIntPtr written;
            int rc = NativeMethods.nyzro_stack_read_entry(
                _handle,
                Utf8Native.ToNullTerminatedUtf8(relPath),
                destinationBuffer,
                new UIntPtr(capacity),
                out written
            );
            if (rc != 0) throw Utf8Native.BuildException(rc, "nyzro_stack_read_entry failed");
            return written.ToUInt64();
        }

        public byte[] Read(string relPath)
        {
            ulong sz = GetEntrySize(relPath);
            int ilen = checked((int)sz);
            if (ilen == 0)
            {
                ReadInto(relPath, IntPtr.Zero, 0);
                return Array.Empty<byte>();
            }
            byte[] buf = new byte[ilen];
            GCHandle pin = GCHandle.Alloc(buf, GCHandleType.Pinned);
            try
            {
                ulong written = ReadInto(relPath, pin.AddrOfPinnedObject(), (ulong)ilen);
                int w = checked((int)written);
                if (w != buf.Length) Array.Resize(ref buf, w);
                return buf;
            }
            finally
            {
                pin.Free();
            }
        }

        public byte[] ReadRange(string relPath, ulong fileOffset, int length)
        {
            EnsureOpen();
            if (relPath == null) throw new ArgumentNullException("relPath");
            if (length < 0) throw new ArgumentOutOfRangeException("length");
            if (length == 0)
            {
                UIntPtr w0;
                int rc0 = NativeMethods.nyzro_stack_read_range(
                    _handle,
                    Utf8Native.ToNullTerminatedUtf8(relPath),
                    fileOffset,
                    UIntPtr.Zero,
                    IntPtr.Zero,
                    UIntPtr.Zero,
                    out w0
                );
                if (rc0 != 0) throw Utf8Native.BuildException(rc0, "nyzro_stack_read_range failed");
                return Array.Empty<byte>();
            }
            byte[] buf = new byte[length];
            GCHandle pin = GCHandle.Alloc(buf, GCHandleType.Pinned);
            try
            {
                UIntPtr written;
                int rc = NativeMethods.nyzro_stack_read_range(
                    _handle,
                    Utf8Native.ToNullTerminatedUtf8(relPath),
                    fileOffset,
                    new UIntPtr((uint)length),
                    pin.AddrOfPinnedObject(),
                    new UIntPtr((uint)length),
                    out written
                );
                if (rc != 0) throw Utf8Native.BuildException(rc, "nyzro_stack_read_range failed");
                int w = checked((int)written.ToUInt64());
                if (w != buf.Length) Array.Resize(ref buf, w);
                return buf;
            }
            finally
            {
                pin.Free();
            }
        }

        public string ListDirJson(string dirPrefix = null)
        {
            EnsureOpen();
            IntPtr outPtr;
            UIntPtr outLen;
            int rc = NativeMethods.nyzro_stack_list_dir_json(
                _handle,
                string.IsNullOrEmpty(dirPrefix) ? null : Utf8Native.ToNullTerminatedUtf8(dirPrefix),
                out outPtr,
                out outLen
            );
            if (rc != 0)
            {
                if (outPtr != IntPtr.Zero) NativeMethods.nyzro_free_buffer(outPtr, outLen);
                throw Utf8Native.BuildException(rc, "nyzro_stack_list_dir_json failed");
            }
            return Utf8Native.ConsumeAllocatedUtf8(outPtr, outLen);
        }

        private void EnsureOpen()
        {
            if (_disposed || _handle == null || _handle.IsInvalid || _handle.IsClosed)
            {
                throw new ObjectDisposedException("NyzroMountStack");
            }
        }

        public void Dispose()
        {
            if (!_disposed)
            {
                _disposed = true;
                if (_handle != null && !_handle.IsInvalid)
                {
                    _handle.Dispose();
                }
            }
        }
    }

    public sealed class NyzroAsyncReadHandle : IDisposable
    {
        private IntPtr _handle;
        private bool _disposed;

        internal NyzroAsyncReadHandle(IntPtr handle)
        {
            _handle = handle;
        }

        public int Poll()
        {
            if (_disposed || _handle == IntPtr.Zero) return -2;
            return NativeMethods.nyzro_vfs_async_poll(_handle);
        }

        public void Cancel()
        {
            if (!_disposed && _handle != IntPtr.Zero)
            {
                NativeMethods.nyzro_vfs_async_cancel(_handle);
            }
        }

        public byte[] Wait()
        {
            if (_disposed || _handle == IntPtr.Zero)
            {
                throw new ObjectDisposedException("NyzroAsyncReadHandle");
            }
            IntPtr outPtr;
            UIntPtr outLen;
            int rc = NativeMethods.nyzro_vfs_async_wait(_handle, out outPtr, out outLen);
            if (rc != 0)
            {
                throw Utf8Native.BuildException(rc, "nyzro_vfs_async_wait failed");
            }
            if (outPtr == IntPtr.Zero) return new byte[0];
            try
            {
                int len = checked((int)outLen.ToUInt64());
                byte[] res = new byte[len];
                if (len > 0) Marshal.Copy(outPtr, res, 0, len);
                return res;
            }
            finally
            {
                NativeMethods.nyzro_free_buffer(outPtr, outLen);
            }
        }

        public void Dispose()
        {
            if (!_disposed)
            {
                _disposed = true;
                if (_handle != IntPtr.Zero)
                {
                    NativeMethods.nyzro_vfs_async_free(_handle);
                    _handle = IntPtr.Zero;
                }
            }
        }
    }
}
