#include "CourtViewport.h"
#include "CourtMode.h"
#include "CourtState.h"
#include "EngineUtils.h"
#include "Misc/PackageName.h"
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
    Choice=-1;
    Row=0;
    bRoster=false;
#if UE_BUILD_DEVELOPMENT
    bRoster=Owner->GetNetMode()==NM_Standalone && CourtTeamSize()==5 &&
        (bInteractive || FParse::Param(FCommandLine::Get(),TEXT("CaptureHeroMenu"))) &&
        FPackageName::DoesPackageExist(TEXT("/Game/Review/Sera/M_Pulse"));
    bHasCass=bRoster && FPackageName::DoesPackageExist(TEXT("/Game/Review/Cass/Cass")) &&
        FPackageName::DoesPackageExist(TEXT("/Game/Review/Fan/FanHub")) &&
        FPackageName::DoesPackageExist(TEXT("/Game/Review/Fan/FanLeaf"));
#endif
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

bool UCourtViewport::CanChoose() const
{
    return bRoster && Player.IsValid() && Player->GetNetMode()==NM_Standalone && !bResult;
}

int32 UCourtViewport::ChosenLane() const
{
    const auto* Hero=Player.IsValid() ? Cast<AVaelPawn>(Player->GetPawn()) : nullptr;
    return Choice>=0 ? Choice : Hero ? Hero->Lane : 0;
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
    if (Choice>=0 && CanChoose())
    {
        auto* Mode=GetWorld()->GetAuthGameMode<ACourtMode>();
        if (!Mode || !Mode->ChooseHero(PC,ChosenLane())) return;
    }
    Choice=-1;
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
        else if (CanChoose() && Args.Key==EKeys::One) Choice=0;
        else if (CanChoose() && Args.Key==EKeys::Two) Choice=4;
        else if (CanChoose() && HasCass() && Args.Key==EKeys::Three) Choice=3;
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
    if (FParse::Param(FCommandLine::Get(),TEXT("CaptureHeroMenu")))
    {
        if (Frame==50) Press(EKeys::Two);
        if (HasCass())
        {
            if (Frame==155) Press(EKeys::Escape);
            if (Frame==160) Press(EKeys::Three);
            if (Frame==175) Press(EKeys::Enter);
            if (Frame==170 || Frame==200)
            {
                const auto* Hero=Cast<AVaelPawn>(Player->GetPawn());
                if (Hero) UE_LOG(LogTemp,Display,TEXT("Court fan pick %d %d %d %d %d %d"),
                    Frame,ChosenLane(),Hero->Lane,int32(Hero->bCass),int32(Hero->HP),int32(bMenu));
            }
        }
        if (Frame==230) Press(EKeys::One);
        if (Frame==255) Press(EKeys::Enter);
        if (Frame==295) Press(EKeys::Escape);
        if (Frame==45 || Frame==75 || Frame==150 || Frame==240 || Frame==285 || Frame==300)
        {
            const auto* Hero=Cast<AVaelPawn>(Player->GetPawn());
            int32 Total=0,Support=0,Humans=0;
            for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
            {
                ++Total;
                Support+=It->bSera;
                Humans+=It->IsPlayerControlled();
            }
            if (Hero) UE_LOG(LogTemp,Display,TEXT("Court pick %d %d %d %d %d %d %d %d %d %d"),
                Frame,int32(CanChoose()),int32(ChosenLane()==4),int32(Hero->bSera),Hero->Lane,
                int32(Hero->MaxHealth()),Total,Support,Humans,int32(bMenu));
        }
    }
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
