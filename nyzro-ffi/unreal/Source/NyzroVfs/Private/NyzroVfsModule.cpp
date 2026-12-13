/*
 * Nyzro Unreal Engine 5 Plugin Module Registration
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Contact & Commercial Licensing: info@nyeo.eu
 */

#include "CoreMinimal.h"
#include "HAL/PlatformProcess.h"
#include "Interfaces/IPluginManager.h"
#include "Logging/LogMacros.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"

class FNyzroVfsModule : public IModuleInterface
{
public:
    virtual void StartupModule() override
    {
        const TSharedPtr<IPlugin> Plugin = IPluginManager::Get().FindPlugin(TEXT("NyzroVfs"));
        if (!Plugin.IsValid())
        {
            UE_LOG(LogTemp, Warning, TEXT("NyzroVfs plugin descriptor not found via IPluginManager."));
            return;
        }

        const FString BinBase = FPaths::Combine(Plugin->GetBaseDir(), TEXT("ThirdParty/NyzroSDK/bin"));
        FString LibPath;
#if PLATFORM_WINDOWS
        LibPath = FPaths::Combine(BinBase, TEXT("win-x64/nyzro_sdk.dll"));
#elif PLATFORM_LINUX
        LibPath = FPaths::Combine(BinBase, TEXT("linux-x64/libnyzro_sdk.so"));
#elif PLATFORM_MAC
        LibPath = FPaths::Combine(BinBase, TEXT("macos-arm64/libnyzro_sdk.dylib"));
#endif

        if (LibPath.IsEmpty())
        {
            return;
        }

        if (!FPaths::FileExists(LibPath))
        {
            UE_LOG(LogTemp, Warning, TEXT("Nyzro SDK native library not found at: %s"), *LibPath);
            return;
        }

        LibraryHandle = FPlatformProcess::GetDllHandle(*LibPath);
        if (LibraryHandle == nullptr)
        {
            UE_LOG(LogTemp, Warning, TEXT("Failed to load Nyzro SDK native library from: %s"), *LibPath);
        }
    }

    virtual void ShutdownModule() override
    {
        if (LibraryHandle != nullptr)
        {
            FPlatformProcess::FreeDllHandle(LibraryHandle);
            LibraryHandle = nullptr;
        }
    }

private:
    void* LibraryHandle = nullptr;
};

IMPLEMENT_MODULE(FNyzroVfsModule, NyzroVfs)
