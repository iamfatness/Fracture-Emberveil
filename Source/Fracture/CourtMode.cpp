#include "CourtMode.h"
#include "CourtState.h"
#include "VaelRules.h"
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

void ACourtMode::RestartPlayer(AController* Player)
{
    if (!Player || Player->GetPawn()) return;
    int32 Counts[2]{};
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It) ++Counts[It->Team];
    const int32 Side = Counts[0] > Counts[1] ? 1 : 0;
    if (Counts[Side] >= 5) return;
    const float Sign = Side ? -1.f : 1.f;
    RestartPlayerAtTransform(Player, FTransform(FRotator(0,Side ? 180 : 0,0),
        FVector(-1440*Sign, (Counts[Side]-2)*150, 100)));
    if (AVaelPawn* Pawn = Cast<AVaelPawn>(Player->GetPawn()))
    {
        Pawn->Team = Side;
        Pawn->SpawnAtHome();
    }
}

void ACourtMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    TRACE_CPUPROFILER_EVENT_SCOPE(Fracture_Dominion);
    ACourtState* State = GetWorld()->GetGameState<ACourtState>();
    if (!State) return;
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
        if (It->ShelterUntil > Now) Label += TEXT("  PROTECTED");
        if (It->DawnUntil > Now) Label += It->DawnUntil > Now+4 ? TEXT("  DAWN INCOMING") : TEXT("  DAWN");
        if (It->VeilUntil > Now) Label += TEXT("  VEIL");
        if (It->RallyUntil > Now) Label += TEXT("  RALLY");
        DrawText(Label, It->Team == Hero->Team ? FLinearColor(0,1,1) : FLinearColor::Red, Pos.X,Pos.Y,nullptr,1.25f);
    }
}
