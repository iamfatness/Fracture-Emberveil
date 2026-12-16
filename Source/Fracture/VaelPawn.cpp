#include "CourtMode.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "CourtMovement.h"
#include "CourtViewport.h"
#include "CourtState.h"
#include "DrillRoutes.h"
#include "AbilitySystemComponent.h"
#include "NativeGameplayTags.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/LocalPlayer.h"
#include "Engine/StaticMesh.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/AnimSequence.h"
#include "Materials/MaterialInterface.h"
#include "EngineUtils.h"
#include "Misc/PackageName.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerState.h"
#include "InputMappingContext.h"
#include "InputAction.h"
#include "Net/UnrealNetwork.h"
#include "UObject/ConstructorHelpers.h"


UE_DEFINE_GAMEPLAY_TAG_STATIC(TAG_Defeated, "State.Defeated");

UVaelAction::UVaelAction()
{
    NetExecutionPolicy = EGameplayAbilityNetExecutionPolicy::ServerOnly;
    NetSecurityPolicy = EGameplayAbilityNetSecurityPolicy::ServerOnly;
    InstancingPolicy = EGameplayAbilityInstancingPolicy::InstancedPerActor;
    ActivationBlockedTags.AddTag(TAG_Defeated);
}

void UVaelAction::ActivateAbility(const FGameplayAbilitySpecHandle Handle,
    const FGameplayAbilityActorInfo* Info, const FGameplayAbilityActivationInfo Activation,
    const FGameplayEventData* Event)
{
    if (AVaelPawn* Hero = Cast<AVaelPawn>(Info->AvatarActor.Get()))
        if (FGameplayAbilitySpec* Spec = Info->AbilitySystemComponent->FindAbilitySpecFromHandle(Handle))
            Hero->ExecuteAction(Spec->InputID);
    EndAbility(Handle, Info, Activation, false, false);
}

bool AVaelPawn::FacesSource(const FVector& Source) const
{
    if (CourtTeamSize()!=FractureRules::TeamSize) return true;
    const FVector Delta=Source-GetActorLocation();
    const FVector Local=FRotator(0,GetActorRotation().Yaw,0).UnrotateVector(Delta);
    return FractureRules::VeilFaces(float(Local.X),float(Local.Y));
}

AVaelPawn::AVaelPawn(const FObjectInitializer& Initializer)
    : Super(Initializer.SetDefaultSubobjectClass<UCourtMovement>(ACharacter::CharacterMovementComponentName))
{
    PrimaryActorTick.bCanEverTick = true;
    bReplicates = true;
    AutoPossessAI = EAutoPossessAI::Disabled;
    bUseControllerRotationYaw = true;
    GetCapsuleComponent()->InitCapsuleSize(42,96);
    GetCharacterMovement()->MaxWalkSpeed = 340;
    GetCharacterMovement()->JumpZVelocity = 420;
    GetCharacterMovement()->AirControl = .45f;
#if UE_BUILD_DEVELOPMENT
    const bool Baseline = FParse::Param(FCommandLine::Get(),TEXT("CaptureFootwork")) &&
        FParse::Param(FCommandLine::Get(),TEXT("BaselineFootwork")) &&
        FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        FParse::Param(FCommandLine::Get(),TEXT("unattended"));
    if (!Baseline)
#endif
    {
        auto* Move=GetCharacterMovement();
        // Faster ground turns without raising run speed or airborne acceleration.
        Move->MaxAcceleration=3400.f;
        Move->GroundFriction=12.f;
        Move->BrakingDecelerationWalking=4200.f;
        Move->BrakingFrictionFactor=1.4f;
#if UE_BUILD_DEVELOPMENT
        // Reproduce the close pass and defeat in the build 105 standalone fixture.
        const TCHAR* Cmd = FCommandLine::Get();
        if (FParse::Param(Cmd,TEXT("CaptureClosePass")) && FParse::Param(Cmd,TEXT("CaptureFight")) &&
            FParse::Param(Cmd,TEXT("FractureCapture")) && FParse::Param(Cmd,TEXT("RenderOffScreen")) &&
            FParse::Param(Cmd,TEXT("unattended")))
        {
            Move->BrakingDecelerationWalking=2550.f;
            Move->GroundFriction=18.f;
            Move->BrakingFrictionFactor=16.8f/Move->GroundFriction;
        }
#endif
        Move->AirControl=.45f*2048.f/Move->MaxAcceleration;
    }
    // Shorten the visual trail during close contact without changing capsule movement.
    GetCharacterMovement()->NetworkSimulatedSmoothLocationTime = .060f;
    Abilities = CreateDefaultSubobject<UAbilitySystemComponent>(TEXT("Abilities"));
    Abilities->SetIsReplicated(true);
    Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("Eye"));
    Eye->SetupAttachment(GetCapsuleComponent());
    Eye->SetRelativeLocation(FVector(0,0,46));
    Eye->bUsePawnControlRotation = true;
    Eye->FieldOfView = 96;
    Eye->PostProcessSettings.bOverride_MotionBlurAmount = true;
    Eye->PostProcessSettings.MotionBlurAmount = 0.f;
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
#if UE_BUILD_DEVELOPMENT
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Orb(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    Corona = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("DawnField"));
    Corona->SetupAttachment(GetCapsuleComponent());
    Corona->SetAbsolute(false,true,true);
    Corona->SetStaticMesh(Orb.Object);
    Corona->SetRelativeScale3D(FVector(FractureRules::FieldRadius/50.f));
    Corona->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Corona->SetGenerateOverlapEvents(false);
    Corona->SetCanEverAffectNavigation(false);
    Corona->SetCastShadow(false);
    Corona->SetVisibility(false);
#endif
    Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
    Body->SetupAttachment(GetCapsuleComponent());
    Body->SetStaticMesh(Cube.Object);
    Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Body->SetRelativeScale3D(FVector(.5,.78,1.86));
    Body->SetOwnerNoSee(true);
    Arm = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Arm"));
    Arm->SetupAttachment(Eye);
    Arm->SetStaticMesh(Cube.Object);
    Arm->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Arm->SetRelativeScale3D(FVector(.48,.12,.14));
    Arm->SetOnlyOwnerSee(true);
    Arm->SetCastShadow(false);
    VeilUntil = RallyUntil = -10.f;
}

UAbilitySystemComponent* AVaelPawn::GetAbilitySystemComponent() const { return Abilities; }

void AVaelPawn::BeginPlay()
{
    Super::BeginPlay();
    Abilities->InitAbilityActorInfo(this,this);
    LoadReview();
#if UE_BUILD_DEVELOPMENT
    if (GetNetMode()==NM_Standalone &&
        ((Lane==4 && !bSera && FParse::Param(FCommandLine::Get(),TEXT("PlaySera"))) ||
         (Lane==3 && !bCass && FParse::Param(FCommandLine::Get(),TEXT("PlayCass")))))
    {
        SetDrillBot(bDrillBot);
        HP=MaxHealth();
    }
#endif
    if (HasAuthority())
        for (int32 I = 0; I < FractureRules::Count; ++I)
            Abilities->GiveAbility(FGameplayAbilitySpec(UVaelAction::StaticClass(),1,I,this));
}

void AVaelPawn::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AVaelPawn,Team);
    DOREPLIFETIME(AVaelPawn,bDrillBot);
    DOREPLIFETIME_CONDITION(AVaelPawn,Result,COND_OwnerOnly);
    DOREPLIFETIME(AVaelPawn,HP);
    DOREPLIFETIME(AVaelPawn,Charge);
    DOREPLIFETIME(AVaelPawn,VeilUntil);
    DOREPLIFETIME(AVaelPawn,RallyUntil);
    DOREPLIFETIME(AVaelPawn,DawnUntil);
    DOREPLIFETIME_CONDITION(AVaelPawn,GuardUntil,COND_OwnerOnly);
    DOREPLIFETIME(AVaelPawn,ReviveAt);
    DOREPLIFETIME(AVaelPawn,MovementSpeed);
    DOREPLIFETIME(AVaelPawn,ShelterUntil);
    DOREPLIFETIME_CONDITION(AVaelPawn,RecapPosition,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,RecapHits,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,RecapSources,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,RecapDuration,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,Impact,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,bCoveredHit,COND_OwnerOnly);
    DOREPLIFETIME(AVaelPawn,CounterUntil);
    DOREPLIFETIME_CONDITION(AVaelPawn,PushAt,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,PushedAt,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,CoverAt,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,LastLoss,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,LastRange,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,LastContact,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,LastCount,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,ContactFlags,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,FinishAt,COND_OwnerOnly);
    DOREPLIFETIME_CONDITION(AVaelPawn,FinishCount,COND_OwnerOnly);
    DOREPLIFETIME(AVaelPawn,LastSwing);
}

