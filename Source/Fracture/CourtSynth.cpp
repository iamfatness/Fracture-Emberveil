#include "CourtSynth.h"
#include "CourtAudio.h"
#include "CourtMode.h"
#include "CourtViewport.h"
#include "CourtState.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

struct FCourtSoundFeed
{
    CourtAudio::Bank Sounds;
    CourtAudio::Mailbox Events;
};

class FCourtGenerator final : public ISoundGenerator
{
    TSharedRef<FCourtSoundFeed,ESPMode::ThreadSafe> Feed;
    CourtAudio::Mixer Mix;
public:
    FCourtGenerator(TSharedRef<FCourtSoundFeed,ESPMode::ThreadSafe> InFeed,float Rate)
        : Feed(InFeed), Mix(Rate) {}
    int32 GetNumChannels() const override { return 2; }
    int32 OnGenerateAudio(float* Out,int32 Samples) override
    {
        Mix.Render(Feed->Sounds,Feed->Events,Out,Samples/2);
        if (Samples%2) Out[Samples-1] = 0;
        return Samples;
    }
};

UCourtSynth::UCourtSynth(const FObjectInitializer& Initializer) : Super(Initializer)
{
    NumChannels = 2;
    bAllowSpatialization = false; // The generator already renders stereo.
}

ISoundGeneratorPtr UCourtSynth::CreateSoundGenerator(const FSoundGeneratorInitParams& Params)
{
    if (!Feed || Params.SampleRate<=0 || Params.NumChannels!=2) return nullptr;
    return MakeShared<FCourtGenerator,ESPMode::ThreadSafe>(Feed.ToSharedRef(),Params.SampleRate);
}

void UCourtSynth::Open()
{
    if (GetNetMode()==NM_DedicatedServer) return;
    const TCHAR* Cmd = FCommandLine::Get();
#if UE_BUILD_DEVELOPMENT
    FString Token;
    FGuid Id;
    if (GetNetMode()==NM_Standalone && FParse::Param(Cmd,TEXT("RenderOffScreen")) &&
        FParse::Param(Cmd,TEXT("FractureCapture")) && FParse::Param(Cmd,TEXT("unattended")) &&
        FParse::Param(Cmd,TEXT("nosound")) && FParse::Param(Cmd,TEXT("DUMPMOVIE")) &&
        FParse::Value(Cmd,TEXT("CourtMix="),Token) && FGuid::ParseExact(Token,EGuidFormats::Digits,Id))
    {
        Feed = MakeShared<FCourtSoundFeed,ESPMode::ThreadSafe>();
        Recorder = MakeShared<FCourtGenerator,ESPMode::ThreadSafe>(Feed.ToSharedRef(),48000.f);
        CapturePath = FPaths::Combine(FPaths::ProjectSavedDir(),Id.ToString(EGuidFormats::Digits).ToLower()+TEXT(".f32"));
        Recording.Reserve(320*3200);
        return;
    }
#endif
    if (FParse::Param(Cmd,TEXT("nosound")) || !GetWorld()->AllowAudioPlayback()) return;
    Feed = MakeShared<FCourtSoundFeed,ESPMode::ThreadSafe>();
    Start();
}

void UCourtSynth::CaptureFrame(int32 Frame)
{
#if UE_BUILD_DEVELOPMENT
    if (!Recorder) return;
    const int32 Offset = Recording.AddUninitialized(3200);
    Recorder->OnGenerateAudio(Recording.GetData()+Offset,3200);
    if (Frame==320)
    {
        TArrayView<const uint8> Bytes(reinterpret_cast<const uint8*>(Recording.GetData()),Recording.Num()*sizeof(float));
        if (FFileHelper::SaveArrayToFile(Bytes,*CapturePath))
            UE_LOG(LogTemp,Display,TEXT("Court stereo mix complete"));
    }
#endif
}

