#include "CourtMode.h"
#include "CourtViewport.h"
#include "CourtState.h"
#include "DrillRoutes.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "GameFramework/PlayerController.h"

namespace
{
    const FLinearColor Night(.004f,.011f,.027f,.94f), Track(.042f,.078f,.12f),
        Ice(.11f,.83f,1.f), Ember(1.f,.18f,.09f), Gold(1.f,.66f,.22f),
        Quiet(.57f,.7f,.84f), White(1.f,1.f,1.f);

    struct Panel
    {
        AHUD& HUD;
        float X, Y, S;
        void Box(float L,float T,float W,float H,FLinearColor Color) const
        {
            if (W>0 && H>0) HUD.DrawRect(Color,X+L*S,Y+T*S,W*S,H*S);
        }
        void Line(float A,float B,float C,float D,FLinearColor Color,float Weight=1.f) const
        {
            HUD.DrawLine(X+A*S,Y+B*S,X+C*S,Y+D*S,Color,Weight*S);
        }
        void Center(float U,float V,const FString& Text,FLinearColor Color,float Size) const
        {
            float W=0,H=0;
            HUD.GetTextSize(Text,W,H,nullptr,Size*S);
            HUD.DrawText(Text,Color,X+U*S-W*.5f,Y+V*S-H*.5f,nullptr,Size*S);
        }
        void Diamond(float U,float V,float R,FLinearColor Color,float Weight=1.f) const
        {
            for (int A : {-1,1}) for (int B : {-1,1})
                Line(U+A*R,V,U,V+B*R,Color,Weight);
        }
    };
}

void ACourtHUD::DrawObjective(const ACourtState& State,const AVaelPawn& Hero,float Scale)
{
    using namespace FractureRules;
    const Panel P{*this,Canvas->ClipX*.5f,14*Scale,Scale};
    const FLinearColor Sun = Hero.Team==0 ? Ice : Ember, Moon = Hero.Team==1 ? Ice : Ember;
    FLinearColor Tint = Gold;
    const TCHAR* Status = TEXT("OPEN");
    switch (State.PointStatus)
    {
        case SunControl: Status=TEXT("SUN HOLDS"); Tint=Sun; break;
        case MoonControl: Status=TEXT("MOON HOLDS"); Tint=Moon; break;
        case SunAdvantage: Status=TEXT("SUN ADVANTAGE"); Tint=Sun; break;
        case MoonAdvantage: Status=TEXT("MOON ADVANTAGE"); Tint=Moon; break;
        case Stalled: Status=TEXT("CONTESTED"); break;
        default: break;
    }
    P.Box(-203,0,406,50,Night);
    P.Box(-203,0,406,1,Track);
    P.Box(-203,46,406,4,Track);
    for (int Side=0; Side<2; ++Side)
    {
        const float Sign=Side ? 1.f : -1.f;
        const FLinearColor Color=Side ? Moon : Sun;
        const float Score=Side ? State.MoonScore : State.SunScore;
        const float Fill=2.01f*Score;
        P.Box(Side ? 203-Fill : -203,46,Fill,4,Color);
        P.Box(Side ? 200 : -203,0,3,46,Color);
        P.Center(Sign*171,23,Side ? TEXT("MOON") : TEXT("SUN"),Color,1.05f);
        P.Center(Sign*106,22,FString::Printf(TEXT("%d%%"),FMath::FloorToInt(Score)),White,1.65f);
        P.Line(Sign*77,7,Sign*64,39,Track,1.4f);
    }
    P.Center(0,13,TEXT("DOMINION"),Quiet,.95f);
    P.Center(0,31,Status,Tint,1.1f);
    P.Diamond(0,48,5,Night,5);
    P.Diamond(0,48,5,Tint,1.6f);
    if (Hero.HP<=0 || !PlayerOwner) return;
    const FVector Position = Hero.GetActorLocation();
    const Point Here{float(Position.X),float(Position.Y)};
    const Point Direction = Guide(Here);
    if (Direction.Length()<.5f) return;
    // The controller may already have turned since the scene camera was sampled.
    FVector ViewLocation;
    FRotator ViewRotation;
    PlayerOwner->GetPlayerViewPoint(ViewLocation,ViewRotation);
    const Point D = Compass(Direction,FMath::DegreesToRadians(float(ViewRotation.Yaw)));
    const Point Tip{-53+10*D.X,70+10*D.Y};
    P.Box(-75,55,150,31,Night);
    P.Line(-53-8*D.X,70-8*D.Y,Tip.X,Tip.Y,Ice,2.6f);
    for (int Wing : {-1,1})
        P.Line(Tip.X,Tip.Y,Tip.X-8*D.X+Wing*6*D.Y,Tip.Y-8*D.Y-Wing*6*D.X,Ice,2.6f);
    P.Center(14,70,FString::Printf(TEXT("POINT   %d m"),FMath::RoundToInt(Here.Length()*.01f)),White,1.1f);
}

