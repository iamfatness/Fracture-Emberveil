#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Character.h"
#include "AbilitySystemInterface.h"
#include "Abilities/GameplayAbility.h"
#include "CourtTiming.h"
#include "CourtAim.h"
#include "Drill.h"
#include "VaelHand.h"
#include "VaelMotion.h"
#include "CourtMode.generated.h"

int32 CourtTeamSize();

// A timestamp must never be applied without its corresponding sector and
// mitigation result. A custom serializer keeps the two arcs in one update.
USTRUCT()
struct FCourtImpactState
{
    GENERATED_BODY()
    UPROPERTY() float HurtAt = -10.f;
    UPROPERTY() float OtherHitAt = -10.f;
    UPROPERTY() uint8 HurtSector = 0;
    UPROPERTY() uint8 HurtOutcome = 0;
    UPROPERTY() uint8 OtherHit = 0;

    bool NetSerialize(FArchive& Ar, UPackageMap*, bool& Success)
    {
        Ar << HurtAt << OtherHitAt << HurtSector << HurtOutcome << OtherHit;
        Success = !Ar.IsError();
        return true;
    }
};

template<> struct TStructOpsTypeTraits<FCourtImpactState> : TStructOpsTypeTraitsBase2<FCourtImpactState>
{
    enum { WithNetSerializer = true };
};

class UInputMappingContext;
struct FInputActionValue;

UCLASS()
class FRACTURE_API UVaelAction : public UGameplayAbility
{
    GENERATED_BODY()
public:
    UVaelAction();
    virtual void ActivateAbility(const FGameplayAbilitySpecHandle Handle,
        const FGameplayAbilityActorInfo* ActorInfo, const FGameplayAbilityActivationInfo ActivationInfo,
        const FGameplayEventData* TriggerEventData) override;
};

USTRUCT()
struct FCourtResult
{
    GENERATED_BODY()
    UPROPERTY() float OnPoint = 0;
    UPROPERTY() float Damage = 0;
    UPROPERTY() int32 FinalBlows = 0;
    UPROPERTY() int32 Defeats = 0;
    UPROPERTY() bool Ready = false;
};