void AVaelPawn::SetupPlayerInputComponent(UInputComponent* Input)
{
    Super::SetupPlayerInputComponent(Input);
    APlayerController* PC = CastChecked<APlayerController>(Controller);
    LocalInput = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer());
    if (!LocalInput) return;
    if (Mapping) LocalInput->RemoveMappingContext(Mapping);
    Mapping = NewObject<UInputMappingContext>(this);
    UEnhancedInputComponent* Bindings = CastChecked<UEnhancedInputComponent>(Input);
    auto Key = [&](FKey K)
    {
        UInputAction* Action = NewObject<UInputAction>(Mapping);
        Action->ValueType = EInputActionValueType::Axis1D;
        Mapping->MapKey(Action,K);
        return Action;
    };
    const auto Held = ETriggerEvent::Triggered;
    const auto Pressed = ETriggerEvent::Started;
    Bindings->BindAction(Key(EKeys::W),Held,this,&AVaelPawn::Forward,1.f);
    Bindings->BindAction(Key(EKeys::S),Held,this,&AVaelPawn::Forward,-1.f);
    Bindings->BindAction(Key(EKeys::A),Held,this,&AVaelPawn::Strafe,-1.f);
    Bindings->BindAction(Key(EKeys::D),Held,this,&AVaelPawn::Strafe,1.f);
    Bindings->BindAction(Key(EKeys::MouseX),Held,this,&AVaelPawn::Look,true);
    Bindings->BindAction(Key(EKeys::MouseY),Held,this,&AVaelPawn::Look,false);
    UInputAction* JumpKey = Key(EKeys::SpaceBar);
    Bindings->BindAction(JumpKey,Pressed,static_cast<ACharacter*>(this),&ACharacter::Jump);
    Bindings->BindAction(JumpKey,ETriggerEvent::Completed,static_cast<ACharacter*>(this),&ACharacter::StopJumping);
    UInputAction* Attack = Key(EKeys::LeftMouseButton);
    Bindings->BindAction(Attack,Pressed,this,&AVaelPawn::SendAction,uint8(0));
    Bindings->BindAction(Attack,ETriggerEvent::Completed,this,&AVaelPawn::Release);
    UInputAction* GuardKey = Key(EKeys::E);
    Bindings->BindAction(GuardKey,Pressed,this,&AVaelPawn::SendAction,uint8(1));
    Bindings->BindAction(GuardKey,ETriggerEvent::Completed,this,&AVaelPawn::ReleaseVeil);
    Bindings->BindAction(GuardKey,ETriggerEvent::Canceled,this,&AVaelPawn::ReleaseVeil);
    Bindings->BindAction(Key(EKeys::R),Pressed,this,&AVaelPawn::SendAction,uint8(2));
    Bindings->BindAction(Key(EKeys::X),Pressed,this,&AVaelPawn::SendAction,uint8(3));
    LocalInput->AddMappingContext(Mapping,0);
    if (auto* View = Cast<UCourtViewport>(GetWorld()->GetGameViewport())) SetAim(View->Aim());
}

void AVaelPawn::EndPlay(const EEndPlayReason::Type Reason)
{
    if (LocalInput && Mapping) LocalInput->RemoveMappingContext(Mapping);
    Super::EndPlay(Reason);
}

void AVaelPawn::Forward(const FInputActionValue& V, float Sign) { AddMovementInput(GetActorForwardVector(),Sign*V.Get<float>()); }
void AVaelPawn::Strafe(const FInputActionValue& V, float Sign) { AddMovementInput(GetActorRightVector(),Sign*V.Get<float>()); }
void AVaelPawn::SetAim(const CourtAim::Settings& NewAim)
{
    Aim = NewAim;
    Eye->SetFieldOfView(float(Aim.Fov));
}

void AVaelPawn::Look(const FInputActionValue& V, bool bHorizontal)
{
    const float Degrees = Aim.Look(V.Get<float>(),bHorizontal);
    if (bHorizontal) AddControllerYawInput(Degrees);
    else AddControllerPitchInput(Degrees);
}
#if !UE_BUILD_SHIPPING
namespace
{
    bool PairTrial()
    {
        static const bool Enabled=FParse::Param(FCommandLine::Get(),TEXT("CourtPairs")) &&
            FParse::Param(FCommandLine::Get(),TEXT("FullCourt")) &&
            FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
            FParse::Param(FCommandLine::Get(),TEXT("unattended"));
        return Enabled;
    }
    bool CounterTrial()
    {
        static const bool Enabled=FParse::Param(FCommandLine::Get(),TEXT("CourtCounters")) &&
            FParse::Param(FCommandLine::Get(),TEXT("FullCourt")) &&
            FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
            FParse::Param(FCommandLine::Get(),TEXT("unattended"));
        return Enabled;
    }
    bool SweepTrial()
    {
        static const bool Enabled=FParse::Param(FCommandLine::Get(),TEXT("CourtTaps")) &&
            FParse::Param(FCommandLine::Get(),TEXT("FullCourt")) &&
            FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
            FParse::Param(FCommandLine::Get(),TEXT("unattended"));
        return Enabled;
    }
}

void AVaelPawn::SampleSweepPress()
{
    const double Stamp=FPlatformTime::Seconds();
    const float Now=GetWorld()->GetGameState<ACourtState>()->GetServerWorldTimeSeconds();
    const float Pitch=FMath::DegreesToRadians(float(GetControlRotation().GetNormalized().Pitch));
    const FTransform Facing=GetActorTransform();
    const FVector EyeShift=Eye->GetComponentLocation()-Facing.TransformPosition(FVector(0,0,46));
    FString Targets;
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        if (It->Team==Team || !It->GetPlayerState()) continue;
        const FVector Center=It->GetActorLocation();
        const FVector Shown=It->GetMesh()->GetComponentLocation();
        const FVector2D Shift=CastChecked<UCourtMovement>(It->GetCharacterMovement())->VisualShift();
        auto Inside=[&](FVector Point)
        {
            const FVector D=Facing.InverseTransformPosition(Point);
            return FractureRules::InsideSweep(D.X,D.Y,D.Z,Pitch);
        };
        // Keep vertical extent and occlusion common, isolate the horizontal pose.
        const FVector Model=FVector(Shown.X,Shown.Y,Center.Z)-EyeShift;
        const bool Eligible=It->HP>0 && !FractureRules::Sheltered(It->Team,Center.X,It->ShelterUntil,Now);
        const FVector PriorModel=FVector(Shown.X,Shown.Y,Center.Z)-
            CastChecked<UCourtMovement>(GetCharacterMovement())->ReferenceOffset();
        Targets+=FString::Printf(TEXT(" %d,%d,%d,%d,%d,%d,%d"),It->GetPlayerState()->GetPlayerId(),
            int32(Eligible),int32(VisibleTo(*It)),int32(Inside(Center)),
            int32(Inside(Model-FVector(Shift.X,Shift.Y,0))),int32(Inside(Model)),int32(Inside(PriorModel)));
    }
    ++ProbeTap;
    UE_LOG(LogTemp,Display,TEXT("Court tap %d %d %.9f %d%s"),GetPlayerState()->GetPlayerId(),
        ProbeTap,Stamp,int32(HP>0),*Targets);
}
#endif

void AVaelPawn::SendAction(uint8 Slot)
{
    if (Slot == FractureRules::Sweep && !HasAuthority() && HP > 0)
    {
        const ACourtState* State = GetWorld()->GetGameState<ACourtState>();
        if (State && State->Winner < 0 && HandMotion.Begin(State->GetServerWorldTimeSeconds(),LastSwing))
        {
#if !UE_BUILD_SHIPPING
            if (FParse::Param(FCommandLine::Get(),TEXT("CourtRenderTest")))
            {
                SweepPressedAt = FPlatformTime::Seconds();
                PrepMillis = -1;
            }
#endif
        }
    }
#if !UE_BUILD_SHIPPING
    if (Slot==FractureRules::Sweep && !HasAuthority() && SweepTrial() && GetPlayerState())
        SampleSweepPress();
#endif
    ServerInput(Slot);
}
void AVaelPawn::ReleaseVeil() { ServerInput(FractureRules::Count+1); }
void AVaelPawn::Release() { ServerInput(FractureRules::Count); }

void AVaelPawn::ServerInput_Implementation(uint8 Slot)
{
#if !UE_BUILD_SHIPPING
    CastChecked<UCourtMovement>(GetCharacterMovement())->DrainBurst();
#endif
    if (Slot == FractureRules::Count+1) { bVeilHeld=false; return; }
    if (Slot == FractureRules::Count) { bHeld = false; return; }
#if !UE_BUILD_SHIPPING
    const bool Probe=Slot==FractureRules::Sweep && SweepTrial() && GetPlayerState() && !IsLocallyControlled();
    const double Stamp=Probe ? FPlatformTime::Seconds() : 0.;
    const float Before=LastSwing;
    if (Probe)
    {
        ++ProbeTap;
        ProbeHits.Reset();
        if (bHeld) UE_LOG(LogTemp,Error,TEXT("Court repeated tap"));
        if (HP<=0) UE_LOG(LogTemp,Display,TEXT("Court verdict %d %d %.9f down 0"),
            GetPlayerState()->GetPlayerId(),ProbeTap,Stamp);
    }
#endif
    if (HP <= 0 || Slot >= FractureRules::Count) return;
    if (bSera)
    {
        const auto* Match=GetWorld()->GetGameState<ACourtState>();
        if (!Match || Match->Winner>=0 || GetNetMode()!=NM_Standalone) return;
        const float Time=Match->GetServerWorldTimeSeconds();
        if (Slot==FractureRules::Sweep) bHeld=true;
        else CastSupport(Slot,Time);
        return;
    }
    if (Slot == FractureRules::Veil) bVeilHeld=true;
    if (Slot == FractureRules::Sweep)
    {
        if (!bHeld && !bDrillBot)
        {
            const ACourtState* State = GetWorld()->GetGameState<ACourtState>();
            if (State && State->Winner < 0)
                PendingSweep.Press(State->GetServerWorldTimeSeconds(),NextSwing);
        }
        bHeld = true;
    }
    // Only the immediate reliable press qualifies. Scheduled and drill
    // activations always use live positions.
    TGuardValue<float> PressScope(PressLookback,
        Slot==FractureRules::Sweep && !IsLocallyControlled() && !bDrillBot && GetPlayerState()
            ? FractureRules::SweepLookback(GetPlayerState()->GetPingInMilliseconds()) : 0.f);
    ActivateSlot(Slot);
#if !UE_BUILD_SHIPPING
    if (Probe)
    {
        FString Targets;
        for (int32 Id : ProbeHits) Targets+=FString::Printf(TEXT(" %d"),Id);
        UE_LOG(LogTemp,Display,TEXT("Court verdict %d %d %.9f %s %d%s"),GetPlayerState()->GetPlayerId(),
            ProbeTap,Stamp,Before==LastSwing ? TEXT("blocked") : TEXT("swing"),
            Before==LastSwing ? 0 : LastCount,*Targets);
    }
#endif
}

