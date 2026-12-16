#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "VaelMotion.h"
#include "VaelPerformance.generated.h"

UCLASS(Transient)
class FRACTURE_API UVaelPerformance : public UAnimInstance
{
    GENERATED_BODY()
public:
    void Drive(UAnimSequence* Clip, VaelMotion::Pose Pose, UAnimSequence* TravelClip,
               VaelMotion::Pose Travel, FVector LocalVelocity, float Dt, float Health,
               float SwingAge, bool Guarding, uint32 Seed);
    virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;

private:
    friend struct FVaelProxy;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> Sequence;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> Previous;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> Legs;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> PriorLegs;
    double LegTime = 0, PriorLegTime = 0;
    float LegBlendAge = 1;
    double Time = 0, PreviousTime = 0, Gait = 0, Idle = 0;
    float Clock = 0, HitAge = 1, LastHealth = -1, Strength = 0, BlendAge = 1;
    bool GroundedStride = false;
    VaelMotion::Heading Direction;
    VaelMotion::Balance Balance;
    VaelMotion::Drape Cape;
    float LastYaw=0, FanAge=1;
    VaelMotion::GroundStep Stride;
    VaelMotion::Expression Expression{};
};
