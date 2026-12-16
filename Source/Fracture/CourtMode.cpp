#include "CourtMode.h"
#include "CourtState.h"
#include "Drill.h"
#include "EngineUtils.h"
#include "Engine/Canvas.h"
#include "GameFramework/PlayerController.h"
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
    const int32 Side = Roster.JoinSide();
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

void ACourtHUD::DrawHUD()
{
    Super::DrawHUD();
    ACourtState* State = GetWorld()->GetGameState<ACourtState>();
    AVaelPawn* Hero = Cast<AVaelPawn>(GetOwningPawn());
    if (!State || !Hero || !Canvas) return;
    const float Now = State->GetServerWorldTimeSeconds();
    const float X = Canvas->ClipX*.5f, Y = Canvas->ClipY*.5f;
    auto Side = [](int32 Team){ return Team ? TEXT("Moon") : TEXT("Sun"); };
    DrawText(FString::Printf(TEXT("Sun %.1f    DOMINION    Moon %.1f"),State->SunScore,State->MoonScore),
        FLinearColor::Yellow,X-135,30,nullptr,1.3f);
    int32 Members[2]{}, Bots[2]{};
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        ++Members[It->Team];
        if (It->bDrillBot) ++Bots[It->Team];
    }
    DrawText(FString::Printf(TEXT("Sun %d (%d bots)    Moon %d (%d bots)"),
        Members[0],Bots[0],Members[1],Bots[1]),FLinearColor::White,X-130,58);
    if (State->Winner >= 0)
    {
        DrawText(FString::Printf(TEXT("%s wins    Next round %.0f"),Side(State->Winner),FMath::Max(0.f,State->RestartAt-Now)),FLinearColor::Yellow,X-125,Y,nullptr,2);
        return;
    }
    if (Hero->HP <= 0)
    {
        DrawText(FString::Printf(TEXT("Regroup in %.1f"),FMath::Max(0.f,Hero->ReviveAt-Now)),
            FLinearColor::White,X-75,Y,nullptr,1.7f);
        if (Hero->LastLoss > 0)
            DrawText(FString::Printf(TEXT("Vael  /  Close Sweep   %.1f HP at %.1f m"),Hero->LastLoss,Hero->LastRange),
                FLinearColor::White,X-132,Y+42,nullptr,1.2f);
        return;
    }
    if (Hero->LastCount && Now-Hero->LastContact < .25f)
        DrawText(FString::Printf(TEXT("%d HIT"),Hero->LastCount),FLinearColor::Yellow,X+20,Y-25,nullptr,1.2f);
    DrawText(TEXT("+"),FLinearColor::White,X-5,Y-10,nullptr,1.5f);
    DrawText(FString::Printf(TEXT("%s   Vael   %.0f HP    LMB Sweep    E Veil %.1f    R Rally %.1f    X Dawn %.0f%%"),
        Side(Hero->Team),Hero->HP,FMath::Max(0.f,Hero->VeilUntil+5-Now),
        FMath::Max(0.f,Hero->RallyUntil+7-Now),Hero->Charge),FLinearColor::White,32,2*Y-64,nullptr,1.4f);
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        if (It->HP <= 0) continue;
        const bool bSelf = *It == Hero;
        FVector2D Pos(X-45,2*Y-102);
        if (!bSelf && (!PlayerOwner->LineOfSightTo(*It) ||
            !PlayerOwner->ProjectWorldLocationToScreen(It->GetActorLocation()+FVector(0,0,118),Pos))) continue;
        FString Label = bSelf ? FString() : FString::Printf(TEXT("%s %.0f"), Side(It->Team), It->HP);
        if (It->bDrillBot) Label += TEXT("  BOT");
        if (It->ShelterUntil > Now) Label += TEXT("  PROTECTED");
        if (It->DawnUntil > Now) Label += It->DawnUntil > Now+4 ? TEXT("  DAWN INCOMING") : TEXT("  DAWN");
        if (It->VeilUntil > Now) Label += TEXT("  VEIL");
        if (It->RallyUntil > Now) Label += TEXT("  RALLY");
        DrawText(Label, It->Team == Hero->Team ? FLinearColor(0,1,1) : FLinearColor::Red, Pos.X,Pos.Y,nullptr,1.25f);
    }
}
