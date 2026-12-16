#include "CourtMovement.h"
#include "CourtSpacing.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerState.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "CourtMode.h"
#include "CourtState.h"
#include "Camera/CameraComponent.h"

#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

void UCourtMovement::ClearPush()
{
    PreviousPush=ActivePush={};
}

float UCourtMovement::StartPush(const FVector& Travel)
{
    const bool Remote=CharacterOwner->GetRemoteRole()==ROLE_AutonomousProxy && !CharacterOwner->IsLocallyControlled();
    const float Start=Remote ? GetPredictionData_Server_Character()->CurrentClientTimeStamp : 0.f;
    PreviousPush=ActivePush;
    ActivePush={Travel,Start,0,Remote};
    return Start;
}

float UCourtMovement::ReceivePush(const FVector& Travel,float Stamp)
{
    const float Age=FractureTiming::MoveAge(GetPredictionData_Client_Character()->CurrentTimeStamp,
        Stamp,MinTimeBetweenTimeStampResets);
    if (Age>=0 && Age<FractureTiming::PushDuration)
    {
        PreviousPush=ActivePush;
        ActivePush={Travel,Stamp,0,true};
    }
    return Age;
}

void UCourtMovement::ApplyPush(FPush& Push,float Seconds)
{
    if (Push.Travel.IsZero()) return;
    float Age=Push.Elapsed+Seconds;
    if (Push.RemoteClock)
    {
        const auto* Saved=GetCurrentReplayedSavedMove();
        const float Stamp=Saved ? Saved->TimeStamp : CharacterOwner->HasAuthority()
            ? GetPredictionData_Server_Character()->CurrentClientTimeStamp
            : GetPredictionData_Client_Character()->CurrentTimeStamp;
        Age=FractureTiming::MoveAge(Stamp,Push.Start,MinTimeBetweenTimeStampResets);
    }
    else Push.Elapsed=Age;
    // Keep the previous interval available for late saved moves only.
    if (Age>1.f) { Push={}; return; }
    const double Part=FractureTiming::PushStep(Age,Seconds);
    if (Part<=0.) return;
    const FVector Delta=Push.Travel*Part;
    if (IsMovingOnGround())
        MoveAlongFloor(Delta/Seconds,Seconds,nullptr);
    else
    {
        FHitResult Hit;
        SafeMoveUpdatedComponent(Delta,UpdatedComponent->GetComponentQuat(),true,Hit);
        if (Hit.IsValidBlockingHit()) SlideAlongSurface(Delta,1.f-Hit.Time,Hit.Normal,Hit,true);
    }
}

void UCourtMovement::OnMovementUpdated(float Seconds,const FVector& OldLocation,const FVector& OldVelocity)
{
    Super::OnMovementUpdated(Seconds,OldLocation,OldVelocity);
    if (!HasValidData() || Seconds<=SMALL_NUMBER || MovementMode==MOVE_None ||
        CharacterOwner->GetLocalRole()==ROLE_SimulatedProxy) return;
    // Preserve the ordinary steering velocity. The push is a separate swept
    // movement inside the same prediction scope, never input for the next move.
    ApplyPush(PreviousPush,Seconds);
    ApplyPush(ActivePush,Seconds);
}