void ACourtHUD::DrawCombat(const AVaelPawn& Hero,float Now,float Scale)
{
    const Panel P{*this,Canvas->ClipX*.5f,Canvas->ClipY*.5f,Scale};
    const float Hurt=Now-Hero.Impact.HurtAt;
    const float Hit=Now-Hero.LastContact;
    const bool Confirm=Hero.LastCount>0 && Hit>=-.1f && Hit<.26f;
    const TCHAR* Outcome = Hero.ContactFlags==FractureRules::VeilReduced ? TEXT("VEIL") :
        Hero.ContactFlags==FractureRules::DawnReduced ? TEXT("DAWN") :
        Hero.ContactFlags==FractureRules::VeilBypassed ? TEXT("FLANK") : nullptr;
    const auto& HitInk = Outcome && Hero.ContactFlags!=FractureRules::VeilBypassed ? Ice : Gold;
    // The central dot and its dark outline stay visible against both sky and plate.
    P.Box(-2,-2,4,4,Night);
    P.Box(-1,-1,2,2,White);
    for (int I : {-1,1})
    {
        P.Line(5*I,0,11*I,0,Night,4);
        P.Line(5*I,0,11*I,0,White,2);
        P.Line(0,5*I,0,10*I,Night,4);
        P.Line(0,5*I,0,10*I,White,2);
        if (Confirm) for (int J : {-1,1})
        {
            const float A=7+FMath::Clamp(1-Hit/.12f,0.f,1.f)*5;
            P.Line(A*I,A*J,(A+6)*I,(A+6)*J,Night,4);
            P.Line(A*I,A*J,(A+6)*I,(A+6)*J,HitInk,2);
        }
    }
    if (Hero.LastCount>0 && Hit>=-.1f && Hit<.45f && (Outcome || Hero.LastCount>1))
    {
        FString Text = Outcome ? FString(Outcome) : FString::Printf(TEXT("%d HITS"),Hero.LastCount);
        if (Outcome && Hero.LastCount>1) Text += FString::Printf(TEXT(" x%d"),Hero.LastCount);
        P.Box(-36,22,72,17,Night);
        P.Center(0,30,Text,HitInk,1.f);
    }
    if (Hero.ShowFinish(Now))
    {
        const float Age=Now-Hero.FinishAt;
        const float Fade=FMath::Clamp((1.1f-Age)/.3f,0.f,1.f);
        const float Settle=FMath::Clamp(1.f-Age/.14f,0.f,1.f);
        const float V=136+9*Settle*Settle;
        const auto Ink=Gold.CopyWithNewOpacity(Fade);
        P.Box(-84,V-13,168,26,Night.CopyWithNewOpacity(.86f*Fade));
        for (int Side : {-1,1})
        {
            P.Line(84*Side,V-13,92*Side,V,Ink,2);
            P.Line(92*Side,V,84*Side,V+13,Ink,2);
        }
        P.Diamond(-64,V,7+4*Settle,Ink,1.6f);
        P.Diamond(-64,V,3,Ink,2);
        const FString Caption=Hero.FinishCount==1 ? FString(TEXT("FINAL BLOW")) :
            FString::Printf(TEXT("%d FINAL BLOWS"),int32(Hero.FinishCount));
        P.Center(10,V,Caption,White.CopyWithNewOpacity(Fade),1.32f);
    }
    auto DrawImpact=[&](uint8 Sector,uint8 Kind,float Age)
    {
        const float Angle = FMath::DegreesToRadians(22.5f*Sector-float(PlayerOwner->GetControlRotation().Yaw));
        const float A = FMath::Clamp((.68f-Age)/.4f,0.f,1.f);
        const float R = 87+FMath::Clamp(Age*18,0.f,9.f);
        const float U=FMath::Sin(Angle), V=-FMath::Cos(Angle);
        const FLinearColor Red(1.f,.055f,.015f,A), Dark(0,0,0,.72f*A);
        // A curved band and a pointed notch remain legible at diagonal bearings.
        for (int Pass=0; Pass<2; ++Pass)
        {
            const float Weight = Pass ? 4.f : 7.f;
            const auto Ink = Pass ? (Kind==FractureRules::VeilReduced ? FLinearColor(1.f,.68f,.13f,A) :
                Kind==FractureRules::DawnReduced ? Ice.CopyWithNewOpacity(A) : Red) : Dark;
            for (int Side : {-1,1})
            {
                float X=U*(R+7), Y=V*(R+7);
                for (int K=1; K<=5; ++K)
                {
                    const float T=Angle+Side*(.06f*K+.02f);
                    const float NX=R*FMath::Sin(T), NY=-R*FMath::Cos(T);
                    P.Line(X,Y,NX,NY,Ink,Weight);
                    X=NX;
                    Y=NY;
                }
            }
        }
        P.Line(U*(R-3),V*(R-3),U*(R+5),V*(R+5),FLinearColor(1,.82f,.54f,A),3);
    };
    const bool Other=Hero.ShowOtherHit(Now);
    if (PlayerOwner && Other) DrawImpact(Hero.Impact.OtherHit&15,Hero.Impact.OtherHit>>4,Now-Hero.Impact.OtherHitAt);
    if (PlayerOwner && FractureRules::RecentImpact(Now,Hero.Impact.HurtAt))
        DrawImpact(Hero.Impact.HurtSector,Hero.Impact.HurtOutcome,Hurt);
    const Panel Life{*this,22*Scale,Canvas->ClipY-86*Scale,Scale};
    const float HP = FMath::Clamp(Hero.HP/Hero.MaxHealth(),0.f,1.f);
    const FLinearColor Color = HP<=.3f ? Ember : Ice;
    Life.Box(0,0,258,66,Night);
    Life.Box(0,0,3,66,Color);
    Life.Diamond(30,31,17,Color,1.6f);
    Life.Diamond(30,31,11,Gold);
    Life.Line(24,26,30,38,White,2);
    Life.Line(36,26,30,38,White,2);
    Life.Center(83,20,Hero.bSera ? TEXT("SERA") : Hero.bCass ? TEXT("CASS") : TEXT("VAEL"),White,1.38f);
    Life.Center(132,20,Hero.Team ? TEXT("MOON") : TEXT("SUN"),Ice,1.f);
    Life.Center(187,18,FString::FromInt(FMath::CeilToInt(Hero.HP)),Color,1.8f);
    Life.Center(231,21,FString::Printf(TEXT("/ %d"),int32(Hero.MaxHealth())),Quiet,1.f);
    Life.Box(60,37,184,12,Track);
    if (Hurt>=-.1f && Hurt<.46f)
        Life.Box(60,37,184*FMath::Min(1.f,HP+Hero.LastLoss/Hero.MaxHealth()),12,Hero.VeilHit() ? Gold : Ember);
    Life.Box(60,37,184*HP,12,Color);
    for (int I=1; I<8; ++I) Life.Box(59+23*I,37,2,12,Night);

    if (Hero.PressureUntil>Now)
    {
        Life.Box(0,-52,195,23,Night);
        Life.Center(97,-41,TEXT("HEALING   -30%"),Ember,1.15f);
    }
    else if (FractureRules::RecentImpact(Now,Hero.CoverAt))
    {
        Life.Box(0,-52,165,23,Night);
        Life.Center(82,-41,TEXT("ALLY COVERED"),Ice,1.13f);
    }
    // Keep a live bypass warning ahead of a later frontal reduction.
    const bool Flanked=Hero.Impact.HurtOutcome==FractureRules::VeilBypassed ||
        (Other && (Hero.Impact.OtherHit>>4)==FractureRules::VeilBypassed);
    const bool DawnHit=Hero.Impact.HurtOutcome==FractureRules::DawnReduced;
    if (Hurt>=-.1f && Hurt<.68f && (Flanked || Hero.VeilHit() || DawnHit))
    {
        const auto& Tint = Flanked ? Ember : DawnHit ? Ice : Gold;
        const TCHAR* Result = Flanked ? TEXT("FLANKED") : DawnHit ? TEXT("DAWN   -45%") :
            Hero.bCoveredHit ? TEXT("COVER   -75%") : TEXT("VEIL   -75%");
        Life.Box(0,-26,165,23,Night);
        Life.Box(0,-26,3,23,Tint);
        Life.Diamond(17,-15,6,Tint,1.6f);
        Life.Center(91,-15,Result,Tint,1.19f);
    }
    else if (Hero.GuardUntil>Now || Hero.VeilUntil>Now)
    {
        Life.Box(0,-26,165,23,Night);
        Life.Box(0,-26,3,23,Gold);
        const FString Guard=Hero.VeilUntil>Now ?
            (CourtTeamSize()==FractureRules::TeamSize ? TEXT("FRONT 140  /  75%") : TEXT("VEIL   /   75%")) :
            FString::Printf(TEXT("DAWN   /   45%%   %.1f s"),Hero.GuardUntil-Now);
        Life.Center(82,-15,Guard,Gold,1.08f);
    }

    if (Hero.CounterUntil>Now || Now-Hero.PushAt<.54f || Now-Hero.PushedAt<.54f)
    {
        const Panel Prompt{*this,Canvas->ClipX-378*Scale,Life.Y-42*Scale,Scale};
        const float Left=Hero.CounterUntil-Now;
        Prompt.Box(0,0,354,35,Night);
        if (Left>0) Prompt.Box(0,32,354*FMath::Clamp(Left/2.4f,0.f,1.f),3,Gold);
        const FString Message=Left>0 ? FString::Printf(TEXT("PUSH    /    E + CENTER HIT    %.1f s"),Left) :
            Hero.PushedAt>Hero.PushAt ? TEXT("PUSHED") : TEXT("PUSH");
        Prompt.Center(177,16,Message,Gold,1.18f);
    }
    auto Skill=[&](int Index,const TCHAR* Key,const TCHAR* Label,float Until,float Delay,float Duration)
    {
        const Panel Card{*this,Canvas->ClipX-(378-120*Index)*Scale,Life.Y,Scale};
        const bool Ultimate=Index==2;
        const bool Winding=Ultimate && Until-Now>Duration;
        const bool Active=Until>Now;
        const float Left=FMath::Max(0.f,Until+Delay-Now);
        const bool Ready=Ultimate ? Hero.Charge>=100 : Left<=0;
        const float Fill=Winding ? (Duration+FractureRules::DawnWarning-(Until-Now))/FractureRules::DawnWarning :
            Active ? (Until-Now)/Duration : Ultimate ? Hero.Charge*.01f : 1-Left/(Duration+Delay);
        const FLinearColor Accent=Active ? Gold : Ready ? Ice : Quiet;
        Card.Box(0,0,114,66,Night);
        Card.Box(0,62,114,4,Track);
        Card.Box(0,62,114*FMath::Clamp(Fill,0.f,1.f),4,Accent);
        Card.Diamond(21,29,15,Accent,1.4f);
        Card.Center(21,29,Key,White,1.18f);
        Card.Center(73,17,Label,White,Hero.bSera || Hero.bCass ? .96f : 1.23f);
        const FString Value=Winding ? FString(TEXT("CASTING")) : Active ? FString::Printf(TEXT("UP  %.1f s"),Until-Now) :
            Ready ? FString(TEXT("READY")) : Ultimate ? FString::Printf(TEXT("%d%%"),FMath::FloorToInt(Hero.Charge)) :
            FString::Printf(TEXT("%.1f s"),Left);
        Card.Center(73,40,Value,Accent,1.12f);
    };
    if (Hero.bCass)
    {
        Skill(0,TEXT("E"),TEXT("FORGE"),Hero.ForgeUntil,4,2);
        Skill(1,TEXT("R"),TEXT("TEMPER"),Hero.TemperUntil,5,2);
        Skill(2,TEXT("X"),TEXT("CRUCIBLE"),Hero.CrucibleUntil,0,4);
        if (Now-Hero.PushedAt>=.54f)
        {
            const Panel Fan{*this,Canvas->ClipX-378*Scale,Life.Y-33*Scale,Scale};
            Fan.Box(0,0,354,28,Night);
            const bool Low=Hero.HP<Hero.MaxHealth()*.5f;
            Fan.Center(177,13,Hero.CrucibleUntil>Now && Hero.CrucibleUntil<=Now+4 ?
                TEXT("CRUCIBLE    /    Full damage to all targets") : Low ?
                TEXT("BELLOWS    /    10% faster attacks") : TEXT("LMB    Fan    /    4.6 m    /    Two targets"),Low ? Gold : White,1.08f);
        }
        return;
    }
    if (Hero.bSera)
    {
        Skill(0,TEXT("E"),TEXT("SANCTUARY"),Hero.SanctuaryUntil,5,3);
        Skill(1,TEXT("R"),TEXT("GRACE"),Hero.GraceUntil,7,1);
        Skill(2,TEXT("X"),TEXT("DAYBREAK"),Hero.DaybreakUntil,0,FractureRules::Sera::DayActive);
        if (Now-Hero.PushedAt>=.54f)
        {
            const Panel Pulse{*this,Canvas->ClipX-378*Scale,Life.Y-33*Scale,Scale};
            Pulse.Box(0,0,354,28,Night);
            Pulse.Center(177,12,Hero.DaybreakUntil>Now ? TEXT("DAYBREAK   /   6 m   /   Stay in sight") :
                TEXT("LMB   Mend or pulse      Mercy below 40% HP"),White,1.05f);
            Pulse.Box(0,25,354*FMath::Clamp((Now-Hero.PulseAt)/FractureRules::Sera::Period,0.f,1.f),3,
                Hero.bMending ? Ice : Gold);
        }
        return;
    }
    Skill(0,TEXT("E"),TEXT("VEIL"),Hero.VeilUntil,5,2);
    Skill(1,TEXT("R"),TEXT("RALLY"),Hero.RallyUntil,7,2);
    Skill(2,TEXT("X"),TEXT("DAWN"),Hero.DawnUntil,0,FractureRules::DawnProtection);
}

