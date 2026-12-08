// Nyzro C# / Unity / Godot .NET Stream Starter Example
// Compile with: csc /unsafe- csharp_unity_stream.cs ..\csharp\NyzroSdk.cs
using System;
using System.IO;
using System.Text;
using Nyeo.Nyzro;

public static class CSharpUnityStreamExample
{
    public static void Main(string[] args)
    {
        Console.WriteLine("Nyzro SDK v" + NyzroLicense.SdkVersion());
        Console.WriteLine("License: " + NyzroLicense.StatusJson());

        byte[] payload = Encoding.UTF8.GetBytes("Unity AssetBundle Header + Streaming Audio Data");
        byte[] packed = NyzroBufferCodec.Compress(payload, "bundle.dat", NyzroProfile.GameVfs, useGpu: true);
        byte[] unpacked = NyzroBufferCodec.Decompress(packed, useGpu: true);
        Console.WriteLine("Buffer roundtrip ok: " + (unpacked.Length == payload.Length));

        if (args.Length >= 1)
        {
            using (var mount = NyzroArchiveMount.Mount(args[0], cacheMb: 64))
            {
                Console.WriteLine("Entries: " + mount.EntryCount);
                if (mount.EntryCount > 0)
                {
                    string first = mount.EntryPathAt(0);
                    using (NyzroEntryStream stream = mount.OpenStream(first))
                    {
                        byte[] head = new byte[Math.Min(64, (int)stream.Length)];
                        int read = stream.Read(head, 0, head.Length);
                        Console.WriteLine("Streamed " + read + " bytes from " + first);
                    }
                }
            }
        }
    }
}
