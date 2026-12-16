#include "CourtMode.h"
#include "CourtMarkers.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "CourtViewport.h"
#include "CourtSynth.h"
#include "UnrealClient.h"
#include "InputKeyEventArgs.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#endif
#include "CourtState.h"
#include "DrillRoutes.h"
#include "EngineUtils.h"
#include "Engine/Canvas.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerState.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

int32 CourtTeamSize()
{
#if UE_BUILD_DEVELOPMENT
    static const bool Stress = []()
    {
        const TCHAR* Cmd = FCommandLine::Get();
        FString Token;
        FGuid Id;
        return FParse::Param(Cmd,TEXT("CourtTwelve")) && FParse::Param(Cmd,TEXT("FullCourt")) &&
            FParse::Param(Cmd,TEXT("RenderOffScreen")) && FParse::Param(Cmd,TEXT("unattended")) &&
            FParse::Param(Cmd,TEXT("FractureMotion")) && FParse::Value(Cmd,TEXT("FractureSmoke="),Token) &&
            FGuid::ParseExact(Token,EGuidFormats::Digits,Id);
    }();
    if (Stress) return FractureRules::StressSize;
#endif
    return FractureRules::TeamSize;
}

void ACourtController::UpdateHiddenComponents(const FVector& ViewLocation, TSet<FPrimitiveComponentId>& Hidden)
{
    Super::UpdateHiddenComponents(ViewLocation,Hidden);
    const AVaelPawn* OwnerPawn = Cast<AVaelPawn>(GetPawn());
    if (!OwnerPawn || OwnerPawn->HP>0 || GetViewTarget()!=OwnerPawn) return;

    // A fallen player no longer blocks passage. Keep passing models out of
    // this camera only, without changing visibility on the listen host's peers.
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        if (*It==OwnerPawn || FVector::DistSquared(ViewLocation,It->GetActorLocation())>125.*125.) continue;
        TInlineComponentArray<UPrimitiveComponent*> Parts;
        It->GetComponents(Parts);
        for (const UPrimitiveComponent* Part : Parts)
            if (Part->IsRegistered()) Hidden.Add(Part->GetPrimitiveSceneId());
    }
}

ACourtMode::ACourtMode()
{
    PlayerControllerClass = ACourtController::StaticClass();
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
        FractureRules::Roster Roster(CourtTeamSize());
        for (TActorIterator<AVaelPawn> It(World); It; ++It)
        {
            const bool bUnique = Roster.Add(It->Team,It->Lane,It->IsPlayerControlled());
            ensure(bUnique);
        }
        return Roster;
    }

    FTransform Home(int32 Side, int32 Lane)
    {
        const auto Pose = FractureRules::Entry(Side,Lane,false);
        return FTransform(FRotator(0,Side ? 180 : 0,0),
            FVector(Pose.X,Pose.Y,100));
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
    int32 Lane = Roster.FreeLane(Side,true);
#if UE_BUILD_DEVELOPMENT
    if (Side>=0 && GetNetMode()==NM_Standalone && CourtTeamSize()==5 &&
        FParse::Param(FCommandLine::Get(),TEXT("PlaySera")) && !Roster.Human[Side][4]) Lane=4;
    if (Side>=0 && GetNetMode()==NM_Standalone && CourtTeamSize()==5 &&
        FParse::Param(FCommandLine::Get(),TEXT("PlayCass")) && !Roster.Human[Side][3]) Lane=3;
#endif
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
        if ((Lane==4 || Lane==3) && GetNetMode()==NM_Standalone) Pawn->SetDrillBot(false);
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
        if (GetNetMode()!=NM_Standalone && State->GetServerWorldTimeSeconds()>=State->RestartAt)
            RestartFinishedRound();
        return;
    }
    int32 Counts[2]{};
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
        if (It->HP > 0 && It->GetActorLocation().Size2D() < FractureRules::Radius)
        {
            ++Counts[It->Team];
            It->Record.OnPoint += DeltaSeconds;
        }
    State->AdvancePoint(DeltaSeconds, Counts[0], Counts[1]);
    if (State->Winner>=0)
        for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
            if (It->IsPlayerControlled())
            {
                It->Result = It->Record;
                It->Result.Ready = true;
                It->ForceNetUpdate();
            }
}

bool ACourtMode::ChooseHero(APlayerController* Player,int32 Lane)
{
#if UE_BUILD_DEVELOPMENT
    if (!Player || !Player->IsLocalController() || GetNetMode()!=NM_Standalone ||
        CourtTeamSize()!=5 || !GetWorld()->IsPaused()) return false;
    auto* State=GetWorld()->GetGameState<ACourtState>();
    auto* Old=Cast<AVaelPawn>(Player->GetPawn());
    if (!State || !Old || State->Winner>=0) return false;
    if (Lane!=0 && Lane!=3 && Lane!=4) return false;
    if (Old->Lane==Lane) return true;
    TArray<AVaelPawn*> Previous;
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        if (*It!=Old && It->GetController()) return false;
        Previous.Add(*It);
    }
    // Build the new seat before releasing the old one. All previous bot
    // targets and effects retire with their pawns when the new round starts.
    FActorSpawnParameters Params;
    Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    auto* Next=GetWorld()->SpawnActor<AVaelPawn>(AVaelPawn::StaticClass(),Home(Old->Team,Lane),Params);
    if (!Next) return false;
    Next->Team=Old->Team;
    Next->Lane=Lane;
    Next->SetDrillBot(false);
    if (Next->bSera!=(Lane==4) || Next->bCass!=(Lane==3)) { Next->Destroy(); return false; }
    Player->Possess(Next);
    if (Player->GetPawn()!=Next)
    {
        Next->Destroy();
        Player->Possess(Old);
        return false;
    }
    for (auto* Pawn : Previous) Pawn->Destroy();
    State->ResetRound();
    Next->ResetForRound();
    FillDrill(GetWorld(),ReadRoster(GetWorld()));
    return true;
#else
    return false;
#endif
}

