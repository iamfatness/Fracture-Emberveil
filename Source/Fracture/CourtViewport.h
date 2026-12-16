#pragma once
#include "CoreMinimal.h"
#include "Engine/GameViewportClient.h"
#include "CourtAim.h"
#include "CourtViewport.generated.h"

UCLASS()
class FRACTURE_API UCourtViewport : public UGameViewportClient
{
    GENERATED_BODY()
public:
    void StartControls(APlayerController* Owner);
    virtual bool InputKey(const FInputKeyEventArgs& Args) override;
    virtual bool InputAxis(const FInputKeyEventArgs& Args) override;
    virtual void LostFocus(FViewport* InViewport) override;
    void FinishOffline();
    bool IsResult() const { return bResult; }
    bool IsMenu() const { return bMenu; }
    bool CanChoose() const;
    int32 ChosenLane() const;
    bool HasCass() const { return bHasCass; }
    bool PausedHere() const { return bPausedHere; }
    int32 Selection() const { return Row; }
    const CourtAim::Settings& Aim() const { return Settings; }
#if UE_BUILD_DEVELOPMENT
    void Probe(int32 Frame);
#endif
private:
    TWeakObjectPtr<APlayerController> Player;
    CourtAim::Settings Settings;
    int32 Row = 0;
    int32 Choice = -1;
    bool bRoster = false, bHasCass=false;
    bool bMenu = false;
    bool bResult = false;
    bool bPausedHere = false;
    bool bInteractive = false;
    void Open();
    void Resume();
    void Apply();
};
