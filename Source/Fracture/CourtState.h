#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameStateBase.h"
#include "Dominion.h"
#include "CourtState.generated.h"

UCLASS()
class FRACTURE_API ACourtState : public AGameStateBase
{
 GENERATED_BODY()
 FractureRules::Round Round;
public:
 UPROPERTY(Replicated, BlueprintReadOnly, Category="Court")
 float SunScore=0;
 UPROPERTY(Replicated, BlueprintReadOnly, Category="Court")
 float MoonScore=0;
 UPROPERTY(Replicated, BlueprintReadOnly, Category="Court")
 int32 Winner=-1;
 UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="Court")
 void AdvancePoint(float Seconds,bool SunInside,bool MoonInside);
 virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
};