void ACourtMode::RestartFinishedRound()
{
    ACourtState* State = GetWorld()->GetGameState<ACourtState>();
    if (!State || State->Winner<0) return;
    // Vacate all old slots before placing the first returning pawn.
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
        It->SetActorEnableCollision(false);
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
        It->ResetForRound();
    State->ResetRound();
}

void AVaelPawn::OnRep_ReplicatedMovement()
{
    TRACE_CPUPROFILER_EVENT_SCOPE(Fracture_MovementReceived);
    Super::OnRep_ReplicatedMovement();
    if (GetLocalRole() != ROLE_SimulatedProxy || GetNetMode()!=NM_Client) return;
    const bool bPlayer = !bDrillBot && IsPlayerControlled();
    const bool bMoving = bPlayer && HP > 0 && GetVelocity().Size2D() >= 100.;
    RemoteGaps.Receive(FPlatformTime::Seconds(),bMoving);
#if !UE_BUILD_SHIPPING
    if (bPlayer)
        if (ACourtState* State = GetWorld()->GetGameState<ACourtState>())
            if (const APlayerState* PS = GetPlayerState())
                State->RecordRemoteMove(bMoving,PS->GetPlayerId());
#endif
}

void ACourtHUD::DrawTiming(const ACourtState& State)
{
    const FLinearColor Panel(.004f,.009f,.023f,.93f), Cyan(.1f,.78f,1.f), Gold(1.f,.66f,.22f);
    const bool bOnline = GetNetMode()!=NM_Standalone;
    const float Top = Canvas->ClipX >= 890 ? 15.f : 84.f;
    const float Height = GetNetMode()==NM_Client ? 96.f : (bOnline ? 75.f : 50.f);
    DrawRect(Panel,22,Top,245,Height);
    DrawRect(Cyan,22,Top,3,Height);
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
    if (GetNetMode()!=NM_Client) return;
    const double Now = FPlatformTime::Seconds();
    double Gap = 0;
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
        Gap = FMath::Max(Gap,It->RemoteGaps.RecentMs(Now));
    Line(69,Gap>0 ? FString::Printf(TEXT("Remote move gap   %.1f ms"),Gap) : FString(TEXT("Remote move gap   --")),
        Gap>50. ? Gold : FLinearColor::White);
}