void ACourtHUD::DrawResult(const ACourtState& State,const AVaelPawn& Hero,float Scale)
{
    const bool Won = State.Winner==Hero.Team;
    const FLinearColor Accent = Won ? Gold : Ember;
    const Panel P{*this,Canvas->ClipX*.5f,Canvas->ClipY*.5f,Scale};
    DrawRect(FLinearColor(.001f,.003f,.009f,.58f),0,0,Canvas->ClipX,Canvas->ClipY);
    P.Box(-312,-222,624,444,Night);
    P.Box(-312,-222,624,3,Accent);
    P.Center(0,-190,TEXT("BASALT COURT     /     DOMINION"),Quiet,1.18f);
    P.Center(0,-147,Won ? TEXT("VICTORY") : TEXT("DEFEAT"),Accent,3.f);
    P.Diamond(0,-81,13,Gold,2);
    P.Diamond(0,-81,6,Gold);
    for (int Side=0; Side<2; ++Side)
    {
        const int X = Side ? 148 : -148;
        const FLinearColor Tint = Side==Hero.Team ? Ice : Ember;
        const float Score = Side ? State.MoonScore : State.SunScore;
        const FString Team = Side ? TEXT("MOON") : TEXT("SUN");
        P.Center(X,-101,Side==Hero.Team ? Team+TEXT("   /   YOU") : Team,Tint,1.1f);
        P.Center(X,-69,FString::Printf(TEXT("%d%%"),FMath::FloorToInt(Score)),White,2.2f);
        P.Box(X-116,-43,232,4,Track);
        P.Box(X-116,-43,232*Score*.01f,4,Tint);
    }
    P.Center(0,-8,Hero.bSera ? TEXT("SERA     /     YOUR ROUND") : Hero.bCass ? TEXT("CASS     /     YOUR ROUND") : TEXT("VAEL     /     YOUR ROUND"),Gold,1.06f);
    const auto& R = Hero.Result;
    if (R.Ready)
    {
        auto Stat = [&](int X,const TCHAR* Label,const FString& Value)
        {
            P.Center(X,33,Value,White,1.9f);
            P.Center(X,63,Label,Quiet,1.08f);
        };
        Stat(-207,TEXT("On point"),FString::Printf(TEXT("%.1f s"),R.OnPoint));
        Stat(-69,TEXT("Damage"),FString::FromInt(FMath::RoundToInt(R.Damage)));
        Stat(69,TEXT("Final blows"),FString::FromInt(R.FinalBlows));
        Stat(207,TEXT("Defeats"),FString::FromInt(R.Defeats));
    }
    else P.Center(0,46,TEXT("Waiting for round stats"),Quiet,1.22f);
    P.Box(-270,96,540,1,Track);
    if (GetNetMode()==NM_Standalone)
    {
        P.Box(-230,117,460,45,Ice);
        P.Center(0,139,TEXT("ENTER     Play again with mouse look"),Night,1.36f);
        P.Center(0,190,TEXT("Mouse free      /      Q     Quit game"),White,1.15f);
    }
    else
    {
        const int Wait = FMath::Max(0,FMath::CeilToInt(State.RestartAt-State.GetServerWorldTimeSeconds()));
        P.Center(0,150,FString::Printf(TEXT("Next round in %d s"),Wait),Ice,1.6f);
    }
}

