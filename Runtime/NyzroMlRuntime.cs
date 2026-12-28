using System;
using System.Runtime.InteropServices;
using System.Text;

namespace Nyeo.Nyzro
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
        private static extern int nyzro_ml_pack_model(
            byte[] srcModelPathUtf8,
            byte[] dstNzoUtf8,
            uint mode,
            uint vramBudgetMb,
            byte[] passwordUtf8,
            byte recoveryPercent,
            out IntPtr outReportJsonPtr,
            out UIntPtr outReportJsonLen);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern int nyzro_ml_open_nzo(
            byte[] nzoPathUtf8,
            byte[] passwordUtf8,
            out IntPtr outHandle);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern int nyzro_ml_open_model(
            byte[] modelPathUtf8,
            uint mode,
            uint vramBudgetMb,
            out IntPtr outHandle);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern int nyzro_ml_open_safetensors(
            byte[] stPathUtf8,
            uint mode,
            uint vramBudgetMb,
            out IntPtr outHandle);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern void nyzro_ml_close(IntPtr handle);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern int nyzro_ml_stats_json(IntPtr handle, out IntPtr outPtr, out UIntPtr outLen);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern int nyzro_ml_manifest_json(IntPtr handle, out IntPtr outPtr, out UIntPtr outLen);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern int nyzro_ml_gemv_f32(
            IntPtr handle,
            byte[] tensorNameUtf8,
            [In] float[] xIn,
            UIntPtr cols,
            [Out] float[] yOut,
            UIntPtr rows);

        [DllImport(DllName, CallingConvention = CallingConvention.Cdecl)]
        private static extern int nyzro_ml_decompress_bf16(
            IntPtr handle,
            byte[] tensorNameUtf8,
            [Out] ushort[] dstBf16,
            UIntPtr dstElems,
            out UIntPtr outWritten);

        private IntPtr _handle;
        private bool _disposed;

        private NyzroMlModel(IntPtr handle) => _handle = handle;

        private static byte[] ToUtf8Z(string value)
        {
            if (value == null) return null;
            int count = Encoding.UTF8.GetByteCount(value);
            byte[] buf = new byte[count + 1];
            Encoding.UTF8.GetBytes(value, 0, value.Length, buf, 0);
            buf[count] = 0;
            return buf;
        }

        private static string PtrToUtf8(IntPtr ptr, int len)
        {
            if (ptr == IntPtr.Zero || len <= 0) return string.Empty;
            byte[] buf = new byte[len];
            Marshal.Copy(ptr, buf, 0, len);
            return Encoding.UTF8.GetString(buf);
        }

        private static string ConsumeOwnedJson(IntPtr ptr, UIntPtr len, string fallback)
        {
            try
            {
                if (ptr == IntPtr.Zero) return fallback;
                int byteLen = checked((int)len.ToUInt64());
                return byteLen == 0 ? fallback : PtrToUtf8(ptr, byteLen);
            }
            finally
            {
                if (ptr != IntPtr.Zero) nyzro_free_buffer(ptr, len);
            }
        }

        private static string GetLastError()
        {
            IntPtr p = nyzro_last_error();
            if (p == IntPtr.Zero) return "unknown error";
            int len = 0;
            while (Marshal.ReadByte(p, len) != 0) len++;
            return len == 0 ? "unknown error" : PtrToUtf8(p, len);
        }

        private void EnsureOpen()
        {
            if (_disposed || _handle == IntPtr.Zero)
            {
                throw new ObjectDisposedException(nameof(NyzroMlModel));
            }
        }

        public static string PackModel(
            string srcModelPath,
            string dstNzoPath,
            NyzroMlMode mode = NyzroMlMode.Auto,
            uint vramBudgetMb = 0,
            string password = null,
            byte recoveryPercent = 3)
        {
            if (string.IsNullOrEmpty(srcModelPath)) throw new ArgumentException("srcModelPath must not be empty", nameof(srcModelPath));
            if (string.IsNullOrEmpty(dstNzoPath)) throw new ArgumentException("dstNzoPath must not be empty", nameof(dstNzoPath));
            int rc = nyzro_ml_pack_model(
                ToUtf8Z(srcModelPath),
                ToUtf8Z(dstNzoPath),
                (uint)mode,
                vramBudgetMb,
                string.IsNullOrEmpty(password) ? null : ToUtf8Z(password),
                recoveryPercent,
                out IntPtr ptr,
                out UIntPtr len);
            if (rc != 0)
            {
                if (ptr != IntPtr.Zero) nyzro_free_buffer(ptr, len);
                throw new InvalidOperationException($"nyzro_ml_pack_model failed ({rc}): {GetLastError()}");
            }
            return ConsumeOwnedJson(ptr, len, "{}");
        }

        public static NyzroMlModel OpenNzo(string nzoPath, string password = null)
        {
            if (string.IsNullOrEmpty(nzoPath)) throw new ArgumentException("nzoPath must not be empty", nameof(nzoPath));
            int rc = nyzro_ml_open_nzo(
                ToUtf8Z(nzoPath),
                string.IsNullOrEmpty(password) ? null : ToUtf8Z(password),
                out IntPtr h);
            if (rc != 0 || h == IntPtr.Zero) throw new InvalidOperationException($"nyzro_ml_open_nzo failed ({rc}): {GetLastError()}");
            return new NyzroMlModel(h);
        }

        public static NyzroMlModel OpenModel(string modelPath, NyzroMlMode mode = NyzroMlMode.Auto, uint vramBudgetMb = 0)
        {
            if (string.IsNullOrEmpty(modelPath)) throw new ArgumentException("modelPath must not be empty", nameof(modelPath));
            int rc = nyzro_ml_open_model(ToUtf8Z(modelPath), (uint)mode, vramBudgetMb, out IntPtr h);
            if (rc != 0 || h == IntPtr.Zero) throw new InvalidOperationException($"nyzro_ml_open_model failed ({rc}): {GetLastError()}");
            return new NyzroMlModel(h);
        }

        public static NyzroMlModel OpenSafetensors(string stPath, NyzroMlMode mode = NyzroMlMode.Auto, uint vramBudgetMb = 0)
        {
            if (string.IsNullOrEmpty(stPath)) throw new ArgumentException("stPath must not be empty", nameof(stPath));
            int rc = nyzro_ml_open_safetensors(ToUtf8Z(stPath), (uint)mode, vramBudgetMb, out IntPtr h);
            if (rc != 0 || h == IntPtr.Zero) throw new InvalidOperationException($"nyzro_ml_open_safetensors failed ({rc}): {GetLastError()}");
            return new NyzroMlModel(h);
        }

        public string StatsJson()
        {
            EnsureOpen();
            int rc = nyzro_ml_stats_json(_handle, out IntPtr ptr, out UIntPtr len);
            if (rc != 0)
            {
                if (ptr != IntPtr.Zero) nyzro_free_buffer(ptr, len);
                throw new InvalidOperationException($"nyzro_ml_stats_json failed ({rc}): {GetLastError()}");
            }
            return ConsumeOwnedJson(ptr, len, "{}");
        }

        public string ManifestJson()
        {
            EnsureOpen();
            int rc = nyzro_ml_manifest_json(_handle, out IntPtr ptr, out UIntPtr len);
            if (rc != 0)
            {
                if (ptr != IntPtr.Zero) nyzro_free_buffer(ptr, len);
                throw new InvalidOperationException($"nyzro_ml_manifest_json failed ({rc}): {GetLastError()}");
            }
            return ConsumeOwnedJson(ptr, len, "{}");
        }

        public float[] GemvF32(string tensorName, float[] x, int rows)
        {
            EnsureOpen();
            if (string.IsNullOrEmpty(tensorName)) throw new ArgumentException("tensorName must not be empty", nameof(tensorName));
            if (x == null) throw new ArgumentNullException(nameof(x));
            if (rows <= 0) throw new ArgumentOutOfRangeException(nameof(rows));
            var y = new float[rows];
            int rc = nyzro_ml_gemv_f32(_handle, ToUtf8Z(tensorName), x, (UIntPtr)x.Length, y, (UIntPtr)rows);
            if (rc != 0) throw new InvalidOperationException($"nyzro_ml_gemv_f32 failed ({rc}): {GetLastError()}");
            return y;
        }

        public ushort[] DecompressBf16(string tensorName, int numElems)
        {
            EnsureOpen();
            if (string.IsNullOrEmpty(tensorName)) throw new ArgumentException("tensorName must not be empty", nameof(tensorName));
            if (numElems <= 0) throw new ArgumentOutOfRangeException(nameof(numElems));
            var dst = new ushort[numElems];
            int rc = nyzro_ml_decompress_bf16(_handle, ToUtf8Z(tensorName), dst, (UIntPtr)numElems, out UIntPtr written);
            if (rc != 0) throw new InvalidOperationException($"nyzro_ml_decompress_bf16 failed ({rc}): {GetLastError()}");
            int got = (int)written.ToUInt64();
            if (got != dst.Length)
            {
                Array.Resize(ref dst, got);
            }
            return dst;
        }

        public void Dispose()
        {
            if (_disposed) return;
            _disposed = true;
            if (_handle != IntPtr.Zero)
            {
                nyzro_ml_close(_handle);
                _handle = IntPtr.Zero;
            }
        }
    }
}

namespace Nyzro.Vfs
{
    [Obsolete("Moved to Nyeo.Nyzro.NyzroMlMode")]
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
}