#if UE_BUILD_DEVELOPMENT
// Standalone capture only. Cross the near edge of the eastern pillar, then
// rotate the same rival without changing range or the attacker's aim.
void ACourtHUD::ProbeCorner(int32 Frame)
{
    auto* Hero = Cast<AVaelPawn>(GetOwningPawn());
    if (!Hero || Frame<10) return;
    AVaelPawn* Rival = nullptr;
    AVaelPawn* Second = nullptr;
    const bool Crossfire=FParse::Param(FCommandLine::Get(),TEXT("CaptureCrossfire"));
    const bool Counter=FParse::Param(FCommandLine::Get(),TEXT("CaptureCounter"));
    const bool Escort=FParse::Param(FCommandLine::Get(),TEXT("CaptureEscort"));
    AVaelPawn* Friend=nullptr;
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        if (*It==Hero) continue;
        if (!Counter || It->Team==Hero->Team || It->Lane!=0)
            It->GetCharacterMovement()->DisableMovement();
        if (It->Team!=Hero->Team && It->Lane==0)
        {
            Rival=*It;
            It->HoldCornerPose();
        }
        else if (Escort && It->Team==Hero->Team && !Friend)
        {
            Friend=*It;
            It->HoldCornerPose();
        }
        else if (Crossfire && It->Team!=Hero->Team && It->Lane==1)
        {
            Second=*It;
            It->HoldCornerPose();
        }
        else
        {
            It->SetActorTickEnabled(false);
            It->SetActorHiddenInGame(true);
            It->SetActorEnableCollision(false);
        }
    }
    if (!Rival) return;
    if (Counter)
    {
        // Exercise real input dispatch, damage, locomotion and point scoring.
        const int32 Phase=(Frame-10)/100, At=(Frame-10)%100;
        if (Phase>2) return;
        const auto* State=GetWorld()->GetGameState<ACourtState>();
        const float Now=State->GetServerWorldTimeSeconds();
        if (At<10)
        {
            Hero->ResetForRound();
            Rival->ResetForRound();
            Rival->HoldCornerPose();
            Hero->SetActorLocationAndRotation(FVector(330,0,98.15),FRotator::ZeroRotator);
            PlayerOwner->SetControlRotation(FRotator::ZeroRotator);
            Rival->SetActorLocationAndRotation(FVector(565,0,98.15),FRotator(0,180,0));
        }
        if (At==15) Hero->SendAction(FractureRules::Veil);
        if (At==25) Rival->ExecuteAction(FractureRules::Sweep);
        if (At==35 && Phase==1) Rival->ExecuteAction(FractureRules::Veil);
        if (At==40 && Phase==0) Hero->ReleaseVeil();
        if (At==55)
        {
            Hero->SendAction(FractureRules::Sweep);
            Hero->Release();
            Hero->ReleaseVeil();
        }
        if (At==48 || At==56 || At==88)
            UE_LOG(LogTemp,Display,TEXT("Counter proof %d %d %.2f %.2f %.2f %d %d %.3f"),
                Phase,At,Rival->GetActorLocation().X,Hero->HP,Rival->HP,
                int32(Hero->CounterUntil>Now),int32(State->PointStatus),State->SunScore);
        return;
    }
    if (Escort && Friend)
    {
        const bool Follow=FParse::Param(FCommandLine::Get(),TEXT("EscortFollow"));
        AVaelPawn* Front=Follow ? Friend : Hero;
        AVaelPawn* Rear=Follow ? Hero : Friend;
        const int32 Phase=FMath::Min(Frame/50,5);
        const float Now=GetWorld()->GetGameState<ACourtState>()->GetServerWorldTimeSeconds();
        const FVector Middle(0,0,98.15);
        const FVector Back(-120,Phase==2 ? 120 : 0,98.15);
        const FVector Enemy=Phase==4 ? FVector(0,175,98.15) : FVector(150,0,98.15);
        const FRotator Heading(0,Phase==3 ? 105 : 0,0);
        PlayerOwner->SetControlRotation(Follow ? FRotator::ZeroRotator : Heading);
        Front->SetActorLocationAndRotation(Middle,Heading);
        Rear->SetActorLocationAndRotation(Back,FRotator::ZeroRotator);
        Rival->SetActorLocationAndRotation(Enemy,(Back-Enemy).Rotation());
        Front->VeilUntil=Phase && Front->HP>0 ? Now+1 : 0;
        Front->UpdateVeil(Now);
        if (Frame%50==35)
        {
            if (Phase==5) Front->HP=5;
            const float Before=Rear->HP,GuardHP=Front->HP;
            Rival->ExecuteAction(FractureRules::Sweep);
            UE_LOG(LogTemp,Display,TEXT("Escort contact %d %.2f %.2f %d %d %d"),
                Frame,GuardHP-Front->HP,Before-Rear->HP,int32(Rear->bCoveredHit),
                int32(Front->CoverAt==Now),Rival->LastCount);
        }
        return;
    }
    if (FParse::Param(FCommandLine::Get(),TEXT("CaptureDefense")))
    {
        // Rays just to either side of the pillar corner at (640,350).
        const FVector Origin(515,465,98.15);
        const FRotator Aim(0,-43,0);
        Rival->SetActorLocationAndRotation(Origin,Aim);
        const float Turn=FMath::Clamp((Frame-155)/20.f,0.f,1.f)-FMath::Clamp((Frame-205)/20.f,0.f,1.f);
        const FRotator Facing(0,136+115*Turn,0);
        PlayerOwner->SetControlRotation(Facing);
        const float Hide=1.f-FMath::Clamp((Frame-45)/20.f,0.f,1.f);
        const FVector Live=Origin+FRotator(0,-44+2.8*Hide,0).Vector()*316.;
        Hero->SetActorLocationAndRotation(Live,Facing);
        const float Now=GetWorld()->GetGameState<ACourtState>()->GetServerWorldTimeSeconds();
        Hero->VeilUntil=Frame>=130 && Frame<194 ? Now+1 : 0;
        Hero->DawnUntil=Frame>=217 && Frame<245 ? Now+1 : 0;
        if (Second)
        {
            Second->SetActorLocationAndRotation(FVector(660,12,98.15),FRotator(0,71,0));
            if (Frame==188)
            {
                const float Before=Hero->HP;
                Second->ExecuteAction(FractureRules::Sweep);
                UE_LOG(LogTemp,Display,TEXT("Defense followup %d %d %d %d %.2f %.3f %d"),
                    int32(Hero->Impact.OtherHit&15),int32(Hero->Impact.OtherHit>>4),int32(Hero->Impact.HurtSector),
                    int32(Hero->Impact.HurtOutcome),Before-Hero->HP,Now-Hero->Impact.OtherHitAt,int32(Hero->ShowOtherHit(Now)));
            }
        }
        if (Frame%50==35)
        {
            // Seed a 60 ms history for a simulated late press. Both ends
            // are outside the pillar. Only one ray clears it at 35 and 85.
            const FVector Past=Origin+FRotator(0,Frame==85 ? -41.2 : -44.,0).Vector()*302.;
            Hero->SweepTrail={};
            for (int32 I=0; I<=4; ++I)
            {
                const FVector Pos=FMath::Lerp(Past,Live,I*.25);
                Hero->SweepTrail.Record(Now-(4-I)*.015f,Pos.X,Pos.Y);
            }
            FCollisionQueryParams Query;
            Query.AddIgnoredActor(Hero);
            Query.AddIgnoredActor(Rival);
            const bool Clear=!GetWorld()->LineTraceTestByChannel(Origin,Past,ECC_Visibility,Query);
            const float Before=Hero->HP;
            TGuardValue<float> Scope(Rival->PressLookback,.060f);
            Rival->ExecuteAction(FractureRules::Sweep);
            UE_LOG(LogTemp,Display,TEXT("Defense contact %d %d %d %.2f %.2f %d %d %.2f %d"),
                Frame,int32(Rival->VisibleTo(Hero)),int32(Clear),Hero->GetDistanceTo(Rival),
                FVector::Dist(Past,Origin),int32(Hero->Impact.HurtAt==Now ? Hero->Impact.HurtOutcome : 0),
                int32(Rival->ContactFlags),Before-Hero->HP,int32(Rival->LastSwing==Now));
        }
        return;
    }
    const FVector Here(535,450,98.15);
    const FRotator Aim(0,-47,0);
    PlayerOwner->SetControlRotation(Aim);
    Hero->SetActorLocationAndRotation(Here,Aim);
    const float Peek = FMath::Clamp(FMath::Min(Frame-50,270-Frame)/20.f,0.f,1.f);
    const float Turn = FMath::Clamp((Frame-100)/20.f,0.f,1.f);
    const FVector There(740,300-70*Peek,98.15);
    Rival->SetActorLocationAndRotation(There,FRotator(0,137+120*Turn,0));
    const float Now = GetWorld()->GetGameState<ACourtState>()->GetServerWorldTimeSeconds();
    Rival->VeilUntil = Frame>=20 && Frame<160 ? Now+1 : 0;
    Rival->UpdateVeil(Now);
    UE_LOG(LogTemp,Display,TEXT("Veil boundary %d %d %d %d %d"),Frame,
        int32(Rival->VeilUntil>Now),int32(Rival->FacesSource(Here)),int32(Hero->VisibleTo(Rival)),
        int32(Rival->VeilArc && Rival->VeilArc->IsVisible()));
    Rival->DawnUntil = Frame>=165 && Frame<210 ? Now+1 : 0;
    if (Frame%50==35)
    {
        const float Before=Rival->HP;
        Hero->ExecuteAction(FractureRules::Sweep);
        UE_LOG(LogTemp,Display,TEXT("Corner contact %d %d %d %.2f %.2f %d %.2f"),Frame,Hero->LastCount,
            int32(Hero->ContactFlags),Before-Rival->HP,Hero->GetDistanceTo(Rival),int32(Hero->LastSwing==Now),Hero->HP);
    }
}

