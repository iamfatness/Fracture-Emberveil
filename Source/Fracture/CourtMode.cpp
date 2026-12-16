#include "CourtMode.h"
#include "CourtSynth.h"
#include "UnrealClient.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#endif
#include "CourtState.h"
#include "Drill.h"
#include "EngineUtils.h"
#include "Engine/Canvas.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerState.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

ACourtMode::ACourtMode()
{
    GameStateClass = ACourtState::StaticClass();
    DefaultPawnClass = AVaelPawn::StaticClass();
    HUDClass = ACourtHUD::StaticClass();
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.bStartWithTickEnabled = true;
}

namespace
{
    FractureRules::Roster ReadRoster(UWorld* World)
    {
        FractureRules::Roster Roster;
        for (TActorIterator<AVaelPawn> It(World); It; ++It)
        {
            const bool bUnique = Roster.Add(It->Team,It->Lane,It->IsPlayerControlled());
            ensure(bUnique);
        }
        return Roster;
    }

    FTransform Home(int32 Side, int32 Lane)
    {
        const float Sign = Side ? -1.f : 1.f;
        return FTransform(FRotator(0,Side ? 180 : 0,0),
            FVector(-1440*Sign,FractureRules::LaneY(Lane)*Sign,100));
    }

    void FillDrill(UWorld* World, FractureRules::Roster Roster)
    {
        for (int32 Side = 0; Side < 2; ++Side)
        {
            for (int32 Lane = Roster.FreeLane(Side,false); Lane >= 0; Lane = Roster.FreeLane(Side,false))
            {
                FActorSpawnParameters Params;
                Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
                AVaelPawn* Bot = World->SpawnActor<AVaelPawn>(AVaelPawn::StaticClass(),Home(Side,Lane),Params);
                if (!Bot) break;
                Bot->Team = Side;
                Bot->Lane = Lane;
                Bot->SetDrillBot(true);
                Bot->SpawnAtHome();
                Roster.Add(Side,Lane,false);
            }
        }
    }
}

void ACourtMode::RestartPlayer(AController* Player)
{
    if (!IsValid(Player) || Player->GetPawn() || !Player->IsPlayerController()) return;
    const auto Roster = ReadRoster(GetWorld());
    int32 Side = Roster.JoinSide();
#if UE_BUILD_DEVELOPMENT
    if (GetNetMode()==NM_Standalone && FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")) &&
        FParse::Param(FCommandLine::Get(),TEXT("CaptureMoon"))) Side = 1;
#endif
    const int32 Lane = Roster.FreeLane(Side,true);
    if (Lane < 0) return;
    // Transfer the existing pawn, including defeat timer, charge and position.
    // Reconnecting must not provide a fresh health bar during an active fight.
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        if (It->Team != Side || It->Lane != Lane || It->GetController()) continue;
        const FRotator Facing = It->GetActorRotation();
        // FinishRestartPlayer performs possession as in RestartPlayerAtTransform.
        Player->SetPawn(*It);
        FinishRestartPlayer(Player,Facing);
        if (Player->GetPawn() == *It)
        {
            It->SetDrillBot(false);
        }
        return;
    }
    RestartPlayerAtTransform(Player,Home(Side,Lane));
    if (AVaelPawn* Pawn = Cast<AVaelPawn>(Player->GetPawn()))
    {
        Pawn->Team = Side;
        Pawn->Lane = Lane;
        Pawn->SpawnAtHome();
    }
}

void ACourtMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    TRACE_CPUPROFILER_EVENT_SCOPE(Fracture_Dominion);
    ACourtState* State = GetWorld()->GetGameState<ACourtState>();
    if (!State) return;
    State->SampleAuthority();
    const auto Roster = ReadRoster(GetWorld());
#if !UE_BUILD_SHIPPING
    State->MeasureServerFrame(Roster.Players[0]+Roster.Players[1]);
#endif
    if (Roster.Players[0]+Roster.Players[1] == 0)
    {
        for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It) It->Destroy();
        if (State->SunScore > 0 || State->MoonScore > 0) State->ResetRound();
        return;
    }
    // Logout may destroy the old pawn or leave it unpossessed.
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
        if (!It->GetController() && !It->bDrillBot) It->SetDrillBot(true);
    FillDrill(GetWorld(),Roster);
#if !UE_BUILD_SHIPPING
    if (State->WaitingForCourt()) return;
