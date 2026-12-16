#pragma once

#include "CoreMinimal.h"
#include "Components/SynthComponent.h"
#include "CourtSynth.generated.h"

struct FCourtSoundFeed;
class FCourtGenerator;

UCLASS()
class UCourtSynth final : public USynthComponent
{
    GENERATED_BODY()
public:
    UCourtSynth(const FObjectInitializer& Init);
    void Open();
    void Listen(APlayerController* Viewer, float Delta);
    void CaptureFrame(int32 Frame);
private:
    virtual ISoundGeneratorPtr CreateSoundGenerator(const FSoundGeneratorInitParams& Params) override;
    TSharedPtr<FCourtSoundFeed,ESPMode::ThreadSafe> Feed;
#if UE_BUILD_DEVELOPMENT
    TSharedPtr<FCourtGenerator,ESPMode::ThreadSafe> Recorder;
    FString CapturePath;
    TArray<float> Recording;
#endif
    struct FHistory
    {
        float HP=0, Swing=0, Contact=0, Veil=0, Rally=0, Dawn=0, Travel=0;
        bool Falling=false, Ready=false;
        float Pulse=-10, Sanctuary=-10, Grace=-10, Daybreak=-10;
        float Forge=-10, Temper=-10, Crucible=-10;
    };
    TMap<TWeakObjectPtr<class AVaelPawn>,FHistory> History;
    TWeakObjectPtr<class AVaelPawn> Listener;
    int32 Winner = -1;
    bool bMuted = false;
};
