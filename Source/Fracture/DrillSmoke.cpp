#include "CourtState.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

#if !UE_BUILD_SHIPPING
#include "CourtMode.h"
#include "CourtMovement.h"
#include "VaelRules.h"
#include "EngineUtils.h"
#include "Engine/GameViewportClient.h"
#include "UnrealClient.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/NetDriver.h"
#include "Engine/NetConnection.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerState.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformTime.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformProcess.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "TimerManager.h"

// A private local smoke ID isolates files. Driving also requires an offscreen process and a local start signal.
void ACourtState::StartSmokeProbe()
{
    FString Token;
    FGuid Id;
    if (!FParse::Value(FCommandLine::Get(),TEXT("FractureSmoke="),Token) ||
        !FGuid::ParseExact(Token,EGuidFormats::Digits,Id)) return;
    bDriveRequested = FParse::Param(FCommandLine::Get(),TEXT("FractureMotion")) &&
        FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        FParse::Param(FCommandLine::Get(),TEXT("unattended")) &&
        (FParse::Param(FCommandLine::Get(),TEXT("nullrhi")) ||
         (FParse::Param(FCommandLine::Get(),TEXT("CourtRenderTest")) &&
          FParse::Param(FCommandLine::Get(),TEXT("FullCourt")) &&
          FParse::Param(FCommandLine::Get(),TEXT("nosound")) &&
          FParse::Param(FCommandLine::Get(),TEXT("d3d11")) &&
          GetNetMode()==NM_Client));
    bFullCourt = bDriveRequested && FParse::Param(FCommandLine::Get(),TEXT("FullCourt"));
    SmokePath = FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Smoke"),
        Id.ToString(EGuidFormats::Digits).ToLower(),FString::FromInt(FPlatformProcess::GetCurrentProcessId()));
    GetWorldTimerManager().SetTimer(SmokeTimer,this,&ACourtState::SampleDrill,.25f,true);
}

// Hold raw timestamps until shutdown. File writes inside Tick distort the
// interval distribution, particularly on machines with real-time indexing.
void ACourtState::MeasureServerFrame(int32 Humans)
{
    if (SmokePath.IsEmpty() || !HasAuthority()) return;
    if (Humans == (bFullCourt ? 2*CourtTeamSize() : 2) && (!bFullCourt || (DriveStart && !bSamplingEnded)) && DuelTimes.Num() < 65536)
    {
        TRACE_CPUPROFILER_EVENT_SCOPE(Fracture_HostSample);
        const int32 Index = DuelTimes.Add(FPlatformTime::Seconds());
        if (!bFullCourt || AuthorityFrames.Num()>=60000) return;
        // Look without allocating prediction state or changing the movement pipeline.
        for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
        {
            if (!It->IsPlayerControlled() || It->IsLocallyControlled()) continue;
            const APlayerState* PS = It->GetPlayerState();
            const UCharacterMovementComponent* Move = It->GetCharacterMovement();
            if (!PS || !Move || !Move->HasPredictionData_Server()) continue;
            const auto* Data = Move->GetPredictionData_Server_Character();
            const FVector Pos = It->GetActorLocation();
            AuthorityFrames.Add(FAuthorityFrame{PS->GetPlayerId(),Index,
                Data->LastReceivedClientTimeStamp, Data->CurrentClientTimeStamp,
                Pos.X, Pos.Y, It->HP > 0 ? It->GetVelocity().Size2D() : 0.,
                It->ReplicationPasses,It->GetNetUpdateFrequency()});
        }
    }
}

float ACourtState::DriveTime() const
{
    return DriveStart > 0 ? float(FPlatformTime::Seconds()-DriveStart) : -1.f;
}

void AVaelPawn::PreReplication(IRepChangedPropertyTracker& Tracker)
{
    Super::PreReplication(Tracker);
    ++ReplicationPasses;
}