#endif
    if (State->Winner >= 0)
    {
        if (State->GetServerWorldTimeSeconds() < State->RestartAt) return;
        // Vacate all old slots before placing the first returning pawn.
        for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
            It->SetActorEnableCollision(false);
        for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
            It->ResetForRound();
        State->ResetRound();
        return;
    }
    int32 Counts[2]{};
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
        if (It->HP > 0 && It->GetActorLocation().Size2D() < FractureRules::Radius)
            ++Counts[It->Team];
    State->AdvancePoint(DeltaSeconds, Counts[0], Counts[1]);
}

void ACourtHUD::DrawTiming(const ACourtState& State)
{
    const FLinearColor Panel(.004f,.009f,.023f,.93f), Cyan(.1f,.78f,1.f), Gold(1.f,.66f,.22f);
    const bool bOnline = GetNetMode()!=NM_Standalone;
    const float Top = Canvas->ClipX >= 890 ? 15.f : 84.f;
    DrawRect(Panel,22,Top,245,bOnline ? 75.f : 50.f);
    DrawRect(Cyan,22,Top,3,bOnline ? 75.f : 50.f);
    auto Line = [&](float Y, const FString& Text, FLinearColor Ink)
    {
        DrawText(Text,Ink,35,Top+Y,nullptr,1.12f);
    };
    const APlayerState* PS = PlayerOwner ? PlayerOwner->GetPlayerState<APlayerState>() : nullptr;
    const float Ping = PS ? PS->GetPingInMilliseconds() : 0;
    FString Title = TEXT("F6    /    OFFLINE");
    if (GetNetMode()==NM_ListenServer) Title = TEXT("F6    /    HOST");
    if (GetNetMode()==NM_Client)
        Title = Ping>0 ? FString::Printf(TEXT("F6    /    PING   %.0f ms"),Ping) : TEXT("F6    /    PING   --");
    Line(7,Title,Cyan);
    Line(27,FrameWindow.Rate>0 ? FString::Printf(TEXT("%.0f FPS     peak %.1f ms"),FrameWindow.Rate,
        FrameWindow.WorstMs) : FString(TEXT("Sampling frames...")),FLinearColor::White);
    if (!bOnline) return;
    if (const FCourtPacing* P = State.RecentPacing())
        Line(48,FString::Printf(TEXT("Server %.1f Hz    peak %.1f ms"),P->Hz,P->PeakMs),
            P->Hz<60 || P->PeakMs>25 ? Gold : FLinearColor::White);
    else Line(48,TEXT("Server   --"),Gold);
}

