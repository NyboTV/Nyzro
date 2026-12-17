/*
 * Nyzro Unreal Engine 5 GameInstance Subsystem (VFS + Blueprint Auto-Updater)
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Contact & Commercial Licensing: info@nyeo.eu
 */
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Async/Async.h"
#include "NyzroUnrealVfs.h"
#include "NyzroUpdaterSubsystem.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FNyzroUpdaterEvent, const FString&, JsonOrError);

/**
 * Drop-in UE5 GameInstanceSubsystem exposing Zero-Disk VFS mounts,
 * gameplay-safe frame-time budgeting, Ed25519-signed auto-updates,
 * resumable delta-chain downloads, and offline .nyzd patches to C++ & Blueprints.
 */
UCLASS(BlueprintType)
class NYZROVFS_API UNyzroUpdaterSubsystem : public UGameInstanceSubsystem
{
    GENERATED_BODY()

public:
    UPROPERTY(BlueprintAssignable, Category = "Nyzro|Updater")
    FNyzroUpdaterEvent OnUpdateProgress;

    UPROPERTY(BlueprintAssignable, Category = "Nyzro|Updater")
    FNyzroUpdaterEvent OnUpdateCompleted;

    UPROPERTY(BlueprintAssignable, Category = "Nyzro|Updater")
    FNyzroUpdaterEvent OnUpdateFailed;

    virtual void Deinitialize() override
    {
        CancelActiveUpdate();
        Mounts.Empty();
        nyzro::NyzroLicense::shutdown_all();
        Super::Deinitialize();
    }

    UFUNCTION(BlueprintCallable, Category = "Nyzro|Licensing")
    void SetLicenseKey(const FString& Key)
    {
        try
        {
            NyzroUE::SetLicenseKey(Key);
        }
        catch (const std::exception& Ex)
        {
            UE_LOG(LogTemp, Error, TEXT("Nyzro SetLicenseKey failed: %s"), UTF8_TO_TCHAR(Ex.what()));
        }
    }

    UFUNCTION(BlueprintCallable, Category = "Nyzro|Licensing")
    void SetAppId(const FString& AppId)
    {
        try
        {
            NyzroUE::SetAppId(AppId);
        }
        catch (const std::exception& Ex)
        {
            UE_LOG(LogTemp, Error, TEXT("Nyzro SetAppId failed: %s"), UTF8_TO_TCHAR(Ex.what()));
        }
    }

    UFUNCTION(BlueprintCallable, Category = "Nyzro|VFS")
    bool MountPack(const FString& MountKey, const FString& ArchivePath, const FString& Password, int32 CacheMb = 128)
    {
        try
        {
            NyzroUE::FNyzroArchiveMount Mount = NyzroUE::FNyzroArchiveMount::Mount(
                ArchivePath,
                Password,
                false,
                static_cast<uint32>(FMath::Max(1, CacheMb))
            );
            Mounts.Add(MountKey, MakeShared<NyzroUE::FNyzroArchiveMount>(MoveTemp(Mount)));
            return true;
        }
        catch (const std::exception& Ex)
        {
            UE_LOG(LogTemp, Error, TEXT("Nyzro MountPack failed: %s"), UTF8_TO_TCHAR(Ex.what()));
            return false;
        }
    }

    UFUNCTION(BlueprintCallable, Category = "Nyzro|VFS")
    void UnmountPack(const FString& MountKey)
    {
        Mounts.Remove(MountKey);
    }

    UFUNCTION(BlueprintCallable, Category = "Nyzro|VFS")
    void SetGameplaySafeBudget(const FString& MountKey, int32 MaxWorkers = 2, int32 MaxThroughputMbS = 200)
    {
        try
        {
            if (TSharedPtr<NyzroUE::FNyzroArchiveMount>* Found = Mounts.Find(MountKey))
            {
                if (Found->IsValid())
                {
                    (*Found)->SetBudget(
                        static_cast<uint32>(FMath::Max(0, MaxWorkers)),
                        static_cast<uint32>(FMath::Max(0, MaxThroughputMbS)),
                        false
                    );
                }
            }
        }
        catch (const std::exception& Ex)
        {
            UE_LOG(LogTemp, Error, TEXT("Nyzro SetGameplaySafeBudget failed: %s"), UTF8_TO_TCHAR(Ex.what()));
        }
    }