void ACourtState::RecordRemoteMove(bool bMoving,int32 PlayerId)
{
    if (DriveStart && !bSamplingEnded && GetNetMode()==NM_Client && RemoteMoveTimes.Num()<65536)
    {
        RemoteMoveTimes.Add((bMoving ? 1. : -1.) * FPlatformTime::Seconds());
        if (bFullCourt) MoverIds.Add(PlayerId);
    }
}

// Keep PNG compression off the game thread during dedicated visual runs.
void ACourtState::SaveFilmFrame(int32 Width, int32 Height, const TArray<FColor>& Pixels)
{
    if (!Film || bSamplingEnded || FilmTimes.Num()>=900) return;
    if (Width!=1280 || Height!=720 || Pixels.Num()!=Width*Height || Film->IsError())
    {
        UE_LOG(LogTemp,Error,TEXT("Court film size or write failure"));
        Film.Reset();
        return;
    }
    FilmTimes.Add(FPlatformTime::Seconds());
    Film->Serialize(const_cast<FColor*>(Pixels.GetData()),Pixels.Num()*sizeof(FColor));
}

// Compare the proxy capsule to the smoothed model at the same point in every pawn tick.
void ACourtState::RecordProxyFrame(const AVaelPawn& Pawn)
{
    if (!bFullCourt || !DriveStart || bSamplingEnded || ProxyFrames.Num()>=100000 ||
        GetNetMode()!=NM_Client || !Pawn.IsPlayerControlled()) return;
    // Measure game-thread cadence once per frame, independent of proxy tick order.
    if (LastProbeFrame != GFrameCounter && ClientFrames.Num()<16384)
    {
        TRACE_CPUPROFILER_EVENT_SCOPE(Fracture_ViewSample);
        ClientFrames.Add(FPlatformTime::Seconds());
        ClientFrameIds.Add(GFrameCounter);
        if (Film && FilmTimes.Num()<900) FScreenshotRequest::RequestScreenshot(false);
        LastProbeFrame = GFrameCounter;
    }
    if (const APlayerState* PS = Pawn.GetPlayerState())
        ProxyFrames.Add(FProxyFrame{PS->GetPlayerId(), FPlatformTime::Seconds(),
            Pawn.GetActorLocation(), Pawn.GetMesh()->GetComponentLocation(),
            Pawn.HP > 0 ? Pawn.GetVelocity() : FVector::ZeroVector,
            CastChecked<UCourtMovement>(Pawn.GetCharacterMovement())->VisualShift(),
            CastChecked<UCourtMovement>(Pawn.GetCharacterMovement())->TrialShift()});
}

void ACourtState::RecordEye(const AVaelPawn& Pawn,FVector Eye,FVector Shift,FVector Reference)
{
    if (bFullCourt && DriveStart && !bSamplingEnded && EyeSamples.Num()<16384)
        EyeSamples.Add(FEyeSample{GFrameCounter,Pawn.GetActorLocation(),Eye,Shift,Reference});
}

