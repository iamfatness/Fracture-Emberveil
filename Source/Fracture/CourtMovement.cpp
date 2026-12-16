#include "CourtMovement.h"
#include "CourtMode.h"
#include "CourtState.h"
#include "Camera/CameraComponent.h"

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