void ACourtHUD::ProbeRound(int32 Frame)
{
    // Only the unattended standalone capture calls this. Let Dominion finish normally.
    if (Frame>=12000) { FPlatformMisc::RequestExit(false); return; }
    auto* State = GetWorld()->GetGameState<ACourtState>();
    auto* Hero = Cast<AVaelPawn>(GetOwningPawn());
    auto* View = Cast<UCourtViewport>(GetWorld()->GetGameViewport());
    if (!Hero || !View || !State) return;
    if (!FinishedFrame && State->Winner<0)
    {
        if (Frame<=300) Hero->CaptureFight(Frame);
        if (FParse::Param(FCommandLine::Get(),TEXT("CaptureFall")))
        {
            if (Hero->HP<=0 && !FallFrame)
            {
                FallFrame=Frame;
                UE_LOG(LogTemp,Display,TEXT("Court fall %d %d %d %.2f %.2f"),Frame,
                    int32(Hero->RecapPosition),Hero->RecapHits,Hero->LastLoss,Hero->GetActorLocation().Size2D());
            }
            if (FallFrame && Frame==FallFrame+3) FScreenshotRequest::RequestScreenshot(true,true);
            if ((FallFrame && Frame>=FallFrame+12) || Frame>1500) FPlatformMisc::RequestExit(false);
            return;
        }
        if (Hero->HP<=0) bProbeDown = true;
        if (bProbeDown && Hero->HP>0 && !ReturnFrame) ReturnFrame = Frame;
        if (ReturnFrame && FParse::Param(FCommandLine::Get(),TEXT("CaptureReturn")))
        {
            const int32 Since = Frame-ReturnFrame;
            if (Since==1 || Since==38) FScreenshotRequest::RequestScreenshot(true,true);
            if (Since==0 || Since==38)
            {
                const auto Position = Hero->GetActorLocation();
                UE_LOG(LogTemp,Display,TEXT("Court return %d %.2f %.2f %.3f"),Since,
                    Position.X,Position.Y,Hero->GetActorRotation().Yaw);
            }
            if (Since<38)
                Hero->AddMovementInput(Hero->GetActorForwardVector(),1.f);
            else if (Hero->HP>0)
            {
                const auto Position = Hero->GetActorLocation();
                const auto Guide = FractureRules::Guide({float(Position.X),float(Position.Y)});
                auto Facing = Guide.Length()>.5f ? FVector(Guide.X,Guide.Y,0).Rotation() : (-Position).Rotation();
                Facing.Pitch = 0;
                PlayerOwner->SetControlRotation(Facing);
                if (Position.Size2D()>175.)
                    Hero->AddMovementInput(Facing.Vector(),1.f);
                Hero->CaptureFight(96+Since%190);
            }
        }
        if (Frame==110) FScreenshotRequest::RequestScreenshot(true,true);
        return;
    }
    if (!FinishedFrame) FinishedFrame = Frame;
    const int32 Age = Frame-FinishedFrame;
    if (Age==30) FScreenshotRequest::RequestScreenshot(true,true);
    if (Age==365)
    {
        FInputKeyEventArgs Args;
        Args.Key = EKeys::Enter;
        Args.Event = IE_Pressed;
        View->InputKey(Args);
    }
    if (Age==1 || Age==360 || Age==365 || Age==395)
    {
        int32 Reset = 0;
        for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
            if (It->HP==It->MaxHealth() && It->Charge==0 && !It->Result.Ready &&
                It->Record.Damage==0 && It->Record.Defeats==0 && It->Record.FinalBlows==0 &&
                It->Record.OnPoint==0 && It->GetActorEnableCollision() &&
                It->GetActorLocation().Size2D()>1200) ++Reset;
        const auto& R = Hero->Result;
        UE_LOG(LogTemp,Display,TEXT("Court result %d %d %d %.3f %.3f %d %d %d %.3f %.3f %d %d %d %d %d %.3f"),
            Age,Hero->Team,State->Winner,State->SunScore,State->MoonScore,int32(View->IsResult()),
            int32(GetWorld()->IsPaused()),int32(R.Ready),R.OnPoint,R.Damage,R.FinalBlows,R.Defeats,Reset,
            int32(View->GetMouseCaptureMode()==EMouseCaptureMode::NoCapture),
            int32(View->GetMouseLockMode()==EMouseLockMode::DoNotLock),Hero->Charge);
    }
    if (Age==395) FScreenshotRequest::RequestScreenshot(true,true);
    if (Age==410) FPlatformMisc::RequestExit(false);
}
#endif

