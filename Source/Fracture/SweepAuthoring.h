#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "SweepAuthoring.generated.h"

UCLASS()
class USweepAuthoring : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
#if WITH_EDITOR
    UFUNCTION(BlueprintCallable, Category="Fracture|Review")
    static class UNiagaraSystem* CreateSweep(class UMaterialInterface* Surface, bool Contact);
#endif
};
