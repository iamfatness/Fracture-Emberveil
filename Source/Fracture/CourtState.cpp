#include "CourtState.h"
#include "Net/UnrealNetwork.h"
#include "Modules/ModuleManager.h"
IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, Fracture, "Fracture");
void ACourtState::AdvancePoint(float Seconds,int32 SunInside,int32 MoonInside){
 if(!HasAuthority())return;
 const uint8 Next=FractureRules::PointState(SunInside,MoonInside);
 if (PointStatus!=Next)
 {
     PointStatus=Next;
     OnRep_PointStatus();
 }
 Round.Tick(Seconds,SunInside,MoonInside);
 SunScore=Round.Score[0]; MoonScore=Round.Score[1]; Winner=Round.Winner;
 if(Winner>=0 && RestartAt==0) RestartAt=GetServerWorldTimeSeconds()+10.f;
}
void ACourtState::OnRep_PointStatus()
{
    // Apply before scene rendering, including standalone and listen hosts.
    if (SealViewer!=INDEX_NONE) UpdateSeal(SealViewer);
}

void ACourtState::SampleAuthority()
{
    if (!HasAuthority() || GetNetMode()==NM_Standalone) return;
    const double Now = FPlatformTime::Seconds();
    if (!ServerWindow.Sample(Now)) return;
    Pacing.Hz = ServerWindow.Rate;
    Pacing.PeakMs = ServerWindow.WorstMs;
    ++Pacing.Sequence;
    LastReport = Now;
}

void ACourtState::OnRep_Pacing()
{
    LastReport = FPlatformTime::Seconds();
#if !UE_BUILD_SHIPPING
    if (bFullCourt && DriveStart && !bSamplingEnded)
        UE_LOG(LogTemp,Display,TEXT("Court pacing %u %.3f %.3f"),uint32(Pacing.Sequence),Pacing.Hz,Pacing.PeakMs);
#endif
}

const FCourtPacing* ACourtState::RecentPacing() const
{
    return LastReport >= 0 && FPlatformTime::Seconds()-LastReport < 2.5 ? &Pacing : nullptr;
}

void ACourtState::ResetRound(){
 if(!HasAuthority())return;
 PointStatus=FractureRules::Open;
 OnRep_PointStatus();
 Round=FractureRules::Round{};
 SunScore=MoonScore=RestartAt=0;
 Winner=-1;
 ForceNetUpdate();
}
void ACourtState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const {
 Super::GetLifetimeReplicatedProps(OutLifetimeProps);
 DOREPLIFETIME(ACourtState,Pacing);
 DOREPLIFETIME(ACourtState,PointStatus);
 DOREPLIFETIME(ACourtState,SunScore);
 DOREPLIFETIME(ACourtState,MoonScore);
 DOREPLIFETIME(ACourtState,Winner);
 DOREPLIFETIME(ACourtState,RestartAt);
}
