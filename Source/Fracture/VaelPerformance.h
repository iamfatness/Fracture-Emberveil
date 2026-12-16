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
    void Drive(UAnimSequence* Clip, VaelMotion::Pose Pose, float Dt, float Health,
               float SwingAge, bool Guarding, uint32 Seed);
    virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;

private:
    friend struct FVaelProxy;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> Sequence;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> Previous;
    double Time = 0, PreviousTime = 0, Gait = 0, Idle = 0;
    float Clock = 0, HitAge = 1, LastHealth = -1, Strength = 0, BlendAge = 1;
    VaelMotion::Expression Expression{};
};
