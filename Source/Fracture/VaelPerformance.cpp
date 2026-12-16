#include "VaelPerformance.h"
#include "Animation/AnimInstanceProxy.h"
#include "TwoBoneIK.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimationPoseData.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

void UVaelPerformance::Drive(UAnimSequence* Clip, VaelMotion::Pose Pose, UAnimSequence* TravelClip,
               VaelMotion::Pose Travel, FVector LocalVelocity, float Dt, float Health,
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
        PriorLegs = nullptr;
        LegBlendAge = 1;
        Previous = nullptr;
        BlendAge = 1;
    }
    else if (Health<LastHealth)
    {
        HitAge = 0;
        Strength = FMath::Clamp((LastHealth-Health)/39.f,.2f,1.f);
    }
    if (Reset) Direction = {};
    const bool GroundStride = Travel.Action==VaelMotion::Walk || Travel.Action==VaelMotion::Run;
    Direction.Advance(GroundStride ? float(LocalVelocity.X) : 0.f,
                      GroundStride ? float(LocalVelocity.Y) : 0.f,Dt);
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
    // Keep advancing one gait clock even through consecutive combat clips.
    const double Duration = TravelClip->GetPlayLength();
    double TravelTime = Duration*Travel.Phase;
    if (Travel.Phase<0)
    {
        double& Cycle = Travel.Action==VaelMotion::Idle ? Idle : Gait;
        Cycle = FMath::Fmod(Cycle+Dt*Travel.Rate/Duration,1.);
        TravelTime = Duration*Cycle;
    }
    Time = Pose.Phase>=0 ? Clip->GetPlayLength()*Pose.Phase : TravelTime;
    // A stationary cast keeps its authored planted stance.
    const bool Moving = Travel.Action!=VaelMotion::Idle;
    UAnimSequence* Lower = Moving ? TravelClip : Clip;
    if (Legs!=Lower)
    {
        PriorLegs = Reset ? nullptr : Legs;
        PriorLegTime = LegTime;
        Legs = Lower;
        LegBlendAge = 0;
    }
    LegTime = Moving ? TravelTime : Time;
    LegBlendAge += Dt;
    if (LegBlendAge>=.085f) PriorLegs = nullptr;
}

// Only PreUpdate reads the instance. Both clips are also retained by the pawn.
struct FVaelProxy final : FAnimInstanceProxy
{
    explicit FVaelProxy(UAnimInstance* Instance) : FAnimInstanceProxy(Instance) {}
    const UAnimSequence* Current = nullptr;
    const UAnimSequence* Prior = nullptr;
    double Time = 0, PriorTime = 0;
    const UAnimSequence* Legs = nullptr;
    const UAnimSequence* PriorLegs = nullptr;
    double LegTime = 0, PriorLegTime = 0;
    float LegAlpha = 1;
    float Alpha = 1;
    VaelMotion::Expression Face{};
    VaelMotion::Heading Direction;
    bool Trace = false, Steps = false;

