#pragma once
#include "CoreMinimal.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ViewCorrection.h"
#include "CourtMovement.generated.h"

UCLASS()
class FRACTURE_API UCourtMovement : public UCharacterMovementComponent
{
    GENERATED_BODY()
public:
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* TickFunction) override;
protected:
    virtual void SmoothClientPosition(float DeltaSeconds) override;
    virtual void OnClientCorrectionReceived(FNetworkPredictionData_Client_Character& Data, float TimeStamp,
        FVector NewLocation, FVector NewVelocity, FMovementBaseInterfaceData* Base, FName Bone,
        bool HasBase, bool Relative, uint8 Mode, FVector Gravity) override;
    virtual bool ClientUpdatePositionAfterServerUpdate() override;
private:
    TOptional<FVector> BeforeReplay;
    FVector Shift = FVector::ZeroVector;
    CourtView::Correction Offset;
    CourtView::ProxySpring Spring;
    CourtView::ProxyCatchup Catchup;
    CourtView::VisualRemainder Remainder;
};