void UCourtSynth::Listen(APlayerController* Viewer,float Delta)
{
    using CourtAudio::Cue;
    if (!Feed || !Viewer) return;
    auto* Hero = Cast<AVaelPawn>(Viewer->GetPawn());
    const auto* State = GetWorld()->GetGameState<ACourtState>();
    if (!Hero || !State) return;
    if (Viewer->WasInputKeyJustPressed(EKeys::M))
    {
        bMuted = !bMuted;
        SetVolumeMultiplier(bMuted ? 0.f : 1.f);
    }
    if (Hero!=Listener.Get())
    {
        History.Reset();
        Listener = Hero;
        Winner = State->Winner;
    }
    auto Send = [&](CourtAudio::Event E)
    {
        if (!bMuted && E.Gain>.001f && Feed->Events.Send(E))
        {
#if UE_BUILD_DEVELOPMENT
            if (Recorder) UE_LOG(LogTemp,Display,TEXT("Court cue %d local %d"),int32(E.Kind),int32(E.Local));
#endif
        }
    };
    if (Winner!=State->Winner)
    {
        Winner = State->Winner;
        if (Winner>=0) Send({Winner==Hero->Team ? Cue::Win : Cue::Loss,0,1,1,true});
        else History.Reset();
    }
    if (Winner>=0) return;
    for (auto It=History.CreateIterator(); It; ++It)
        if (!It.Key().IsValid()) It.RemoveCurrent();

    const FVector Front = FRotator(0,Viewer->GetControlRotation().Yaw,0).Vector();
    const FVector Right(-Front.Y,Front.X,0);
    const float Now = State->GetServerWorldTimeSeconds();
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        AVaelPawn* P = *It;
        FHistory& Old = History.FindOrAdd(P);
        const bool Self = P==Hero;
        const bool Falling = P->GetCharacterMovement()->IsFalling();
        auto Emit = [&](Cue Kind)
        {
            if (!Self && Hero->HP<=0) return;
            const FVector D = P->GetActorLocation()-Hero->GetActorLocation();
            auto E = CourtAudio::Locate(Kind,float(D.Dot(Front)),float(D.Dot(Right)),Self,Hero->Team==P->Team,false);
            if (E.Gain<=.001f) return;
            if (!Self && !Viewer->LineOfSightTo(P)) E.Gain *= .28f;
            Send(E);
        };
        if (Old.Ready)
        {
            if (Self && Old.HP>0 && P->HP<Old.HP) Emit(P->HP<=0 ? Cue::Down : P->VeilHit() ? Cue::VeilImpact : Cue::Hurt);
            if (Self && Old.HP<=0 && P->HP>0) Emit(Cue::Return);
            if (P->HP>0 && Old.HP>0)
            {
                if (P->bSera && P->PulseAt>Old.Pulse && Now-P->PulseAt<.12f)
                    Emit(P->bMending ? Cue::Mend : Cue::Pulse);
                if (P->GraceUntil>Old.Grace && P->GraceUntil>Now) Emit(Cue::Grace);
                if (P->DaybreakUntil>Old.Daybreak && P->DaybreakUntil>Now) Emit(Cue::Daybreak);
                if (P->SanctuaryUntil>Old.Sanctuary && P->SanctuaryUntil>Now) Emit(Cue::Sanctuary);
                if (!P->bSera && P->LastSwing>Old.Swing && Now-P->LastSwing<.5f) Emit(P->bCass ? Cue::Fan : Cue::Sweep);
                if (P->ForgeUntil>Old.Forge && P->ForgeUntil>Now) Emit(Cue::ForgeHeart);
                if (P->TemperUntil>Old.Temper && P->TemperUntil>Now) Emit(Cue::Temper);
                if (P->CrucibleUntil>Old.Crucible && P->CrucibleUntil>Now) Emit(Cue::Crucible);
                if (Self && P->LastContact>Old.Contact && Now-P->LastContact<.5f) Emit(P->FinishAt==P->LastContact ? Cue::Finish : Cue::Hit);
                if (P->VeilUntil>Old.Veil && P->VeilUntil>Now) Emit(Cue::Veil);
                if (P->RallyUntil>Old.Rally && P->RallyUntil>Now) Emit(Cue::Rally);
                if (P->DawnUntil>Old.Dawn && P->DawnUntil>Now) Emit(Cue::Dawn);
                if (Old.Falling && !Falling) Emit(Cue::Land);
                if (!Falling && !Old.Falling)
                {
                    Old.Travel += float(P->GetVelocity().Size2D())*Delta;
                    if (Old.Travel>=125.f) { Old.Travel=0; Emit(Cue::Step); }
                }
                else Old.Travel = 0;
            }
            else Old.Travel = 0;
        }
        Old = {P->HP,P->LastSwing,P->LastContact,P->VeilUntil,P->RallyUntil,P->DawnUntil,Old.Travel,Falling,true,
               P->PulseAt,P->SanctuaryUntil,P->GraceUntil,P->DaybreakUntil,P->ForgeUntil,P->TemperUntil,P->CrucibleUntil};
    }
}

void ACourtHUD::BeginPlay()
{
    Super::BeginPlay();
    if (auto* View = Cast<UCourtViewport>(GetWorld()->GetGameViewport())) View->StartControls(PlayerOwner);
    bShowTiming = FParse::Param(FCommandLine::Get(),TEXT("CourtStats"));
    if (GetNetMode()!=NM_DedicatedServer)
    {
        Soundscape = NewObject<UCourtSynth>(this);
        Soundscape->RegisterComponent();
        Soundscape->Open();
    }
}

void ACourtHUD::Tick(float Delta)
{
    Super::Tick(Delta);
    if (PlayerOwner && PlayerOwner->WasInputKeyJustPressed(EKeys::F6)) bShowTiming = !bShowTiming;
    if (Soundscape) Soundscape->Listen(PlayerOwner,Delta);
}
