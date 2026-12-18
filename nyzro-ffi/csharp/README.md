# Nyzro SDK for .NET (`Nyeo.Nyzro.Sdk`)

Pure-Rust lossless **Zero-Disk Game VFS (`.nzo`)**, **Binary Delta Patching (`.nyzd`)**, **Async NVMe**, and **HTTP-Range Streaming** for **.NET, MonoGame, Stride, FNA, Godot 4 C#, and Custom Game Launchers**.

Pre-bundled with native runtime libraries (`runtimes/win-x64/native/nyzro_sdk.dll`, `runtimes/linux-x64/native/libnyzro_sdk.so`, and macOS ARM64 when available) for instant zero-configuration `DllImport("nyzro_sdk")` resolution.

## Installation

```bash
dotnet add package Nyeo.Nyzro.Sdk
```

## Quickstart

```csharp
using System;
using System.IO;
using Nyeo.Nyzro;

Console.WriteLine("Nyzro SDK: " + NyzroLicense.SdkVersion());

// Optional: activate an offline Ed25519 commercial license key
// NyzroLicense.SetLicenseKey("NYZLIC-2. ...");

// Mount a compressed .nzo pack and stream entries directly into memory
using (var mount = NyzroArchiveMount.Open("assets.nzo"))
using (var stream = mount.OpenEntryStream("config/settings.json"))
using (var reader = new StreamReader(stream))
{
    string json = reader.ReadToEnd();
    Console.WriteLine($"Read {json.Length} chars with zero disk extraction.");
}
```

## Supported Targets

- `netstandard2.0` (.NET Framework 4.6.1+, Mono, legacy MonoGame/FNA)
- `net8.0` (.NET 8/9+, Godot 4 .NET, Stride, modern MonoGame, WPF/WinUI, ASP.NET Patch Servers)

## Licensing

- **Free for 30-day local evaluation & hobby projects** with under 50,000 EUR annual revenue.
- **Commercial Indie / Studio / Enterprise offline keys (`NYZLIC-2`)**: https://nyeo.eu/nyzro
- Full license terms: see `LICENSE_SDK_COMMERCIAL.md` inside the package.
- Documentation & Benchmarks: https://github.com/NyboTV/Nyzro