void UCourtMovement::MoveAlongFloor(const FVector& InVelocity,float Dt,FStepDownResult* Down)
{
#if !UE_BUILD_SHIPPING
    static const bool Test=FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        FParse::Param(FCommandLine::Get(),TEXT("unattended"));
    static const bool Baseline=Test && FParse::Param(FCommandLine::Get(),TEXT("CourtCapsuleOnly"));
    static const bool Allies=!Test || !FParse::Param(FCommandLine::Get(),TEXT("CourtSpacing")) ||
        FParse::Param(FCommandLine::Get(),TEXT("CourtAllySpacing"));
    static const bool Ease=Test && FParse::Param(FCommandLine::Get(),TEXT("CourtEaseSpacing")) &&
        FParse::Param(FCommandLine::Get(),TEXT("FullCourt"));
#else
    constexpr bool Baseline=false, Allies=true, Ease=false;
#endif
    const auto* Walker=Cast<AVaelPawn>(CharacterOwner);
    if (!Baseline && Walker && Walker->HP>0 && Walker->GetLocalRole()!=ROLE_SimulatedProxy &&
        Dt>SMALL_NUMBER && InVelocity.SizeSquared2D()>0.)
    {
        CourtSpacing::Limits Limits;
        const FVector Here=Walker->GetActorLocation();
        const double Travel=InVelocity.Size2D()*Dt;
        const CourtSpacing::Step Wanted{InVelocity.X*Dt,InVelocity.Y*Dt};
#if !UE_BUILD_SHIPPING
        static const bool Follow=Test && FParse::Param(FCommandLine::Get(),TEXT("FullCourt")) &&
            FParse::Param(FCommandLine::Get(),TEXT("CourtFollow"));
        CourtSpacing::Limits Original;
        double Lead=0;
        bool Replay=false;
        if (Follow && GetNetMode()==NM_Client && Walker->GetLocalRole()==ROLE_AutonomousProxy &&
            Walker->GetPlayerState() && InVelocity.SizeSquared2D()<=600.*600.)
        {
            const auto* Saved=GetCurrentReplayedSavedMove();
            Replay=Saved!=nullptr;
            const double Age=Saved ? FractureTiming::MoveAge(GetPredictionData_Client_Character()->CurrentTimeStamp,
                Saved->TimeStamp,MinTimeBetweenTimeStampResets) : 0.;
            Lead=CourtSpacing::LeadSeconds(Walker->GetPlayerState()->GetPingInMilliseconds(),Age);
        }
#endif
        for (TActorIterator<AVaelPawn> It(GetWorld());It;++It)
        {
            const bool Ally=It->Team==Walker->Team;
            if (*It==Walker || (Ally && !Allies) || It->HP<=0 || !It->GetActorEnableCollision()) continue;
            const FVector Gap=It->GetActorLocation()-Here;
            const FVector OtherTravel=It->GetVelocity()*Dt;
            CourtSpacing::Step Center{Gap.X,Gap.Y};
#if !UE_BUILD_SHIPPING
            if (Lead>0.)
            {
                Original.Add(Center,Gap.Z,Travel,Ally,{OtherTravel.X,OtherTravel.Y},Ease ? Dt : 0.);
                if (Ally && It->GetCharacterMovement()->IsMovingOnGround())
                    Center=CourtSpacing::PredictedGap(Center,{It->GetVelocity().X,It->GetVelocity().Y},Wanted,Lead);
            }
#endif
            Limits.Add(Center,Gap.Z,Travel,Ally,{OtherTravel.X,OtherTravel.Y},Ease ? Dt : 0.);
        }
#if !UE_BUILD_SHIPPING
        if (Lead>0.)
        {
            const auto Diff=Limits.Slide(Wanted)-Original.Slide(Wanted);
            if (Diff.Dot(Diff)>.0001)
            {
                if (Replay) ++ReplayChanges;
                else ++LiveChanges;
            }
        }
#endif
        if (!Limits.Allowed(Wanted))
        {
            const auto S=Limits.Slide(Wanted);
#if !UE_BUILD_SHIPPING
            static bool Logged=false;
            if (!Logged)
            {
                UE_LOG(LogTemp,Display,TEXT("Court opposing slide active allies %d"),int32(Allies));
                if (Ease) UE_LOG(LogTemp,Display,TEXT("Court eased spacing active"));
                Logged=true;
            }
#endif
            Super::MoveAlongFloor(FVector(S.X/Dt,S.Y/Dt,InVelocity.Z),Dt,Down);
            return;
        }
    }
    Super::MoveAlongFloor(InVelocity,Dt,Down);
}

bool UCourtMovement::UsesContinuity()
{
#if !UE_BUILD_SHIPPING
    static const bool Baseline=FParse::Param(FCommandLine::Get(),TEXT("CourtBaseline")) &&
        FParse::Param(FCommandLine::Get(),TEXT("FullCourt")) &&
        FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        FParse::Param(FCommandLine::Get(),TEXT("unattended"));
    return !Baseline;
#else
    return true;
#endif
}