void AVaelPawn::ActivateSlot(uint8 Slot)
{
    if (FGameplayAbilitySpec* Spec = Abilities->FindAbilitySpecFromInputID(Slot))
        Abilities->TryActivateAbility(Spec->Handle,false);
}

bool AVaelPawn::VisibleTo(const AVaelPawn* Target) const
{
    FCollisionQueryParams Query;
    Query.AddIgnoredActor(this);
    Query.AddIgnoredActor(Target);
    return !GetWorld()->LineTraceTestByChannel(GetActorLocation(),Target->GetActorLocation(),ECC_Visibility,Query);
}

float AVaelPawn::FieldEnd(bool bWall, float Time) const
{
    float End = 0;
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        if (It->Team != Team || It->HP <= 0) continue;
        const float Expires = bWall ? It->DawnUntil : It->RallyUntil;
        if (Expires<=Time || Expires<=End || (bWall && !FractureRules::GuardActive(Expires-Time))) continue;
        if (*It == this || (GetDistanceTo(*It)<=FractureRules::FieldRadius && VisibleTo(*It)))
            End = Expires;
    }
    return End;
}

void AVaelPawn::EarnCounter(float Now)
{
    if (bCounterEarned || HP<=0 || CourtTeamSize()!=FractureRules::TeamSize) return;
    CounterUntil=Now+2.4f;
    bCounterEarned=true;
    ForceNetUpdate();
}

void AVaelPawn::ClientVeilPush_Implementation(FVector Force,float StartStamp,float HitTime)
{
    if (GetLocalRole()!=ROLE_AutonomousProxy || HP<=0) return;
#if !UE_BUILD_SHIPPING
    if (CounterTrial() && FParse::Param(FCommandLine::Get(),TEXT("CourtPushBaseline"))) return;
#endif
    const float Age=CastChecked<UCourtMovement>(GetCharacterMovement())->ReceivePush(Force,StartStamp);
    if (Age<0 || Age>=FractureTiming::PushDuration) return;
#if !UE_BUILD_SHIPPING
    if (CounterTrial() && GetPlayerState())
        UE_LOG(LogTemp,Display,TEXT("Court push motion %d %.6f %llu %.6f"),
            GetPlayerState()->GetPlayerId(),HitTime,static_cast<unsigned long long>(GFrameCounter),Age);
#endif
}

void AVaelPawn::ClearCounter()
{
    bVeilHeld=bCounterEarned=false;
    CounterUntil=0;
    PushAt=PushedAt=-10.f;
    CastChecked<UCourtMovement>(GetCharacterMovement())->ClearPush();
}

