#include "CourtMode.h"

#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"

#if UE_BUILD_DEVELOPMENT
#include "VaelMotion.h"
#include "Camera/CameraComponent.h"
#include "NiagaraComponent.h"
#include "NiagaraSystem.h"
#include "VaelPerformance.h"
#include "Animation/AnimSequence.h"
#include "Dom/JsonObject.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Misc/PackageName.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace VaelReview
{
    static UStaticMeshComponent* Attach(AVaelPawn* Pawn,USceneComponent* Parent,FName Socket,
                                        const TCHAR* Model,bool FirstPerson,float Scale)
    {
        if (!FApp::CanEverRender() || FParse::Param(FCommandLine::Get(),TEXT("nullrhi"))) return nullptr;
        const bool Arc=FCString::Strcmp(Model,TEXT("DawnArc"))==0;
        const FString Path=FString::Printf(TEXT("/Game/Review/%s/%s"),
            Arc ? TEXT("Solar") : FCString::Strncmp(Model,TEXT("Fan"),3)==0 ? TEXT("Fan") : TEXT("Equipment"),Model);
        if (!FPackageName::DoesPackageExist(Path)) return nullptr;
        auto* Mesh=LoadObject<UStaticMesh>(nullptr,*(Path+TEXT(".")+Model));
        auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Hand/M_Hand.M_Hand"));
        if (!Mesh || !Finish) return nullptr;
        auto* Item=NewObject<UStaticMeshComponent>(Pawn);
        Item->SetupAttachment(Parent,Socket);
        Item->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Item->SetGenerateOverlapEvents(false);
        Item->SetCanEverAffectNavigation(false);
        Item->SetOnlyOwnerSee(FirstPerson);
        Item->SetOwnerNoSee(!FirstPerson);
        Item->SetCastShadow(false);
        Item->SetLightingChannels(true,true,false);
        Item->SetStaticMesh(Mesh);
        Item->SetMaterial(0,Finish);
        // The imported hand bone carries FBX unit scale. Keep the prop in centimetres.
        Item->SetAbsolute(false,false,true);
        Item->SetRelativeScale3D(FVector(Scale));
        Item->RegisterComponent();
        if (Arc) UE_LOG(LogTemp,Display,TEXT("Dawn Arc attached owner %d scale %.3f"),int32(FirstPerson),Scale);
        return Item;
    }

    // Only accept a single imported revision under the local review mount.
    static USkeletalMesh* ReadKit(TArray<TObjectPtr<UAnimSequence>>& Loaded)
    {
        FString Json, MeshPath;
        TSharedPtr<FJsonObject> Root;
        const TSharedPtr<FJsonObject>* Clips = nullptr;
        const FString Cooked = FPaths::Combine(FPaths::ProjectContentDir(),TEXT("ReviewData/VaelReview.json"));
        const FString PathToKit = FPaths::FileExists(Cooked) ? Cooked :
            FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("VaelReview.json"));
        if (!FFileHelper::LoadFileToString(Json,*PathToKit) ||
            !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json),Root) ||
            !Root.IsValid() || !Root->TryGetStringField(TEXT("mesh"),MeshPath) ||
            !Root->TryGetObjectField(TEXT("clips"),Clips) || !Clips || !Clips->IsValid())
            return nullptr;

        FString Revision = MeshPath;
        if (!Revision.RemoveFromStart(TEXT("/Game/Review/vael_"),ESearchCase::CaseSensitive) ||
            !Revision.RemoveFromEnd(TEXT("/Vael.Vael"),ESearchCase::CaseSensitive) || Revision.IsEmpty())
            return nullptr;
        for (TCHAR C : Revision)
            if (!FChar::IsAlnum(C) && C != TEXT('_')) return nullptr;

        USkeletalMesh* Model = LoadObject<USkeletalMesh>(nullptr,*MeshPath);
        if (!Model || !Model->GetSkeleton()) return nullptr;
        const double Height = 2.0 * Model->GetBounds().BoxExtent.Z;
        if (!FMath::IsFinite(Height) || Height < 150 || Height > 235) return nullptr;

        static const TCHAR* const Names[] = {
            TEXT("Idle"), TEXT("Walk"), TEXT("Run"), TEXT("Jump"), TEXT("Guard"), TEXT("Sweep")
        };
        static_assert(UE_ARRAY_COUNT(Names) == VaelMotion::Count);
        const FString Directory = FPaths::GetPath(MeshPath);
        for (const TCHAR* Name : Names)
        {
            FString Path;
            const FString Expected = FString::Printf(TEXT("%s/%s.%s"),*Directory,Name,Name);
            if (!(*Clips)->TryGetStringField(Name,Path) || !Path.Equals(Expected,ESearchCase::CaseSensitive))
                return nullptr;
            UAnimSequence* Sequence = LoadObject<UAnimSequence>(nullptr,*Path);
            if (!Sequence || Sequence->GetSkeleton() != Model->GetSkeleton() ||
                !FMath::IsFinite(Sequence->GetPlayLength()) || Sequence->GetPlayLength() <= 0)
                return nullptr;
            Loaded.Add(Sequence);
        }
        return Model;
    }
}
#endif