    UFUNCTION(BlueprintCallable, Category = "Nyzro|VFS")
    bool ContainsEntry(const FString& MountKey, const FString& RelPath) const
    {
        try
        {
            if (const TSharedPtr<NyzroUE::FNyzroArchiveMount>* Found = Mounts.Find(MountKey))
            {
                return Found->IsValid() && (*Found)->Contains(RelPath);
            }
        }
        catch (const std::exception& Ex)
        {
            UE_LOG(LogTemp, Error, TEXT("Nyzro ContainsEntry failed: %s"), UTF8_TO_TCHAR(Ex.what()));
        }
        return false;
    }

    UFUNCTION(BlueprintCallable, Category = "Nyzro|VFS")
    TArray<uint8> ReadEntryBytes(const FString& MountKey, const FString& RelPath) const
    {
        try
        {
            if (const TSharedPtr<NyzroUE::FNyzroArchiveMount>* Found = Mounts.Find(MountKey))
            {
                if (Found->IsValid())
                {
                    return (*Found)->ReadEntry(RelPath);
                }
            }
        }
        catch (const std::exception& Ex)
        {
            UE_LOG(LogTemp, Error, TEXT("Nyzro ReadEntryBytes failed: %s"), UTF8_TO_TCHAR(Ex.what()));
        }
        return TArray<uint8>();
    }

    UFUNCTION(BlueprintCallable, Category = "Nyzro|Updater")
    FString CheckForUpdate(const FString& ManifestUrlOrJson, const FString& CurrentVersion, const FString& PublicKeyB64 = TEXT(""))
    {
        try
        {
            FTCHARToUTF8 SrcUtf8(*ManifestUrlOrJson);
            FTCHARToUTF8 VerUtf8(*CurrentVersion);
            FTCHARToUTF8 PkUtf8(*PublicKeyB64);
            std::string Opts = std::string("{\"manifest_source\":\"") + EscapeJson(SrcUtf8.Get())
                + "\",\"current_version\":\"" + EscapeJson(VerUtf8.Get()) + "\"";
            if (!PublicKeyB64.IsEmpty())
            {
                Opts += std::string(",\"public_key_b64\":\"") + EscapeJson(PkUtf8.Get()) + "\"";
            }
            Opts += "}";
            const std::string Json = nyzro::NyzroAutoUpdater::check_json(Opts);
            return UTF8_TO_TCHAR(Json.c_str());
        }
        catch (const std::exception& Ex)
        {
            const std::string Esc = EscapeJson(Ex.what());
            return FString::Printf(TEXT("{\"error\":\"%s\"}"), UTF8_TO_TCHAR(Esc.c_str()));
        }
    }

