#include "CourtState.h"

#if !UE_BUILD_SHIPPING
#include "CourtMode.h"
#include "VaelRules.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformTime.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformProcess.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "TimerManager.h"

// Local diagnostics only. No network commands, game-state mutation or arbitrary file paths.
void ACourtState::StartSmokeProbe()
{
    FString Token;
    FGuid Id;
    if (!FParse::Value(FCommandLine::Get(),TEXT("FractureSmoke="),Token) ||
        !FGuid::ParseExact(Token,EGuidFormats::Digits,Id)) return;
    SmokePath = FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Smoke"),
        Id.ToString(EGuidFormats::Digits).ToLower(),FString::FromInt(FPlatformProcess::GetCurrentProcessId()));
    GetWorldTimerManager().SetTimer(SmokeTimer,this,&ACourtState::SampleDrill,.25f,true);
}

// Hold raw timestamps until shutdown. File writes inside Tick distort the
// interval distribution, particularly on machines with real-time indexing.
void ACourtState::MeasureServerFrame(int32 Humans)
{
    if (SmokePath.IsEmpty() || GetNetMode() != NM_DedicatedServer) return;
    if (Humans == 2 && DuelTimes.Num() < 65536)
        DuelTimes.Add(FPlatformTime::Seconds());
}

void ACourtState::SampleDrill()
{
    const ENetMode Mode = GetNetMode();
    if (Mode != NM_Client && Mode != NM_DedicatedServer) return;
    if (IFileManager::Get().FileExists(*(SmokePath+TEXT(".quit"))))
    {
        GetWorldTimerManager().ClearTimer(SmokeTimer);
        if (Mode == NM_DedicatedServer && !DuelTimes.IsEmpty())
        {
            FString Times;
            for (double Stamp : DuelTimes)
                Times += FString::Printf(TEXT("%.9f\n"), Stamp);
            FFileHelper::SaveStringToFile(Times, *(SmokePath+TEXT(".ticks")),
                FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        }
        FPlatformMisc::RequestExit(false);
        return;
    }
    int32 Team[2]{}, Bots[2]{}, Owned = -1, Players = 0, Active = 0, Hits = 0;
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        if (It->Team < 0 || It->Team > 1 || It->HasAuthority() != HasAuthority()) return;
        ++Team[It->Team];
        if (It->bDrillBot)
        {
            ++Bots[It->Team];
            if (It->HP > 0 && It->GetActorLocation().Size2D() < FractureRules::Radius) ++Active;
            if (HasAuthority() && It->LastContact >= 0) ++Hits;
        }
        if (It->IsPlayerControlled())
        {
            ++Players;
            if (It->IsLocallyControlled()) Owned = It->Team;
        }
    }
    const FString Row = FString::Printf(
        TEXT("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.3f,%.3f,%.3f\n"),
        Mode == NM_DedicatedServer ? 1 : 0, HasAuthority() ? 1 : 0, Players, Owned,
        Team[0],Team[1],Bots[0],Bots[1],Active,Hits,SunScore,MoonScore,GetServerWorldTimeSeconds());
    FFileHelper::SaveStringToFile(Row,*(SmokePath+TEXT(".csv")),
        FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,&IFileManager::Get(),FILEWRITE_Append);
}
#endif