void ACourtHUD::DrawHUD()
{
    TRACE_CPUPROFILER_EVENT_SCOPE(Fracture_HUD);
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
        // Preserve the elapsed duration of the 30 Hz authored input sequence.
        // Held inputs are injected each engine frame, including repeated phases.
        static const int32 FightRate=[]()
        {
            int32 Rate=30;
            if (FParse::Param(FCommandLine::Get(),TEXT("CaptureFight")) &&
                FParse::Value(FCommandLine::Get(),TEXT("FightRate="),Rate) && (Rate==45 || Rate==60 || Rate==64 || Rate==144))
                return Rate;
            return 30;
        }();
        const int32 FightPhase=(Frames*30+FightRate-1)/FightRate;
        if (FParse::Param(FCommandLine::Get(),TEXT("CaptureCorner")) &&
            FParse::Param(FCommandLine::Get(),TEXT("unattended"))) ProbeCorner(Frames);
        if (FParse::Param(FCommandLine::Get(),TEXT("CaptureFootwork")) &&
            FParse::Param(FCommandLine::Get(),TEXT("unattended")))
        {
            if (auto* Subject=Cast<AVaelPawn>(GetOwningPawn()))
            {
                static const bool Contact=FParse::Param(FCommandLine::Get(),TEXT("CaptureContact"));
                static const bool Friend=FParse::Param(FCommandLine::Get(),TEXT("ContactAlly"));
                static TWeakObjectPtr<AVaelPawn> Blocker;
                for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
                    if (*It!=Subject)
                    {
                        // Bot seats can fill after the initial HUD draw.
                        It->RallyUntil=-10.f;
                        It->SetActorTickEnabled(false);
                        It->GetCharacterMovement()->DisableMovement();
                        if (Contact && !Blocker.IsValid() && (It->Team==Subject->Team)==Friend)
                        {
                            Blocker=*It;
                            const FVector P=Subject->GetActorLocation()+Subject->GetActorForwardVector()*290.;
                            It->SetActorLocation(P,false,nullptr,ETeleportType::TeleportPhysics);
                            UE_LOG(LogTemp,Display,TEXT("Court blocker %d %.4f %.4f"),int32(Friend),P.X,P.Y);
                        }
                        It->SetActorEnableCollision(Blocker.Get()==*It);
                        It->SetActorHiddenInGame(Blocker.Get()!=*It);
                    }
                Subject->CaptureFootwork(Frames);
            }
            if (Frames>900) FPlatformMisc::RequestExit(false);
            return;
        }
        // Repeatable visibility fixture for the close, distant and rival cases.
        if (FParse::Param(FCommandLine::Get(),TEXT("CaptureSightline")) &&
            FParse::Param(FCommandLine::Get(),TEXT("unattended")) && Frames>=10)
        {
            if (auto* Local = Cast<AVaelPawn>(GetOwningPawn()))
            {
                bool PlacedAlly = false, PlacedRival = false;
                for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
                {
                    if (*It==Local) continue;
                    const bool Ally = It->Team==Local->Team;
                    bool& Placed = Ally ? PlacedAlly : PlacedRival;
                    It->SetActorTickEnabled(false);
                    It->GetCharacterMovement()->DisableMovement();
                    It->SetActorEnableCollision(false);
                    if (FParse::Param(FCommandLine::Get(),TEXT("CaptureLineup")))
                    {
                        const bool Show=!Ally && (It->Lane==0 || It->Lane==4);
                        It->SetActorHiddenInGame(!Show);
                        if (!Show) continue;
                        const FVector Forward=Local->GetActorForwardVector(),Right=Local->GetActorRightVector();
                        const float Depth=Frames<100 ? 470.f : Frames<200 ? 360.f : 530.f;
                        It->SetActorLocationAndRotation(Local->GetActorLocation()+Forward*Depth+
                            Right*(It->Lane==0 ? -90.f : 90.f),Local->GetActorRotation()+FRotator(0,Frames<100 ? 180 : Frames<200 ? 90 : 0,0));
                        if (Frames==75 || Frames==150 || Frames==290)
                        {
                            const auto* Body=It->GetMesh();
                            const double Base=Body->GetComponentLocation().Z;
                            UE_LOG(LogTemp,Display,TEXT("Court lineup %d %d %.2f %.2f %.2f %.2f %.2f %.2f"),Frames,int32(It->bSera),
                                Body->GetSocketLocation(TEXT("head")).Z-Base,Body->GetSocketLocation(TEXT("pelvis")).Z-Base,
                                Body->GetSocketLocation(TEXT("foot_L")).Z-Base,Body->GetSocketLocation(TEXT("foot_R")).Z-Base,
                                Body->GetSocketLocation(TEXT("knee_L")).Z-Base,Body->GetSocketLocation(TEXT("knee_R")).Z-Base);
                        }
                        continue;
                    }
                    It->SetActorHiddenInGame(Placed || (Ally && Frames>=200));
                    if (Placed) continue;
                    Placed = true;
                    if (FParse::Param(FCommandLine::Get(),TEXT("CaptureSteps")))
                    {
                        It->SetActorHiddenInGame(Ally);
                        if (Ally) continue;
                        It->Tags.AddUnique(TEXT("CourtStepSubject"));
                        // A repeatable sideways shuttle, then back away and return.
                        const int32 T = (Frames-10)%120;
                        static const bool Diagonal=FParse::Param(FCommandLine::Get(),TEXT("DiagonalSteps"));
                        const bool Cut=Diagonal && Frames>=250;
                        const int32 Phase = T/30;
                        const float U = float(T%30)/30;
                        const float Lateral = Phase==0 ? -240*U : Phase==1 ? -240+240*U : 0;
                        const float Depth = Phase<2 ? 300 : Phase==2 ? 300+240*U : 540-240*U;
                        const FVector Forward = Local->GetActorForwardVector(), Right = Local->GetActorRightVector();
                        const FVector Slant=(Forward-Right)*0.7071067811865475;
                        const float OutAndBack=Phase==1 ? 1.f-U : U;
                        const FVector Position=Cut ? Forward*300.f+Slant*(240.f*OutAndBack) :
                            Forward*Depth+Right*Lateral;
                        It->SetActorLocationAndRotation(Local->GetActorLocation()+Position,
                            Local->GetActorRotation()+FRotator(0,180,0));
                        It->GetCharacterMovement()->Velocity = Cut ? (Phase==1 ? -240.f : 240.f)*Slant :
                            Phase==0 ? -240*Right : Phase==1 ? 240*Right :
                            Phase==2 ? 240*Forward : -240*Forward;
                        It->CaptureCast(GetWorld()->GetGameState<ACourtState>()->GetServerWorldTimeSeconds(),
                            T==12 || T==47 || T==72);
                        continue;
                    }
                    const bool Signals = FParse::Param(FCommandLine::Get(),TEXT("CaptureSignals"));
                    if (Signals && ((Frames<200)!=Ally))
                    {
                        It->SetActorHiddenInGame(true);
                        continue;
                    }
                    const float Distance = Signals ? (Frames<100 ? 120.f : 370.f) : Frames<100 ? (Ally ? 120.f : 375.f) :
                        Frames<200 ? (Ally ? 410.f : 620.f) : 120.f;
                    It->SetActorLocationAndRotation(Local->GetActorLocation()+Distance*Local->GetActorForwardVector(),
                        Local->GetActorRotation()+FRotator(0,Ally && !Signals ? 0 : 180,0));
                    if (FParse::Param(FCommandLine::Get(),TEXT("FrameAllyGear")) && (Ally || Frames>=200))
                        It->FrameCarriedArc(*Local,Distance);
                    if (Signals)
                        It->CaptureCast(GetWorld()->GetGameState<ACourtState>()->GetServerWorldTimeSeconds(),
                            Frames==42 || Frames==147 || Frames==297);
                }
            }
        }
        if (FParse::Param(FCommandLine::Get(),TEXT("CaptureControls")))
            if (auto* View = Cast<UCourtViewport>(GetWorld()->GetGameViewport())) View->Probe(Frames);
        if (Soundscape) Soundscape->CaptureFrame(Frames);
        if (const auto* Viewer = Cast<AVaelPawn>(GetOwningPawn()))
        {
            if (FParse::Param(FCommandLine::Get(),TEXT("CaptureDawn")))
            {
                const float Clock = GetWorld()->GetGameState<ACourtState>()->GetServerWorldTimeSeconds();
                UE_LOG(LogTemp,Display,TEXT("Dawn frame %d %.5f %.5f %d %.2f"),Frames,
                    Viewer->DawnUntil-Clock,Viewer->GuardUntil-Clock,int32(Viewer->ShowsDawn()),Viewer->HP);
            }
            const FVector Origin = Viewer->GetActorLocation();
            double Ally = 5000., Rival = 5000., Front = 5000.;
            int32 Close = 0;
            for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
            {
                if (*It==Viewer || It->HP<=0) continue;
                if (It->Team!=Viewer->Team && It->ShowsDawn() &&
                    FParse::Param(FCommandLine::Get(),TEXT("CaptureRivalDawn")))
                    UE_LOG(LogTemp,Display,TEXT("Dawn rival %d %.4f %.4f"),Frames,
                        It->DawnUntil-GetWorld()->GetTimeSeconds(),Viewer->GuardUntil-GetWorld()->GetTimeSeconds());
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
            if (const auto* Status = GetWorld()->GetGameState<ACourtState>())
                UE_LOG(LogTemp,Display,TEXT("Court capture status %d %d %d %d"),Frames,
                    int32(Status->PointStatus),int32(Viewer->VeilHit()),int32(Viewer->VeilUntil>Status->GetServerWorldTimeSeconds()));
            UE_LOG(LogTemp,Display,TEXT("Court approach %d %d %.2f %.2f %.2f %.2f %.2f %.2f %d"),
                Frames,Viewer->Team,Origin.X,Origin.Y,Viewer->HP,Ally,Rival,Front,Close);
        }
        if (FParse::Param(FCommandLine::Get(),TEXT("CaptureFight")))
        {
            if (auto* Subject = Cast<AVaelPawn>(GetOwningPawn())) Subject->CaptureFight(FightPhase);
        }
        else if (FParse::Param(FCommandLine::Get(),TEXT("CaptureAdvance")) && Frames < 205)
            if (APawn* Subject = GetOwningPawn())
                Subject->AddMovementInput(Subject->GetActorForwardVector(),1.f);
        if (FParse::Param(FCommandLine::Get(),TEXT("CaptureRound")))
            ProbeRound(Frames);
        else if (Frames==45 || Frames==150 || Frames==300)
            FScreenshotRequest::RequestScreenshot(true, true);
        else if (Frames==(320*FightRate+29)/30) FPlatformMisc::RequestExit(false);
    }
#endif
    ACourtState* State = GetWorld()->GetGameState<ACourtState>();
    AVaelPawn* Hero = Cast<AVaelPawn>(GetOwningPawn());
    if (!State || !Canvas) return;
    if (bShowTiming) DrawTiming(*State);
    if (!Hero) return;
    const float Now = State->GetServerWorldTimeSeconds();
    const float X = Canvas->ClipX*.5f, Y = Canvas->ClipY*.5f;
    const FLinearColor Plate(.004f,.009f,.023f,.93f), Sun(.1f,.78f,1.f);
    const float Scale = FMath::Clamp(FMath::Min(X/640.f,Y/360.f),.72f,1.7f);
    State->UpdateSeal(Hero->Team);
    auto* View = Cast<UCourtViewport>(GetWorld()->GetGameViewport());
    if (Hero->HP<=0 || State->Winner>=0) MarkerFocus.Reset();
    if (State->Winner>=0 && GetNetMode()==NM_Standalone && View) View->FinishOffline();
    if (View && View->IsMenu() && !View->IsResult())
    {
        DrawControls(*View,FMath::Min(Scale,FMath::Min(X/305.f,Y/222.f)));
        return;
    }
    if (State->Winner >= 0)
    {
        DrawResult(*State,*Hero,FMath::Min(Scale,FMath::Min(X/350.f,Y/248.f)));
        return;
    }
    DrawObjective(*State,*Hero,Scale);
    if (Hero->HP <= 0)
    {
        const float Wait = FMath::Max(0.f,Hero->ReviveAt-Now);
        const float Top = FMath::Min(Y+46,2*Y-194);
        DrawRect(Plate,X-208,Top,416,173);
        DrawRect(Sun,X-208,Top,4,173);
        DrawText(Hero->Team ? TEXT("MOON    /    DOWN") : TEXT("SUN    /    DOWN"),Sun,X-184,Top+13,nullptr,1.1f);
        DrawText(FString::Printf(TEXT("Regroup in %.1f s"),Wait),FLinearColor::White,
                 X-185,Top+36,nullptr,1.8f);
        if (Hero->RecapHits>0 && Hero->RecapSources>0 && Hero->LastLoss>0)
        {
            DrawRect(FLinearColor(.09f,.14f,.22f),X-184,Top+73,368,1);
            DrawText(FString::Printf(TEXT("%d hits   /   %d %s   /   %.1f s"),Hero->RecapHits,
                Hero->RecapSources,Hero->RecapSources==1 ? TEXT("opponent") : TEXT("opponents"),
                Hero->RecapDuration),FLinearColor::White,X-184,Top+84,nullptr,1.25f);
            DrawText(FString::Printf(TEXT("Final hit    %s    %.1f HP at %.1f m"),
                Hero->bFanFinal ? TEXT("Cass fan") : Hero->bPulseFinal ? TEXT("Sera pulse") : TEXT("Vael sweep"),Hero->LastLoss,
                Hero->LastRange),FLinearColor(1.f,.72f,.46f),X-184,Top+111,nullptr,1.1f);
            const uint8 Fall=Hero->RecapPosition;
            static const TCHAR* const Bearings[] = {TEXT("Front"),TEXT("Front right"),TEXT("Right"),
                TEXT("Rear right"),TEXT("Behind"),TEXT("Rear left"),TEXT("Left"),TEXT("Front left")};
            const TCHAR* Guard=Fall&FractureRules::FallBypassed ? TEXT("   /   Outside Veil") :
                Fall&FractureRules::FallBlocked ? TEXT("   /   Veil reduced hit") : TEXT("");
            DrawText(FString::Printf(TEXT("%s   /   %s%s"),Bearings[(((Fall&15)+1)/2)%8],
                Fall&FractureRules::FallOnPoint ? TEXT("On point") : TEXT("Off point"),Guard),
                Sun,X-184,Top+137,nullptr,1.15f);
        }
        return;
    }
    DrawCombat(*Hero,Now,Scale);
    DrawMarkers(Hero,Now,Scale);
}