void UCourtMovement::SmoothClientPosition(float DeltaSeconds)
{
    // Reserve part of the 60 ms window for the final visual adjustment.
    // Only remote proxies use this window. Leave owner replay untouched.
#if !UE_BUILD_SHIPPING
    static const bool ShortWindow=UsesContinuity() &&
        (!FParse::Param(FCommandLine::Get(),TEXT("CourtContinuity")) ||
         FParse::Param(FCommandLine::Get(),TEXT("CourtShortWindow")));
#else
    constexpr bool ShortWindow=true;
#endif
    if (ShortWindow && HasValidData() && GetNetMode()==NM_Client &&
        CharacterOwner->GetLocalRole()==ROLE_SimulatedProxy &&
        NetworkSmoothingMode==ENetworkSmoothingMode::Exponential)
    {
        auto* Data=GetPredictionData_Client_Character();
        TGuardValue<float> Window(Data->SmoothNetUpdateTime,.042f);
        Super::SmoothClientPosition(DeltaSeconds);
#if !UE_BUILD_SHIPPING
        static bool Logged=false;
        if (!Logged)
        {
            UE_LOG(LogTemp,Display,TEXT("Court proxy window %.3f"),Data->SmoothNetUpdateTime);
            Logged=true;
        }
#endif
        return;
    }
#if !UE_BUILD_SHIPPING
    static const bool TestSpring = FParse::Param(FCommandLine::Get(),TEXT("CourtSpring"));
    static const bool TestCatchup = FParse::Param(FCommandLine::Get(),TEXT("CourtCatchup"));
    static const bool TestRemainder = FParse::Param(FCommandLine::Get(),TEXT("CourtRemainder"));
    static const bool Centered = FParse::Param(FCommandLine::Get(),TEXT("CourtCentered"));
    static const bool TestFilter = (int(TestCatchup)+int(TestSpring)+int(TestRemainder)==1) &&
        FParse::Param(FCommandLine::Get(),TEXT("FullCourt")) &&
        FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen"));
    if (TestFilter && HasValidData() && GetNetMode()==NM_Client &&
        CharacterOwner->GetLocalRole()==ROLE_SimulatedProxy &&
        NetworkSmoothingMode==ENetworkSmoothingMode::Exponential &&
        Velocity.SizeSquared2D()>=10000. && CastChecked<AVaelPawn>(CharacterOwner)->HP>0)
    {
        auto* Data = GetPredictionData_Client_Character();
        FVector Next = Data->MeshTranslationOffset;
        if (TestRemainder)
        {
            SmoothClientPosition_Interpolate(DeltaSeconds);
            const FVector EngineOffset = Data->MeshTranslationOffset;
            if (bNetworkSmoothingComplete || Next.SizeSquared2D()>1600.) Remainder = {};
            else Remainder.Advance(DeltaSeconds,Next.X-EngineOffset.X,Next.Y-EngineOffset.Y,
                                   EngineOffset.Size2D(),Centered);
            Data->MeshTranslationOffset += FVector(Remainder.X,Remainder.Y,0.);
            SmoothClientPosition_UpdateVisuals();
            Data->MeshTranslationOffset = EngineOffset;
            static bool Logged = false;
            if (!Logged)
            {
                UE_LOG(LogTemp,Display,TEXT("Court proxy remainder active"));
                if (Centered)
                {
                    UE_LOG(LogTemp,Display,TEXT("Court centered correction active"));
                }
                Logged = true;
            }
            return;
        }
        if (TestCatchup) Catchup.Advance(DeltaSeconds,Next.X,Next.Y);
        else Spring.Advance(DeltaSeconds,Next.X,Next.Y);
        // Keep engine rotation, vertical displacement and completion handling.
        SmoothClientPosition_Interpolate(DeltaSeconds);
        Data->MeshTranslationOffset.X = Next.X;
        Data->MeshTranslationOffset.Y = Next.Y;
        if (Next.X || Next.Y) bNetworkSmoothingComplete = false;
        SmoothClientPosition_UpdateVisuals();
        static bool Reported = false;
        if (!Reported)
        {
            UE_LOG(LogTemp,Display,TEXT("Court proxy %s active"),TestCatchup ? TEXT("catchup") : TEXT("spring"));
            Reported = true;
        }
        return;
    }
    Remainder = {};
    Spring = {};
    Catchup = {};
#endif
    Super::SmoothClientPosition(DeltaSeconds);
}

void UCourtMovement::OnClientCorrectionReceived(FNetworkPredictionData_Client_Character& Data, float TimeStamp,
    FVector NewLocation, FVector NewVelocity, FMovementBaseInterfaceData* Base, FName Bone,
    bool HasBase, bool Relative, uint8 Mode, FVector Gravity)
{
    // Several corrections may arrive before the next movement tick.
    if (UpdatedComponent && !BeforeReplay.IsSet())
        BeforeReplay = UpdatedComponent->GetComponentLocation();
    Super::OnClientCorrectionReceived(Data,TimeStamp,NewLocation,NewVelocity,Base,Bone,HasBase,Relative,Mode,Gravity);
}

