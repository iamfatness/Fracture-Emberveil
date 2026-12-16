#include "CourtState.h"
#include "Net/UnrealNetwork.h"
#include "Modules/ModuleManager.h"
IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, Fracture, "Fracture");
void ACourtState::AdvancePoint(float Seconds,int32 SunInside,int32 MoonInside){
 if(!HasAuthority())return;
 Round.Tick(Seconds,SunInside,MoonInside);
 SunScore=Round.Score[0]; MoonScore=Round.Score[1]; Winner=Round.Winner;
}
void ACourtState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const {
 Super::GetLifetimeReplicatedProps(OutLifetimeProps);
 DOREPLIFETIME(ACourtState,SunScore);
 DOREPLIFETIME(ACourtState,MoonScore);
 DOREPLIFETIME(ACourtState,Winner);
}
