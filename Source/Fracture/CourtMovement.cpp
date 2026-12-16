#include "CourtMovement.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "CourtMode.h"
#include "CourtState.h"
#include "Camera/CameraComponent.h"

#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

void UCourtMovement::SmoothClientPosition(float DeltaSeconds)
{
#if !UE_BUILD_SHIPPING
    static const bool TestSpring = FParse::Param(FCommandLine::Get(),TEXT("CourtSpring"));
    static const bool TestCatchup = FParse::Param(FCommandLine::Get(),TEXT("CourtCatchup"));
    static const bool TestRemainder = FParse::Param(FCommandLine::Get(),TEXT("CourtRemainder"));
    static const bool Centered = FParse::Param(FCommandLine::Get(),TEXT("CourtCentered"));
    static const bool TestFilter = (int(TestCatchup)+int(TestSpring)+int(TestRemainder)==1) &&
        FParse::Param(FCommandLine::Get(),TEXT("FullCourt")) &&
        FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen"));
    if (TestFilter && HasValidData() && GetNetMode()==NM_Client &&
        CharacterOwner->GetLocalRole()==ROLE_SimulatedProxy &&
        NetworkSmoothingMode==ENetworkSmoothingMode::Exponential &&
        Velocity.SizeSquared2D()>=10000. && CastChecked<AVaelPawn>(CharacterOwner)->HP>0)
    {
        auto* Data = GetPredictionData_Client_Character();
        FVector Next = Data->MeshTranslationOffset;
        if (TestRemainder)
        {
            SmoothClientPosition_Interpolate(DeltaSeconds);
            const FVector EngineOffset = Data->MeshTranslationOffset;
            if (bNetworkSmoothingComplete || Next.SizeSquared2D()>1600.) Remainder = {};
            else Remainder.Advance(DeltaSeconds,Next.X-EngineOffset.X,Next.Y-EngineOffset.Y,
                                   EngineOffset.Size2D(),Centered);
            Data->MeshTranslationOffset += FVector(Remainder.X,Remainder.Y,0.);
            SmoothClientPosition_UpdateVisuals();
            Data->MeshTranslationOffset = EngineOffset;
            static bool Logged = false;
            if (!Logged)
            {
                UE_LOG(LogTemp,Display,TEXT("Court proxy remainder active"));
                if (Centered)
                {
                    UE_LOG(LogTemp,Display,TEXT("Court centered correction active"));
                }
                Logged = true;
            }
            return;
        }
        if (TestCatchup) Catchup.Advance(DeltaSeconds,Next.X,Next.Y);
        else Spring.Advance(DeltaSeconds,Next.X,Next.Y);
        // Keep engine rotation, vertical displacement and completion handling.
        SmoothClientPosition_Interpolate(DeltaSeconds);
        Data->MeshTranslationOffset.X = Next.X;
        Data->MeshTranslationOffset.Y = Next.Y;
        if (Next.X || Next.Y) bNetworkSmoothingComplete = false;
        SmoothClientPosition_UpdateVisuals();
        static bool Reported = false;
        if (!Reported)
        {
            UE_LOG(LogTemp,Display,TEXT("Court proxy %s active"),TestCatchup ? TEXT("catchup") : TEXT("spring"));
            Reported = true;
        }
        return;
    }
    Remainder = {};
    Spring = {};
    Catchup = {};
#endif
    Super::SmoothClientPosition(DeltaSeconds);
}

void UCourtMovement::OnClientCorrectionReceived(FNetworkPredictionData_Client_Character& Data, float TimeStamp,
    FVector NewLocation, FVector NewVelocity, FMovementBaseInterfaceData* Base, FName Bone,
    bool HasBase, bool Relative, uint8 Mode, FVector Gravity)
{
    // Several corrections may arrive before the next movement tick.
    if (UpdatedComponent && !BeforeReplay.IsSet())
        BeforeReplay = UpdatedComponent->GetComponentLocation();
    Super::OnClientCorrectionReceived(Data,TimeStamp,NewLocation,NewVelocity,Base,Bone,HasBase,Relative,Mode,Gravity);
}

bool UCourtMovement::ClientUpdatePositionAfterServerUpdate()
{
    const bool Replayed = Super::ClientUpdatePositionAfterServerUpdate();
    // A correction can finish with no saved moves to replay.
    if (BeforeReplay.IsSet() && UpdatedComponent)
        Shift += UpdatedComponent->GetComponentLocation()-BeforeReplay.GetValue();
    BeforeReplay.Reset();
    return Replayed;
}

void UCourtMovement::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* TickFunction)
{
    TRACE_CPUPROFILER_EVENT_SCOPE(Fracture_Movement);
    Super::TickComponent(DeltaTime,TickType,TickFunction);
    AVaelPawn* Pawn = Cast<AVaelPawn>(CharacterOwner);
    if (!Pawn || !Pawn->Eye) return;
    if (Pawn->GetLocalRole()!=ROLE_AutonomousProxy || !Pawn->IsLocallyControlled() || Pawn->HP<=0)
    {
        if (Offset.X || Offset.Y || Offset.Z) Pawn->Eye->SetRelativeLocation(FVector(0,0,46));
        Offset = {};
        BeforeReplay.Reset();
        Shift = FVector::ZeroVector;
        return;
    }
    Offset.Advance(DeltaTime,Shift.X,Shift.Y,Shift.Z);
    const FVector Local = Pawn->GetActorQuat().UnrotateVector(FVector(Offset.X,Offset.Y,Offset.Z));
    Pawn->Eye->SetRelativeLocation(Local + FVector(0,0,46));
#if !UE_BUILD_SHIPPING
    if (ACourtState* State = GetWorld()->GetGameState<ACourtState>())
        State->RecordEye(*Pawn,Pawn->Eye->GetComponentLocation(),Shift);
#endif
    Shift = FVector::ZeroVector;
}