    virtual void PreUpdate(UAnimInstance* Instance, float Dt) override
    {
        FAnimInstanceProxy::PreUpdate(Instance,Dt);
        const auto* Actor = CastChecked<UVaelPerformance>(Instance);
        Current = Actor->Sequence.Get();
        Prior = Actor->Previous.Get();
        Time = Actor->Time;
        PriorTime = Actor->PreviousTime;
        Alpha = VaelMotion::Ease(Actor->BlendAge/.085f);
        Legs = Actor->Legs.Get();
        PriorLegs = Actor->PriorLegs.Get();
        LegTime = Actor->LegTime;
        PriorLegTime = Actor->PriorLegTime;
        LegAlpha = VaelMotion::Ease(Actor->LegBlendAge/.085f);
        Face = Actor->Expression;
        static const bool Capture = FParse::Param(FCommandLine::Get(),TEXT("CaptureFight"));
        Direction = Actor->Direction;
        static const bool CaptureSteps = FParse::Param(FCommandLine::Get(),TEXT("CaptureSteps"));
        Steps = CaptureSteps;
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
        if (Legs && (Legs!=Current || PriorLegs!=Prior || (PriorLegs && PriorLegTime!=PriorTime)))
        {
            static const FName Lower[] = {TEXT("pelvis"),TEXT("hip_L"),TEXT("knee_L"),TEXT("foot_L"),
                                          TEXT("hip_R"),TEXT("knee_R"),TEXT("foot_R")};
            FPoseContext Base(Output);
            Base.ResetToRefPose();
            FAnimationPoseData BaseData(Base);
            Legs->GetAnimationPose(BaseData,FAnimExtractContext(LegTime));
            FPoseContext OldBase(Output);
            if (PriorLegs)
            {
                OldBase.ResetToRefPose();
                FAnimationPoseData OldData(OldBase);
                PriorLegs->GetAnimationPose(OldData,FAnimExtractContext(PriorLegTime));
            }
            double MaxTurn = 0;
            int32 Applied = 0;
            for (const FName& Name : Lower)
            {
                const auto Index = Find(Name);
                if (Index.GetInt()==INDEX_NONE) continue;
                auto& Joint = Base.Pose[Index];
                if (PriorLegs) Joint.BlendWith(OldBase.Pose[Index],1.f-LegAlpha);
                if (Trace) MaxTurn = FMath::Max(MaxTurn,Joint.GetRotation().AngularDistance(Pose[Index].GetRotation()));
                Pose[Index] = Joint;
                ++Applied;
            }
            if (Trace && Legs!=Current)
                UE_LOG(LogTemp,Display,TEXT("Court stride %d %.5f %.5f"),Applied,LegTime,MaxTurn);
        }
        // The review mesh faces +Y in component space. Its right axis is -X.
        if (Direction.Forward<.999f || FMath::Abs(Direction.Right)>.002f)
        {
            static const FName Chain[] = {TEXT("hip_L"),TEXT("knee_L"),TEXT("foot_L"),
                                          TEXT("hip_R"),TEXT("knee_R"),TEXT("foot_R")};
            for (int32 Side : {0,3})
            {
                const auto H = Find(Chain[Side]);
                const auto K = Find(Chain[Side+1]);
                const auto F = Find(Chain[Side+2]);
                if (H.GetInt()<0 || K.GetInt()<0 || F.GetInt()<0 ||
                    Pose.GetParentBoneIndex(K)!=H || Pose.GetParentBoneIndex(F)!=K) continue;
                FTransform Parent = FTransform::Identity;
                for (auto I=Pose.GetParentBoneIndex(H); I.GetInt()>=0; I=Pose.GetParentBoneIndex(I))
                    Parent = Parent * Pose[I];
                FTransform Hip = Pose[H]*Parent;
                FTransform Knee = Pose[K]*Hip;
                FTransform Foot = Pose[F]*Knee;
                const FVector Start = Hip.GetLocation();
                const FVector Ankle = Foot.GetLocation();
                const double Reach = Ankle.Y-Start.Y;
                const double Out = Start.X<Parent.GetLocation().X ? -1. : 1.;
                // Shorten the inward step to keep the boots on separate tracks.
                FVector Goal = Ankle;
                Goal.Y = Start.Y + Reach*Direction.Forward;
                Goal.X -= .70*Reach*Direction.Right;
                const double Width = FMath::Abs(Start.X-Parent.GetLocation().X);
                Goal.X = Parent.GetLocation().X + Out*FMath::Max(.78*Width,Out*(Goal.X-Parent.GetLocation().X));
                const FQuat Sole = Foot.GetRotation();
                const FVector Pole = Start+FVector(.15*Out,1,0)*FMath::Max(Width,1.);
                AnimationCore::SolveTwoBoneIK(Hip,Knee,Foot,Pole,Goal,false,1.,1.);
                Foot.SetRotation(Sole);
                const float Mix = VaelMotion::Ease(3.f*FMath::Max(1.f-Direction.Forward,FMath::Abs(Direction.Right)));
                auto Apply = [&](auto Index, const FTransform& Local)
                {
                    Pose[Index].SetRotation(FQuat::Slerp(Pose[Index].GetRotation(),Local.GetRotation(),Mix).GetNormalized());
                };
                Apply(H,Hip.GetRelativeTransform(Parent));
                Apply(K,Knee.GetRelativeTransform(Hip));
                Apply(F,Foot.GetRelativeTransform(Knee));
                if (Steps)
                {
                    const FTransform Result = Pose[F]*(Pose[K]*(Pose[H]*Parent));
                    const FVector End = Result.GetLocation();
                    UE_LOG(LogTemp,Display,TEXT("Court step %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f"),
                        Direction.Forward,Direction.Right,Reach,End.Y-Start.Y,Ankle.X-End.X,
                        Out*(End.X-Parent.GetLocation().X),End.Z-Ankle.Z,Sole.AngularDistance(Result.GetRotation()));
                }
            }
        }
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
