#include "VaelPerformance.h"
#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimationPoseData.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

void UVaelPerformance::Drive(UAnimSequence* Clip, VaelMotion::Pose Pose, float Dt, float Health,
                             float SwingAge, bool Guarding, uint32 Seed)
{
    if (!Sequence)
    {
        Clock = VaelMotion::Stagger(Seed)*7.9f;
        Gait = VaelMotion::Stagger(Seed+7u);
        Idle = VaelMotion::Stagger(Seed+11u);
    }
    Clock = FMath::Fmod(Clock+Dt,7.9f);
    HitAge += Dt;
    const bool Reset = Health>LastHealth || Health<=0;
    if (Reset)
    {
        HitAge = 1;
        Previous = nullptr;
        BlendAge = 1;
    }
    else if (Health<LastHealth)
    {
        HitAge = 0;
        Strength = FMath::Clamp((LastHealth-Health)/39.f,.2f,1.f);
    }
    LastHealth = Health;
    Expression = VaelMotion::Face(Clock,HitAge,Strength,SwingAge,Guarding);
    if (Sequence!=Clip)
    {
        Previous = Reset ? nullptr : Sequence;
        PreviousTime = Time;
        Sequence = Clip;
        Time = 0;
        BlendAge = 0;
    }
    BlendAge += Dt;
    if (BlendAge>=.085f) Previous = nullptr;
    const double Length = Clip->GetPlayLength();
    if (Pose.Phase>=0)
        Time = Length*Pose.Phase;
    else
    {
        // A walk/run speed change should not swap the planted foot.
        double& Cycle = Pose.Action==VaelMotion::Idle ? Idle : Gait;
        Cycle = FMath::Fmod(Cycle+Dt*Pose.Rate/Length,1.);
        Time = Length*Cycle;
    }
}

// Only PreUpdate reads the instance. Both clips are also retained by the pawn.
struct FVaelProxy final : FAnimInstanceProxy
{
    explicit FVaelProxy(UAnimInstance* Instance) : FAnimInstanceProxy(Instance) {}
    const UAnimSequence* Current = nullptr;
    const UAnimSequence* Prior = nullptr;
    double Time = 0, PriorTime = 0;
    float Alpha = 1;
    VaelMotion::Expression Face{};
    bool Trace = false;

    virtual void PreUpdate(UAnimInstance* Instance, float Dt) override
    {
        FAnimInstanceProxy::PreUpdate(Instance,Dt);
        const auto* Actor = CastChecked<UVaelPerformance>(Instance);
        Current = Actor->Sequence.Get();
        Prior = Actor->Previous.Get();
        Time = Actor->Time;
        PriorTime = Actor->PreviousTime;
        Alpha = VaelMotion::Ease(Actor->BlendAge/.085f);
        Face = Actor->Expression;
        static const bool Capture = FParse::Param(FCommandLine::Get(),TEXT("CaptureFight"));
        Trace = Capture;
    }

    virtual bool Evaluate(FPoseContext& Output) override
    {
        Output.ResetToRefPose();
        if (!Current) return true;
        FAnimationPoseData PoseData(Output);
        Current->GetAnimationPose(PoseData,FAnimExtractContext(Time));
        auto& Pose = Output.Pose;
        if (Prior && Alpha<1)
        {
            FPoseContext Old(Output);
            Old.ResetToRefPose();
            FAnimationPoseData OldData(Old);
            Prior->GetAnimationPose(OldData,FAnimExtractContext(PriorTime));
            for (const auto Index : Pose.ForEachBoneIndex())
                Pose[Index].BlendWith(Old.Pose[Index],1.f-Alpha);
        }
        const auto& Bones = Pose.GetBoneContainer();
        auto Find = [&Bones](FName Name)
        {
            return Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(Bones.GetPoseBoneIndexForBoneName(Name)));
        };
        static const FName Names[] = {TEXT("lid_L"),TEXT("lower_L"),TEXT("brow_L"),TEXT("smile_L"),
            TEXT("lid_R"),TEXT("lower_R"),TEXT("brow_R"),TEXT("smile_R"),TEXT("jaw"),TEXT("head")};
        TArray<FCompactPoseBoneIndex,TInlineAllocator<10>> Indices;
        for (const FName& Name : Names)
        {
            const auto Index = Find(Name);
            if (Index.GetInt()==INDEX_NONE) return true;
            Indices.Add(Index);
        }
        // Derive vertical and lateral axes from the rest pose in head space.
        auto Rest = [&](int I) { return Bones.GetRefPoseTransform(Indices[I]).GetTranslation(); };
        const FVector Span = Rest(0)-Rest(1);
        const FVector Across = (Rest(0)-Rest(4)).GetSafeNormal();
        const double Close = FMath::Max(Face.Blink,.62f*Face.Flinch+.14f*Face.Tension);
        for (int I : {0,4})
        {
            Pose[Indices[I]].SetTranslation(Rest(I)-Span*(.51*Close));
            Pose[Indices[I+1]].SetTranslation(Rest(I+1)+Span*(.40*Close));
            Pose[Indices[I+2]].AddToTranslation(-Span*(.26*Face.Flinch+.12*Face.Tension));
            Pose[Indices[I+3]].AddToTranslation(-Span*((I ? .36 : .48)*Face.Flinch+.28*Face.Tension));
        }
        Pose[Indices[8]].AddToTranslation(-Span*.13*Face.Flinch);
        auto& Jaw = Pose[Indices[8]];
        Jaw.SetRotation(FQuat::Slerp(Jaw.GetRotation(),Bones.GetRefPoseTransform(Indices[8]).GetRotation(),
            .25*Face.Flinch+.22*Face.Tension));
        auto& Head = Pose[Indices[9]];
        Head.SetRotation((Head.GetRotation()*FQuat(Across,.095*Face.Flinch)).GetNormalized());
        if (Trace)
        {
            const double Opening = (Pose[Indices[0]].GetTranslation()-Pose[Indices[1]].GetTranslation()).Size();
            UE_LOG(LogTemp,Display,TEXT("Court face %.4f %.4f %.4f %.4f %.4f"),Face.Blink,Face.Flinch,
                Span.Size(),Opening,Alpha);
        }
        return true;
    }
};

FAnimInstanceProxy* UVaelPerformance::CreateAnimInstanceProxy()
{
    return new FVaelProxy(this);
}
