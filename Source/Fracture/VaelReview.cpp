#include "CourtMode.h"

#if UE_BUILD_DEVELOPMENT
#include "VaelMotion.h"
#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace VaelReview
{
    // Only accept a single imported revision under the local review mount.
    static USkeletalMesh* ReadKit(TArray<TObjectPtr<UAnimSequence>>& Loaded)
    {
        FString Json, MeshPath;
        TSharedPtr<FJsonObject> Root;
        const TSharedPtr<FJsonObject>* Clips = nullptr;
        if (!FFileHelper::LoadFileToString(Json,*FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("VaelReview.json"))) ||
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
    if (GetNetMode() == NM_DedicatedServer || !FParse::Param(FCommandLine::Get(),TEXT("VaelReview"))) return;
    TArray<TObjectPtr<UAnimSequence>> Loaded;
    USkeletalMesh* Model = VaelReview::ReadKit(Loaded);
    if (!Model)
    {
        UE_LOG(LogTemp,Warning,TEXT("Vael review kit missing or invalid. Keeping proxy body."));
        return;
    }

    float Yaw = -90.f;
    float OverrideYaw = 0.f;
    if (FParse::Value(FCommandLine::Get(),TEXT("VaelReviewYaw="),OverrideYaw) && FMath::IsFinite(OverrideYaw))
        Yaw = OverrideYaw;
    USkeletalMeshComponent* Visual = GetMesh();
    Visual->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Visual->SetOwnerNoSee(true);
    Visual->SetSkeletalMesh(Model);
    Visual->SetRelativeLocationAndRotation(FVector(0,0,-96),FRotator(0,Yaw,0));
    CacheInitialMeshOffset(Visual->GetRelativeLocation(),Visual->GetRelativeRotation());
    ReviewClips = MoveTemp(Loaded);
    Body->SetVisibility(false);
    Visual->SetVisibility(HP > 0);
    UE_LOG(LogTemp,Display,TEXT("Vael review mesh and six clips loaded."));
#endif
}

void AVaelPawn::UpdateReview(float Now)
{
#if UE_BUILD_DEVELOPMENT
    const FVector MotionVelocity = GetVelocity();
    const auto Previous = ReviewClip == INDEX_NONE ? VaelMotion::Count : static_cast<VaelMotion::Clip>(ReviewClip);
    const auto Pose = VaelMotion::Select(Now,LastSwing,VeilUntil,GetCharacterMovement()->IsFalling(),
                                         float(MotionVelocity.Z),float(MotionVelocity.Size2D()),Previous);
    UAnimSequence* Sequence = ReviewClips[Pose.Action].Get();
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