void ACourtHUD::DrawMarkers(AVaelPawn* Hero,float Now,float Scale)
{
    if (!PlayerOwner) return;
    const float X=Canvas->ClipX*.5f, Y=Canvas->ClipY*.5f;
    const FLinearColor Plate(.004f,.009f,.023f,.93f), Sun(.1f,.78f,1.f);
    const float Bottom = 2*Y-88*Scale;
    TArray<FBox2D,TInlineAllocator<32>> Occupied;
    Occupied.Emplace(FVector2D(X-216*Scale,0),FVector2D(X+216*Scale,106*Scale));
    Occupied.Emplace(FVector2D(X-40*Scale,Y-40*Scale),FVector2D(X+40*Scale,Y+40*Scale));
    if (Hero->ShowFinish(Now))
        Occupied.Emplace(FVector2D(X-95*Scale,Y+121*Scale),FVector2D(X+95*Scale,Y+161*Scale));
    auto ReserveImpact=[&](uint8 Sector)
    {
        const float Az = FMath::DegreesToRadians(22.5f*Sector-float(PlayerOwner->GetControlRotation().Yaw));
        const FVector2D Arrow(X+FMath::Sin(Az)*90*Scale,Y-FMath::Cos(Az)*90*Scale);
        const FVector2D Padding(37*Scale,37*Scale);
        Occupied.Emplace(Arrow-Padding,Arrow+Padding);
    };
    if (FractureRules::RecentImpact(Now,Hero->Impact.HurtAt)) ReserveImpact(Hero->Impact.HurtSector);
    if (Hero->ShowOtherHit(Now)) ReserveImpact(Hero->Impact.OtherHit&15);
    if (bShowTiming)
    {
        const float Top = Canvas->ClipX >= 890 ? 15.f : 84.f;
        Occupied.Emplace(FVector2D(20,Top-2),FVector2D(269,Top+(GetNetMode()==NM_Client ? 98 : 77)));
    }
    struct FPlate
    {
        AVaelPawn* Pawn;
        FVector2D Anchor;
        float Distance;
        FString Status;
        int32 Rank;
    };
    TArray<FPlate,TInlineAllocator<12>> Plates;
    AVaelPawn* Focus=nullptr;
    float Best=MAX_flt;
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        if (It->HP<=0) continue;
        const bool bSelf=*It==Hero;
        FVector2D Pos(X,Bottom-5);
        float Cost=-1.f;
        const float Distance=Hero->GetDistanceTo(*It);
        if (!bSelf)
        {
            if (!PlayerOwner->LineOfSightTo(*It)) continue;
            FVector Center=It->GetActorLocation();
            // Match the displayed horizontal pose while keeping a steady height.
            const FVector Mesh=It->GetMesh()->GetComponentLocation();
            Center.X=Mesh.X;
            Center.Y=Mesh.Y;
            FVector2D Chest,Face;
            if (!PlayerOwner->ProjectWorldLocationToScreen(Center+FVector(0,0,118),Pos) ||
                !PlayerOwner->ProjectWorldLocationToScreen(Center+FVector(0,0,22),Chest) ||
                !PlayerOwner->ProjectWorldLocationToScreen(Center+FVector(0,0,72),Face)) continue;
            const float HalfHeight=FMath::Abs(float(Pos.Y-Chest.Y));
            const double Radius=FMath::Max(6.f*Scale,.22f*HalfHeight);
            Occupied.Emplace(Face-FVector2D(Radius,Radius),Face+FVector2D(Radius,Radius));
            // Keep the marker near the crown at close range, with clearance
            // for the largest health strip, team shape and projected face.
            Pos.Y=FMath::Min(Pos.Y+.17*HalfHeight,Face.Y-Radius-21*Scale);
            if (It->Team!=Hero->Team && Pos.Y>=4*Scale && Pos.Y<Bottom)
            {
                Cost=CourtMarkers::FocusCost((Chest.X-X)/Scale,(Chest.Y-Y)/Scale,
                    HalfHeight/Scale,Distance,MarkerFocus.Get()==*It);
                if (Cost>=0 && Cost<Best) { Best=Cost; Focus=*It; }
            }
        }
        FString Label;
        if (It->DaybreakUntil>Now) Label=It->DaybreakUntil-Now>FractureRules::Sera::DayActive ? TEXT("DAYBREAK SOON") : TEXT("DAYBREAK");
        else if (It->GraceUntil>Now) Label=TEXT("GRACE");
        else if (It->DawnUntil > Now) Label = It->DawnUntil > Now+FractureRules::DawnProtection ? TEXT("DAWN INCOMING") : TEXT("DAWN");
        else if (It->ShelterUntil > Now) Label = TEXT("PROTECTED");
        else if (It->VeilUntil > Now && (It->Team==Hero->Team || It->FacesSource(Hero->GetActorLocation())))
            Label = TEXT("VEIL");
        else if (It->SanctuaryUntil > Now) Label=TEXT("SANCTUARY");
        else if (It->PressureUntil>Now && It->Team==Hero->Team && Hero->bSera) Label=TEXT("HEAL -30%");
        else if (It->bCass) Label=It->CrucibleUntil>Now ? (It->CrucibleUntil-Now>4 ? TEXT("CRUCIBLE SOON") : TEXT("CRUCIBLE")) :
            It->TemperUntil>Now ? TEXT("TEMPER") : It->ForgeUntil>Now ? TEXT("FORGE") : TEXT("CASS");
        else if (It->bSera) Label=TEXT("SERA");
        else if (It->RallyUntil > Now) Label = TEXT("RALLY");
        Plates.Add(FPlate{*It,Pos,Distance,MoveTemp(Label),0});
    }