UCLASS()
class FRACTURE_API AVaelPawn : public ACharacter, public IAbilitySystemInterface
{
    GENERATED_BODY()
public:
    AVaelPawn(const FObjectInitializer& Initializer);
    virtual UAbilitySystemComponent* GetAbilitySystemComponent() const override;
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
#if !UE_BUILD_SHIPPING
    virtual void PreReplication(IRepChangedPropertyTracker& Tracker) override;
    uint32 ReplicationPasses = 0;
    void CaptureFootwork(int32 Frame);
    void CaptureFight(int32 Frame);
#if UE_BUILD_DEVELOPMENT
    void HoldCornerPose() { NextDecision=MAX_flt; Steering=FVector::ZeroVector; }
    void FrameCarriedArc(const AVaelPawn& Viewer,float Distance);
    void CaptureCast(float Now, bool Start)
    {
        if (Start) LastSwing = Now;
        if (!ReviewClips.IsEmpty()) UpdateReview(Now);
    }
#endif
    bool ShowsDawn() const;
#endif
    virtual void OnRep_ReplicatedMovement() override;
    FractureTiming::MoveGaps RemoteGaps;
    virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UPROPERTY(Replicated) int32 Team = 0;
    UPROPERTY(Replicated) float HP = 320.f;
    UPROPERTY(Replicated) float Charge = 0.f;
    UPROPERTY(Replicated) float VeilUntil = 0.f;
    UPROPERTY(Replicated) float RallyUntil = 0.f;
    UPROPERTY(Replicated) float GuardUntil = 0.f;
    UPROPERTY(Replicated) float DawnUntil = 0.f;
    UPROPERTY(Replicated) float ReviveAt = 0.f;
    UPROPERTY(Replicated) float ShelterUntil = 0.f;
    UPROPERTY(Replicated) uint8 RecapPosition = 0;
    UPROPERTY(Replicated) int32 RecapHits = 0;
    UPROPERTY(Replicated) int32 RecapSources = 0;
    UPROPERTY(Replicated) float RecapDuration = 0;
    UPROPERTY(Replicated) FCourtImpactState Impact;
    bool FacesSource(const FVector& Source) const;
    UPROPERTY(Replicated) bool bCoveredHit = false;
    UPROPERTY(Replicated) float CounterUntil = 0.f;
    UPROPERTY(Replicated) float PushAt = -10.f;
    UPROPERTY(Replicated) float PushedAt = -10.f;
    UPROPERTY(Replicated) float CoverAt = -10.f;
    bool ShowOtherHit(float Now) const
    {
        return Impact.OtherHit && FractureRules::RecentImpact(Now,Impact.OtherHitAt) &&
            FractureRules::SeparateArcs(Impact.HurtSector,Impact.OtherHit&15);
    }
    bool VeilHit() const { return Impact.HurtOutcome==FractureRules::VeilReduced; }
    UPROPERTY(Replicated) float LastLoss = 0.f;
    UPROPERTY(Replicated) float LastRange = 0.f;
    UPROPERTY(Replicated) float LastContact = -1.f;
    UPROPERTY(Replicated) int32 LastCount = 0;
    UPROPERTY(Replicated) uint8 ContactFlags = 0;
    UPROPERTY(Replicated) float FinishAt = -10.f;
    UPROPERTY(Replicated) uint8 FinishCount = 0;
#if !UE_BUILD_SHIPPING
    float LoggedFinish = -10.f, LoggedContact = -10.f, LoggedHurt = -10.f;
#endif
    bool ShowFinish(float Now) const { return FinishCount && Now-FinishAt>=-.1f && Now-FinishAt<1.1f; }
    UPROPERTY(Replicated) float MovementSpeed = 340.f;
    UPROPERTY(Replicated) float LastSwing = -1.f;
    UPROPERTY(Replicated) bool bDrillBot = false;
    // Accumulate on the server. Only the final snapshot goes to the owner.
    FCourtResult Record;
    UPROPERTY(Replicated) FCourtResult Result;
    int32 Lane = 0;
    // The optional standalone support drill never replaces a network seat.
    bool bSera = false, bPulseFinal = false, bCass=false, bFanFinal=false;
    float ForgeUntil=-10, TemperUntil=-10, CrucibleUntil=-10;
    float PulseAt=-10;
    bool bMending=false;
    float SanctuaryUntil = -10.f, GraceUntil=-10.f, DaybreakUntil=-10.f;
    float PressureUntil=0.f;
    float MaxHealth() const { return bSera ? FractureRules::Sera::MaxHealth : bCass ? FractureRules::Cass::MaxHealth : FractureRules::Health; }
    void SetDrillBot(bool bEnabled);
    void ExecuteAction(int32 Slot);
    void SpawnAtHome();
    void ResetForRound();

private:
#if UE_BUILD_DEVELOPMENT
    friend class ACourtHUD;
#endif
    friend class UCourtMovement;
    friend class UCourtViewport;
    CourtAim::Settings Aim;
    void SetAim(const CourtAim::Settings& NewAim);
    UPROPERTY() TObjectPtr<class UCameraComponent> Eye;
    FractureRules::LifeDamage DamageHistory;
    UPROPERTY() TObjectPtr<UAbilitySystemComponent> Abilities;
    UPROPERTY() TObjectPtr<UInputMappingContext> Mapping;
    UPROPERTY() TObjectPtr<class UEnhancedInputLocalPlayerSubsystem> LocalInput;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Body;
    UPROPERTY() TObjectPtr<UStaticMeshComponent> Arm;
    UPROPERTY(Transient) TObjectPtr<class USkeletalMeshComponent> Glove;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> CarriedLeaves;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> CarriedFan;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> FanHub;
    UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> FanLeaves;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> SunEdge;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> SunCrest;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> CarriedEdge;
    VaelHand::Motion HandMotion;
#if !UE_BUILD_SHIPPING
    int32 ProbeTap = 0, LastTapWindow = -1;
    TArray<int32> ProbeHits;
    void SampleSweepPress();
    double SweepPressedAt = 0;
    float PrepMillis = -1;
    bool bCounterLead=false;
    float LoggedPush=-10.f, LoggedPushed=-10.f;
#endif
    bool bCheckedGlove = false;
    UPROPERTY(Transient) TObjectPtr<class UNiagaraComponent> SweepArc;
    UPROPERTY(Transient) TObjectPtr<class UNiagaraComponent> ContactArc;
    UPROPERTY(Transient) TObjectPtr<class UNiagaraComponent> CastRing;
    float ObservedSwing = -1.f;
    float ShownSwing = -1.f;
    void UpdateSweep(float Now, bool Viewer);
    void UpdateHand(float Now,float Dt);
    UPROPERTY(Transient) TArray<TObjectPtr<class UAnimSequence>> ReviewClips;
    UPROPERTY(Transient) TObjectPtr<class UMaterialInterface> AllySurface;
    UPROPERTY(Transient) TObjectPtr<class UMaterialInterface> RivalSurface;
    int32 ReviewRelation = INDEX_NONE;
    int32 ReviewClip = INDEX_NONE;
    VaelMotion::Clip TravelClip = VaelMotion::Count;
    UPROPERTY(Transient) TObjectPtr<class UStaticMeshComponent> Corona;
    UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> DawnSurface;
    void UpdateDawn(float Now);
    UPROPERTY(Transient) TObjectPtr<class UStaticMeshComponent> VeilArc;
    UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> VeilSurface;
    void UpdateVeil(float Now);
    void LoadReview();
    void UpdateReview(float Now);
    void RunDrill(float Now);
    void RunSera(float Now,float Dt);
    void CastSupport(int32 Slot,float Now);
    void CastPulse(AVaelPawn* Target,float Now);
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> Prism;
    TWeakObjectPtr<AVaelPawn> PulseTarget;
    UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> PulseBeam;
    float NextPulse=0;
    void UpdatePulse(float Now);
    void ActivateSlot(uint8 Slot);
    double NextDecision = 0.;
    FVector Steering = FVector::ZeroVector;
    float NextSwing = 0.f;
    VaelHand::SweepBuffer PendingSweep;
    FractureRules::SweepHistory SweepTrail;
    float PressLookback = 0.f;
    bool bReturning = false;
    bool bHeld = false;
    bool bVeilHeld = false;
    bool bCounterEarned = false;
    void EarnCounter(float Now);
    void ClearCounter();
    UFUNCTION(Client, Reliable) void ClientVeilPush(FVector Force, float StartStamp, float HitTime);
    void ReleaseVeil();
    bool bWasDead = false;
    float FieldEnd(bool bWall, float Time) const;
    bool HasField(bool bWall,float Time) const { return FieldEnd(bWall,Time)>Time; }
    bool VisibleTo(const AVaelPawn* Target) const;
    void Forward(const FInputActionValue& Value, float Sign);
    void Strafe(const FInputActionValue& Value, float Sign);
    void Look(const FInputActionValue& Value, bool bHorizontal);
    void SendAction(uint8 Slot);
    void Release();
    UFUNCTION(Server, Reliable) void ServerInput(uint8 Slot);
};

