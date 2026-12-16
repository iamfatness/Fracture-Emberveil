#include "VaelPerformance.h"
#include "CourtMode.h"
#include "VaelHand.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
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
    const bool Reset = VaelMotion::ResetMotion(LastHealth,Health);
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
    if (Reset)
    {
        Direction = {};
        Balance = {};
        Stride = {};
        Cape = {};
    }
    const float Yaw=float(GetOwningActor()->GetActorRotation().Yaw);
    const float Turn=Reset || Dt<=0 ? 0.f : FMath::FindDeltaAngleDegrees(LastYaw,Yaw)/Dt;
    LastYaw=Yaw;
    Cape.Advance(float(LocalVelocity.X),float(LocalVelocity.Y),float(LocalVelocity.Z),Turn,Dt);
    Balance.Advance(float(LocalVelocity.X),float(LocalVelocity.Y),Dt,Travel.Action!=VaelMotion::Jump,
                    Pose.Action==VaelMotion::Guard || Pose.Action==VaelMotion::Sweep);
    const bool GroundStride = Travel.Action==VaelMotion::Walk || Travel.Action==VaelMotion::Run;
    GroundedStride = GroundStride && !Reset;
    Stride.Advance(float(LocalVelocity.X),float(LocalVelocity.Y),Dt,GroundedStride);
    Direction.Advance(GroundStride ? float(LocalVelocity.X) : 0.f,
                      GroundStride ? float(LocalVelocity.Y) : 0.f,Dt);
    LastHealth = Health;
    FanAge=SwingAge;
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
        const float Rate = Travel.Action==VaelMotion::Run ?
            VaelMotion::Cadence(Travel.Rate,Direction.Right) : Travel.Rate;
        Cycle = FMath::Fmod(Cycle+Dt*Rate/Duration,1.);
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
    VaelMotion::Balance Balance;
    VaelMotion::Drape Cape;
    VaelMotion::GroundStep Stride;
    bool Trace = false, Steps = false, Plant = false;
    struct FContact
    {
        FVector World = FVector::ZeroVector;
        FVector Offset = FVector::ZeroVector;
        double Height = 0;
        float Weight = 0, Release = 0;
        uint32 Frame = 0;
    };
    FContact Contacts[2];
    uint32 SampleFrame = 0;
    float SampleDt = 0;
    bool Support = false, Fan = false;
    float Cut=0, Snap=0;

    virtual void PreUpdate(UAnimInstance* Instance, float Dt) override
    {
        FAnimInstanceProxy::PreUpdate(Instance,Dt);
        const auto* Actor = CastChecked<UVaelPerformance>(Instance);
        const auto* Hero=Cast<AVaelPawn>(Actor->GetOwningActor());
        Support=Hero && Hero->bSera;
        Fan=Hero && Hero->bCass;
        Cut=VaelHand::FanCut(Actor->FanAge);
        Snap=VaelHand::FanSnap(Actor->FanAge);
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
        Balance = Actor->Balance;
        Cape = Actor->Cape;
        Stride = Actor->Stride;
        static const bool CaptureSteps = FParse::Param(FCommandLine::Get(),TEXT("CaptureSteps"));
        Steps = CaptureSteps && Actor->GetOwningActor() &&
            Actor->GetOwningActor()->ActorHasTag(TEXT("CourtStepSubject"));
        ++SampleFrame;
        SampleDt = Dt;
        Plant = Actor->GroundedStride && Dt>0 && Dt<.06f;
        Trace = Capture;
    }

    virtual bool Evaluate(FPoseContext& Output) override
    {
        TRACE_CPUPROFILER_EVENT_SCOPE(Fracture_EvaluatePose);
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
        // Extend both leg segments before the contact solve. Moving the hip
        // up by the extra reach leaves the standing sole at the same height.
        static const FName Waist(TEXT("pelvis"));
        static const FName Chain[] = {TEXT("hip_L"),TEXT("knee_L"),TEXT("foot_L"),
                                      TEXT("hip_R"),TEXT("knee_R"),TEXT("foot_R")};
        const auto Pelvis=Find(Waist);
        const double Rise=Support ? 2. : 6.;
        const bool FullLegs=Pelvis.GetInt()>=0 && Find(Chain[1]).GetInt()>=0 &&
            Find(Chain[2]).GetInt()>=0 && Find(Chain[4]).GetInt()>=0 && Find(Chain[5]).GetInt()>=0;
        if (FullLegs)
        {
            for (int Bone : {1,2,4,5})
            {
                const auto Index=Find(Chain[Bone]);
                auto& Joint=Pose[Index];
                // The imported skeleton carries unit conversion above the legs.
                // Measure the segment in component space before adding cm.
                FVector Segment=Joint.GetTranslation();
                for (auto I=Pose.GetParentBoneIndex(Index); I.GetInt()>=0; I=Pose.GetParentBoneIndex(I))
                    Segment=Pose[I].TransformVector(Segment);
                if (Segment.Size()>1.)
                    Joint.AddToTranslation(Joint.GetTranslation()*(Rise*.5/Segment.Size()));
            }
            FTransform RootSpace=FTransform::Identity;
            for (auto I=Pose.GetParentBoneIndex(Pelvis); I.GetInt()>=0; I=Pose.GetParentBoneIndex(I))
                RootSpace=RootSpace*Pose[I];
            Pose[Pelvis].AddToTranslation(RootSpace.InverseTransformVector(FVector(0,0,Rise)));
        }
        // The review mesh faces +Y in component space. Its right axis is -X.
        const bool Steer = Direction.Forward<.999f || FMath::Abs(Direction.Right)>.002f;
        const float GroundBlend = Stride.Blend;
        if (Steer || Plant || GroundBlend>0)
        {
            // Lower the centre of mass to leave room for an extended leg.
            // Keep ankle targets in mesh space as the pelvis descends.
            double Drop = 0;
            if (GroundBlend>0 && Pelvis.GetInt()>=0)
            {
                FTransform Ancestor=FTransform::Identity;
                for (auto I=Pose.GetParentBoneIndex(Pelvis); I.GetInt()>=0; I=Pose.GetParentBoneIndex(I))
                    Ancestor=Pose[I]*Ancestor;
                const double Height=(Pose[Pelvis]*Ancestor).GetLocation().Z;
                const double Low=83.+(FullLegs ? Rise : 0.)+2.*Stride.Along*Stride.Along+1.5*FMath::Cos(4.*PI*Stride.Phase);
                Drop=GroundBlend*(Height-Low);
                Pose[Pelvis].AddToTranslation(Ancestor.InverseTransformVector(FVector(0,0,-Drop)));
            }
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
                if (Steer)
                {
                    AnimationCore::SolveTwoBoneIK(Hip,Knee,Foot,Pole,Goal,false,1.,1.);
                    Foot.SetRotation(Sole);
                }
                const float Mix = VaelMotion::Ease(3.f*FMath::Max(1.f-Direction.Forward,FMath::Abs(Direction.Right)));
                auto Apply = [&](auto Index, const FTransform& Local)
                {
                    Pose[Index].SetRotation(FQuat::Slerp(Pose[Index].GetRotation(),Local.GetRotation(),Mix).GetNormalized());
                };
                Apply(H,Hip.GetRelativeTransform(Parent));
                Apply(K,Knee.GetRelativeTransform(Hip));
                Apply(F,Foot.GetRelativeTransform(Knee));
                FTransform Result = Pose[F]*(Pose[K]*(Pose[H]*Parent));
                if (Steps && Steer)
                {
                    const FVector End = Result.GetLocation();
                    UE_LOG(LogTemp,Display,TEXT("Court step %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f"),
                        Direction.Forward,Direction.Right,Reach,End.Y-Start.Y,Ankle.X-End.X,
                        Out*(End.X-Parent.GetLocation().X),End.Z-Ankle.Z,Sole.AngularDistance(Result.GetRotation()));
                }
                auto Step=Stride.Foot(Out<0.);
                auto& Contact = Contacts[Side/3];
                const FTransform& MeshWorld = GetComponentTransform();
                const bool Continuous=Plant && Contact.Frame>0 && Contact.Frame+1==SampleFrame;
                if (!Continuous || GroundBlend<.999f) Contact.Release=0;
                if (GroundBlend>0)
                {
                    Hip=Pose[H]*Parent;
                    Knee=Pose[K]*Hip;
                    Foot=Result;
                    const FVector Rest=Result.GetLocation()+FVector(0,0,Drop);
                    const FVector Place(Parent.GetLocation().X+Out*Step.Width,Parent.GetLocation().Y+Step.Depth,Step.Height);
                    FVector Aim=FMath::Lerp(Rest,Place,double(GroundBlend));
                    // During a cut the old support point and the new track can
                    // diverge. Pivot on the planted leg while it can still bear
                    // weight. Pick it up before the body passes over the boot.
                    if (Continuous && GroundBlend>.999f)
                    {
                        FVector Pivot=MeshWorld.InverseTransformPosition(Contact.World);
                        Pivot.Z=Aim.Z;
                        const double Gap=(Pivot-Aim).Size2D();
                        if (Step.Down && Contact.Weight>.999f && Gap>8.)
                        {
                            const double Span=(Knee.GetLocation()-Start).Size()+
                                (Foot.GetLocation()-Knee.GetLocation()).Size();
                            if (Gap<=32. && Out*(Pivot.X-Parent.GetLocation().X)>=.8*Width &&
                                (Pivot-Start).Size()<Span-.1)
                            {
                                // Leave the final few centimetres to the normal
                                // contact solve so it can also correct small jitter.
                                Aim=Pivot+(Aim-Pivot).GetClampedToMaxSize(5.);
                            }
                            else if (Gap<65.) Contact.Release=.12f;
                        }
                        if (Contact.Release>0)
                        {
                            const float U=FMath::Min(1.f,(.12f-Contact.Release+SampleDt)/.12f);
                            const float Lift=11.f*FMath::Sin(PI*U);
                            const FVector Offset=(Aim-Pivot).GetClampedToMaxSize(
                                SampleDt*(180.+480.*VaelMotion::Ease(2.f*U)));
                            Aim=Pivot+Offset;
                            Aim.X=Parent.GetLocation().X+Out*FMath::Max(.8*Width,Out*(Aim.X-Parent.GetLocation().X));
                            Aim.Z=FMath::Max(Aim.Z,10.+Lift);
                            Step.Down=Step.Down && U>=1.f;
                            Contact.Release=FMath::Max(0.f,Contact.Release-SampleDt);
                        }
                        // A boot crossing the ground after a cut must slow down
                        // before the sole lands. Let the raised leg catch up.
                        if (Gap<65. && (Contact.Weight<.999f || !Step.Down))
                        {
                            const double Lift=FMath::Max(Aim.Z,Contact.Height)-10.;
                            const double Limit=SampleDt*(245.+420.*VaelMotion::Ease(float(Lift/14.)));
                            Aim=Pivot+(Aim-Pivot).GetClampedToMaxSize(Limit);
                            Aim.X=Parent.GetLocation().X+Out*FMath::Max(.8*Width,Out*(Aim.X-Parent.GetLocation().X));
                            const double Span=(Knee.GetLocation()-Start).Size()+
                                (Foot.GetLocation()-Knee.GetLocation()).Size();
                            const double Radius=FMath::Sqrt(FMath::Max(0.,Span*Span-FMath::Square(Aim.Z-Start.Z)));
                            const FVector Flat=(Aim-Start).GetSafeNormal2D()*FMath::Min(Radius,(Aim-Start).Size2D());
                            Aim=FVector(Start.X+Flat.X,Start.Y+Flat.Y,Aim.Z);
                        }
                    }
                    const FVector Guide=Start+FVector(.4*Out,1,0)*Width;
                    AnimationCore::SolveTwoBoneIK(Hip,Knee,Foot,Guide,Aim,false,1.,1.);
                    // Keep the boot flat at contact instead of rolling through a forward toe-off.
                    FQuat Neutral=FQuat::Identity;
                    for (auto I=F; I.GetInt()>=0; I=Pose.GetParentBoneIndex(I))
                        Neutral=Bones.GetRefPoseTransform(I).GetRotation()*Neutral;
                    Foot.SetRotation(FQuat::Slerp(Result.GetRotation(),Neutral,GroundBlend));
                    Pose[H].SetRotation(Hip.GetRelativeTransform(Parent).GetRotation().GetNormalized());
                    Pose[K].SetRotation(Knee.GetRelativeTransform(Hip).GetRotation().GetNormalized());
                    Pose[F].SetRotation(Foot.GetRelativeTransform(Knee).GetRotation().GetNormalized());
                    Result=Pose[F]*(Pose[K]*(Pose[H]*Parent));
                }
                if (!Plant) continue;
                // Preserve a low ankle's world position across adjacent evaluations.
                // Let the boot recover during lift. Never move the capsule or stretch a bone.
                const FVector Base = Result.GetLocation();
                const FVector World = MeshWorld.TransformPosition(Base);
                // Lock only on consecutive stance samples in the ground cycle.
                // Holding the last swing sample would pull a grounded boot away
                // from its intended placement even at constant speed.
                const float Weight = FMath::Lerp(1.f-VaelMotion::Ease(float((Base.Z-13.)/5.)),
                    Step.Down ? 1.f : 0.f,GroundBlend);
                if (Continuous &&
                    FVector::DistSquared(World,Contact.World)<45.*45.)
                {
                    const FVector Anchor = MeshWorld.InverseTransformPosition(Contact.World);
                    // Lead a descending step slightly so the hold has room to
                    // absorb forward motion before reaching its correction limit.
                    const float Approach = VaelMotion::Ease(float((Contact.Height-Base.Z)/(90.*SampleDt)))*
                        VaelMotion::Ease(float((29.-Base.Z)/10.));
                    const FVector Lead = FVector(-Direction.Right,Direction.Forward,0.)*(6.*Approach*(1.-GroundBlend));
                    const FVector Residual = FMath::Lerp(Lead,MeshWorld.InverseTransformVector(Contact.Offset),
                        FMath::Exp(-SampleDt/.035f)*(1.f-GroundBlend));
                    FVector Delta = FMath::Lerp(Residual,Anchor-Base,FMath::Min(Weight,Contact.Weight));
                    Delta.Z = 0;
                    FVector Target = Base+Delta.GetClampedToMaxSize(9.);
                    Target.X = Parent.GetLocation().X+Out*FMath::Max(.78*Width,Out*(Target.X-Parent.GetLocation().X));
                    Hip = Pose[H]*Parent;
                    Knee = Pose[K]*Hip;
                    Foot = Result;
                    const double Length = FVector::Distance(Start,Knee.GetLocation())+FVector::Distance(Knee.GetLocation(),Base);
                    const double Radius = FMath::Sqrt(FMath::Max(0.,Length*Length-FMath::Square(Base.Z-Start.Z)));
                    const FVector Flat = (Target-Start).GetSafeNormal2D()*FMath::Min(Radius,(Target-Start).Size2D());
                    Target = FVector(Start.X+Flat.X,Start.Y+Flat.Y,Base.Z);
                    const double Shift = FVector::Distance(Base,Target);
                    if (Shift>.01 && Shift<=9.001 && Out*(Target.X-Parent.GetLocation().X)>=.76*Width)
                    {
                        // Retain the authored knee plane, including at diagonal headings.
                        const FVector Axis = (Base-Start).GetSafeNormal();
                        const FVector Bend = FVector::VectorPlaneProject(Knee.GetLocation()-Start,Axis);
                        const FVector Guide = Bend.SizeSquared()>.01 ? Start+Bend.GetSafeNormal()*Width : Pole;
                        AnimationCore::SolveTwoBoneIK(Hip,Knee,Foot,Guide,Target,false,1.,1.);
                        Foot.SetRotation(Result.GetRotation());
                        Pose[H].SetRotation(Hip.GetRelativeTransform(Parent).GetRotation().GetNormalized());
                        Pose[K].SetRotation(Knee.GetRelativeTransform(Hip).GetRotation().GetNormalized());
                        Pose[F].SetRotation(Foot.GetRelativeTransform(Knee).GetRotation().GetNormalized());
                    }
                }
                const FTransform Final = Pose[F]*(Pose[K]*(Pose[H]*Parent));
                Contact.World = MeshWorld.TransformPosition(Final.GetLocation());
                Contact.Offset = Contact.World-World;
                Contact.Frame = SampleFrame;
                Contact.Height = Base.Z;
                Contact.Weight = Weight;
                if (Steps)
                {
                    if (GroundBlend>.999f)
                    {
                        const int32 Axis=FMath::Abs(Stride.Across)>.9999f ? 0 :
                                         FMath::Abs(Stride.Along)>.9999f ? 1 :
                                         FMath::Abs(FMath::Abs(Stride.Along)-.70710678f)<.0001f ? 2 : 3;
                        UE_LOG(LogTemp,Display,TEXT("Court support %u %d %d %.4f %.4f %.4f %d"),
                            SampleFrame,Side/3,int32(Step.Down),Contact.World.X,Contact.World.Y,Final.GetLocation().Z,Axis);
                    }
                    UE_LOG(LogTemp,Display,TEXT("Court plant %u %d %.4f %.4f %.4f %.4f %.4f %.4f %.4f %.4f"),
                        SampleFrame,Side/3,Base.Z,World.X,World.Y,Contact.World.X,Contact.World.Y,
                        Final.GetLocation().Z-Base.Z,Out*(Final.GetLocation().X-Parent.GetLocation().X),
                        Final.GetRotation().AngularDistance(Result.GetRotation()));
                }
            }
        }
        auto Turn = [&](FName Name, const FQuat& Rotation)
        {
            const auto Joint=Find(Name);
            if (Joint.GetInt()<0) return;
            FQuat Parent=FQuat::Identity;
            for (auto I=Pose.GetParentBoneIndex(Joint); I.GetInt()>=0; I=Pose.GetParentBoneIndex(I))
                Parent=Pose[I].GetRotation()*Parent;
            Pose[Joint].SetRotation((Parent.Inverse()*Rotation*Parent*Pose[Joint].GetRotation()).GetNormalized());
        };
        // Apply in component axes after leg IK. The torso faces +Y, right
        // is -X. Counter-rotate the head to keep the gaze on the play.
        if (FMath::Abs(Balance.Bank)+FMath::Abs(Balance.Pitch)>.0001f)
        {
            const FQuat Lean=FQuat(FVector::ForwardVector,-Balance.Pitch)*
                             FQuat(FVector::RightVector,-Balance.Bank);
            static const FName Torso(TEXT("torso")), Gaze(TEXT("head"));
            Turn(Torso,Lean);
            Turn(Gaze,FQuat::Slerp(FQuat::Identity,Lean.Inverse(),.72));
        }
        // Cass cuts from her left across the body. Lead with the wrist,
        // rotate the rib cage through contact and keep the head on target.
        if (Fan && (Cut>0 || Snap>0))
        {
            static const FName Chest(TEXT("torso")), Eyes(TEXT("head")), Upper(TEXT("shoulder_L")),
                Fore(TEXT("elbow_L")), Grip(TEXT("hand_L")), OffSide(TEXT("shoulder_R"));
            Turn(Chest,FQuat(FVector::UpVector,.19*Cut));
            Turn(Eyes,FQuat(FVector::UpVector,-.16*Cut));
            Turn(Upper,FQuat(FVector::UpVector,.49*Cut)*FQuat(FVector::ForwardVector,.12*Snap-.19*Cut));
            Turn(Fore,FQuat(FVector::UpVector,.28*Cut)*FQuat(FVector::ForwardVector,.08*Snap-.11*Cut));
            Turn(Grip,FQuat(FVector::RightVector,-1.32*Cut));
            Turn(OffSide,FQuat(FVector::ForwardVector,-.24*Cut));
            if (Trace && Find(Grip).GetInt()>=0 && Find(Fore).GetInt()>=0 && Find(Upper).GetInt()>=0)
                UE_LOG(LogTemp,Display,TEXT("Court fan arm %.4f %.4f"),Cut,Snap);
        }
        // Layer movement over the authored cloth without moving its anchor.
        // In component space -X is right and -Y points behind the shoulders.
        static const FName Mantle(TEXT("cape")), Hem(TEXT("tip"));
        const auto Edge=Find(Hem);
        if (Edge.GetInt()>=0 && Pose.GetParentBoneIndex(Edge)==Find(Mantle))
        {
            auto Deflect=[&](FName Name,float Lift,float Swing)
            {
                Turn(Name,FQuat(FVector::ForwardVector,-Lift)*FQuat(FVector::RightVector,-Swing));
            };
            Deflect(Mantle,Cape.Lift.Angle,Cape.Swing.Angle);
            Deflect(Hem,Cape.HemLift.Angle,Cape.HemSwing.Angle);
            Pose[Edge].SetScale3D(Pose[Edge].GetScale3D()*.86);
        }
        // The neck pivot remains attached. Scale its children as a unit so
        // the jaw, hair and expression joints follow the revised proportions.
        static const FName Skull(TEXT("head"));
        const auto SkullIndex=Find(Skull);
        if (SkullIndex.GetInt()>=0)
            Pose[SkullIndex].SetScale3D(Pose[SkullIndex].GetScale3D()*.84);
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
