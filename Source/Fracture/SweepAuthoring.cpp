#include "SweepAuthoring.h"
#if WITH_EDITOR
#include "NiagaraSystem.h"
#include "Stateless/Modules/NiagaraStatelessModule_DynamicMaterialParameters.h"
#include "NiagaraSystemFactoryNew.h"
#include "NiagaraEmitterFactoryNew.h"
#include "NiagaraEmitter.h"
#include "NiagaraEmitterHandle.h"
#include "NiagaraSpriteRendererProperties.h"
#include "Stateless/NiagaraStatelessEmitter.h"
#include "Stateless/Modules/NiagaraStatelessModule_InitializeParticle.h"
#include "Materials/MaterialInterface.h"
#include "AssetRegistry/AssetRegistryModule.h"

UNiagaraSystem* USweepAuthoring::CreateSweep(UMaterialInterface* Surface, FName Style)
{
    UClass* Template = FindObject<UClass>(nullptr,TEXT("/Script/Niagara.NiagaraStatelessEmitterDefault"));
    if (!Surface || !Template) return nullptr;
    const bool Observer = Style==TEXT("AllyCast") || Style==TEXT("RivalCast");
    if (!Observer && Style!=TEXT("Contact") && Style!=TEXT("Sweep")) return nullptr;
    const FString Name = TEXT("NS_")+Style.ToString();
    const FString Path = TEXT("/Game/Review/Sweep/")+Name;
    if (FPackageName::DoesPackageExist(Path)) return nullptr;
    auto* System = NewObject<UNiagaraSystem>(CreatePackage(*Path),*Name,RF_Public|RF_Standalone|RF_Transactional);
    UNiagaraSystemFactoryNew::InitializeSystem(System,true);
    auto* Source = NewObject<UNiagaraEmitter>();
    UNiagaraEmitterFactoryNew::InitializeEmitter(Source,false);
    Source->SetUniqueEmitterName(TEXT("Crescent"));
    Source->bIsInheritable = false;
    System->AddEmitterHandle(*Source,TEXT("Crescent"),FGuid());
    auto& Handle = System->GetEmitterHandle(0);
    auto* Emitter = NewObject<UNiagaraStatelessEmitter>(System,TEXT("Arc"),RF_Transactional);
    Emitter->SetUniqueEmitterName(TEXT("Crescent"));
    Emitter->SetEmitterTemplate(CastChecked<UNiagaraStatelessEmitterTemplate>(Template->GetDefaultObject()));
    Emitter->AddSpawnInfo().Amount.InitConstant(1);
    auto State = Emitter->GetEmitterState();
    State.LoopBehavior = ENiagaraLoopBehavior::Once;
    State.LoopDuration.InitConstant(.24f);
    Emitter->SetEmitterState(State);
    bool Initialized = false, HasClock = false;
    for (const auto& Module : Emitter->GetModules())
    {
        if (auto* Dynamic = Cast<UNiagaraStatelessModule_DynamicMaterialParameters>(Module.Get()))
        {
            Dynamic->SetIsModuleEnabled(true);
            Dynamic->Parameter0.XChannelDistribution.InitCurve({0.f,1.f});
            HasClock = true;
        }
        if (auto* Init = Cast<UNiagaraStatelessModule_InitializeParticle>(Module.Get()))
        {
            Init->LifetimeDistribution.InitConstant(.24f);
            Init->SpriteSizeDistribution.InitConstant(Observer ? FVector2f(42,42) : FVector2f(98,38));
            Initialized = true;
        }
    }
    if (!Initialized || !HasClock) return nullptr;
    auto* Sprite = NewObject<UNiagaraSpriteRendererProperties>(Emitter,TEXT("SunThread"),RF_Transactional);
    Sprite->Material = Surface;
    Emitter->AddRenderer(Sprite,FGuid());
    Handle.SetStatelessEmitter(Emitter);
    Handle.SetEmitterMode(*System,ENiagaraEmitterMode::Stateless);
    System->PostEditChange();
    System->RequestCompile(true);
    System->WaitForCompilationComplete(false,false);
    FAssetRegistryModule::AssetCreated(System);
    System->MarkPackageDirty();
    return System;
}
#endif
