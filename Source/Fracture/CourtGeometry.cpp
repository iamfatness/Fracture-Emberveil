#include "CourtState.h"
#include "DrillRoutes.h"
#include "Components/StaticMeshComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/DirectionalLight.h"
#include "Engine/World.h"
#include "UObject/ConstructorHelpers.h"

#if UE_BUILD_DEVELOPMENT
#include "Materials/Material.h"
#include "Components/SkyLightComponent.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace CourtReview
{
    static bool FitsCourt(const FBoxSphereBounds& Bounds, int32 Yaw)
    {
        // A diagonal rotation would move the visible pillars off their blockers.
        if (Yaw % 90 != 0) return false;
        FVector Size = Bounds.BoxExtent * 2.0;
        if (Yaw % 180 != 0) Swap(Size.X,Size.Y);
        return FMath::Abs(Size.X - 3916.) <= 196. && FMath::Abs(Size.Y - 2916.) <= 146. &&
               FMath::Abs(Size.Z - 903.) <= 45. && Bounds.Origin.Size2D() <= 50. &&
               FMath::Abs(Bounds.Origin.Z - Bounds.BoxExtent.Z) <= 50.;
    }

    static bool Install(AActor* Arena)
    {
        const TCHAR* Args = FCommandLine::Get();
        if (!FParse::Param(Args,TEXT("CourtReview")) &&
            !FPaths::FileExists(FPaths::Combine(FPaths::ProjectContentDir(),TEXT("ReviewData/VaelReview.json")))) return false;

        int32 Yaw = 0;
        FParse::Value(Args,TEXT("CourtReviewYaw="),Yaw);
        const FRotator Rotation(0,Yaw % 360,0);
        UStaticMesh* Model = LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Review/Basalt/BasaltCourt.BasaltCourt"));
        if (!Model || Model->GetNumLODs() == 0 || Model->GetNumVertices(0) == 0 || !FitsCourt(Model->GetBounds(),Yaw))
        {
            UE_LOG(LogTemp,Warning,TEXT("Basalt court missing or misaligned. Check units, pivot and CourtReviewYaw. Keeping proxies."));
            return false;
        }

        const auto& Materials = Model->GetStaticMaterials();
        if (Materials.IsEmpty() || Materials.ContainsByPredicate([](const FStaticMaterial& Slot)
            { return !Slot.MaterialInterface || Slot.MaterialInterface == UMaterial::GetDefaultMaterial(MD_Surface); }))
        {
            UE_LOG(LogTemp,Warning,TEXT("Basalt court needs assigned materials. Keeping proxies."));
            return false;
        }

        UStaticMeshComponent* Art = NewObject<UStaticMeshComponent>(Arena);
        Art->SetMobility(EComponentMobility::Static);
        Art->SetWorldLocationAndRotation(FVector::ZeroVector,Rotation);
        Art->SetCanEverAffectNavigation(false);
        Art->SetGenerateOverlapEvents(false);
        if (!Art->SetStaticMesh(Model))
        {
            Art->DestroyComponent();
            UE_LOG(LogTemp,Warning,TEXT("Basalt court mesh assignment failed. Keeping proxies."));
            return false;
        }
        Art->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Arena->AddInstanceComponent(Art);
        Art->RegisterComponent();
        if (!Art->IsRegistered())
        {
            Art->DestroyComponent();
            UE_LOG(LogTemp,Warning,TEXT("Basalt court registration failed. Keeping proxies."));
            return false;
        }
        UE_LOG(LogTemp,Display,TEXT("Basalt court visuals loaded at yaw %d. Proxy collision active."),Yaw);
        return true;
    }
}
#endif

ACourtState::ACourtState()
{
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
    Block = Cube.Object;
    SetActorHiddenInGame(false);
}

// Reconstruct the same static geometry once on every peer, including late joins.
void ACourtState::BeginPlay()
{
    Super::BeginPlay();
#if !UE_BUILD_SHIPPING
    StartSmokeProbe();
#endif
    // Every peer has the same replicated GameState. Stable subobject names
    // let character movement resolve its base, including on a late join.
    AActor* Arena = this;
    int32 BoxIndex = 0;
    bool bReviewVisible = false;
#if UE_BUILD_DEVELOPMENT
    if (GetNetMode() != NM_DedicatedServer) bReviewVisible = CourtReview::Install(Arena);
    if (bReviewVisible)
    {
        if (UMaterialInterface* Horizon = LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Game/Review/Finish/M_Horizon.M_Horizon")))
        {
            UStaticMeshComponent* Sky = NewObject<UStaticMeshComponent>(Arena);
            Arena->AddInstanceComponent(Sky);
            Sky->SetStaticMesh(Block);
            Sky->SetWorldScale3D(FVector(900));
            Sky->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Sky->SetCastShadow(false);
            Sky->SetMaterial(0,Horizon);
            Sky->RegisterComponent();
            USkyLightComponent* Fill = NewObject<USkyLightComponent>(Arena);
            Arena->AddInstanceComponent(Fill);
            Fill->SetMobility(EComponentMobility::Movable);
            Fill->SkyDistanceThreshold = 25000;
            Fill->SetIntensity(1.4f);
            Fill->RegisterComponent();
            Fill->RecaptureSky();
        }
    }
#endif
    auto Box = [&](FVector Location, FVector Dimensions, bool bSolid = true)
    {
        const FName BoxName(*FString::Printf(TEXT("CourtBox_%d"),BoxIndex++));
        UStaticMeshComponent* Mesh = NewObject<UStaticMeshComponent>(Arena,BoxName);
        Mesh->SetNetAddressable();
        if (bSolid) Mesh->SetMobility(EComponentMobility::Static);
        Arena->AddInstanceComponent(Mesh);
        Mesh->SetStaticMesh(Block);
        Mesh->SetWorldLocation(Location);
        Mesh->SetWorldScale3D(Dimensions / 100.);
        Mesh->SetCollisionProfileName(bSolid ? TEXT("BlockAll") : TEXT("NoCollision"));
        // Keep all trace and movement blockers. The non-solid scoring ring stays visible.
        if (bReviewVisible && bSolid) Mesh->SetVisibility(false);
        Mesh->RegisterComponent();
        return Mesh;
    };
    Box({0,0,-50}, {3800,2800,100});
    for (int32 S : {-1, 1})
    {
        Box({1850.*S,0,175}, {100,2800,350});
        Box({0,1350.*S,175}, {3800,100,350});
        for (int32 I = -4; I <= 4; ++I)
        {
            const double H = FMath::Min(3,5-FMath::Abs(I))*36.;
            Box({80.*I,670.*S,H/2}, {80,190,H});
        }
    }
    for (const auto& Pillar : FractureRules::Pillars())
        Box({Pillar.Center.X,Pillar.Center.Y,162.5}, {2.*Pillar.Half.X,2.*Pillar.Half.Y,325});
    for (int32 I = 0; I < 48; ++I)
    {
        FRotator Rotation(0,7.5*I,0);
        Box(Rotation.Vector()*FractureRules::Radius, {16,48,8}, false)->SetWorldRotation(Rotation);
    }
    if (GetNetMode() != NM_DedicatedServer)
    {
        ADirectionalLight* Sun = GetWorld()->SpawnActor<ADirectionalLight>();
        Sun->GetLightComponent()->SetMobility(EComponentMobility::Movable);
        Sun->SetActorRotation(FRotator(-57,32,0));
        if (bReviewVisible) Sun->GetLightComponent()->SetIntensity(3.2f);
    }
}
