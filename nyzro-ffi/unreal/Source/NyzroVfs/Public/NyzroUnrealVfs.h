/*
 * Nyzro Unreal Engine 5 C++ Runtime Wrapper
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Contact & Commercial Licensing: info@nyeo.eu
 */
#pragma once

#include "CoreMinimal.h"
#include "NyzroGameVfs.hpp"

#include <string>
#include <vector>

namespace NyzroUE
{
    inline FString SdkVersion()
    {
        return UTF8_TO_TCHAR(nyzro::NyzroLicense::sdk_version().c_str());
    }

    inline void SetLicenseKey(const FString& Key)
    {
        if (Key.IsEmpty())
        {
            nyzro::NyzroLicense::clear_license_key();
            return;
        }
        FTCHARToUTF8 Utf8(*Key);
        nyzro::NyzroLicense::set_license_key(Utf8.Get());
    }

    inline void SetAppId(const FString& AppId)
    {
        if (AppId.IsEmpty())
        {
            nyzro::NyzroLicense::clear_app_id();
            return;
        }
        FTCHARToUTF8 Utf8(*AppId);
        nyzro::NyzroLicense::set_app_id(Utf8.Get());
    }

    class FNyzroArchiveMount final
    {
    public:
        static FNyzroArchiveMount Mount(
            const FString& ArchivePath,
            const FString& Password = FString(),
            bool bUseGpu = false,
            uint32 CacheMb = 128
        )
        {
            FTCHARToUTF8 PathUtf8(*ArchivePath);
            FTCHARToUTF8 PwUtf8(*Password);
            FNyzroArchiveMount Wrapper;
            Wrapper.MountHandle = nyzro::NyzroArchiveMount::mount(
                PathUtf8.Get(),
                Password.IsEmpty() ? std::string() : std::string(PwUtf8.Get()),
                bUseGpu,
                CacheMb
            );
            // Default to gameplay-safe CPU/I/O limits so background reads never spike frame times.
            Wrapper.MountHandle.set_gameplay_safe_budget();
            return Wrapper;
        }

        bool IsOpen() const noexcept { return MountHandle.is_open(); }

        void SetBudget(uint32 MaxConcurrentDecodes, uint32 MaxThroughputMbS, bool bAllowGpu = false) const
        {
            MountHandle.set_budget(MaxConcurrentDecodes, MaxThroughputMbS, bAllowGpu, false);
        }

        bool Contains(const FString& RelPath) const
        {
            FTCHARToUTF8 PathUtf8(*RelPath);
            return MountHandle.contains(PathUtf8.Get());
        }

        TArray<uint8> ReadEntry(const FString& RelPath) const
        {
            FTCHARToUTF8 PathUtf8(*RelPath);
            const std::vector<uint8_t> Data = MountHandle.read(PathUtf8.Get());
            TArray<uint8> Out;
            Out.Append(Data.data(), static_cast<int32>(Data.size()));
            return Out;
        }

        TArray<uint8> ReadRange(const FString& RelPath, uint64 Offset, uint32 Length) const
        {
            FTCHARToUTF8 PathUtf8(*RelPath);
            const std::vector<uint8_t> Data = MountHandle.read_range(
                PathUtf8.Get(),
                Offset,
                static_cast<size_t>(Length)
            );
            TArray<uint8> Out;
            Out.Append(Data.data(), static_cast<int32>(Data.size()));
            return Out;
        }

        FString ListDirJson(const FString& DirPrefix = FString()) const
        {
            FTCHARToUTF8 PrefixUtf8(*DirPrefix);
            const std::string Json = MountHandle.list_dir(
                DirPrefix.IsEmpty() ? std::string() : std::string(PrefixUtf8.Get())
            );
            return UTF8_TO_TCHAR(Json.c_str());
        }

    private:
        nyzro::NyzroArchiveMount MountHandle;
    };

    inline FString ApplyDeltaPatch(
        const FString& OldNzo,
        const FString& PatchNyzd,
        const FString& OutputNewNzo
    )
    {
        FTCHARToUTF8 OldUtf8(*OldNzo);
        FTCHARToUTF8 PatchUtf8(*PatchNyzd);
        FTCHARToUTF8 OutUtf8(*OutputNewNzo);
        const std::string Report = nyzro::NyzroArchiver::apply_delta_patch(
            OldUtf8.Get(),
            PatchUtf8.Get(),
            OutUtf8.Get()
        );
        return UTF8_TO_TCHAR(Report.c_str());
    }
}