    UFUNCTION(BlueprintCallable, Category = "Nyzro|Updater")
    void ApplyUpdateAsync(
        const FString& ManifestUrlOrJson,
        const FString& CurrentVersion,
        const FString& TargetArchivePath,
        const FString& PublicKeyB64 = TEXT(""),
        const FString& ArchivePassword = TEXT(""),
        const FString& RemountKey = TEXT("")
    )
    {
        if (!RemountKey.IsEmpty())
        {
            UnmountPack(RemountKey);
        }
        try
        {
            ActiveControl = MakeShared<nyzro::NyzroJobControl>();
        }
        catch (const std::exception& Ex)
        {
            OnUpdateFailed.Broadcast(UTF8_TO_TCHAR(Ex.what()));
            return;
        }
        TSharedPtr<nyzro::NyzroJobControl> CtrlCopy = ActiveControl;
        TWeakObjectPtr<UNyzroUpdaterSubsystem> WeakSelf(this);

        FTCHARToUTF8 SrcUtf8(*ManifestUrlOrJson);
        FTCHARToUTF8 VerUtf8(*CurrentVersion);
        FTCHARToUTF8 TgtUtf8(*TargetArchivePath);
        FTCHARToUTF8 PkUtf8(*PublicKeyB64);
        FTCHARToUTF8 PwdUtf8(*ArchivePassword);
        std::string Opts = std::string("{\"manifest_source\":\"") + EscapeJson(SrcUtf8.Get())
            + "\",\"current_version\":\"" + EscapeJson(VerUtf8.Get())
            + "\",\"target_archive\":\"" + EscapeJson(TgtUtf8.Get()) + "\"";
        if (!PublicKeyB64.IsEmpty()) Opts += std::string(",\"public_key_b64\":\"") + EscapeJson(PkUtf8.Get()) + "\"";
        if (!ArchivePassword.IsEmpty()) Opts += std::string(",\"password\":\"") + EscapeJson(PwdUtf8.Get()) + "\"";
        Opts += "}";

        Async(EAsyncExecution::ThreadPool, [WeakSelf, CtrlCopy, Opts, TargetArchivePath, ArchivePassword, RemountKey]()
        {
            try
            {
                const std::string Report = nyzro::NyzroAutoUpdater::apply(
                    Opts,
                    CtrlCopy.Get(),
                    [WeakSelf](const std::string& ProgressJson)
                    {
                        FString Msg = UTF8_TO_TCHAR(ProgressJson.c_str());
                        AsyncTask(ENamedThreads::GameThread, [WeakSelf, Msg]()
                        {
                            if (WeakSelf.IsValid()) WeakSelf->OnUpdateProgress.Broadcast(Msg);
                        });
                    }
                );
                FString ReportF = UTF8_TO_TCHAR(Report.c_str());
                AsyncTask(ENamedThreads::GameThread, [WeakSelf, ReportF, TargetArchivePath, ArchivePassword, RemountKey]()
                {
                    if (!WeakSelf.IsValid()) return;
                    if (!RemountKey.IsEmpty()) WeakSelf->MountPack(RemountKey, TargetArchivePath, ArchivePassword, 128);
                    WeakSelf->OnUpdateCompleted.Broadcast(ReportF);
                });
            }
            catch (const std::exception& Ex)
            {
                FString Err = UTF8_TO_TCHAR(Ex.what());
                AsyncTask(ENamedThreads::GameThread, [WeakSelf, Err]()
                {
                    if (WeakSelf.IsValid()) WeakSelf->OnUpdateFailed.Broadcast(Err);
                });
            }
        });
    }

    UFUNCTION(BlueprintCallable, Category = "Nyzro|Updater")
    FString ApplyLocalPatch(const FString& TargetArchivePath, const FString& PatchPathOrDir, const FString& Password = TEXT(""), const FString& RemountKey = TEXT(""))
    {
        if (!RemountKey.IsEmpty()) UnmountPack(RemountKey);
        try
        {
            FTCHARToUTF8 TgtUtf8(*TargetArchivePath);
            FTCHARToUTF8 PatUtf8(*PatchPathOrDir);
            FTCHARToUTF8 PwdUtf8(*Password);
            std::string Opts = std::string("{\"target_archive\":\"") + EscapeJson(TgtUtf8.Get())
                + "\",\"patch_path\":\"" + EscapeJson(PatUtf8.Get()) + "\"";
            if (!Password.IsEmpty()) Opts += std::string(",\"password\":\"") + EscapeJson(PwdUtf8.Get()) + "\"";
            Opts += "}";
            const std::string Report = nyzro::NyzroAutoUpdater::apply_local_patch(Opts);
            if (!RemountKey.IsEmpty()) MountPack(RemountKey, TargetArchivePath, Password, 128);
            return UTF8_TO_TCHAR(Report.c_str());
        }
        catch (const std::exception& Ex)
        {
            const std::string Esc = EscapeJson(Ex.what());
            return FString::Printf(TEXT("{\"error\":\"%s\"}"), UTF8_TO_TCHAR(Esc.c_str()));
        }
    }

    UFUNCTION(BlueprintCallable, Category = "Nyzro|Updater")
    void CancelActiveUpdate()
    {
        if (ActiveControl.IsValid()) ActiveControl->cancel();
    }

    UFUNCTION(BlueprintCallable, Category = "Nyzro|Updater")
    void SetUpdatePaused(bool bPaused)
    {
        if (ActiveControl.IsValid()) ActiveControl->set_paused(bPaused);
    }

private:
    static std::string EscapeJson(const char* In)
    {
        std::string Out;
        if (!In) return Out;
        for (const char* P = In; *P; ++P)
        {
            if (*P == '\\') Out += "\\\\";
            else if (*P == '"') Out += "\\\"";
            else if (*P == '\n') Out += "\\n";
            else if (*P == '\r') Out += "\\r";
            else Out += *P;
        }
        return Out;
    }

    TMap<FString, TSharedPtr<NyzroUE::FNyzroArchiveMount>> Mounts;
    TSharedPtr<nyzro::NyzroJobControl> ActiveControl;
};
