#include "CourtState.h"
#include "VaelRules.h"
#include "Components/StaticMeshComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/DirectionalLight.h"
#include "Engine/World.h"
#include "UObject/ConstructorHelpers.h"

ACourtState::ACourtState()
{
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
    Block = Cube.Object;
}

// Reconstruct the same static geometry once on every peer, including late joins.
void ACourtState::BeginPlay()
{
    Super::BeginPlay();
    AActor* Arena = GetWorld()->SpawnActor<AActor>();
    auto Box = [&](FVector Location, FVector Dimensions, bool bSolid = true)
    {
        UStaticMeshComponent* Mesh = NewObject<UStaticMeshComponent>(Arena);
        Arena->AddInstanceComponent(Mesh);
        Mesh->SetStaticMesh(Block);
        Mesh->SetWorldLocation(Location);
        Mesh->SetWorldScale3D(Dimensions / 100.);
        Mesh->SetCollisionProfileName(bSolid ? TEXT("BlockAll") : TEXT("NoCollision"));
        Mesh->RegisterComponent();
        return Mesh;
    };
    Box({0,0,-50}, {3800,2800,100});
    for (int32 S : {-1, 1})
    {
        Box({1850.*S,0,175}, {100,2800,350});
        Box({0,1350.*S,175}, {3800,100,350});
        Box({0,1000.*S,130}, {330,220,260});
        Box({480.*S,820.*S,115}, {140,200,230});
        for (int32 T : {-1, 1})
        {
            Box({850.*S,600.*T,150}, {250,400,300});
            for (int32 I = 0; I < 4; ++I)
            {
                const double H = (I + 1)*20.;
                Box({(790.-75.*I)*S,1100.*T,H/2}, {75,300,H});
            }
        }
    }
    for (int32 I = 0; I < 48; ++I)
    {
        FRotator Rotation(0,7.5*I,0);
        Box(Rotation.Vector()*FractureRules::Radius, {16,48,8}, false)->SetWorldRotation(Rotation);
    }
    if (GetNetMode() != NM_DedicatedServer)
    {
        ADirectionalLight* Sun = GetWorld()->SpawnActor<ADirectionalLight>();
        Sun->GetLightComponent()->SetMobility(EComponentMobility::Movable);
        Sun->SetActorRotation(FRotator(-65,30,0));
    }
}