void ACourtHUD::DrawControls(const UCourtViewport& Controls,float Scale)
{
    DrawRect(FLinearColor(.001f,.005f,.012f,.52f),0,0,Canvas->ClipX,Canvas->ClipY);
    const bool Choose=Controls.CanChoose();
    if (Choose) Scale=FMath::Min(Scale,Canvas->ClipY/571.f);
    const Panel P{*this,Canvas->ClipX*.5f,Canvas->ClipY*.5f+(Choose ? 65*Scale : 0),Scale};
    const auto& Aim = Controls.Aim();
    P.Box(-277,-199,554,398,Night);
    P.Box(-277,-199,554,2,Gold);
    const auto* Subject=Cast<AVaelPawn>(GetOwningPawn());
    const bool Switch=Choose && Subject && Subject->Lane!=Controls.ChosenLane();
    if (Choose)
    {
        if (!Portraits) Portraits=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Review/Sera/Portraits.Portraits"));
        P.Box(-277,-329,554,136,Night);
        P.Box(-277,-329,554,2,Gold);
        P.Center(0,-303,TEXT("BASALT COURT      /      OFFLINE 5v5"),Gold,1.18f);
        P.Center(0,-268,TEXT("Choose your hero"),White,2.2f);
        const bool Trio=Controls.HasCass();
        if (Trio && !CassPortrait) CassPortrait=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Review/Cass/CassFace.CassFace"));
        const float Width=Trio ? 164.f : 247.f;
        const float Photo=Trio ? 65.f : 84.f;
        for (int I=0; I<(Trio ? 3 : 2); ++I)
        {
            const bool Picked=Controls.ChosenLane()==(I==2 ? 3 : I==1 ? 4 : 0);
            const FLinearColor Accent=I==2 ? Ember : I ? Ice : Gold;
            const float Left=-253.f+I*(Trio ? 171.f : 259.f);
            P.Box(Left,-237,Width,92,Picked ? FLinearColor(.028f,.11f,.16f) : Track);
            auto* Face=I==2 ? CassPortrait.Get() : Portraits.Get();
            if (Face)
                DrawTexture(Face,P.X+Left*Scale,P.Y-237*Scale,Photo*Scale,89*Scale,
                    I==2 ? .19f : (I ? .685f : .012f)+(Trio ? .032f : 0),I==2 ? .02f : .008f,
                    I==2 ? .62f : Trio ? .228f : .292f,I==2 ? .86f : .303f,Picked ? White : Quiet);
            P.Box(Left,-148,Width,3,Picked ? Accent : Track);
            const float Mid=Left+(Photo+Width)*.5f;
            P.Center(Mid,-211,I==2 ? TEXT("3  CASS") : I ? TEXT("2  SERA") : TEXT("1  VAEL"),Picked ? White : Quiet,1.42f);
            P.Center(Mid,-179,I==2 ? TEXT("DPS  215 HP") : I ? TEXT("Heal  180 HP") : TEXT("Tank  320 HP"),Accent,1.04f);
        }
        P.Center(0,-122,Controls.ChosenLane()==3 ? TEXT("LMB   Fan      E   Forge Heart      R   Temper      X   Crucible") :
            Controls.ChosenLane()==4 ? TEXT("LMB   Mend or pulse     E   Sanctuary     R   Grace     X   Daybreak") :
            TEXT("LMB   Sweep      E   Veil      R   Rally      X   Dawn"),White,1.18f);
    }
    else
    {
        P.Center(0,-166,Subject && Subject->bSera ? TEXT("BASALT COURT    /    SERA") : TEXT("BASALT COURT    /    VAEL"),Gold,1.16f);
        P.Center(0,-131,TEXT("Mouse & camera"),White,2.25f);
    }
    P.Center(0,-99,Controls.PausedHere() ? TEXT("Mouse free     /     Offline match paused") :
        TEXT("Mouse free     /     Match continues"),Ice,1.13f);
    const TCHAR* Labels[] = {TEXT("Sensitivity"),TEXT("Field of view"),TEXT("Invert vertical look")};
    const FString Values[] = {FString::Printf(TEXT("%.2f"),Aim.Sensitivity*.01f),
        FString::Printf(TEXT("%d degrees"),Aim.Fov),Aim.Invert ? TEXT("On") : TEXT("Off")};
    for (int I=0; I<3; ++I)
    {
        const bool Selected = I==Controls.Selection();
        const float Top = -72+I*44;
        P.Box(-246,Top,492,40,Selected ? FLinearColor(.018f,.13f,.19f) : Track);
        if (Selected) P.Box(-246,Top,3,40,Ice);
        DrawText(Labels[I],White,P.X-226*Scale,P.Y+(Top+10)*Scale,nullptr,1.3f*Scale);
        P.Center(144,Top+19,Values[I],Selected ? Ice : White,1.25f);
        if (Selected) for (int Side : {-1,1})
            for (int K : {-1,1}) P.Line(144+Side*78,Top+19,144+Side*72,Top+19+K*6,Ice,2);
    }
    P.Center(0,80,TEXT("Up / Down   Select      Left / Right   Adjust      Home   Reset"),Quiet,1.08f);
    P.Box(-246,108,492,44,Ice);
    P.Center(0,130,Switch ? TEXT("ENTER     Switch hero & restart offline round") : TEXT("ENTER     Save & play with mouse look"),Night,1.34f);
    P.Center(0,174,TEXT("Press Esc during play to release the mouse"),White,1.1f);
}
