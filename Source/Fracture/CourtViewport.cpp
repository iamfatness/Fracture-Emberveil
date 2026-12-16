#include "CourtViewport.h"
#include "CourtMode.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"
#include "Kismet/KismetSystemLibrary.h"

namespace
{
    constexpr const TCHAR* Section = TEXT("Fracture.Aim");
}

void UCourtViewport::StartControls(APlayerController* Owner)
{
    if (!Owner || !Owner->IsLocalController()) return;
    Player = Owner;
    bResult = bMenu = bPausedHere = false;
    bInteractive = !FApp::IsUnattended() && !IsRunningCommandlet() &&
        !FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        !FParse::Param(FCommandLine::Get(),TEXT("nullrhi"));
    if (bInteractive)
    {
        GConfig->GetInt(Section,TEXT("Sensitivity"),Settings.Sensitivity,GGameUserSettingsIni);
        GConfig->GetInt(Section,TEXT("FieldOfView"),Settings.Fov,GGameUserSettingsIni);
        GConfig->GetBool(Section,TEXT("InvertY"),Settings.Invert,GGameUserSettingsIni);
        Settings.Clamp();
        Open();
    }
#if UE_BUILD_DEVELOPMENT
    else if (FParse::Param(FCommandLine::Get(),TEXT("CaptureControls"))) Open();
#endif
}

void UCourtViewport::FinishOffline()
{
    if (bResult || !Player.IsValid() || Player->GetNetMode()!=NM_Standalone) return;
    bResult = true;
    Open();
}

void UCourtViewport::Open()
{
    auto* PC = Player.Get();
    if (!PC || bMenu) return;
    bMenu = true;
    if (auto* Hero = Cast<AVaelPawn>(PC->GetPawn()))
    {
        Hero->StopJumping();
        Hero->Release();
    }
    PC->FlushPressedKeys();
    if (bInteractive)
    {
        PC->SetShowMouseCursor(true);
        PC->SetInputMode(FInputModeGameAndUI().SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock)
            .SetHideCursorDuringCapture(false));
    }
    SetMouseLockMode(EMouseLockMode::DoNotLock);
    SetMouseCaptureMode(EMouseCaptureMode::NoCapture);
    bPausedHere = PC->GetNetMode()==NM_Standalone && !GetWorld()->IsPaused() && PC->SetPause(true);
    Apply();
}

void UCourtViewport::Apply()
{
    if (Player.IsValid())
        if (auto* Hero = Cast<AVaelPawn>(Player->GetPawn())) Hero->SetAim(Settings);
}

void UCourtViewport::Resume()
{
    auto* PC = Player.Get();
    if (!PC || !bMenu) return;
    if (bInteractive && (!Viewport || !Viewport->HasFocus())) return;
    if (bResult)
    {
        auto* Mode = GetWorld()->GetAuthGameMode<ACourtMode>();
        if (!Mode || PC->GetNetMode()!=NM_Standalone) return;
        Mode->RestartFinishedRound();
        bResult = false;
    }
    PC->FlushPressedKeys();
    Apply();
    if (bPausedHere) PC->SetPause(false);
    bPausedHere = bMenu = false;
    if (!bInteractive) return;
    GConfig->SetInt(Section,TEXT("Sensitivity"),Settings.Sensitivity,GGameUserSettingsIni);
    GConfig->SetInt(Section,TEXT("FieldOfView"),Settings.Fov,GGameUserSettingsIni);
    GConfig->SetBool(Section,TEXT("InvertY"),Settings.Invert,GGameUserSettingsIni);
    GConfig->Flush(false,GGameUserSettingsIni);
    PC->SetShowMouseCursor(false);
    PC->SetInputMode(FInputModeGameOnly());
}

void UCourtViewport::LostFocus(FViewport* InViewport)
{
    if (bInteractive) Open();
    Super::LostFocus(InViewport);
}

bool UCourtViewport::InputKey(const FInputKeyEventArgs& Args)
{
    if (!Player.IsValid()) return Super::InputKey(Args);
    if (bResult)
    {
        if (Args.Event==IE_Pressed)
        {
            if (Args.Key==EKeys::Enter) Resume();
            else if (Args.Key==EKeys::Q && bInteractive && Viewport && Viewport->HasFocus())
                UKismetSystemLibrary::QuitGame(GetWorld(),Player.Get(),EQuitPreference::Quit,false);
        }
        return true;
    }
    if (Args.Key==EKeys::Escape && Args.Event==IE_Pressed)
    {
        Open();
        return true;
    }
    if (!bMenu) return Super::InputKey(Args);
    if (Args.Event==IE_Pressed)
    {
        if (Args.Key==EKeys::Enter) Resume();
        else if (Args.Key==EKeys::Down) Row = (Row+1)%3;
        else if (Args.Key==EKeys::Up) Row = (Row+2)%3;
        else if (Args.Key==EKeys::Home) Settings = {};
        else if (Args.Key==EKeys::Right || Args.Key==EKeys::Left)
            Settings.Adjust(Row,Args.Key==EKeys::Right ? 1 : -1);
        Apply();
    }
    return true;
}

bool UCourtViewport::InputAxis(const FInputKeyEventArgs& Args)
{
    return bMenu || Super::InputAxis(Args);
}

#if UE_BUILD_DEVELOPMENT
void UCourtViewport::Probe(int32 Frame)
{
    if (bInteractive || !Player.IsValid()) return;
    auto Press = [&](FKey Key)
    {
        FInputKeyEventArgs Args;
        Args.Key = Key;
        Args.Event = IE_Pressed;
        InputKey(Args);
    };
    if (Frame==55) { Press(EKeys::Right); Press(EKeys::Down); Press(EKeys::Right); }
    if (Frame==65) { Press(EKeys::Down); Press(EKeys::Right); }
    if (Frame==95) Press(EKeys::Enter);
    if (Frame==210) Press(EKeys::Escape);
    if (Frame==245) Press(EKeys::Home);
    if (Frame==45 || Frame==75 || Frame==150 || Frame==225 || Frame==300)
        UE_LOG(LogTemp,Display,TEXT("Court controls %d %d %d %d %d %d %d %d %d"),Frame,int32(bMenu),
            int32(GetWorld()->IsPaused()),Row,Settings.Sensitivity,Settings.Fov,int32(Settings.Invert),
            int32(GetMouseCaptureMode()==EMouseCaptureMode::NoCapture),
            int32(GetMouseLockMode()==EMouseLockMode::DoNotLock));
}
#endif