#if UE_BUILD_DEVELOPMENT
    if (GetNetMode()==NM_Standalone && FParse::Param(FCommandLine::Get(),TEXT("CaptureCorner")) &&
        FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")))
        UE_LOG(LogTemp,Display,TEXT("Corner focus %d"),int32(Focus!=nullptr));
#endif
    MarkerFocus=Focus;
    for (auto& Item:Plates)
        Item.Rank=CourtMarkers::Priority(Item.Pawn->DawnUntil>Now,Item.Pawn==Focus,
            Item.Pawn->HP<Item.Pawn->MaxHealth(),!Item.Status.IsEmpty());
    Plates.Sort([](const FPlate& A,const FPlate& B)
    {
        return A.Rank!=B.Rank ? A.Rank>B.Rank : A.Distance<B.Distance;
    });
    for (const auto& Item:Plates)
    {
        const auto* Pawn=Item.Pawn;
        const bool Ally=Pawn->Team==Hero->Team;
        const bool Emphasis=Pawn==Focus;
        const auto& Label=Item.Status;
        const FLinearColor Tint=Ally ? Sun : FLinearColor(1.f,.19f,.10f);
        FVector2D Pos=Item.Anchor;
        float TW=0,TH=0;
        if (!Label.IsEmpty()) GetTextSize(Label,TW,TH,nullptr,Scale);
        if (Pawn!=Hero)
        {
            const float HP=FMath::Clamp(Pawn->HP/Pawn->MaxHealth(),0.f,1.f);
            const auto Bar=CourtMarkers::HealthBar(Emphasis,HP,!Label.IsEmpty());
            const float Half=FMath::Max(TW*.5f+5*Scale,(Bar.Width ? Bar.Width*.5f+3 : 9.f)*Scale);
            const float Rise=Label.IsEmpty() ? 4*Scale : TH+8*Scale;
            const float Lower=(Bar.Height+13)*Scale;
            if (Pos.X<Half || Pos.X>2*X-Half || Pos.Y>Bottom-Lower) continue;
            bool Placed=false;
            // Give the focused rival enough room to clear a frontal hit arrow.
            const int32 Attempts=Emphasis ? 5 : Item.Rank>=2 ? 3 : 1;
            for (int32 Step=0;Step<Attempts;++Step)
            {
                Pos.Y=Item.Anchor.Y-Step*12*Scale;
                if (Pos.Y<Rise) break;
                const FBox2D Rect(Pos-FVector2D(Half,Rise),Pos+FVector2D(Half,Lower));
                if (Occupied.ContainsByPredicate([&](const FBox2D& R){ return R.Intersect(Rect); })) continue;
                Occupied.Add(Rect);
                Placed=true;
                break;
            }
            if (!Placed) continue;
            const float W=Bar.Width*Scale,H=Bar.Height*Scale;
            const float Left=Pos.X-W*.5f;
            if (W>0)
            {
                DrawRect(Plate,Left-2*Scale,Pos.Y-2*Scale,W+4*Scale,H+4*Scale);
                DrawRect(FLinearColor(.065f,.085f,.13f),Left,Pos.Y,W,H);
                DrawRect(Tint,Left,Pos.Y,W*HP,H);
                for (int32 Part=1;Part<Bar.Divisions;++Part)
                    DrawRect(Plate,Left+Part*W/Bar.Divisions,Pos.Y,Scale,H);
            }
            // Shape carries team identity even when the two colors are hard to separate.
            const float Tip=Pos.Y+H+9*Scale;
            for (int32 Pass=0;Pass<2;++Pass)
            {
                const auto Ink=Pass ? Tint : Plate;
                const float Weight=(Pass ? 2.f : 5.f)*Scale;
                for (int32 Side:{-1,1})
                {
                    const float Wing=Pos.X+Side*(Ally ? 4 : Emphasis ? 7 : 5)*Scale;
                    DrawLine(Wing,Tip-4*Scale,Pos.X,Tip,Ink,Weight);
                    if (Ally) DrawLine(Wing,Tip-4*Scale,Pos.X,Tip-8*Scale,Ink,Weight);
                }
            }
        }
        if (Label.IsEmpty()) continue;
        DrawRect(Plate,Pos.X-TW*.5f-4*Scale,Pos.Y-TH-7*Scale,TW+8*Scale,TH+4*Scale);
        DrawText(Label,Tint,Pos.X-TW*.5f,Pos.Y-TH-5*Scale,nullptr,Scale);
    }
}
