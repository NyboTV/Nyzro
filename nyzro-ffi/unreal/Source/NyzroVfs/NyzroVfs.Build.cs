// Copyright (c) 2026 Nyeo. All Rights Reserved.

using System.IO;
using UnrealBuildTool;

public class NyzroVfs : ModuleRules
{
    public NyzroVfs(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        bEnableExceptions = true;

        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "Projects" });

        // Copy Nyzro-SDK-vX.Y.Z/{include,cpp,bin,lib} into Plugins/NyzroVfs/ThirdParty/NyzroSDK/
        string SdkRoot = Path.GetFullPath(Path.Combine(ModuleDirectory, "../../ThirdParty/NyzroSDK"));
        PublicIncludePaths.Add(Path.Combine(SdkRoot, "include"));
        PublicIncludePaths.Add(Path.Combine(SdkRoot, "cpp"));

        if (Target.Platform == UnrealTargetPlatform.Win64)
        {
            string LibPath = Path.Combine(SdkRoot, "lib/win-x64/nyzro_sdk.lib");
            string DllPath = Path.Combine(SdkRoot, "bin/win-x64/nyzro_sdk.dll");
            if (File.Exists(LibPath))
            {
                PublicAdditionalLibraries.Add(LibPath);
            }
            if (File.Exists(DllPath))
            {
                PublicDelayLoadDLLs.Add("nyzro_sdk.dll");
                RuntimeDependencies.Add("$(BinaryOutputDir)/nyzro_sdk.dll", DllPath);
            }
        }
        else if (Target.Platform == UnrealTargetPlatform.Linux)
        {
            string SoPath = Path.Combine(SdkRoot, "bin/linux-x64/libnyzro_sdk.so");
            if (File.Exists(SoPath))
            {
                PublicAdditionalLibraries.Add(SoPath);
                RuntimeDependencies.Add("$(BinaryOutputDir)/libnyzro_sdk.so", SoPath);
            }
        }
        else if (Target.Platform == UnrealTargetPlatform.Mac)
        {
            string DylibPath = Path.Combine(SdkRoot, "bin/macos-arm64/libnyzro_sdk.dylib");
            if (File.Exists(DylibPath))
            {
                PublicAdditionalLibraries.Add(DylibPath);
                RuntimeDependencies.Add("$(BinaryOutputDir)/libnyzro_sdk.dylib", DylibPath);
            }
        }
        else if (Target.Platform == UnrealTargetPlatform.Android)
        {
            string Arm64So = Path.Combine(SdkRoot, "bin/android-arm64/libnyzro_sdk.so");
            if (File.Exists(Arm64So))
            {
                PublicAdditionalLibraries.Add(Arm64So);
            }
        }
    }
}