bool UCourtMovement::ClientUpdatePositionAfterServerUpdate()
{
    const bool Replayed = Super::ClientUpdatePositionAfterServerUpdate();
    // A correction can finish with no saved moves to replay.
    if (BeforeReplay.IsSet() && UpdatedComponent)
        Shift += UpdatedComponent->GetComponentLocation()-BeforeReplay.GetValue();
    BeforeReplay.Reset();
    return Replayed;
}

#if !UE_BUILD_SHIPPING
void UCourtMovement::DrainBurst()
{
    if (!HeldAt) return;
    const double Delay = 1000.*(FPlatformTime::Seconds()-HeldAt);
    HeldAt = 0;
    if (!HasValidData() || !DelayedOwner.IsValid() || CharacterOwner->GetController()!=DelayedOwner.Get() ||
        CastChecked<AVaelPawn>(CharacterOwner)->HP<=0 || MovementMode==MOVE_None)
    {
        ++Cancelled;
        return;
    }
    WaitTotal += Delay;
    WaitPeak = FMath::Max(WaitPeak,Delay);
    ++Drained;
    NextFrame += GFrameCounter!=LastArrival;
    Super::ServerMove_HandleMoveData(DelayedMoves);
}

void UCourtMovement::ReportFollow() const
{
    if (FParse::Param(FCommandLine::Get(),TEXT("CourtFollow")))
        UE_LOG(LogTemp,Display,TEXT("Court follow %d %d"),LiveChanges,ReplayChanges);
}

void UCourtMovement::ReportBurst(int32 PlayerId)
{
    if (Arrivals)
        UE_LOG(LogTemp,Display,TEXT("Court burst %d %d %d %d %d %.4f %.4f"),
            PlayerId,Arrivals,Drained,NextFrame,Cancelled,WaitTotal,WaitPeak);
}

void UCourtMovement::ServerMove_HandleMoveData(const FCharacterNetworkMoveDataContainer& Moves)
{
    static const bool Trial = FParse::Param(FCommandLine::Get(),TEXT("CourtBurst")) &&
        FParse::Param(FCommandLine::Get(),TEXT("FullCourt")) &&
        FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        FParse::Param(FCommandLine::Get(),TEXT("unattended")) &&
        FParse::Param(FCommandLine::Get(),TEXT("nullrhi"));
    if (Trial && (GetNetMode()==NM_ListenServer || GetNetMode()==NM_DedicatedServer) && HasValidData())
    {
        DrainBurst();
        const bool Extra = LastArrival==GFrameCounter;
        LastArrival = GFrameCounter;
        ++Arrivals;
        // Only plain, unchanged movement can wait. Never retain an old move,
        // a dynamic base reference, a rotation change or a root motion change.
        auto Steady = [&](const FCharacterNetworkMoveData* M)
        {
            return M && !M->MovementBasePhysicsObjectOwner && !M->CompressedMoveFlags &&
                M->MovementMode==PackNetworkMovementMode() &&
                M->Acceleration.Equals(Acceleration,1.) &&
                M->ControlRotation.Equals(CharacterOwner->GetControlRotation(),.1);
        };
        auto ClearLane = [&]()
        {
            static const bool OpenOnly=FParse::Param(FCommandLine::Get(),TEXT("CourtOpenBurst"));
            if (!OpenOnly) return true;
            const auto* Walker=CastChecked<AVaelPawn>(CharacterOwner);
            if (Walker->HP<=0) return false;
            for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
            {
                if (*It==Walker || It->HP<=0) continue;
                const double DistanceSq=FVector::DistSquared2D(Walker->GetActorLocation(),It->GetActorLocation());
                if (CourtSpacing::ImmediateMove(DistanceSq,It->Team==Walker->Team,Walker->HP))
                    return false;
            }
            return true;
        };
        if (Extra && IsMovingOnGround() && Velocity.SizeSquared2D()>10000. &&
            !Moves.bHasOldMove && !Moves.bDisableCombinedScopedMove && !Moves.bIsDualHybridRootMotionMove &&
            Steady(Moves.GetNewMoveData()) && (!Moves.bHasPendingMove || Steady(Moves.GetPendingMoveData())) && ClearLane())
        {
            // The container points into its own storage. Copy payloads individually.
            *DelayedMoves.GetNewMoveData() = *Moves.GetNewMoveData();
            DelayedMoves.bHasPendingMove = Moves.bHasPendingMove;
            if (Moves.bHasPendingMove) *DelayedMoves.GetPendingMoveData() = *Moves.GetPendingMoveData();
            HeldAt = FPlatformTime::Seconds();
            DelayedOwner = CharacterOwner->GetController();
            return;
        }
    }
    Super::ServerMove_HandleMoveData(Moves);
}
#endif