void AVaelPawn::ExecuteAction(int32 Slot)
{
    using namespace FractureRules;
    ACourtState* State = GetWorld()->GetGameState<ACourtState>();
    if (!HasAuthority() || !State || State->Winner >= 0 || HP <= 0) return;
    const float Now = State->GetServerWorldTimeSeconds();
    if (bSera && (Slot!=Sweep || !PulseTarget.IsValid())) return;
    if (bCass && Slot!=Sweep)
    {
        if (Slot==Veil && Now>=ForgeUntil+4) ForgeUntil=Now+2;
        else if (Slot==Rally && Now>=TemperUntil+5) TemperUntil=Now+2;
        else if (Slot==Dawn && Charge>=100 && Now>=CrucibleUntil)
        {
            Charge=0;
            CrucibleUntil=Now+DawnDuration;
        }
        else return;
        bReturning=false;
        ShelterUntil=0;
        if (FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")))
            UE_LOG(LogTemp,Display,TEXT("Court Cass cast %d %d %.4f"),Team,Slot,Now);
        return;
    }
    switch (Slot)
    {
        case Veil:
            if (Now >= VeilUntil+5) { CounterUntil=0; bCounterEarned=false; VeilUntil = Now+2; bReturning = false; ShelterUntil = 0; }
            return;
        case Rally:
            if (Now >= RallyUntil+7) { RallyUntil = Now+2; bReturning = false; ShelterUntil = 0; }
            return;
        case Dawn:
            if (Charge >= 100) { Charge = 0; DawnUntil = Now+DawnDuration; ForceNetUpdate(); bReturning = false; ShelterUntil = 0; }
            return;
        case Sweep:
            if (Now < NextSwing) return;
            PendingSweep = {};
            LastSwing = Now;
            ShelterUntil = 0;
            LastCount = ContactFlags = 0;
            NextSwing = Now+(bSera ? Sera::Period : bCass ? Cass::Period(HP,ForgeUntil>Now) : VaelHand::SweepPeriod);
            bReturning = false;
            break;
        default: return;
    }
    AVaelPawn* Center=nullptr;
    bool Resisted=false;
    double BestFocus=0,BestRange=0;
    // Snapshot every eligible guard before this sweep can defeat one of them.
    TArray<AVaelPawn*,TInlineAllocator<5>> Guards;
    if (CourtTeamSize()==FractureRules::TeamSize)
    {
        for (TActorIterator<AVaelPawn> G(GetWorld()); G; ++G)
            if (G->Team!=Team && G->HP>0 && G->VeilUntil>Now &&
                G->FacesSource(GetActorLocation()) && VisibleTo(*G))
                Guards.Add(*G);
    }
    const float Pitch = bDrillBot ? 0.f : FMath::DegreesToRadians(float(GetControlRotation().GetNormalized().Pitch));
    const bool FullFan=bCass && CrucibleUntil>Now && CrucibleUntil-Now<=4.f;
    TArray<AVaelPawn*,TInlineAllocator<5>> Fan;
    if (bCass)
    {
        for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
        {
            if (It->Team==Team || It->HP<=0 || Sheltered(It->Team,float(It->GetActorLocation().X),It->ShelterUntil,Now)) continue;
            const FVector D=GetActorTransform().InverseTransformPosition(It->GetActorLocation());
            if (Cass::InsideFan(D.X,D.Y,D.Z,Pitch) && VisibleTo(*It)) Fan.Add(*It);
        }
        Fan.Sort([this](const AVaelPawn& A,const AVaelPawn& B)
        {
            const double AD=FVector::DistSquared2D(GetActorLocation(),A.GetActorLocation());
            const double BD=FVector::DistSquared2D(GetActorLocation(),B.GetActorLocation());
            return AD==BD ? A.Lane<B.Lane : AD<BD;
        });
    }
    for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
    {
        if (It->Team == Team || It->HP <= 0) continue;
        if (Sheltered(It->Team,float(It->GetActorLocation().X),It->ShelterUntil,Now)) continue;
        const FVector D = GetActorTransform().InverseTransformPosition(It->GetActorLocation());
        const int32 Rank=bCass ? Fan.IndexOfByKey(*It) : INDEX_NONE;
        if (bCass)
        {
            if (Rank<0 || (!FullFan && Rank>1)) continue;
        }
        else if (bSera)
        {
            if (*It!=PulseTarget.Get() || D.Size()>Sera::Range || !VisibleTo(*It)) continue;
        }
        else if (!InsideSweep(D.X,D.Y,D.Z,Pitch))
        {
            const FVector Live=It->GetActorLocation();
            SweepHistory::Sample Past;
            if (!It->SweepTrail.Earlier(Now,PressLookback,Live.X,Live.Y,Past)) continue;
            const FVector Earlier(Past.X,Past.Y,Live.Z);
            const FVector Local=GetActorTransform().InverseTransformPosition(Earlier);
            if (!InsideSweep(Local.X,Local.Y,Local.Z,Pitch) || !VisibleTo(*It)) continue;
            FCollisionQueryParams Query;
            Query.AddIgnoredActor(this);
            Query.AddIgnoredActor(*It);
            if (GetWorld()->LineTraceTestByChannel(GetActorLocation(),Earlier,ECC_Visibility,Query)) continue;
#if !UE_BUILD_SHIPPING
            if (SweepTrial() && GetPlayerState() && It->GetPlayerState())
                UE_LOG(LogTemp,Display,TEXT("Court recovered %d %d %d %.6f %.6f"),
                    GetPlayerState()->GetPlayerId(),ProbeTap,It->GetPlayerState()->GetPlayerId(),
                    PressLookback,FVector::Dist2D(Earlier,Live));
#endif
        }
        else if (!VisibleTo(*It)) continue;
        It->bReturning = false;
        const bool Protected = It->HasField(true,Now);
        const bool Personal=It->VeilUntil>Now && It->FacesSource(GetActorLocation());
        It->bCoveredHit=false;
        if (!Personal)
        {
            AVaelPawn* Cover=nullptr;
            double Nearest=0.;
            for (AVaelPawn* G : Guards)
            {
                if (G==*It || It->Team!=G->Team) continue;
                const FRotator Facing(0,G->GetActorRotation().Yaw,0);
                const FVector S=Facing.UnrotateVector(GetActorLocation()-G->GetActorLocation());
                const FVector A=Facing.UnrotateVector(It->GetActorLocation()-G->GetActorLocation());
                if (!ScreensAlly(float(S.X),float(S.Y),float(S.Z),float(A.X),float(A.Y),float(A.Z)) ||
                    !G->VisibleTo(*It)) continue;
                if (!Cover || A.SizeSquared()<Nearest || (A.SizeSquared()==Nearest && G->Lane<Cover->Lane))
                {
                    Cover=G;
                    Nearest=A.SizeSquared();
                }
            }
            if (Cover)
            {
                Cover->EarnCounter(Now);
                Cover->CoverAt=Now;
                Cover->ForceNetUpdate();
                It->bCoveredHit=true;
            }
        }
        const bool Veiled=Personal || It->bCoveredHit;
        if (Personal) It->EarnCounter(Now);
        // Only current contact can displace. A historical press can still deal damage.
        if (bVeilHeld && CounterUntil>Now && InsideSweep(D.X,D.Y,D.Z,Pitch))
        {
            const double Range=D.Size2D();
            const double Focus=Range>0 ? D.X/Range : 0;
            if (Focus>=.94 && (!Center || Focus>BestFocus || (Focus==BestFocus &&
                (Range<BestRange || (Range==BestRange && It->Lane<Center->Lane)))))
            {
                Center=*It;
                BestFocus=Focus;
                BestRange=Range;
                Resisted=Veiled;
            }
        }
        const uint8 Direction=FractureRules::Sector(float((GetActorLocation()-It->GetActorLocation()).Rotation().Yaw));
        RememberImpact(Now,Direction,It->Impact.HurtAt,It->Impact.HurtSector,It->Impact.HurtOutcome,It->Impact.OtherHitAt,It->Impact.OtherHit);
        It->Impact.HurtOutcome = ContactType(It->VeilUntil>Now,Veiled,Protected);
        ContactFlags |= It->Impact.HurtOutcome;
        It->bPulseFinal=bSera;
        It->bFanFinal=bCass;
        It->LastLoss=FMath::Min(It->HP,bCass ? Cass::Damage(Rank,FullFan,Veiled,Protected) :
            bSera ? Sera::PulseDamage(Veiled,Protected) : SweepDamage(Veiled,Protected));
        if (bCass)
        {
            It->PressureUntil=Now+1.25f;
            const float Gain=TemperUntil>Now ? Sera::Recovery(HP,MaxHealth(),.3f*It->LastLoss,PressureUntil>Now) : 0.f;
            HP+=Gain;
            if (FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")))
                UE_LOG(LogTemp,Display,TEXT("Court fan %d %.4f %d %d %d %.4f %.4f %.3f %.4f"),
                    Team,Now,It->Lane,Rank,int32(FullFan),It->LastLoss,Gain,D.Size2D(),It->PressureUntil);
        }
#if !UE_BUILD_SHIPPING
        if (It->VeilUntil>Now && ProbeTap)
            UE_LOG(LogTemp,Display,TEXT("Veil contact front %d field %d loss %.3f"),int32(Veiled),int32(Protected),It->LastLoss);
#endif
#if UE_BUILD_DEVELOPMENT
        if (GetNetMode()==NM_Standalone && bDrillBot && It->VeilUntil>Now &&
            FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")))
            UE_LOG(LogTemp,Display,TEXT("Guard contest %.4f %d %d %d %d %.2f"),
                Now,Team,Lane,It->Lane,int32(It->Impact.HurtOutcome),It->LastLoss);
        if (GetNetMode()==NM_Standalone && It->IsPlayerControlled() &&
            FParse::Param(FCommandLine::Get(),TEXT("CaptureDawn")))
            UE_LOG(LogTemp,Display,TEXT("Dawn damage %.4f %d %d %.2f"),It->DawnUntil-Now,
                int32(Protected),int32(Veiled),It->LastLoss);
#endif
        It->LastRange = float(D.Size2D())*.01f;
        It->Impact.HurtAt = Now;
        It->Impact.HurtSector = Direction;
#if !UE_BUILD_SHIPPING
        if (SweepTrial() && It->GetPlayerState())
            UE_LOG(LogTemp,Display,TEXT("Court incoming %d %.6f %d %d %.6f %d"),
                It->GetPlayerState()->GetPlayerId(),Now,int32(Direction),int32(It->Impact.HurtOutcome),
                It->Impact.OtherHitAt,int32(It->Impact.OtherHit));
#endif
        Record.Damage += It->LastLoss;
        It->HP -= It->LastLoss;
        It->DamageHistory.Record(Lane,Now,CourtTeamSize());
        LastContact = Now;
        ++LastCount;
#if !UE_BUILD_SHIPPING
        if (ProbeTap && It->GetPlayerState()) ProbeHits.Add(It->GetPlayerState()->GetPlayerId());
#endif
        if (It->HP <= 0)
        {
            ++Record.FinalBlows;
            if (FinishAt!=Now) FinishCount=0;
            FinishAt=Now;
            ++FinishCount;
            ++It->Record.Defeats;
            const FVector Incoming=GetActorLocation()-It->GetActorLocation();
            It->RecapPosition=FractureRules::FallSummary(
                float(Incoming.Rotation().Yaw-It->GetActorRotation().Yaw),
                It->GetActorLocation().Size2D()<FractureRules::Radius,It->VeilUntil>Now || It->bCoveredHit,Veiled);
            It->RecapHits = It->DamageHistory.Hits;
            It->RecapSources = It->DamageHistory.Sources;
            It->RecapDuration = FMath::Max(0.f,Now-It->DamageHistory.First);
            It->ClearCounter();
            It->bHeld = false;
            It->PendingSweep = {};
            It->ReviveAt = Now+WaveWait(Now);
            It->VeilUntil = It->RallyUntil = -10.f;
            It->DaybreakUntil=It->GraceUntil=It->SanctuaryUntil=-10.f;
            It->ForgeUntil=It->TemperUntil=It->CrucibleUntil=-10.f;
            It->GuardUntil = It->DawnUntil = 0;
            It->Abilities->SetLooseGameplayTagCount(TAG_Defeated,1);
            It->GetCharacterMovement()->DisableMovement();
            It->SetActorEnableCollision(false);
        }
        It->ForceNetUpdate();
    }
    if (Center)
    {
        CounterUntil=0;
        if (!Resisted && Center->HP>0 && Now-Center->PushedAt>=FractureTiming::PushDuration)
        {
            const FVector Travel=(Center->GetActorLocation()-GetActorLocation()).GetSafeNormal2D()*160.;
            const float Start=CastChecked<UCourtMovement>(Center->GetCharacterMovement())->StartPush(Travel);
            if (Center->GetRemoteRole()==ROLE_AutonomousProxy && !Center->IsLocallyControlled())
                Center->ClientVeilPush(Travel,Start,Now);
            Center->PushedAt=PushAt=Now;
#if !UE_BUILD_SHIPPING
            if (CounterTrial() && GetPlayerState() && Center->GetPlayerState())
                UE_LOG(LogTemp,Display,TEXT("Court push pair %d %d %.6f"),
                    GetPlayerState()->GetPlayerId(),Center->GetPlayerState()->GetPlayerId(),Now);
#endif
            Center->ForceNetUpdate();
        }
        ForceNetUpdate();
    }
#if !UE_BUILD_SHIPPING
    if (GetNetMode()==NM_Standalone && IsPlayerControlled() && FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")))
        UE_LOG(LogTemp,Display,TEXT("Court owner swing %d"),LastCount);
    if (ProbeTap && LastCount && GetPlayerState())
        UE_LOG(LogTemp,Display,TEXT("Court outcome %d %.6f %d %d"),
            GetPlayerState()->GetPlayerId(),LastContact,LastCount,int32(ContactFlags));
#endif
}

void AVaelPawn::ResetForRound()
{
    if (!HasAuthority()) return;
    Record = Result = {};
    VeilUntil = RallyUntil = LastSwing = LastContact = -10.f;
    ReviveAt = Charge = DawnUntil = NextSwing = ShelterUntil = 0.f;
    LastCount = ContactFlags = 0;
    MovementSpeed = 340.f;
    bHeld = false;
    PendingSweep = {};
    SpawnAtHome();
}

void AVaelPawn::SpawnAtHome()
{
    if (!HasAuthority()) return;
    ClearCounter();
    SweepTrail = {};
    const bool bWave = ReviveAt > 0;
    SetActorEnableCollision(true);
    bool bPlaced = false;
    Steering = FVector::ZeroVector;
    NextDecision = 0;
    const int32 Slots = CourtTeamSize();
    for (int32 I = 0; I < Slots; ++I)
    {
        const int32 Slot = (Lane+I)%Slots;
        const auto Pose = FractureRules::Entry(Team,Slot,bWave);
        const FRotator Facing = FVector(Pose.Forward,Pose.Right,0).Rotation();
        if (TeleportTo(FVector(Pose.X,Pose.Y,100),Facing))
        {
            if (Controller)
            {
                Controller->SetControlRotation(Facing);
                Controller->ClientSetRotation(Facing,true);
            }
            bPlaced = true;
            break;
        }
    }
    if (!bPlaced) { SetActorEnableCollision(false); HP = 0; return; }
    GetCharacterMovement()->StopMovementImmediately();
    GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    bReturning = bWave;
    ShelterUntil = bReturning ? GetWorld()->GetTimeSeconds()+1.25f : 0.f;
    DamageHistory = {};
    RecapPosition = 0;
    RecapHits = RecapSources = 0;
    RecapDuration = 0;
    GuardUntil = 0;
    bCoveredHit=false;
    Impact = {};
    CoverAt = LastContact = FinishAt = -10.f;
    FinishCount = 0;
    ContactFlags = 0;
    LastCount = 0;
    LastLoss = LastRange = 0.f;
    ReviveAt = 0;
    HP = MaxHealth();
    bFanFinal=bPulseFinal=bMending=false;
    ForgeUntil=TemperUntil=CrucibleUntil=-10;
    PulseTarget.Reset();
    NextPulse=0;
    DaybreakUntil=GraceUntil=SanctuaryUntil=PulseAt=-10.f;
    PressureUntil=0;
    Abilities->SetLooseGameplayTagCount(TAG_Defeated,0);
    ForceNetUpdate();
}

void AVaelPawn::Tick(float DeltaSeconds)
{
    TRACE_CPUPROFILER_EVENT_SCOPE(Fracture_Pawn);
    Super::Tick(DeltaSeconds);
#if !UE_BUILD_SHIPPING
    if (!HasAuthority() && IsLocallyControlled() && Impact.HurtAt>LoggedHurt && GetPlayerState() && SweepTrial())
    {
        UE_LOG(LogTemp,Display,TEXT("Court incoming %d %.6f %d %d %.6f %d"),
            GetPlayerState()->GetPlayerId(),Impact.HurtAt,int32(Impact.HurtSector),int32(Impact.HurtOutcome),Impact.OtherHitAt,int32(Impact.OtherHit));
        LoggedHurt=Impact.HurtAt;
    }
    if (!HasAuthority() && LastCount && LastContact>LoggedContact && GetPlayerState() && SweepTrial())
    {
        UE_LOG(LogTemp,Display,TEXT("Court outcome %d %.6f %d %d"),
            GetPlayerState()->GetPlayerId(),LastContact,LastCount,int32(ContactFlags));
        LoggedContact=LastContact;
    }
#endif
    ACourtState* State = GetWorld()->GetGameState<ACourtState>();
    if (!State) return;
    if (State->Winner >= 0)
    {
        if (Corona) Corona->SetVisibility(false);
        if (VeilArc) VeilArc->SetVisibility(false);
        UpdateSweep(0,false);
        if (HasAuthority()) GetCharacterMovement()->DisableMovement();
        return;
    }
    const float Now = State->GetServerWorldTimeSeconds();
#if !UE_BUILD_SHIPPING
    if (State->WaitingForCourt()) return;
    if (GetLocalRole()==ROLE_SimulatedProxy) State->RecordProxyFrame(*this);
    // Inject the mapped actions into the local Enhanced Input subsystem. No OS
    // input, synthetic RPCs, teleports, or direct changes to replicated state.
    if (LocalInput && Mapping && IsLocallyControlled() && IsPlayerControlled() && State->DriveTime() >= 0)
    {
        if (CounterTrial() && GetPlayerState())
        {
            if (PushAt>LoggedPush)
                UE_LOG(LogTemp,Display,TEXT("Court push sent %d %.6f"),GetPlayerState()->GetPlayerId(),PushAt);
            if (PushedAt>LoggedPushed)
            {
                UE_LOG(LogTemp,Display,TEXT("Court push received %d %.6f"),GetPlayerState()->GetPlayerId(),PushedAt);
                UE_LOG(LogTemp,Display,TEXT("Court push frame %d %.6f %llu"),GetPlayerState()->GetPlayerId(),
                    PushedAt,static_cast<unsigned long long>(GFrameCounter));
            }
            LoggedPush=PushAt;
            LoggedPushed=PushedAt;
        }
        const float Time=State->DriveTime();
        // The central pair meets before the other eight arrive. Their
        // movement, attacks and Veil still go through the mapped actions.
        if (CounterTrial() && Time<.25f && FMath::Abs(GetActorLocation().Y)<10.) bCounterLead=true;
        const bool Opening=CounterTrial() && bCounterLead && Time<6.f;
        // Use the local view of the court to brake before contact. Fixed
        // durations left a variable gap when teammates slowed the approach.
        const float Sign=Team==0 ? 1.f : -1.f;
        const bool Advance=Opening && Time<5.05f && Sign*GetActorLocation().X < -117.;
        const double Side=Sign*(GetActorLocation().Y+GetVelocity().Y*.05);
        const int32 Pair=FMath::FloorToInt((Time-.4f)/1.6f);
        const int32 Window=PairTrial() ? Pair*2+int32(Time>=.98f+1.6f*Pair) : FMath::FloorToInt((Time-.4f)/.8f);
        const bool Tap=(PairTrial() || SweepTrial()) && Window>LastTapWindow && Window<38;
        if (Tap) LastTapWindow=Window;
        const float PhaseSeconds = FMath::Fmod(Time,4.f);
        const float Cast = FMath::Fmod(State->DriveTime(),10.f);
        for (const FEnhancedActionKeyMapping& Binding : Mapping->GetMappings())
        {
            const FKey& K = Binding.Key;
            const bool bPress = (K==EKeys::W && (Opening ? Advance : PhaseSeconds<1.3f)) ||
                (Opening && Time<5.05f && ((K==EKeys::D && Side< -8.) || (K==EKeys::A && Side>8.))) ||
                (!Opening && (
                (K==EKeys::D && PhaseSeconds>=1.3f && PhaseSeconds<1.9f) ||
                (K==EKeys::A && PhaseSeconds>=1.9f && PhaseSeconds<3.1f) ||
                (K==EKeys::D && PhaseSeconds>=3.1f && PhaseSeconds<3.7f))) ||
                (K==EKeys::SpaceBar && (!Opening || Time<2.f) && PhaseSeconds>.42f && PhaseSeconds<.55f) ||
                (K==EKeys::X && Charge>=100 && HP>0 && State->DriveTime()>=33.f) ||
                (K==EKeys::E && (CounterTrial() ? (Team==0 ? Cast>3.5f && Cast<6.25f : Cast>6.3f && Cast<9.95f)
                                                   : Cast>1.f && Cast<1.15f)) ||
                (K==EKeys::R && !Opening && Cast>3.f && Cast<3.15f) ||
                (K==EKeys::LeftMouseButton && ((PairTrial() || SweepTrial()) ? Tap : PhaseSeconds<3.4f));
            if (bPress) LocalInput->InjectInputForAction(Binding.Action,FInputActionValue(1.f),{},{});
        }
    }
#endif
    if (HasAuthority())
    {
        if (HP <= 0)
        {
            if (Now >= ReviveAt) SpawnAtHome();
        }
        else
        {
            if (!FractureRules::Sheltered(Team,float(GetActorLocation().X),ShelterUntil,Now))
            {
                ShelterUntil = 0;
                SweepTrail.Record(Now,GetActorLocation().X,GetActorLocation().Y);
            }
            else SweepTrail = {};
            Charge = FMath::Min(100.f,Charge+3*DeltaSeconds);
            if (bSera) RunSera(Now,DeltaSeconds);
            else if (bDrillBot) RunDrill(Now);
            else if (const auto Action=PendingSweep.Next(Now,NextSwing,bHeld); Action!=VaelHand::SweepBuffer::Wait)
            {
                // Scheduled activations use current aim and never count as a new press.
#if !UE_BUILD_SHIPPING
                const float Ready = NextSwing;
                const float Previous = LastSwing;
                ProbeHits.Reset();
#endif
                ActivateSlot(FractureRules::Sweep);
#if !UE_BUILD_SHIPPING
                if (SweepTrial() && ProbeTap && GetPlayerState() && LastSwing!=Previous)
                {
                    if (Action==VaelHand::SweepBuffer::Repeat)
                        UE_LOG(LogTemp,Error,TEXT("Court repeated tap"));
                    FString Targets;
                    for (int32 Id : ProbeHits) Targets+=FString::Printf(TEXT(" %d"),Id);
                    UE_LOG(LogTemp,Display,TEXT("Court deferred %d %d %.9f %d%s"),GetPlayerState()->GetPlayerId(),
                        ProbeTap,FPlatformTime::Seconds(),LastCount,*Targets);
                }
                if (Action==VaelHand::SweepBuffer::Buffered && PairTrial() && GetPlayerState())
                    UE_LOG(LogTemp,Display,TEXT("Court buffered %d %.6f %.6f %.6f"),
                        GetPlayerState()->GetPlayerId(),Ready,Now,LastSwing);
#endif
            }
            if (FMath::Abs(GetActorLocation().X) < 850) bReturning = false;
            if (IsPlayerControlled()) GuardUntil = FieldEnd(true,Now);
            MovementSpeed = FractureRules::Speed(0,HasField(false,Now),bReturning)*(bSera ? 390.f/340.f : bCass ? 415.f/340.f*(ForgeUntil>Now ? 1.3f : 1.f) : 1.f);
        }
    }
    if (bWasDead != (HP <= 0))
    {
        bWasDead = HP <= 0;
        if (bWasDead && !HasAuthority()) CastChecked<UCourtMovement>(GetCharacterMovement())->ClearPush();
        SetActorEnableCollision(!bWasDead);
        Body->SetVisibility(!bWasDead && ReviewClips.IsEmpty());
        if (!ReviewClips.IsEmpty()) GetMesh()->SetVisibility(!bWasDead);
        Arm->SetVisibility(!bWasDead && !Glove);
        if (Glove) Glove->SetVisibility(!bWasDead);
        if (CarriedFan) CarriedFan->SetVisibility(!bWasDead,true);
        if (FanHub) FanHub->SetVisibility(!bWasDead,true);
        if (SunEdge) SunEdge->SetVisibility(!bWasDead);
        if (SunCrest) SunCrest->SetVisibility(!bWasDead);
        if (CarriedEdge) CarriedEdge->SetVisibility(!bWasDead);
        HandMotion = {};
#if !UE_BUILD_SHIPPING
        SweepPressedAt = 0;
#endif
    }
    if (!bWasDead && !ReviewClips.IsEmpty()) UpdateReview(Now);
    if (bSera) UpdatePulse(Now);
    if (Corona) UpdateDawn(Now);
    if (VeilArc) UpdateVeil(Now);
    GetCharacterMovement()->MaxWalkSpeed = MovementSpeed;
    if (!bWasDead && IsLocallyControlled() && IsPlayerControlled() && GetNetMode()!=NM_DedicatedServer)
    {
        UpdateHand(Now,DeltaSeconds);
        UpdateSweep(Now,true);
    }
    else if (SweepArc || CastRing) UpdateSweep(Now,false);
}

void AVaelPawn::SetDrillBot(bool bEnabled)
{
    if (!HasAuthority()) return;
    if (bDrillBot!=bEnabled) Record = Result = {};
    bVeilHeld = false;
    if (bDrillBot!=bEnabled) CastChecked<UCourtMovement>(GetCharacterMovement())->ClearPush();
    bDrillBot = bEnabled;
#if UE_BUILD_DEVELOPMENT
    const auto* ViewportClient=Cast<UCourtViewport>(GetWorld()->GetGameViewport());
    if (!bCass && Lane==3 && GetNetMode()==NM_Standalone && CourtTeamSize()==5 &&
        ((ViewportClient && ViewportClient->CanChoose()) || FParse::Param(FCommandLine::Get(),TEXT("CourtBrawl")) ||
         FParse::Param(FCommandLine::Get(),TEXT("PlayCass"))) &&
        !ReviewClips.IsEmpty() && FPackageName::DoesPackageExist(TEXT("/Game/Review/Cass/Cass")))
    {
        auto* Skin=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Review/Cass/Cass.Cass"));
        auto* Friendly=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Cass/M_AllyClose.M_AllyClose"));
        auto* Rival=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Cass/M_Rival.M_Rival"));
        if (Skin && Friendly && Rival && Skin->GetSkeleton()==ReviewClips[0]->GetSkeleton())
        {
            GetMesh()->SetSkeletalMesh(Skin);
            GetMesh()->SetRelativeScale3D(FVector(.91,.93,1.055));
            AllySurface=Friendly;
            RivalSurface=Rival;
            ReviewRelation=-1;
            bCass=true;
            UE_LOG(LogTemp,Display,TEXT("Court Cass seat %d %d"),Team,Lane);
        }
        else UE_LOG(LogTemp,Error,TEXT("Missing Cass review content"));
    }
    if (!bSera && Lane==4 && GetNetMode()==NM_Standalone && CourtTeamSize()==5 &&
        ((ViewportClient && ViewportClient->CanChoose()) || FParse::Param(FCommandLine::Get(),TEXT("PlaySera")) ||
         (bEnabled && (FParse::Param(FCommandLine::Get(),TEXT("CourtSupport")) || FParse::Param(FCommandLine::Get(),TEXT("PlayCass"))))) && !ReviewClips.IsEmpty())
    {
        auto* Skin=LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Review/Sera/Sera.Sera"));
        auto* Friendly=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Sera/M_AllyClose.M_AllyClose"));
        auto* Rival=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Review/Sera/M_Rival.M_Rival"));
        if (Skin && Friendly && Rival && Skin->GetSkeleton()==ReviewClips[0]->GetSkeleton())
        {
            GetMesh()->SetSkeletalMesh(Skin);
            GetMesh()->SetRelativeScale3D(FVector(.84,.89,1.035));
            AllySurface=Friendly;
            RivalSurface=Rival;
            ReviewRelation=-1;
            bSera=true;
            UE_LOG(LogTemp,Display,TEXT("Court Sera seat %d %d"),Team,Lane);
        }
        else UE_LOG(LogTemp,Error,TEXT("Missing Sera review content"));
    }
#endif
    PendingSweep = {};
    bHeld = false;
    Steering = FVector::ZeroVector;
    NextDecision = 0;
    GetCharacterMovement()->bRunPhysicsWithNoController = bEnabled;
    Abilities->RefreshAbilityActorInfo();
    ForceNetUpdate();
}

void AVaelPawn::CastSupport(int32 Slot,float Now)
{
    using namespace FractureRules;
    if (!HasAuthority() || !bSera || HP<=0 || GetNetMode()!=NM_Standalone) return;
    const bool Trace=FParse::Param(FCommandLine::Get(),TEXT("FractureCapture"));
    if (Slot==Veil && Now>=SanctuaryUntil+5.f) SanctuaryUntil=Now+3.f;
    else if (Slot==Rally && Now>=GraceUntil+7.f)
    {
        GraceUntil=Now+1.f;
        for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
        {
            if (It->Team!=Team || It->HP<=0) continue;
            const float Distance=GetDistanceTo(*It);
            if (!Sera::Within(Distance,*It==this || VisibleTo(*It),false)) continue;
            const float Gain=Sera::Recovery(It->HP,It->MaxHealth(),38.f,It->PressureUntil>Now);
            It->HP+=Gain;
            if (Trace) UE_LOG(LogTemp,Display,TEXT("Court grace %d %d %.3f %.3f"),Team,It->Lane,Gain,Distance);
        }
    }
    else if (Slot==Dawn && Charge>=100 && Now>=DaybreakUntil)
    {
        Charge=0;
        DaybreakUntil=Now+Sera::DayDuration;
    }
    else return;
    ShelterUntil=0;
    bReturning=false;
    if (Trace) UE_LOG(LogTemp,Display,TEXT("Court support cast %d %d %.5f %.2f"),Team,Slot,Now,Charge);
}

void AVaelPawn::RunSera(float Now,float Dt)
{
    using namespace FractureRules;
    if (!HasAuthority() || GetNetMode()!=NM_Standalone) return;
    const bool DecideNow=bDrillBot && DecisionDue(NextDecision,Now);
    const FVector Here=GetActorLocation();
    const float Sign=Team ? -1.f : 1.f;
    const bool ThroughGate=Here.X*Sign>-570.;
    AVaelPawn* Patient=nullptr;
    AVaelPawn* Rival=nullptr;
    float Lowest=1.f, Range=Sera::Range;
    const bool Trace=FParse::Param(FCommandLine::Get(),TEXT("FractureCapture"));
    const bool PulseReady=Now>=NextPulse;
    const float DayTime=Sera::DaySeconds(DaybreakUntil,Now,Dt);
    if (DecideNow || (bDrillBot && PulseReady) || Now<SanctuaryUntil || DayTime>0)
    {
        for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
        {
            if (It->HP<=0) continue;
            const float Distance=GetDistanceTo(*It);
            if (Distance>Sera::Range || (*It!=this && !VisibleTo(*It))) continue;
            if (It->Team!=Team)
            {
                if (Distance<Range && !Sheltered(It->Team,float(It->GetActorLocation().X),It->ShelterUntil,Now))
                { Rival=*It; Range=Distance; }
                continue;
            }
            if (DayTime>0 && Sera::Within(Distance,true,true))
            {
                const bool Cleanse=It->PressureUntil>Now;
                It->PressureUntil=0;
                if (Trace && Cleanse)
                    UE_LOG(LogTemp,Display,TEXT("Court cleanse %d %d %.5f %.2f"),Team,It->Lane,Now,It->PressureUntil);
                const float Gain=Sera::Recovery(It->HP,It->MaxHealth(),30.f*DayTime);
                It->HP+=Gain;
                if (Trace) UE_LOG(LogTemp,Display,TEXT("Court daybreak %d %d %.5f %.4f %.3f %.5f"),
                    Team,It->Lane,Now,Gain,Distance,DayTime);
            }
            if (Distance<Sera::Radius && SanctuaryUntil>Now)
            {
                const float Gain=Sera::Recovery(It->HP,It->MaxHealth(),23.f*Dt,It->PressureUntil>Now);
                It->HP+=Gain;
                if (Trace && Gain>0) UE_LOG(LogTemp,Display,TEXT("Court sanctuary %d %d %.3f %.3f"),Team,It->Lane,Gain,Distance);
            }
            const float Ratio=It->HP/It->MaxHealth();
            if (*It!=this && Ratio<Lowest) { Patient=*It; Lowest=Ratio; }
        }
    }
    if (!bDrillBot)
    {
        if (PulseReady && bHeld && IsLocallyControlled())
        {
            const FVector Start=Eye->GetComponentLocation();
            const FVector End=Start+GetControlRotation().Vector()*Sera::Range;
            FCollisionQueryParams Query;
            Query.AddIgnoredActor(this);
            FHitResult Hit;
            GetWorld()->LineTraceSingleByObjectType(Hit,Start,End,FCollisionObjectQueryParams(ECC_Pawn),Query);
            auto* Aimed=Cast<AVaelPawn>(Hit.GetActor());
            if (Aimed && Aimed->HP>0 && GetDistanceTo(Aimed)<=Sera::Range && VisibleTo(Aimed) &&
                (Aimed->Team==Team || !Sheltered(Aimed->Team,float(Aimed->GetActorLocation().X),Aimed->ShelterUntil,Now)))
            {
                Query.AddIgnoredActor(Aimed);
                if (!GetWorld()->LineTraceTestByChannel(Start,Hit.ImpactPoint,ECC_Visibility,Query))
                    CastPulse(Aimed,Now);
            }
        }
        return;
    }
    if (DecideNow)
    {
        const Point At{float(Here.X),float(Here.Y)};
        const Point Goal{-400.f*Sign,185.f*Sign};
        Point Step=Approach(At,Team,Lane,nullptr,0);
        if (ThroughGate && Clear(At,Goal,44))
            Step=(Goal-At).Length()>36 ? (Goal-At).Unit() : Point{};
        Steering=FVector(Step.X,Step.Y,0);
        auto* Target=Patient ? Patient : Rival;
        const FVector Face=Target ? Target->GetActorLocation()-Here : Steering;
        if (Face.SizeSquared2D()>.01) SetActorRotation(FRotator(0,Face.Rotation().Yaw,0));
        if (ThroughGate && Now>=SanctuaryUntil+5.f &&
            (HP<.7f*MaxHealth() || (Patient && Lowest<.8f && GetDistanceTo(Patient)<Sera::Radius)))
        {
            CastSupport(Veil,Now);
        }
        if (ThroughGate && (HP<.48f*MaxHealth() || (Patient && Lowest<.55f && GetDistanceTo(Patient)<=Sera::Radius)))
            CastSupport(Rally,Now);
        if (ThroughGate && Charge>=100 && Patient && Lowest<.65f && GetDistanceTo(Patient)<=Sera::DayRadius)
            CastSupport(Dawn,Now);
    }
    if (PulseReady && (Patient || (ThroughGate && Rival)))
    {
        auto* Target=Patient ? Patient : Rival;
        SetActorRotation(FRotator(0,(Target->GetActorLocation()-Here).Rotation().Yaw,0));
        CastPulse(Target,Now);
    }
    AddMovementInput(Steering,1.f,true);
}

void AVaelPawn::CastPulse(AVaelPawn* Target,float Now)
{
    using namespace FractureRules;
    PulseTarget=Target;
    PulseAt=Now;
    bMending=Target->Team==Team;
    NextPulse=Now+Sera::Period;
    bReturning=false;
    ShelterUntil=0;
    const float Before=Target->HP;
    if (bMending) Target->HP+=Sera::Mend(Before,Target->MaxHealth(),Target->PressureUntil>Now);
    else ActivateSlot(Sweep);
    if (FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")) && bMending && Target->PressureUntil>Now)
        UE_LOG(LogTemp,Display,TEXT("Court reduced mend %d %d %.4f %.4f %.4f %.4f"),Team,Target->Lane,Now,Before,Target->HP,Target->MaxHealth());
    if (FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")))
        UE_LOG(LogTemp,Display,TEXT("Court pulse %.4f %d %d %d %.3f %.3f %.3f %.3f"),
            Now,Team,Target->Team,Target->Lane,Before,Target->HP,Target->MaxHealth(),GetDistanceTo(Target));
}

void AVaelPawn::RunDrill(float Now)
{
    using namespace FractureRules;
    if (!HasAuthority() || GetController()) return;
    bool Due;
#if UE_BUILD_DEVELOPMENT
    static const bool ClockProbe=FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")) &&
        FParse::Param(FCommandLine::Get(),TEXT("CaptureFight")) &&
        FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        FParse::Param(FCommandLine::Get(),TEXT("unattended"));
    static const bool PreviousClock=FParse::Param(FCommandLine::Get(),TEXT("SlidingClock"));
    const bool MeasureClock=ClockProbe && GetNetMode()==NM_Standalone;
    const bool Starting=NextDecision==0.;
    if (MeasureClock && PreviousClock)
    {
        Due=Now>=NextDecision;
        if (Due) NextDecision=Now+.10f;
    }
    else
#endif
        Due=DecisionDue(NextDecision,Now);
    // Keep attack cadence independent of the slower navigation clock.
    if (bCass && !Due && Now>=NextSwing && Now-LastSwing<.46f)
    {
        for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
        {
            if (It->Team==Team || It->HP<=0 || Sheltered(It->Team,float(It->GetActorLocation().X),It->ShelterUntil,Now)) continue;
            const FVector D=GetActorTransform().InverseTransformPosition(It->GetActorLocation());
            if (Cass::InsideFan(D.X,D.Y,D.Z,0) && VisibleTo(*It)) { ActivateSlot(Sweep); break; }
        }
    }
    if (Due)
    {
#if UE_BUILD_DEVELOPMENT
        if (MeasureClock)
            UE_LOG(LogTemp,Display,TEXT("Drill decision %d %d %.6f %d %d"),
                Team,Lane,Now,int32(Starting),int32(PreviousClock));
#endif
        const FVector Position = GetActorLocation();
        const bool OnPoint = Position.Size2D() < Radius;
        FractureRules::Point Neighbors[2*StressSize]{};
        int32 NeighborCount = 0;

        AVaelPawn* Target = nullptr;
        float Range = 650.f;
        bool bDawnCommitted = false;
        for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
        {
            if (It->HP <= 0) continue;
            const FVector Other = It->GetActorLocation();
            if (*It != this && NeighborCount < 2*StressSize && FVector::DistSquared2D(Position,Other) < 225.*225.)
                Neighbors[NeighborCount++] = {float(Other.X),float(Other.Y)};
            if (It->Team == Team)
            {
                if (It->DawnUntil > Now && GetDistanceTo(*It) <= FractureRules::FieldRadius && VisibleTo(*It))
                    bDawnCommitted = true;
                continue;
            }
            const float Distance = float(FVector::Dist2D(Other,Position));
            if (Distance >= Range || Sheltered(It->Team,float(Other.X),It->ShelterUntil,Now)) continue;
            if (!VisibleTo(*It)) continue;
            Target = *It;
            Range = Distance;
        }
        const auto Heading = Approach({float(Position.X),float(Position.Y)},Team,Lane,Neighbors,NeighborCount);
        Steering = FVector(Heading.X,Heading.Y,0);
        const FVector Face = Target ? Target->GetActorLocation()-Position : Steering;
        if (Face.SizeSquared2D() > .01)
            SetActorRotation(FRotator(0,Face.Rotation().Yaw,0));
        if (Target && OnPoint && Target->GetActorLocation().Size2D() < Radius)
        {
            const FVector Other = Target->GetActorLocation();
            const FVector Incoming = Target->GetVelocity();
            const Point Here{float(Position.X),float(Position.Y)}, There{float(Other.X),float(Other.Y)};
            Point Tangent{};
            if (CourtTeamSize()==TeamSize && (Lane==3 || Lane==4) && Range<=330.f &&
                Target->VeilUntil>Now && Target->FacesSource(Position))
            {
                for (TActorIterator<AVaelPawn> Ally(GetWorld()); Ally; ++Ally)
                {
                    if (*Ally==this || Ally->Team!=Team || Ally->HP<=0) continue;
                    const FVector At=Ally->GetActorLocation();
                    if (At.Size2D()>=Radius || FVector::DistSquared2D(At,Other)>310.*310. ||
                        !Target->FacesSource(At) || !VisibleTo(*Ally) || !Ally->VisibleTo(Target)) continue;
                    const FVector Axis=Target->GetActorForwardVector();
                    Tangent=GuardStep(Here,There,{float(Axis.X),float(Axis.Y)},Lane,true);
                    break;
                }
            }
#if UE_BUILD_DEVELOPMENT
            if (Tangent.Length()>.5f && GetNetMode()==NM_Standalone &&
                FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")))
            {
                const bool Baseline=FParse::Param(FCommandLine::Get(),TEXT("StraightGuard"));
                UE_LOG(LogTemp,Display,TEXT("Guard step %.4f %d %d %d %.2f %d"),
                    Now,Team,Lane,Target->Lane,Range,int32(!Baseline));
                if (Baseline) Tangent={};
            }
#endif
            if (CourtTeamSize()==TeamSize && Tangent.Length()<.01f && Target->VeilUntil<=Now &&
                VeilUntil<=Now && Incoming.SizeSquared2D()<180.*180.)
            {
                const FVector Axis=Target->GetActorForwardVector();
                Tangent=RecoveryStep(Here,There,{float(Axis.X),float(Axis.Y)},Lane,NextSwing-Now);
            }
            const auto Step = Engage(Here,There,Neighbors,NeighborCount,
                                     {float(Incoming.X),float(Incoming.Y)},Tangent);
            Steering = FVector(Step.X,Step.Y,0);
        }
        if (bCass)
        {
            if (Target && Range<540 && Now>=ForgeUntil+4) ActivateSlot(Veil);
            if (Target && Range<=Cass::Range)
            {
                if (HP<180 && Now>=TemperUntil+5) ActivateSlot(Rally);
                if (Charge>=100) ActivateSlot(Dawn);
                if (Now>=NextSwing) ActivateSlot(Sweep);
                // Hold the edge of the fan, outside an unsupported tank's sweep.
                const Point Here{float(Position.X),float(Position.Y)};
                const FVector Away=(Position-Target->GetActorLocation()).GetSafeNormal2D();
                const Point Back{float(Away.X),float(Away.Y)};
                if (OnPoint && Range<340 && (Here+Back*90.f).Length()<Radius && Clear(Here,Here+Back*90.f,44))
                    Steering=Away;
                else if (OnPoint && Range>=340 && Range<410) Steering=FVector::ZeroVector;
            }
            AddMovementInput(Steering,1.f,true);
            return;
        }
        const auto Input = Decide(Range,HP,OnPoint,bReturning,HasField(false,Now),bDawnCommitted,Charge);
        if (Input.CastDawn) ActivateSlot(Dawn);
        if (Input.Defend && Now >= VeilUntil+5) ActivateSlot(Veil);
        if (Input.RallyTeam && Now >= RallyUntil+7) ActivateSlot(Rally);
        if (Input.Attack && Now >= NextSwing)
        {
            const bool Edge=Target && CounterUntil>Now && Target->GetActorLocation().Size2D()<Radius &&
                (Target->GetActorLocation()+Face.GetSafeNormal2D()*160.).Size2D()>=Radius;
            TGuardValue<bool> Intent(bVeilHeld,Edge);
            ActivateSlot(Sweep);
        }
    }
    AddMovementInput(Steering,1.f,true);
}

#if !UE_BUILD_SHIPPING
bool AVaelPawn::ShowsDawn() const
{
    return Corona && Corona->IsVisible();
}

void AVaelPawn::CaptureFootwork(int32 Frame)
{
    if (!LocalInput || !Mapping || GetNetMode()!=NM_Standalone || !IsLocallyControlled()) return;
    const float Dt=GetWorld()->GetDeltaSeconds();
    const float T=(Frame-1)*Dt;
    static const bool Contact=FParse::Param(FCommandLine::Get(),TEXT("CaptureContact"));
    static const bool Chase=FParse::Param(FCommandLine::Get(),TEXT("FootworkChase")) &&
        FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        FParse::Param(FCommandLine::Get(),TEXT("unattended"));
    if (Chase)
    {
        const FVector Cloth=GetMesh()->GetSocketLocation(TEXT("tip"))-GetMesh()->GetSocketLocation(TEXT("cape"));
        UE_LOG(LogTemp,Display,TEXT("Court cloth %d %.3f %.3f %.3f"),Frame,Cloth.X,Cloth.Y,Cloth.Z);
        Eye->bUsePawnControlRotation=false;
        Eye->SetRelativeLocationAndRotation(FVector(-350,46,106),FRotator(-13,0,0));
        Eye->SetFieldOfView(82);
        GetMesh()->SetOwnerNoSee(false);
        if (CarriedEdge) CarriedEdge->SetOwnerNoSee(false);
        Arm->SetHiddenInGame(true,true);
        if (Glove) Glove->SetHiddenInGame(true);
        if (SunCrest) SunCrest->SetHiddenInGame(true);
    }
    const bool Right=Contact ? T>=1.3f && T<2.f : T>=.2f && T<.6f;
    const bool Left=!Contact && T>=.6f && T<1.f;
    const bool Run=Contact ? T>=.35f && T<1.55f : T>=1.3f && T<2.65f;
    const bool Leap=!Contact && T>=1.6f && T<1.68f;
    const bool Retreat=Contact ? T>=2.f && T<2.65f : Chase && T>=3.f && T<3.7f;
    const bool Return=Chase && T>=3.7f && T<4.45f;
    const FVector P=GetActorLocation(), V=GetVelocity();
    UE_LOG(LogTemp,Display,TEXT("Court footwork %d %.7f %d %d %d %.4f %.4f %.4f %.4f %.4f %.4f %d"),
        Frame,Dt,int32(Right)-int32(Left),int32(Run),int32(Leap),P.X,P.Y,P.Z,V.X,V.Y,V.Z,
        int32(GetCharacterMovement()->IsFalling()));
    for (const auto& Binding : Mapping->GetMappings())
    {
        const auto& K=Binding.Key;
        if ((Right && K==EKeys::D) || (Left && K==EKeys::A) || ((Run || Return) && K==EKeys::W) ||
            (Retreat && K==EKeys::S) || (Leap && K==EKeys::SpaceBar))
            LocalInput->InjectInputForAction(Binding.Action,FInputActionValue(1.f),{},{});
    }
    if (T>=(Chase ? 5.f : 3.f)) FPlatformMisc::RequestExit(false);
}

void AVaelPawn::CaptureFight(int32 Frame)
{
    // Called only by the standalone offscreen HUD probe.
    if (!LocalInput || !Mapping || !IsLocallyControlled() || GetNetMode()!=NM_Standalone) return;
    if (bCass && FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        FParse::Param(FCommandLine::Get(),TEXT("unattended")) && FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")))
    {
        if (Frame==127) Charge=100;
        for (const auto& Binding : Mapping->GetMappings())
        {
            const auto& Key=Binding.Key;
            if ((Key==EKeys::W && Frame<75) || (Key==EKeys::E && (Frame==65 || Frame==81)) ||
                (Key==EKeys::R && (Frame==109 || Frame==123)) || (Key==EKeys::X && (Frame==70 || Frame==128 || Frame==156)) ||
                (Key==EKeys::LeftMouseButton && Frame>=77 && Frame<290))
                LocalInput->InjectInputForAction(Binding.Action,FInputActionValue(1.f),{},{});
        }
        UE_LOG(LogTemp,Display,TEXT("Court fan owner %d %d %.4f %.3f %.3f %.3f %.3f"),Frame,Team,LastSwing,HP,ForgeUntil,TemperUntil,CrucibleUntil);
        return;
    }
    // Develop a repeatable offscreen aim path through the same input bindings.
    if (bSera && FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        FParse::Param(FCommandLine::Get(),TEXT("unattended")) &&
        FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")))
    {
        const bool Kit=FParse::Param(FCommandLine::Get(),TEXT("CaptureSupportKit"));
        const bool CloseField=FParse::Param(FCommandLine::Get(),TEXT("CloseField"));
        if (Kit && Frame==174) Charge=100;
        // Simulate the browser damage-role debuff during the warning.
        if (Kit && Frame==187 && !FParse::Param(FCommandLine::Get(),TEXT("CourtBrawl"))) PressureUntil=GetWorld()->GetTimeSeconds()+1.25f;
        FRotator Turn=FRotator::ZeroRotator;
        if (Frame>=85 && HP>0)
        {
            const bool Heal=Frame>=111 && Frame<216;
            float Best=FractureRules::Sera::Range;
            for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
            {
                if (*It==this || It->HP<=0 || (It->Team==Team)!=Heal ||
                    (Heal && It->HP>=It->MaxHealth()) || !VisibleTo(*It)) continue;
                const float Range=GetDistanceTo(*It);
                if (Range>=Best) continue;
                Best=Range;
                const FVector To=It->GetActorLocation()+FVector(0,0,18)-Eye->GetComponentLocation();
                Turn=(To.Rotation()-GetControlRotation()).GetNormalized();
            }
        }
        for (const auto& Binding : Mapping->GetMappings())
        {
            const FKey& Key=Binding.Key;
            if ((Key==EKeys::W && Frame<(CloseField ? 76 : 61)) || (Key==EKeys::E && (Frame==119 || Frame==145)) ||
                (Kit && Key==EKeys::R && (Frame==133 || Frame==153)) ||
                (Kit && Key==EKeys::X && (Frame==91 || Frame==175 || Frame==201)) ||
                (Key==EKeys::LeftMouseButton && Frame>=87 && Frame<290))
                LocalInput->InjectInputForAction(Binding.Action,FInputActionValue(1.f),{},{});
            if (Key==EKeys::MouseX || Key==EKeys::MouseY)
            {
                const float Delta=FMath::Clamp(float(Key==EKeys::MouseX ? Turn.Yaw : Turn.Pitch),-6.f,6.f);
                LocalInput->InjectInputForAction(Binding.Action,FInputActionValue(Delta/.12f),{},{});
            }
        }
        return;
    }
    const bool bDawn = FParse::Param(FCommandLine::Get(),TEXT("CaptureDawn"));
    // Open-loop input only. No target data, actor transforms or desktop input.
    static const bool Moving=FParse::Param(FCommandLine::Get(),TEXT("CaptureFightWeave")) &&
        FParse::Param(FCommandLine::Get(),TEXT("CaptureFight")) &&
        FParse::Param(FCommandLine::Get(),TEXT("FractureCapture")) &&
        FParse::Param(FCommandLine::Get(),TEXT("RenderOffScreen")) &&
        FParse::Param(FCommandLine::Get(),TEXT("unattended"));
    const int32 Beat=(Frame-108)%48;
    const int32 Side=Beat<12 || Beat>=36 ? 1 : -1;
    const bool Weave=Moving && Frame>=108 && Frame<252 && HP>0;
    if (Moving)
        UE_LOG(LogTemp,Display,TEXT("Court weave %d %d %.3f %.3f %.2f %.3f"),
            Frame,Weave ? Side : 0,GetActorRotation().Yaw,GetVelocity().Dot(GetActorRightVector()),HP,GetControlRotation().GetNormalized().Pitch);
    // Start outside range for the paired Niagara miss/contact recording only.
    const int32 FirstSweep=FParse::Param(FCommandLine::Get(),TEXT("CaptureSweepPair")) ? 87 : 96;
    if (bDawn && Frame==77) Charge = 100;
    if (Frame==60 && FParse::Param(FCommandLine::Get(),TEXT("CaptureRivalDawn")))
    {
        AVaelPawn* Rival = nullptr;
        for (TActorIterator<AVaelPawn> It(GetWorld()); It; ++It)
        {
            if (!It->bDrillBot || It->Team==Team || It->HP<=0 || !VisibleTo(*It)) continue;
            if (!Rival || GetDistanceTo(*It)<GetDistanceTo(Rival)) Rival = *It;
        }
        if (Rival)
        {
            Rival->Charge = 100;
            Rival->ActivateSlot(FractureRules::Dawn);
        }
    }
    for (const FEnhancedActionKeyMapping& Binding : Mapping->GetMappings())
    {
        const FKey& Key = Binding.Key;
        if (Weave && Key==EKeys::MouseY)
            LocalInput->InjectInputForAction(Binding.Action,FInputActionValue(3.f*Side),{},{});
        if (Weave && Key==EKeys::MouseX)
            LocalInput->InjectInputForAction(Binding.Action,FInputActionValue(-24.f*Side),{},{});
        if ((Weave && Key==(Side>0 ? EKeys::D : EKeys::A)) ||
            (Key==EKeys::W && Frame<105) ||
            (Key==EKeys::R && Frame==38) ||
            (Key==EKeys::X && bDawn && Frame==77) ||
            (Key==EKeys::E && Frame==(bDawn ? 217 : 93)) ||
            (Key==EKeys::LeftMouseButton && Frame>=FirstSweep && Frame<289))
            LocalInput->InjectInputForAction(Binding.Action,FInputActionValue(1.f),{},{});
    }
}
#endif