void ACourtHUD::DrawHUD()
{
    Super::DrawHUD();
    FrameWindow.Sample(FPlatformTime::Seconds());
#if UE_BUILD_DEVELOPMENT
    if (GetNetMode()==NM_Standalone && FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")))
    {
#if WITH_EDITOR
        if (GShaderCompilingManager && GShaderCompilingManager->IsCompiling()) return;
#endif
        static int32 Frames = 0;
        ++Frames;
        if (Soundscape) Soundscape->CaptureFrame(Frames);
        if (const auto* Viewer = Cast<AVaelPawn>(GetOwningPawn()))
        {
            const FVector Origin = Viewer->GetActorLocation();
            double Ally = 5000., Rival = 5000., Front = 5000.;
            int32 Close = 0;
            for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
            {
                if (*It==Viewer || It->HP<=0) continue;
                const FVector Offset = It->GetActorLocation()-Origin;
                const double Range = Offset.Size2D();
                double& Nearest = It->Team==Viewer->Team ? Ally : Rival;
                Nearest = FMath::Min(Nearest,Range);
                if (Offset.Dot(Viewer->GetActorForwardVector()) > .70710678*Range)
                {
                    Front = FMath::Min(Front,Range);
                    if (Range<150.) ++Close;
                }
            }
            UE_LOG(LogTemp,Display,TEXT("Court approach %d %d %.2f %.2f %.2f %.2f %.2f %.2f %d"),
                Frames,Viewer->Team,Origin.X,Origin.Y,Viewer->HP,Ally,Rival,Front,Close);
        }
        if (FParse::Param(FCommandLine::Get(),TEXT("CaptureFight")))
        {
            if (auto* Subject = Cast<AVaelPawn>(GetOwningPawn())) Subject->CaptureFight(Frames);
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("CaptureAdvance")) && Frames < 205)
            if (APawn* Subject = GetOwningPawn())
                Subject->AddMovementInput(Subject->GetActorForwardVector(),1.f);
        if (Frames==45 || Frames==150 || Frames==300)
            FScreenshotRequest::RequestScreenshot(true, true);
        if (Frames==320) FPlatformMisc::RequestExit(false);
    }
#endif
    ACourtState* State = GetWorld()->GetGameState<ACourtState>();
    AVaelPawn* Hero = Cast<AVaelPawn>(GetOwningPawn());
    if (!State || !Canvas) return;
    if (bShowTiming) DrawTiming(*State);
    if (!Hero) return;
    const float Now = State->GetServerWorldTimeSeconds();
    const float X = Canvas->ClipX*.5f, Y = Canvas->ClipY*.5f;
    auto Side = [](int32 Team){ return Team ? TEXT("Moon") : TEXT("Sun"); };
    const FLinearColor Plate(.004f,.009f,.023f,.93f), Sun(.1f,.78f,1.f), Moon(1.f,.16f,.1f);
    const FLinearColor West = Hero->Team == 0 ? Sun : Moon;
    const FLinearColor East = Hero->Team == 0 ? Moon : Sun;
    DrawRect(Plate,X-168,15,336,58);
    DrawRect(West,X-168,70,168*State->SunScore*.01f,3);
    DrawRect(East,X+168-168*State->MoonScore*.01f,70,168*State->MoonScore*.01f,3);
    DrawText(FString::Printf(TEXT("%.0f%%"),State->SunScore),West,X-148,28,nullptr,1.7f);
    DrawText(FString::Printf(TEXT("%.0f%%"),State->MoonScore),East,X+102,28,nullptr,1.7f);
    DrawText(TEXT("DOMINION"),FLinearColor(1.f,.66f,.22f),X-42,22,nullptr,1.35f);
    int32 Members[2]{};
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        ++Members[It->Team];
    }
    DrawText(FString::Printf(TEXT("SUN %d     /     MOON %d"),Members[0],Members[1]),
        FLinearColor::White,X-57,48,nullptr,1.f);
    if (State->Winner >= 0)
    {
        DrawRect(Plate,X-185,Y-12,370,55);
        DrawText(FString::Printf(TEXT("%s wins    Next round %.0f"),Side(State->Winner),FMath::Max(0.f,State->RestartAt-Now)),FLinearColor::Yellow,X-125,Y,nullptr,2);
        return;
    }
    if (Hero->HP <= 0)
    {
        const float Wait = FMath::Max(0.f,Hero->ReviveAt-Now);
        const float Top = FMath::Min(Y+46,2*Y-166);
        DrawRect(Plate,X-208,Top,416,145);
        DrawRect(Sun,X-208,Top,4,145);
        DrawText(Hero->Team ? TEXT("MOON    /    DOWN") : TEXT("SUN    /    DOWN"),Sun,X-184,Top+13,nullptr,1.1f);
        DrawText(FString::Printf(TEXT("Regroup in %.1f s"),Wait),FLinearColor::White,
                 X-185,Top+36,nullptr,1.8f);
        if (Hero->RecapHits>0 && Hero->RecapSources>0 && Hero->LastLoss>0)
        {
            DrawRect(FLinearColor(.09f,.14f,.22f),X-184,Top+73,368,1);
            DrawText(FString::Printf(TEXT("%d hits   /   %d %s   /   %.1f s"),Hero->RecapHits,
                Hero->RecapSources,Hero->RecapSources==1 ? TEXT("opponent") : TEXT("opponents"),
                Hero->RecapDuration),FLinearColor::White,X-184,Top+84,nullptr,1.25f);
            DrawText(FString::Printf(TEXT("Final hit    Vael sweep    %.1f HP at %.1f m"),Hero->LastLoss,
                Hero->LastRange),FLinearColor(1.f,.72f,.46f),X-184,Top+111,nullptr,1.1f);
        }
        return;
    }
    if (Hero->LastCount && Now-Hero->LastContact < .25f)
        DrawText(FString::Printf(TEXT("%d HIT"),Hero->LastCount),FLinearColor::Yellow,X+20,Y-25,nullptr,1.2f);
    DrawText(TEXT("+"),FLinearColor::White,X-5,Y-10,nullptr,1.5f);
    const FLinearColor TeamInk = Sun;
    const float Bottom = 2*Y-76;
    DrawRect(Plate,22,Bottom,224,56);
    DrawText(Hero->Team ? TEXT("MOON  /  VAEL") : TEXT("SUN  /  VAEL"),TeamInk,36,Bottom+12,nullptr,1.f);
    DrawText(FString::Printf(TEXT("%.0f / 320"),Hero->HP),FLinearColor::White,140,Bottom+10,nullptr,1.25f);
    DrawRect(FLinearColor(.06f,.09f,.13f),36,Bottom+36,196,7);
    DrawRect(TeamInk,36,Bottom+36,196*FMath::Clamp(Hero->HP/320.f,0.f,1.f),7);
    auto Slot = [&](float Offset, const TCHAR* Name, float Value, bool bCharge)
    {
        const float L = 2*X-Offset;
        const bool bReady = bCharge ? Value>=100 : Value<=0;
        DrawRect(Plate,L,Bottom,102,56);
        DrawText(Name,FLinearColor::White,L+10,Bottom+9,nullptr,1.1f);
        const FString Text = bReady ? FString(TEXT("READY")) :
            (bCharge ? FString::Printf(TEXT("%.0f%%"),Value) : FString::Printf(TEXT("%.1fs"),Value));
        DrawText(Text,bReady ? Sun : FLinearColor(1.f,.66f,.22f),L+10,Bottom+30,nullptr,1.f);
    };
    Slot(344,TEXT("E   VEIL"),Hero->VeilUntil+5-Now,false);
    Slot(234,TEXT("R   RALLY"),Hero->RallyUntil+7-Now,false);
    Slot(124,TEXT("X   DAWN"),Hero->Charge,true);
    TArray<FBox2D> Occupied;
    Occupied.Emplace(FVector2D(X-172,10),FVector2D(X+172,77));
    if (bShowTiming)
    {
        const float Top = Canvas->ClipX >= 890 ? 15.f : 84.f;
        Occupied.Emplace(FVector2D(20,Top-2),FVector2D(269,Top+77));
    }
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        if (It->HP <= 0) continue;
        const bool bSelf = *It == Hero;
        FVector2D Pos(X-45,2*Y-102);
        if (!bSelf && (!PlayerOwner->LineOfSightTo(*It) ||
            !PlayerOwner->ProjectWorldLocationToScreen(It->GetActorLocation()+FVector(0,0,118),Pos))) continue;
        const FLinearColor Tint = It->Team == Hero->Team ?
            FLinearColor(.11f,.78f,1.f) : FLinearColor(1.f,.19f,.1f);
        FString Label;
        if (It->DawnUntil > Now) Label = It->DawnUntil > Now+4 ? TEXT("DAWN INCOMING") : TEXT("DAWN");
        else if (It->ShelterUntil > Now) Label = TEXT("PROTECTED");
        else if (It->VeilUntil > Now) Label = TEXT("VEIL");
        else if (It->RallyUntil > Now) Label = TEXT("RALLY");
        if (!bSelf)
        {
            const double W = 42;
            const double Half = FMath::Max(23.,Label.Len()*4.+6.);
            const double Rise = Label.IsEmpty() ? 3. : 20.;
            if (Pos.X < Half || Pos.X > 2*X-Half || Pos.Y < Rise || Pos.Y > Bottom-8) continue;
            const FBox2D Rect(Pos-FVector2D(Half,Rise),Pos+FVector2D(Half,8));
            if (Occupied.ContainsByPredicate([&](const FBox2D& R){return R.Intersect(Rect);})) continue;
            Occupied.Add(Rect);
            DrawRect(FLinearColor(.005f,.01f,.02f,.88f),Pos.X-W*.5-1,Pos.Y-1,W+2,6);
            DrawRect(Tint,Pos.X-W*.5,Pos.Y,W*FMath::Clamp(It->HP/320.f,0.f,1.f),4);
        }
        if (Label.IsEmpty()) continue;
        DrawRect(Plate,Pos.X-Label.Len()*3.5f-3,Pos.Y-18,Label.Len()*7.5f+6,16);
        DrawText(Label,Tint,Pos.X-Label.Len()*3.5f,Pos.Y-17,nullptr,1.f);
    }
}
