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
    static bool UsesContinuity();
    float StartPush(const FVector& Travel);
    float ReceivePush(const FVector& Travel,float Stamp);
    void ClearPush();
    virtual void OnMovementUpdated(float DeltaSeconds,const FVector& OldLocation,const FVector& OldVelocity) override;
#if !UE_BUILD_SHIPPING
    FVector ReferenceOffset() const { return FVector(PriorEye.X,PriorEye.Y,PriorEye.Z); }
    FVector2D VisualShift() const { return FVector2D(Continuity.DX,Continuity.DY); }
    FVector2D TrialShift() const { return FVector2D(ProxyTrial.DX,ProxyTrial.DY); }
    void DrainBurst();
    void ReportBurst(int32 PlayerId);
    void ReportFollow() const;
    virtual void ServerMove_HandleMoveData(const FCharacterNetworkMoveDataContainer& Moves) override;
#endif
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* TickFunction) override;
protected:
    virtual void MoveAlongFloor(const FVector& InVelocity,float DeltaSeconds,FStepDownResult* OutStepDownResult) override;
    virtual void SmoothClientPosition(float DeltaSeconds) override;
    virtual void OnClientCorrectionReceived(FNetworkPredictionData_Client_Character& Data, float TimeStamp,
        FVector NewLocation, FVector NewVelocity, FMovementBaseInterfaceData* Base, FName Bone,
        bool HasBase, bool Relative, uint8 Mode, FVector Gravity) override;
    virtual bool ClientUpdatePositionAfterServerUpdate() override;
private:
    struct FPush
    {
        FVector Travel=FVector::ZeroVector;
        float Start=0,Elapsed=0;
        bool RemoteClock=false;
    };
    FPush ActivePush,PreviousPush;
    void ApplyPush(FPush& Push,float Seconds);
    CourtView::ProxyContinuity Continuity;
#if !UE_BUILD_SHIPPING
    CourtView::ProxyContinuity ProxyTrial;
    CourtView::Correction PriorEye;
    FCharacterNetworkMoveDataContainer DelayedMoves;
    TWeakObjectPtr<AController> DelayedOwner;
    uint64 LastArrival = MAX_uint64;
    double HeldAt = 0, WaitTotal = 0, WaitPeak = 0;
    int32 LiveChanges=0, ReplayChanges=0;
    int32 Arrivals = 0, Drained = 0, NextFrame = 0, Cancelled = 0;
#endif
    TOptional<FVector> BeforeReplay;
    FVector Shift = FVector::ZeroVector;
    CourtView::Correction Offset;
    CourtView::ProxySpring Spring;
    CourtView::ProxyCatchup Catchup;
    CourtView::VisualRemainder Remainder;
};