void ACourtState::SampleDrill()
{
    TRACE_CPUPROFILER_EVENT_SCOPE(Fracture_SampleDrill);
    const ENetMode Mode = GetNetMode();
    if (Mode == NM_Standalone) return;
    if (IFileManager::Get().FileExists(*(SmokePath+TEXT(".quit"))))
    {
        GetWorldTimerManager().ClearTimer(SmokeTimer);
        if (SampleWrite.IsValid()) SampleWrite.Wait();
        if (Film)
        {
            UGameViewportClient::OnScreenshotCaptured().RemoveAll(this);
            if (Film->Close())
            {
                FString Times;
                for (double T : FilmTimes) Times.Appendf(TEXT("%.9f\n"),T);
                FFileHelper::SaveStringToFile(Times,*(SmokePath+TEXT(".film")),
                    FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
            }
            Film.Reset();
        }
        const TArray<double>& Stamps = HasAuthority() ? DuelTimes : RemoteMoveTimes;
        if (!Stamps.IsEmpty())
        {
            FString Times;
            Times.Reserve(Stamps.Num()*32);
            for (int32 I=0; I<Stamps.Num(); ++I)
            {
                if (bFullCourt && !HasAuthority()) Times.Appendf(TEXT("%d,"),MoverIds[I]);
                Times.Appendf(TEXT("%.9f\n"),Stamps[I]);
            }
            FFileHelper::SaveStringToFile(Times, *(SmokePath+(HasAuthority() ? TEXT(".ticks") : TEXT(".updates"))),
                FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        }
        if (!EyeSamples.IsEmpty())
        {
            FString Rows;
            for (const FEyeSample& F : EyeSamples)
                Rows.Appendf(TEXT("%llu,%.6f,%.6f,%.6f\n"),static_cast<unsigned long long>(F.Frame),
                    F.Reference.X,F.Reference.Y,F.Reference.Z);
            FFileHelper::SaveStringToFile(Rows,*(SmokePath+TEXT(".eye23")),
                FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
            Rows.Reset();
            Rows.Reserve(EyeSamples.Num()*112);
            for (const FEyeSample& F : EyeSamples)
                Rows.Appendf(TEXT("%llu,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f\n"),
                    static_cast<unsigned long long>(F.Frame), F.Location.X,F.Location.Y,F.Location.Z,
                    F.Eye.X,F.Eye.Y,F.Eye.Z,F.Shift.X,F.Shift.Y,F.Shift.Z);
            FFileHelper::SaveStringToFile(Rows,*(SmokePath+TEXT(".eye")),
                FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        }
        if (!ClientFrames.IsEmpty())
        {
            FString Times;
            for (uint64 Frame : ClientFrameIds)
                Times.Appendf(TEXT("%llu\n"),static_cast<unsigned long long>(Frame));
            FFileHelper::SaveStringToFile(Times, *(SmokePath+TEXT(".frameids")),
                FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
            Times.Reset();
            for (double Stamp : ClientFrames) Times.Appendf(TEXT("%.9f\n"),Stamp);
            FFileHelper::SaveStringToFile(Times, *(SmokePath+TEXT(".frames")),
                FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        }
        if (!AuthorityFrames.IsEmpty())
        {
            FString Rows;
            Rows.Reserve(AuthorityFrames.Num()*80);
            for (const FAuthorityFrame& F : AuthorityFrames)
                Rows.Appendf(TEXT("%d,%d,%.9f,%.9f,%.3f,%.3f,%.3f,%u,%.2f\n"),
                    F.Id,F.Tick,F.Received,F.Processed,F.X,F.Y,F.Speed,F.Passes,F.Frequency);
            FFileHelper::SaveStringToFile(Rows,*(SmokePath+TEXT(".moves")),
                FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        }
        if (!ProxyFrames.IsEmpty())
        {
            FString Rows;
            Rows.Reserve(ProxyFrames.Num()*96);
            for (const FProxyFrame& F : ProxyFrames)
                Rows.Appendf(TEXT("%d,%.9f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f\n"),
                    F.Id,F.Seconds,F.Location.X,F.Location.Y,F.Mesh.X,F.Mesh.Y,F.Velocity.X,F.Velocity.Y);
            FFileHelper::SaveStringToFile(Rows,*(SmokePath+TEXT(".visual")),
                FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
            if (UCourtMovement::UsesContinuity())
            {
                Rows.Reset();
                for (const FProxyFrame& F : ProxyFrames)
                    Rows.Appendf(TEXT("%d,%.9f,%.5f,%.5f\n"),F.Id,F.Seconds,F.Shift.X,F.Shift.Y);
                FFileHelper::SaveStringToFile(Rows,*(SmokePath+TEXT(".shift")),
                    FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
                Rows.Reset();
                for (const FProxyFrame& F : ProxyFrames)
                    Rows.Appendf(TEXT("%d,%.9f,%.5f,%.5f\n"),F.Id,F.Seconds,F.Trial.X,F.Trial.Y);
                FFileHelper::SaveStringToFile(Rows,*(SmokePath+TEXT(".trial")),
                    FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
            }
        }
        FPlatformMisc::RequestExit(false);
        return;
    }
    if (bDriveRequested && !DriveStart && IFileManager::Get().FileExists(*(SmokePath+TEXT(".drive"))))
    {
        if (bFullCourt && HasAuthority() && FParse::Param(FCommandLine::Get(),TEXT("CourtFastReplication")))
        {
            for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
                if (It->IsPlayerControlled()) It->SetNetUpdateFrequency(160.f);
        }
        if (bFullCourt && GetNetMode()==NM_Client &&
            FParse::Param(FCommandLine::Get(),TEXT("CourtRenderTest")) &&
            FParse::Param(FCommandLine::Get(),TEXT("CourtFilm")))
        {
            Film.Reset(IFileManager::Get().CreateFileWriter(*(SmokePath+TEXT(".bgra")),FILEWRITE_NoReplaceExisting));
            if (Film) UGameViewportClient::OnScreenshotCaptured().AddUObject(this,&ACourtState::SaveFilmFrame);
        }
        DriveStart = FPlatformTime::Seconds();
    }
    if (bFullCourt && DriveStart && !bSamplingEnded && IFileManager::Get().FileExists(*(SmokePath+TEXT(".end"))))
    {
        bSamplingEnded = true;
        if (!HasAuthority())
            for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
                if (It->GetLocalRole()==ROLE_AutonomousProxy)
                    CastChecked<UCourtMovement>(It->GetCharacterMovement())->ReportFollow();
        if (HasAuthority())
            for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
                if (const auto* Player = It->GetPlayerState())
                    CastChecked<UCourtMovement>(It->GetCharacterMovement())->ReportBurst(Player->GetPlayerId());
    }
    FString Motion;
    int32 Fields = 0, Displayed = 0;
    int32 Team[2]{}, Bots[2]{}, Owned = -1, Players = 0, Active = 0, Hits = 0;
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        if (It->Team < 0 || It->Team > 1 || It->HasAuthority() != HasAuthority()) return;
        ++Team[It->Team];
        if (It->FinishCount && It->FinishAt>=0 && It->FinishAt!=It->LoggedFinish)
        {
            It->LoggedFinish=It->FinishAt;
            const auto* OwnerState=It->GetPlayerState();
            UE_LOG(LogTemp,Display,TEXT("Court finish %d %d %.6f %d"),
                OwnerState ? OwnerState->GetPlayerId() : -1,int32(It->IsLocallyControlled()),
                It->FinishAt,int32(It->FinishCount));
        }
        if (bFullCourt && DriveStart && !bSamplingEnded)
        {
            Fields += It->HP>0 && It->DawnUntil>GetServerWorldTimeSeconds();
            Displayed += It->ShowsDawn();
        }
        if (It->bDrillBot)
        {
            ++Bots[It->Team];
            if (It->HP > 0 && It->GetActorLocation().Size2D() < FractureRules::Radius) ++Active;
            if (HasAuthority() && It->LastContact >= 0) ++Hits;
        }
        if (It->IsPlayerControlled())
        {
            if (DriveStart && !bSamplingEnded && (HasAuthority() || It->IsLocallyControlled()))
            {
                const FVector Pos = It->GetActorLocation(), V = It->GetVelocity();
                const APlayerState* PS = It->GetPlayerState();
                const UNetDriver* Driver = GetWorld()->GetNetDriver();
                const UNetConnection* Link = Driver ? Driver->ServerConnection.Get() : nullptr;
                if (bFullCourt) Motion.Appendf(TEXT("%d,"),PS ? PS->GetPlayerId() : -1);
                Motion += FString::Printf(TEXT("%.3f,%d,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.3f,%.3f,%.3f,%.2f,%d,%d\n"),
                    DriveTime(),It->Team,Pos.X,Pos.Y,Pos.Z,V.X,V.Y,V.Z,It->HP,It->LastSwing,
                    It->VeilUntil,It->RallyUntil,PS ? PS->GetPingInMilliseconds() : -1.f,
                    Link ? Link->InBytesPerSecond : -1, Link ? Link->OutBytesPerSecond : -1);
            }
            ++Players;
            if (Winner>=0 && It->Result.Ready)
            {
                const auto& R = It->Result;
                const auto* Identity = It->GetPlayerState();
                UE_LOG(LogTemp,Display,TEXT("Court final %d %d %d %d %.3f %.3f %d %d"),
                    Identity ? Identity->GetPlayerId() : -1,It->Team,Winner,int32(It->IsLocallyControlled()),
                    R.OnPoint,R.Damage,R.FinalBlows,R.Defeats);
            }
            if (It->IsLocallyControlled())
            {
                Owned = It->Team;
                if (bFullCourt && DriveStart && !bSamplingEnded)
                {
                    const float Clock = GetServerWorldTimeSeconds();
                    UE_LOG(LogTemp,Display,TEXT("Court dawn %.3f %.2f %.3f %.3f %d %.2f"),
                        DriveTime(),It->Charge,It->DawnUntil-Clock,It->GuardUntil-Clock,
                        int32(It->ShowsDawn()),It->HP);
                    UE_LOG(LogTemp,Display,TEXT("Court status %d %d %.3f %.2f"),int32(PointStatus),
                        int32(It->Impact.HurtSector),It->Impact.HurtAt,It->HP);
                    UE_LOG(LogTemp,Display,TEXT("Court recap %.2f %d %d %.3f %.2f"),It->HP,
                        It->RecapHits,It->RecapSources,It->RecapDuration,It->LastLoss);
                }
            }
        }
    }
    if (bFullCourt && DriveStart && !bSamplingEnded)
        UE_LOG(LogTemp,Display,TEXT("Court fields %d %d"),Fields,Displayed);
    const FString Row = FString::Printf(
        TEXT("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.3f,%.3f,%.3f\n"),
        Mode != NM_Client ? 1 : 0, HasAuthority() ? 1 : 0, Players, Owned,
        Team[0],Team[1],Bots[0],Bots[1],Active,Hits,SunScore,MoonScore,GetServerWorldTimeSeconds());
    // Keep sampling on the game thread. Only owned strings cross into the
    // writer. A per-process chain preserves ordering even if a file stalls.
    auto Write = [Path=SmokePath,Data=MoveTemp(Motion),Row]()
    {
        TRACE_CPUPROFILER_EVENT_SCOPE(Fracture_WriteSample);
        auto Append = [&](const FString& Text,const TCHAR* Extension)
        {
            // The Python session polls complete newline-terminated rows during play.
            // Permit that reader even if it opened the file just before this append.
            if (!FFileHelper::SaveStringToFile(Text,*(Path+Extension),
                FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,&IFileManager::Get(),FILEWRITE_Append|FILEWRITE_AllowRead))
            {
                UE_LOG(LogTemp,Error,TEXT("Court sample write failed %s"),Extension);
            }
        };
        if (!Data.IsEmpty()) Append(Data,TEXT(".motion"));
        Append(Row,TEXT(".csv"));
    };
    if (!bFullCourt) Write();
    else if (SampleWrite.IsValid())
        SampleWrite = UE::Tasks::Launch(UE_SOURCE_LOCATION,MoveTemp(Write),
            UE::Tasks::Prerequisites(SampleWrite),UE::Tasks::ETaskPriority::BackgroundNormal);
    else
        SampleWrite = UE::Tasks::Launch(UE_SOURCE_LOCATION,MoveTemp(Write),
            UE::Tasks::ETaskPriority::BackgroundNormal);
}
#endif
