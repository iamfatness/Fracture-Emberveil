#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameStateBase.h"
#include "Dominion.h"
#include "CourtTiming.h"
#include "TimerManager.h"
#include "Tasks/Task.h"
#include "CourtState.generated.h"

USTRUCT()
struct FCourtPacing
{
 GENERATED_BODY()
 UPROPERTY() float Hz = 0;
 UPROPERTY() float PeakMs = 0;
 UPROPERTY() uint16 Sequence = 0;
};

UCLASS()
class FRACTURE_API ACourtState : public AGameStateBase
{
 GENERATED_BODY()
 FractureRules::Round Round;
 FractureTiming::Window ServerWindow;
 UPROPERTY(ReplicatedUsing=OnRep_Pacing) FCourtPacing Pacing;
 double LastReport = -1;
 UFUNCTION() void OnRep_Pacing();
#if !UE_BUILD_SHIPPING
 FTimerHandle SmokeTimer;
 FString SmokePath;
 UE::Tasks::FTask SampleWrite;
 void StartSmokeProbe();
 void SampleDrill();
 TArray<double> DuelTimes;
 TArray<double> ClientFrames;
 TArray<uint64> ClientFrameIds;
 TUniquePtr<FArchive> Film;
 TArray<double> FilmTimes;
 void SaveFilmFrame(int32 Width, int32 Height, const TArray<FColor>& Pixels);
 uint64 LastProbeFrame = 0;
 double DriveStart = 0;
 bool bDriveRequested = false;
 TArray<double> RemoteMoveTimes;
 TArray<int32> MoverIds;
 struct FProxyFrame
 {
     int32 Id;
     double Seconds;
     FVector Location, Mesh, Velocity;
     FVector2D Shift, Trial;
 };
 TArray<FProxyFrame> ProxyFrames;
 struct FEyeSample
 {
     uint64 Frame;
     FVector Location, Eye, Shift, Reference;
 };
 TArray<FEyeSample> EyeSamples;
 struct FAuthorityFrame
 {
     int32 Id, Tick;
     double Received, Processed, X, Y, Speed;
     uint32 Passes;
     float Frequency;
 };
 TArray<FAuthorityFrame> AuthorityFrames;
 bool bFullCourt = false;
 bool bSamplingEnded = false;
public:
 float DriveTime() const;
 bool WaitingForCourt() const { return bFullCourt && !DriveStart; }
 void RecordEye(const class AVaelPawn& Pawn,FVector Eye,FVector Shift,FVector Reference);
 void RecordProxyFrame(const class AVaelPawn& Pawn);
 void RecordRemoteMove(bool bMoving,int32 PlayerId);
 void MeasureServerFrame(int32 Humans);
private:
#endif
 UPROPERTY() TObjectPtr<class UStaticMesh> Block;
 UPROPERTY() TObjectPtr<class UStaticMesh> SealPlane;
 UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> Seal;
 int32 SealStyle = INDEX_NONE;
 int32 SealViewer = INDEX_NONE;
 UFUNCTION() void OnRep_PointStatus();
public:
 ACourtState();
 void SampleAuthority();
 void UpdateSeal(int32 ViewerTeam);
 const FCourtPacing* RecentPacing() const;
 virtual void BeginPlay() override;
 UPROPERTY(ReplicatedUsing=OnRep_PointStatus) uint8 PointStatus = FractureRules::Open;
 UPROPERTY(Replicated, BlueprintReadOnly, Category="Court")
 float SunScore=0;
 UPROPERTY(Replicated, BlueprintReadOnly, Category="Court")
 float MoonScore=0;
 UPROPERTY(Replicated, BlueprintReadOnly, Category="Court")
 int32 Winner=-1;
 UPROPERTY(Replicated) float RestartAt=0;
 void ResetRound();
 UFUNCTION(BlueprintCallable, BlueprintAuthorityOnly, Category="Court")
 void AdvancePoint(float Seconds,int32 SunInside,int32 MoonInside);
 virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
};