void UCourtMovement::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* TickFunction)
{
    TRACE_CPUPROFILER_EVENT_SCOPE(Fracture_Movement);
#if !UE_BUILD_SHIPPING
    if (HeldAt && LastArrival!=GFrameCounter) DrainBurst();
#endif
    Super::TickComponent(DeltaTime,TickType,TickFunction);
    AVaelPawn* Pawn = Cast<AVaelPawn>(CharacterOwner);
    if (!Pawn || !Pawn->Eye) return;
    if (UsesContinuity() && HasValidData() && GetNetMode()==NM_Client &&
        Pawn->GetLocalRole()==ROLE_SimulatedProxy && NetworkSmoothingMode==ENetworkSmoothingMode::Exponential)
    {
        auto* Data=GetPredictionData_Client_Character();
        const FVector EngineOffset=Data->MeshTranslationOffset;
        // Exponential smoothing places the mesh at the capsule plus this world
        // offset. Vael's base translation has only a vertical component.
        const FVector Target=Pawn->GetActorLocation()+EngineOffset;
        const bool Restore=Continuity.DX || Continuity.DY;
        Continuity.Advance(DeltaTime,Target.X,Target.Y,Velocity.X,Velocity.Y,
                           Pawn->HP>0 ? EngineOffset.Size2D() : -1.);
#if !UE_BUILD_SHIPPING
        // Evaluate the alternate residual on the same engine pose and delta.
        // It never enters the displayed mesh, movement prediction or collision.
        static const bool Compare=FParse::Param(FCommandLine::Get(),TEXT("FullCourt")) &&
            FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
            FParse::Param(FCommandLine::Get(),TEXT("unattended"));
        if (Compare)
            ProxyTrial.Advance(DeltaTime,Target.X,Target.Y,Velocity.X,Velocity.Y,
                          Pawn->HP>0 ? EngineOffset.Size2D() : -1.,true);
#endif
        if (Restore || Continuity.DX || Continuity.DY)
        {
            Data->MeshTranslationOffset+=FVector(Continuity.DX,Continuity.DY,0.);
            SmoothClientPosition_UpdateVisuals();
            Data->MeshTranslationOffset=EngineOffset;
        }
#if !UE_BUILD_SHIPPING
        static bool Reported=false;
        if (!Reported && (Continuity.DX || Continuity.DY))
        {
            UE_LOG(LogTemp,Display,TEXT("Court proxy continuity active"));
            Reported=true;
        }
#endif
    }
    else
    {
        Continuity={};
#if !UE_BUILD_SHIPPING
        ProxyTrial={};
#endif
    }
    if (Pawn->GetLocalRole()!=ROLE_AutonomousProxy || !Pawn->IsLocallyControlled() || Pawn->HP<=0)
    {
        if (Offset.X || Offset.Y || Offset.Z) Pawn->Eye->SetRelativeLocation(FVector(0,0,46));
        Offset = {};
#if !UE_BUILD_SHIPPING
        PriorEye = {};
#endif
        BeforeReplay.Reset();
        Shift = FVector::ZeroVector;
        return;
    }
    Offset.Advance(DeltaTime,Shift.X,Shift.Y,Shift.Z);
    const FVector Local = Pawn->GetActorQuat().UnrotateVector(FVector(Offset.X,Offset.Y,Offset.Z));
    Pawn->Eye->SetRelativeLocation(Local + FVector(0,0,46));
#if !UE_BUILD_SHIPPING
    static const bool Compare = FParse::Param(FCommandLine::Get(),TEXT("FullCourt")) &&
        FParse::Param(FCommandLine::Get(),TEXT("unattended")) &&
        FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen"));
    if (Compare)
    {
        PriorEye.Advance(DeltaTime,Shift.X,Shift.Y,Shift.Z,true);
        if (ACourtState* State = GetWorld()->GetGameState<ACourtState>())
            State->RecordEye(*Pawn,Pawn->Eye->GetComponentLocation(),Shift,ReferenceOffset());
    }
#endif
    Shift = FVector::ZeroVector;
}
