using System;
using System.Runtime.InteropServices;

namespace Nyzro.Vfs
{
    public enum NyzroMlMode : uint
    {
        Auto = 0,
        Fast = 1,
        Lossless = 1,
        Balanced = 2,
        SmartE8M4 = 2,
        Hybrid = 3,
        SmartE8M3 = 4,
        Max = 5,
        MaxCompact = 5,
    }

    /// <summary>
    /// Cross-platform AI/ML In-VRAM Compressed Model Loader for Unity (Windows/Linux/macOS/Vulkan/DX12/Metal).
    /// Streams encrypted .nzo AI weights directly into compressed GPU VRAM with zero disk extraction.
    /// </summary>
    public sealed class NyzroMlModel : IDisposable
    {
        private const string DllName = "nyzro_sdk";

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern IntPtr nyzro_last_error();

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern void nyzro_free_buffer(IntPtr ptr, UIntPtr len);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern int nyzro_ml_open_nzo(
            [MarshalAs(UnmanagedType.LPUTF8Str)] string nzoPath,
            [MarshalAs(UnmanagedType.LPUTF8Str)] string password,
            out IntPtr outHandle);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern int nyzro_ml_open_safetensors(
            [MarshalAs(UnmanagedType.LPUTF8Str)] string stPath,
            uint mode,
            uint vramBudgetMb,
            out IntPtr outHandle);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern void nyzro_ml_close(IntPtr handle);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern int nyzro_ml_stats_json(IntPtr handle, out IntPtr outPtr, out UIntPtr outLen);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern int nyzro_ml_gemv_f32(
            IntPtr handle,
            [MarshalAs(UnmanagedType.LPUTF8Str)] string tensorName,
            [In] float[] xIn,
            UIntPtr cols,
            [Out] float[] yOut,
            UIntPtr rows);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern int nyzro_ml_decompress_bf16(
            IntPtr handle,
            [MarshalAs(UnmanagedType.LPUTF8Str)] string tensorName,
            [Out] ushort[] dstBf16,
            UIntPtr dstElems,
            out UIntPtr outWritten);

        private IntPtr _handle;

        private NyzroMlModel(IntPtr handle) => _handle = handle;

        private static string GetLastError()
        {
            IntPtr p = nyzro_last_error();
            return p == IntPtr.Zero ? "unknown error" : Marshal.PtrToStringUTF8(p) ?? "unknown error";
        }

        public static NyzroMlModel OpenNzo(string nzoPath, string password = null)
        {
            int rc = nyzro_ml_open_nzo(nzoPath, password, out IntPtr h);
            if (rc != 0) throw new InvalidOperationException($"nyzro_ml_open_nzo failed ({rc}): {GetLastError()}");
            return new NyzroMlModel(h);
        }

        public static NyzroMlModel OpenSafetensors(string stPath, NyzroMlMode mode = NyzroMlMode.Auto, uint vramBudgetMb = 0)
        {
            int rc = nyzro_ml_open_safetensors(stPath, (uint)mode, vramBudgetMb, out IntPtr h);
            if (rc != 0) throw new InvalidOperationException($"nyzro_ml_open_safetensors failed ({rc}): {GetLastError()}");
            return new NyzroMlModel(h);
        }

        public string StatsJson()
        {
            int rc = nyzro_ml_stats_json(_handle, out IntPtr ptr, out UIntPtr len);
            if (rc != 0) throw new InvalidOperationException($"nyzro_ml_stats_json failed ({rc}): {GetLastError()}");
            try
            {
                return Marshal.PtrToStringUTF8(ptr, (int)len.ToUInt64()) ?? "{}";
            }
            finally
            {
                if (ptr != IntPtr.Zero) nyzro_free_buffer(ptr, len);
            }
        }

        public float[] GemvF32(string tensorName, float[] x, int rows)
        {
            var y = new float[rows];
            int rc = nyzro_ml_gemv_f32(_handle, tensorName, x, (UIntPtr)x.Length, y, (UIntPtr)rows);
            if (rc != 0) throw new InvalidOperationException($"nyzro_ml_gemv_f32 failed ({rc}): {GetLastError()}");
            return y;
        }

        public ushort[] DecompressBf16(string tensorName, int numElems)
        {
            var dst = new ushort[numElems];
            int rc = nyzro_ml_decompress_bf16(_handle, tensorName, dst, (UIntPtr)numElems, out UIntPtr written);
            if (rc != 0) throw new InvalidOperationException($"nyzro_ml_decompress_bf16 failed ({rc}): {GetLastError()}");
            if ((int)written.ToUInt64() != dst.Length)
            {
                Array.Resize(ref dst, (int)written.ToUInt64());
            }
            return dst;
        }

        public void Dispose()
        {
            if (_handle != IntPtr.Zero)
            {
                nyzro_ml_close(_handle);
                _handle = IntPtr.Zero;
            }
        }
    }
}