void AVaelPawn::LoadReview()
{
#if UE_BUILD_DEVELOPMENT
    if (GetNetMode() == NM_DedicatedServer || (!FParse::Param(FCommandLine::Get(),TEXT("VaelReview")) &&
        !FPaths::FileExists(FPaths::Combine(FPaths::ProjectContentDir(),TEXT("ReviewData/VaelReview.json"))))) return;
    TArray<TObjectPtr<UAnimSequence>> Loaded;
    USkeletalMesh* Model = VaelReview::ReadKit(Loaded);
    if (!Model)
    {
        UE_LOG(LogTemp,Warning,TEXT("Vael review kit missing or invalid. Keeping proxy body."));
        return;
    }

    if (Corona && Corona->GetStaticMesh())
    {
        if (auto* Base = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Dawn/M_Dawn.M_Dawn")))
            DawnSurface = Corona->CreateDynamicMaterialInstance(0,Base);
    }

    if (CourtTeamSize()==FractureRules::TeamSize && Corona && Corona->GetStaticMesh() &&
        FApp::CanEverRender() && !FParse::Param(FCommandLine::Get(),TEXT("nullrhi")) &&
        FPackageName::DoesPackageExist(TEXT("/Game/Review/Veil/M_Veil")))
    {
        if (auto* Base=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Veil/M_Veil.M_Veil")))
        {
            VeilArc=NewObject<UStaticMeshComponent>(this);
            VeilArc->SetupAttachment(GetMesh());
            VeilArc->SetStaticMesh(Corona->GetStaticMesh());
            VeilArc->SetRelativeLocation(FVector(0,0,96));
            VeilArc->SetRelativeScale3D(FVector(1.68,1.68,2.12));
            VeilArc->SetOwnerNoSee(true);
            VeilArc->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            VeilArc->SetGenerateOverlapEvents(false);
            VeilArc->SetCanEverAffectNavigation(false);
            VeilArc->SetCastShadow(false);
            VeilArc->SetVisibility(false);
            VeilSurface=VeilArc->CreateDynamicMaterialInstance(0,Base);
            VeilArc->RegisterComponent();
        }
    }
    float Yaw = -90.f;
    float OverrideYaw = 0.f;
    if (FParse::Value(FCommandLine::Get(),TEXT("VaelReviewYaw="),OverrideYaw) && FMath::IsFinite(OverrideYaw))
        Yaw = OverrideYaw;
    USkeletalMeshComponent* Visual = GetMesh();
    Visual->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Visual->SetOwnerNoSee(true);
    Visual->SetLightingChannels(true,true,false);
    Arm->SetLightingChannels(true,true,false);
    Visual->SetSkeletalMesh(Model);
    // Fit the visible body to the standing capsule while keeping the sole at
    // the mesh origin. Equipped props use absolute scale.
    Visual->SetRelativeScale3D(FVector(.94,.94,1.075));
    Visual->SetAnimInstanceClass(UVaelPerformance::StaticClass());
    if (UMaterialInterface* Surface = LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/Review/Finish/M_VaelAtlas.M_VaelAtlas")))
        for (int32 Slot=0; Slot<Visual->GetNumMaterials(); ++Slot) Visual->SetMaterial(Slot,Surface);
    const bool Solid = GetNetMode()==NM_Standalone &&
        FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")) &&
        FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        FParse::Param(FCommandLine::Get(),TEXT("SolidAllies"));
    if (!Solid)
        AllySurface = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Livery/M_AllyClose.M_AllyClose"));
    if (AllySurface)
    {
        UE_LOG(LogTemp,Display,TEXT("Vael close ally mask loaded"));
    }
    else
        AllySurface = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Livery/M_Ally.M_Ally"));
    RivalSurface = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Livery/M_Rival.M_Rival"));
    UStaticMesh* Grip = LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Review/Grip/Grip.Grip"));
    UMaterialInterface* Paint = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Grip/M_Grip.M_Grip"));
    if (Grip && Paint && Grip->GetBounds().BoxExtent.GetMax() < 50)
    {
        Arm->SetStaticMesh(Grip);
        Arm->SetMaterial(0,Paint);
        Arm->SetRelativeScale3D(FVector(.88));
        Arm->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    }
    Visual->SetRelativeLocationAndRotation(FVector(0,0,-96),FRotator(0,Yaw,0));
    CacheInitialMeshOffset(Visual->GetRelativeLocation(),Visual->GetRelativeRotation());
    ReviewClips = MoveTemp(Loaded);
    Body->SetVisibility(false);
    Visual->SetVisibility(HP > 0);
    UE_LOG(LogTemp,Display,TEXT("Vael review mesh and six clips loaded."));
#endif
}

#if UE_BUILD_DEVELOPMENT
void AVaelPawn::FrameCarriedArc(const AVaelPawn& Viewer,float Distance)
{
    // In the isolated sightline fixture only, center the actual attached dial.
    // Move the whole subject, keeping socket orientation and scale intact.
    if (!CarriedEdge || !Viewer.Eye) return;
    const FVector Dial=CarriedEdge->GetComponentTransform().TransformPosition(FVector(0,0,68));
    const FVector Target=Viewer.Eye->GetComponentLocation()+Distance*Viewer.GetActorForwardVector();
    SetActorLocation(GetActorLocation()+Target-Dial);
    if (FParse::Param(FCommandLine::Get(),TEXT("HideArcProbe"))) CarriedEdge->SetVisibility(false);
}
#endif

void AVaelPawn::UpdateReview(float Now)
{
#if UE_BUILD_DEVELOPMENT
    // Possession and replicated team assignment can both arrive after BeginPlay.
    const auto* Viewer = GetWorld()->GetFirstPlayerController();
    const auto* Local = Viewer ? Cast<AVaelPawn>(Viewer->GetPawn()) : nullptr;
    if (Local && AllySurface && RivalSurface)
    {
        const int32 Relation = Local->Team == Team ? 0 : 1;
        if (Relation != ReviewRelation)
        {
            ReviewRelation = Relation;
            static const FName FreeHand(TEXT("hand_L"));
            if (bCass && !CarriedFan && GetMesh()->GetBoneIndex(FreeHand)!=INDEX_NONE)
            {
                CarriedFan=VaelReview::Attach(this,GetMesh(),FreeHand,TEXT("FanHub"),false,1.f);
                if (CarriedFan)
                {
                    CarriedFan->SetRelativeRotation(FRotator(0,0,15));
                    int32 Leaves=0;
                    for (int I=-2; I<=2; ++I)
                        if (auto* Leaf=VaelReview::Attach(this,CarriedFan,NAME_None,TEXT("FanLeaf"),false,1.f))
                        {
                            Leaf->SetRelativeLocationAndRotation(FVector(I*.95,0,12),FRotator(0,0,I*18));
                            CarriedLeaves.Add(Leaf);
                            ++Leaves;
                        }
                    UE_LOG(LogTemp,Display,TEXT("Cass carried fan %d"),Leaves);
                }
            }
            if (!bSera && !bCass && FApp::CanEverRender() && !FParse::Param(FCommandLine::Get(),TEXT("nullrhi")) &&
                GetMesh()->GetBoneIndex(FreeHand)!=INDEX_NONE)
            {
                if (!CarriedEdge)
                {
                    CarriedEdge=VaelReview::Attach(this,GetMesh(),FreeHand,TEXT("DawnArc"),false,1.f);
                    if (CarriedEdge)
                    {
                        CarriedEdge->SetRelativeLocationAndRotation(FVector::ZeroVector,FRotator(0,0,15));
                        UE_LOG(LogTemp,Display,TEXT("Vael carried edge ready"));
                    }
                }
                if (CarriedEdge)
                {
                    const bool SolidTest=GetNetMode()==NM_Standalone &&
                        FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")) &&
                        FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
                        FParse::Param(FCommandLine::Get(),TEXT("unattended")) &&
                        (FParse::Param(FCommandLine::Get(),TEXT("SolidAllies")) ||
                         FParse::Param(FCommandLine::Get(),TEXT("SolidAllyGear")));
                    // Re-evaluate on team changes so an enemy never inherits an ally mask.
                    UMaterialInterface* Gear=nullptr;
                    if (!Relation && !SolidTest)
                        Gear=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Livery/M_AllyArc.M_AllyArc"));
                    if (Gear)
                    {
                        UE_LOG(LogTemp,Display,TEXT("Vael friendly arc mask loaded"));
                    }
                    else
                        Gear=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Hand/M_Hand.M_Hand"));
                    if (Gear) CarriedEdge->SetMaterial(0,Gear);
                }
                if (!CastRing)
                {
                    CastRing = NewObject<UNiagaraComponent>(this);
                    CastRing->SetupAttachment(GetMesh(),FreeHand);
                    CastRing->SetAutoActivate(false);
                    CastRing->SetOwnerNoSee(true);
                    CastRing->RegisterComponent();
                }
                CastRing->SetAsset(LoadObject<UNiagaraSystem>(nullptr,Relation ?
                    TEXT("/Game/Review/Sweep/NS_RivalCast.NS_RivalCast") :
                    TEXT("/Game/Review/Sweep/NS_AllyCast.NS_AllyCast")));
            }
            for (int32 Slot=0; Slot<GetMesh()->GetNumMaterials(); ++Slot)
                GetMesh()->SetMaterial(Slot,Relation ? RivalSurface.Get() : AllySurface.Get());
            UE_LOG(LogTemp,Display,TEXT("Vael livery viewer=%d side=%d rival=%d"),Local->Team,Team,Relation);
        }
    }
    if (CastRing && Local && Local!=this && LastSwing>=0 && Now>=LastSwing && ObservedSwing<LastSwing)
    {
        // Assign once even if occluded. No late flashes on reappearing from cover.
        ObservedSwing = LastSwing;
        const float Distance = GetDistanceTo(Local);
        if (VaelMotion::ShowCast(Now-LastSwing,Distance,ReviewRelation==1) &&
            CastRing->GetAsset() && Viewer->LineOfSightTo(this))
        {
            CastRing->Activate(true);
            if (FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")) ||
                FParse::Param(FCommandLine::Get(),TEXT("CourtRenderTest")))
            {
                UE_LOG(LogTemp,Display,TEXT("Observed sweep %d %.4f %.2f"),ReviewRelation,Now-LastSwing,Distance);
            }
        }
    }
    if (CarriedLeaves.Num()==5)
    {
        const float Snap=VaelHand::FanSnap(Now-LastSwing);
        const float Spread=14+10*Snap+5*VaelHand::Pulse(Now-CrucibleUntil+4.5f,.5f,4.f,4.5f);
        for (int I=0; I<5; ++I)
            CarriedLeaves[I]->SetRelativeRotation(FRotator(0,0,(I-2)*Spread));
    }
    const FVector MotionVelocity = GetVelocity();
    const auto Previous = TravelClip;
    const auto Pose = VaelMotion::Select(Now,(bSera || bCass) ? -1.f : LastSwing,bSera ? SanctuaryUntil : VeilUntil,GetCharacterMovement()->IsFalling(),
                                         float(MotionVelocity.Z),float(MotionVelocity.Size2D()),Previous);
    const auto Travel = VaelMotion::Select(Now,-1,-1,GetCharacterMovement()->IsFalling(),
        float(MotionVelocity.Z),float(MotionVelocity.Size2D()),Previous);
    TravelClip = Travel.Action;
    UAnimSequence* Sequence = ReviewClips[Pose.Action].Get();
    if (auto* Performance = Cast<UVaelPerformance>(GetMesh()->GetAnimInstance()))
    {
        ReviewClip = Pose.Action;
        Performance->Drive(Sequence,Pose,ReviewClips[TravelClip].Get(),Travel,
            GetActorRotation().UnrotateVector(MotionVelocity),GetWorld()->GetDeltaSeconds(),HP,
            LastSwing>=0 ? Now-LastSwing : 1.f,VeilUntil>Now,HasAuthority() ? uint32(Lane+5*Team) : GetUniqueID());
        return;
    }
    if (ReviewClip != Pose.Action)
    {
        ReviewClip = Pose.Action;
        GetMesh()->PlayAnimation(Sequence,Pose.Phase < 0);
    }
    GetMesh()->SetPlayRate(Pose.Rate);
    if (Pose.Phase >= 0) GetMesh()->SetPosition(Pose.Phase * Sequence->GetPlayLength(),false);
#else
    (void)Now;
#endif
}

void AVaelPawn::UpdatePulse(float Now)
{
#if UE_BUILD_DEVELOPMENT
    const auto* Target=PulseTarget.Get();
    if (HP<=0 || !Target || Now-PulseAt>.115f || Target==this)
    {
        if (PulseBeam) PulseBeam->SetVisibility(false);
        return;
    }
    if (!PulseBeam)
    {
        PulseBeam=NewObject<UStaticMeshComponent>(this);
        PulseBeam->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cylinder.Cylinder")));
        PulseBeam->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        PulseBeam->SetGenerateOverlapEvents(false);
        PulseBeam->SetCanEverAffectNavigation(false);
        PulseBeam->SetCastShadow(false);
        PulseBeam->RegisterComponent();
        PulseBeam->CreateDynamicMaterialInstance(0,LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Game/Review/Sera/M_Pulse.M_Pulse")));
    }
    if (auto* Color=Cast<UMaterialInstanceDynamic>(PulseBeam->GetMaterial(0)))
        Color->SetVectorParameterValue(TEXT("Color"),Target->Team==Team ?
            FLinearColor(.08f,3.f,1.3f) : FLinearColor(3.f,.45f,.08f));
    const FVector Start=Prism ? Prism->GetComponentLocation() : GetMesh()->GetSocketLocation(TEXT("hand_R"));
    const FVector End=Target->GetActorLocation()+FVector(0,0,8);
    PulseBeam->SetWorldLocationAndRotation((Start+End)*.5,FRotationMatrix::MakeFromZ(End-Start).ToQuat());
    PulseBeam->SetWorldScale3D(FVector(.022,.022,(End-Start).Size()/100.));
    PulseBeam->SetVisibility(true);
#else
    (void)Now;
#endif
}

void AVaelPawn::UpdateVeil(float Now)
{
#if UE_BUILD_DEVELOPMENT
    if (!VeilArc || !VeilSurface) return;
    const auto* Viewer=GetWorld()->GetFirstPlayerController();
    const auto* Local=Viewer ? Cast<AVaelPawn>(Viewer->GetPawn()) : nullptr;
    const float Remaining=VeilUntil-Now;
    const bool Active=Local && Local!=this && Local->HP>0 && HP>0 && Team!=Local->Team &&
        Remaining>0 && Local->GetDistanceTo(this)<1200.f && FacesSource(Local->GetActorLocation()) &&
        Local->VisibleTo(this);
    if (Active)
    {
        const FVector Axis=GetActorForwardVector();
        VeilSurface->SetVectorParameterValue(TEXT("Heading"),FLinearColor(Axis.X,Axis.Y,0,1));
        VeilSurface->SetVectorParameterValue(TEXT("VeilTint"),FLinearColor(1.f,.012f,.13f));
        VeilSurface->SetScalarParameterValue(TEXT("Elapsed"),2.f-Remaining);
    }
    if (VeilArc->IsVisible()!=Active) VeilArc->SetVisibility(Active);
#else
    (void)Now;
#endif
}

void AVaelPawn::UpdateDawn(float Now)
{
#if UE_BUILD_DEVELOPMENT
    if (!DawnSurface) return;
    const float Remaining = (bSera ? DaybreakUntil : DawnUntil)-Now;
    bool Show = HP>0 && Remaining>0 && ReviewRelation!=INDEX_NONE;
    if (Show && !IsLocallyControlled())
    {
        auto* Observer = GetWorld()->GetFirstPlayerController();
        Show = Observer && Observer->LineOfSightTo(this);
    }
    if (Show)
    {
        if (bSera) Corona->SetRelativeScale3D(FVector(FractureRules::Sera::DayRadius/50.f));
        DawnSurface->SetVectorParameterValue(TEXT("DawnTint"),bSera ?
            (ReviewRelation ? FLinearColor(1.f,.03f,.28f) : FLinearColor(.01f,1.f,.6f)) :
            ReviewRelation ? FLinearColor(1.f,.035f,.006f) : FLinearColor(.005f,.42f,1.f));
        DawnSurface->SetScalarParameterValue(TEXT("Elapsed"),(bSera ? FractureRules::Sera::DayDuration : FractureRules::DawnDuration)-Remaining);
    }
    if (Corona->IsVisible()!=Show) Corona->SetVisibility(Show);
#else
    (void)Now;
#endif
}

void AVaelPawn::UpdateSweep(float Now, bool Viewer)
{
#if UE_BUILD_DEVELOPMENT
    if (CastRing && CastRing->IsActive() && (Viewer || HP<=0 || Now<LastSwing || Now-LastSwing>.42f))
        CastRing->DeactivateImmediate();
    if (!SweepArc || !ContactArc) return;
    if (!Viewer || HP<=0 || LastSwing<0 || Now-LastSwing>.34f)
    {
        if (SweepArc->IsActive()) SweepArc->DeactivateImmediate();
        if (ContactArc->IsActive()) ContactArc->DeactivateImmediate();
        return;
    }
    if (LastSwing<=ShownSwing || Now-LastSwing<.035f || Now-LastSwing>.24f) return;
    ShownSwing = LastSwing;
    const bool Hit = LastCount>0 && LastContact==LastSwing;
    UNiagaraComponent* Arc = Hit ? ContactArc.Get() : SweepArc.Get();
    Arc->Activate(true);
    if (FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")) ||
        FParse::Param(FCommandLine::Get(),TEXT("CourtRenderTest")))
    {
        UE_LOG(LogTemp,Display,TEXT("Sweep arc %.5f %.5f %d %d"),Now,LastSwing,int32(Hit),LastCount);
    }
#endif
}

void AVaelPawn::UpdateHand(float Now,float Dt)
{
#if UE_BUILD_DEVELOPMENT
    if (!bCheckedGlove && !ReviewClips.IsEmpty())
    {
        bCheckedGlove = true;
        if (FApp::CanEverRender() && !FParse::Param(FCommandLine::Get(),TEXT("nullrhi")))
        {
            auto MakeArc = [this](const TCHAR* Path) -> UNiagaraComponent*
            {
                UNiagaraSystem* FX = LoadObject<UNiagaraSystem>(nullptr,Path);
                if (!FX) return nullptr;
                auto* Arc = NewObject<UNiagaraComponent>(this);
                Arc->SetupAttachment(Eye);
                Arc->SetRelativeLocation(FVector(54,0,-15.5));
                Arc->SetOnlyOwnerSee(true);
                Arc->SetAutoActivate(false);
                Arc->SetAsset(FX);
                Arc->RegisterComponent();
                return Arc;
            };
            if (!bSera) SweepArc = MakeArc(TEXT("/Game/Review/Sweep/NS_Sweep.NS_Sweep"));
            if (!bSera) ContactArc = MakeArc(TEXT("/Game/Review/Sweep/NS_Contact.NS_Contact"));
        }
        auto* Palm = LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Review/Hand/Palm.Palm"));
        auto* HoldPose = LoadObject<UAnimSequence>(nullptr,TEXT("/Game/Review/Hand/Hold.Hold"));
        auto* Finish = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Hand/M_Hand.M_Hand"));
        if (Palm && HoldPose && Finish && Palm->GetSkeleton()==HoldPose->GetSkeleton()
            && FMath::IsNearlyEqual(HoldPose->GetPlayLength(),1.f,.025f))
        {
            Glove = NewObject<USkeletalMeshComponent>(this);
            Glove->SetupAttachment(Arm);
            Glove->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Glove->SetOnlyOwnerSee(true);
            Glove->SetCastShadow(false);
            Glove->SetLightingChannels(true,true,false);
            Glove->SetSkeletalMesh(Palm);
            Glove->SetMaterial(0,Finish);
            Glove->RegisterComponent();
            Glove->PlayAnimation(HoldPose,false);
            Glove->SetPlayRate(0);
            Arm->SetVisibility(false);
            if (bSera)
            {
                Prism=NewObject<UStaticMeshComponent>(this);
                Prism->SetupAttachment(Arm);
                Prism->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Sphere.Sphere")));
                Prism->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                Prism->SetOnlyOwnerSee(true);
                Prism->SetCastShadow(false);
                Prism->SetLightingChannels(true,true,false);
                Prism->RegisterComponent();
                Prism->CreateDynamicMaterialInstance(0,LoadObject<UMaterialInterface>(nullptr,
                    TEXT("/Game/Review/Sera/M_Pulse.M_Pulse")));
                UE_LOG(LogTemp,Display,TEXT("Sera first person prism ready"));
            }
            else if (bCass)
            {
                FanHub=VaelReview::Attach(this,Arm,NAME_None,TEXT("FanHub"),true,.64f);
                if (FanHub)
                    for (int I=0; I<5; ++I)
                        if (auto* Leaf=VaelReview::Attach(this,FanHub,NAME_None,TEXT("FanLeaf"),true,.64f))
                            FanLeaves.Add(Leaf);
                UE_LOG(LogTemp,Display,TEXT("Cass first person fan %d"),FanLeaves.Num());
            }
            else SunEdge=VaelReview::Attach(this,Arm,NAME_None,TEXT("DawnArc"),true,.48f);
            if (!bSera && !bCass) SunCrest=VaelReview::Attach(this,Eye,NAME_None,TEXT("SunCrest"),true,.44f);
            if (SunEdge && SunCrest)
                UE_LOG(LogTemp,Display,TEXT("Vael first person equipment ready"));
            UE_LOG(LogTemp,Display,TEXT("Vael articulated hand ready. Bones %d"),Glove->GetNumBones());
        }
    }
#endif
    const FVector V = GetVelocity();
    const auto Pose = HandMotion.Update(Dt,Now,float(V.Size2D()),float(V.Dot(GetActorRightVector())),
        GetCharacterMovement()->IsFalling(),float(V.Z),LastSwing,VeilUntil,RallyUntil,DawnUntil,LastCount>0 && LastContact==LastSwing,
        float(V.Dot(GetActorForwardVector())));
#if UE_BUILD_DEVELOPMENT
    if (bCass && Glove && FanHub && FanLeaves.Num()==5)
    {
        const float Age=Now-LastSwing;
        const float Cut=VaelHand::FanCut(Age);
        const float Snap=VaelHand::FanSnap(Age);
        const float Open=VaelHand::Pulse(Now-CrucibleUntil+4.5f,.5f,4.f,4.5f);
        const float Flick=VaelHand::Pulse(Now-TemperUntil+2,.12f,.18f,.4f);
        const float Rush=VaelHand::Pulse(Now-ForgeUntil+2,.14f,1.8f,2.f);
        Arm->SetRelativeLocationAndRotation(FVector(52+9*Cut,31-24*Cut+.13f*Pose.Roll,-23-6*Cut+3*Flick+.6*FMath::Sin(Now*3)),
            FRotator(3+4*Rush,-10-12*Cut,0));
        const FVector Pivot(8,3,1);
        const FQuat Axis=FRotator(-16+6*Open,16,12-96*Cut+11*Flick).Quaternion();
        FanHub->SetRelativeLocationAndRotation(Pivot,Axis);
        const float Spread=13+10*Snap+5*Open+2*Rush;
        for (int I=0; I<5; ++I)
            FanLeaves[I]->SetRelativeLocationAndRotation(FVector((I-2)*.95,0,12),FRotator(0,0,(I-2)*Spread));
        const FQuat Bind=FRotationMatrix::MakeFromXY(
            FVector(-.355812,.822696,-.443361),FVector(.400176,.562837,.723239)).ToQuat();
        const FVector Elbow=Arm->GetRelativeTransform().InverseTransformPosition(FVector(14,54,-59));
        const FQuat Palm=FRotationMatrix::MakeFromXY(Axis.RotateVector(-FVector::UpVector),Pivot-Elbow).ToQuat()*Bind.Inverse();
        Glove->SetRelativeLocationAndRotation(Pivot-Palm.RotateVector(Bind.RotateVector(FVector(0,7.6,3.25))),Palm);
        Glove->SetPosition(1.f,false);
        if (FParse::Param(FCommandLine::Get(),TEXT("CaptureFight")))
            UE_LOG(LogTemp,Display,TEXT("Court fan pose %.4f %.3f %.3f"),Now,Spread,Cut);
        return;
    }
    if (bSera && Prism && Glove)
    {
        const float Flare=VaelHand::Pulse(Now-PulseAt,.045f,.08f,.23f);
        const float Grace=VaelHand::Pulse(Now-GraceUntil+1,.06f,.17f,.55f);
        const float Day=VaelHand::Pulse(Now-DaybreakUntil+3.5f,.45f,.6f,1.1f);
        const float Field=FMath::Max(VaelHand::Pulse(Now-SanctuaryUntil+3,.18f,2.8f,3.f),1.4f*Day);
        Arm->SetRelativeLocationAndRotation(
            FVector(49+7*Flare+8*Grace,29+.104*Pose.Roll,-24+4*Field+.6*FMath::Sin(Now*3)),
            FRotator(8+12*Flare,-16,-12));
        const FQuat Rest=FRotationMatrix::MakeFromXY(
            FVector(-.355812,.822696,-.443361),FVector(.400176,.562837,.723239)).ToQuat();
        const FQuat Lift=FRotationMatrix::MakeFromXY(
            FVector(0,-1,0),FVector(.82,-.48,.55)).ToQuat()*Rest.Inverse();
        Glove->SetRelativeLocationAndRotation(FVector(9,0,0)-Lift.RotateVector(
            Rest.RotateVector(FVector(0,7.6,3.25))),Lift);
        Glove->SetPosition(.30f-.25f*Flare,false);
        Prism->SetRelativeLocationAndRotation(FVector(11,0,12+FMath::Sin(Now*4)),
            FRotator(45,Now*64,35));
        Prism->SetRelativeScale3D(FVector(.092+.018*Flare+.03*Grace+.05*Day));
        Prism->SetVisibility(HP>0);
        if (auto* Tint=Cast<UMaterialInstanceDynamic>(Prism->GetMaterial(0)))
            Tint->SetVectorParameterValue(TEXT("Color"),Flare>0 && !bMending ?
                FLinearColor(3,.48f,.10f) : FLinearColor(.08f,1.3f+Field,1.25f+Flare));
        return;
    }
#endif
    float Lower=0;
#if UE_BUILD_DEVELOPMENT
    const float Across=VaelHand::Ease((22.f-Pose.Y)/23.f);
    // Dip the whole wrist through the centre so the grip stays seated.
    if (SunEdge)
    {
        const float Grip=VaelHand::Pulse(Now-VeilUntil+2,.14f,1.82f,2.f);
        Lower=Across*(9.f+36.f*(1.f-Across))+2.5f*Grip*(1.f-Across);
    }
#endif
    Arm->SetRelativeLocationAndRotation(FVector(Pose.X,Pose.Y,Pose.Z-Lower),FRotator(Pose.Pitch,Pose.Yaw,Pose.Roll));
    // The equipped hand keeps the fingers wrapped even during a shield cast.
    if (Glove) Glove->SetPosition(1.f-Pose.Open,false);
#if UE_BUILD_DEVELOPMENT
    if (SunEdge)
    {
        // Lay the relic across the lower arc as the wrist crosses the sightline.
        const FVector Pivot(8,3,1-3*Across);
        const FQuat Edge=FRotator(-24-8*Across,22,14-103*Across).Quaternion();
        SunEdge->SetRelativeLocationAndRotation(Pivot,Edge);
        // The imported hand has a tilted bind pose. Place the row of knuckles
        // along the handle and rotate the entire hand around its grasp point.
        const FQuat Bind=FRotationMatrix::MakeFromXY(
            FVector(-.355812,.822696,-.443361),FVector(.400176,.562837,.723239)).ToQuat();
        // Aim the sleeve toward an elbow below the camera. Allow the hand to
        // turn around the handle instead of flipping the sleeve above the fist.
        // As the wrist rolls, projecting the elbow onto the grip plane can
        // point the cuff back up into view. Bias the bend guide down only
        // during the crossing, preserving the idle and extended poses.
        const float Crossing=4.f*Across*(1.f-Across);
        const FVector Elbow=Arm->GetRelativeTransform().InverseTransformPosition(
            FVector(14,54,-59-60*Crossing));
        const FQuat Palm=FRotationMatrix::MakeFromXY(
            Edge.RotateVector(-FVector::UpVector),Pivot-Elbow).ToQuat()*Bind.Inverse();
        const FVector Socket=Bind.RotateVector(FVector(0,7.6,3.25));
        Glove->SetRelativeLocationAndRotation(Pivot-Palm.RotateVector(Socket),Palm);
    }
    if (SunCrest)
    {
        const float Brace=VaelHand::Pulse(Now-VeilUntil+2,.14f,1.82f,2.f);
        const float Kick=VeilHit() ? VaelHand::Pulse(Now-Impact.HurtAt,.04f,.05f,.21f) : 0.f;
        SunCrest->SetRelativeLocationAndRotation(
            FVector(53-3*Kick,-55+9*Brace+.12f*Pose.Y,-31+8*Brace+.16f*Pose.Z),
            FRotator(-8,-34+6*Brace,8+4*Kick));
    }
#endif
#if !UE_BUILD_SHIPPING
    if (SweepPressedAt > 0)
    {
        // Compare the submitted wrist position with the same frame without prep.
        const float Millis = float((FPlatformTime::Seconds()-SweepPressedAt)*1000.);
        if (LastSwing > HandMotion.PriorSwing || Millis >= 300)
        {
            UE_LOG(LogTemp,Display,TEXT("Sweep response prep_ms %.3f observed_ms %.3f confirmed %d glove %d"),
                PrepMillis,Millis,int32(LastSwing > HandMotion.PriorSwing),int32(Glove!=nullptr));
            SweepPressedAt = 0;
        }
        else if (PrepMillis < 0 && HandMotion.Prep*FMath::Sqrt(22.f) >= .25f)
            PrepMillis = Millis;
    }
#endif
}