UCLASS()
class FRACTURE_API ACourtController : public APlayerController
{
    GENERATED_BODY()
public:
    virtual void UpdateHiddenComponents(const FVector& ViewLocation, TSet<FPrimitiveComponentId>& Hidden) override;
};

UCLASS()
class FRACTURE_API ACourtMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ACourtMode();
    void RestartFinishedRound();
    bool ChooseHero(APlayerController* Player,int32 Lane);
    virtual void RestartPlayer(AController* Player) override;
    virtual void Tick(float DeltaSeconds) override;
};

UCLASS()
class FRACTURE_API ACourtHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void BeginPlay() override;
    virtual void Tick(float Delta) override;
    virtual void DrawHUD() override;
private:
    FractureTiming::Window FrameWindow;
    bool bShowTiming = false;
    TWeakObjectPtr<AVaelPawn> MarkerFocus;
    void DrawObjective(const class ACourtState& State,const AVaelPawn& Hero,float Scale);
    void DrawMarkers(AVaelPawn* Hero,float Now,float Scale);
    void DrawCombat(const AVaelPawn& Hero,float Now,float Scale);
    void DrawResult(const ACourtState& State,const AVaelPawn& Hero,float Scale);
#if UE_BUILD_DEVELOPMENT
    void ProbeRound(int32 Frame);
    void ProbeCorner(int32 Frame);
    int32 FinishedFrame = 0;
    int32 ReturnFrame = 0;
    int32 FallFrame = 0;
    bool bProbeDown = false;
#endif
    UPROPERTY(Transient) TObjectPtr<class UTexture2D> CassPortrait;
    UPROPERTY(Transient) TObjectPtr<class UTexture2D> Portraits;
    void DrawControls(const class UCourtViewport& Controls,float Scale);
    void DrawTiming(const class ACourtState& State);
    UPROPERTY(Transient) TObjectPtr<class UCourtSynth> Soundscape;
};
