#include "../Source/Fracture/DrillRoutes.h"
#include <cassert>
#include <cstdio>

using namespace FractureRules;

static float Wave(int Side, bool Return, bool Blocked, int DecisionTicks=6, bool Rally=false)
{
    Point Positions[TeamSize]{}, Velocity[TeamSize]{}, Intent[TeamSize]{};
    bool Arrived[TeamSize]{};
    int Arrivals = 0;
    for (int Lane = 0; Lane < TeamSize; ++Lane)
    {
        const auto P = Entry(Side,Lane,Return);
        Positions[Lane] = {P.X,P.Y};
    }
    constexpr float Dt = 1.f/60;
    for (int Tick = 0; Tick < 600; ++Tick)
    {
        for (int Lane = 0; Lane < TeamSize; ++Lane)
        {
            if (Tick%DecisionTicks == 0)
            {
                Point Neighbors[TeamSize]{};
                int CountPeers = 0;
                for (int I = 0; I < TeamSize; ++I)
                    if (I != Lane) Neighbors[CountPeers++] = Positions[I];
                if (Blocked) Neighbors[CountPeers++] = {Side ? 970.f : -970.f,0};
                Intent[Lane] = Approach(Positions[Lane],Side,Lane,Neighbors,CountPeers);
            }
        }
        for (int Lane = 0; Lane < TeamSize; ++Lane)
        {
            Point& P = Positions[Lane];
            const Point Desired = Intent[Lane]*Speed(0,Rally && Tick < 120,Return && std::abs(P.X)>850);
            auto& V = Velocity[Lane];
            const Point Accel = Desired-V;
            V = V+Accel.Unit()*std::min(2048.f*Dt,Accel.Length());
            auto TryMove = [&](Point Step)
            {
                const Point Next = P+Step;
                if (!Clear(P,Next,42)) return false;
                if (Blocked && (Next-Point{Side ? 970.f : -970.f,0}).Length() < 84) return false;
                for (int I = 0; I < TeamSize; ++I)
                    if (I != Lane && (Next-Positions[I]).Length() < 84) return false;
                P = Next;
                return true;
            };
            if (!TryMove({V.X*Dt,0})) V.X = 0;
            if (!TryMove({0,V.Y*Dt})) V.Y = 0;
            if (!Arrived[Lane] && P.Length() < Radius)
            {
                Arrived[Lane] = true;
                if (++Arrivals == TeamSize) return (Tick+1)*Dt;
            }
        }
    }
    for (int Lane = 0; Lane < TeamSize; ++Lane)
        if (!Arrived[Lane]) std::printf("Stalled lane %d at %.1f,%.1f\n",Lane,Positions[Lane].X,Positions[Lane].Y);
    return 10;
}

static bool Recover(Point P)
{
    for (int I = 0; I < 120; ++I)
    {
        Point Step = Approach(P,0,0,nullptr,0)*34;
        if (!Clear(P,P+Step,42)) { std::printf("Hit %.1f %.1f d %.1f %.1f\n",P.X,P.Y,Step.X,Step.Y); return false; }
        P = P+Step;
        if (P.Length() < Radius) return true;
    }
    std::printf("Unrecovered %.1f %.1f\n",P.X,P.Y);
    return false;
}

// Five opponents converge on one stationary player, starting one lane apart.
// Exercise the same sightline from both ends with a 100 ms decision interval.
static void CheckSpacing(float Side)
{
    Point Line[TeamSize]{};
    for (int I=0; I<TeamSize; ++I)
        Line[I] = {Side*110, Side*LaneY(I)};
    for (int Tick=0; Tick<30; ++Tick)
    {
        Point Next[TeamSize]{};
        for (int I=0; I<TeamSize; ++I)
        {
            Point Others[TeamSize]{}; // Include the player at (0,0).
            int N = 1;
            for (int J=0; J<TeamSize; ++J)
                if (I!=J) Others[N++] = Line[J];
            const auto Step = Engage(Line[I],{},Others,N);
            Next[I] = Line[I] + Step*34;
            assert(Next[I].Length() < Radius);
            for (int J=0; J<I; ++J)
                assert((Next[I]-Next[J]).Length() >= 84);
        }
        std::copy(Next,Next+TeamSize,Line);
    }
    for (const auto& P : Line) std::printf("Slot center (%.1f,%.1f) distance %.1f\n",P.X,P.Y,P.Length());
    std::fflush(stdout);
    float MinGap = Radius;
    for (int I=0; I<TeamSize; ++I)
    {
        assert(Line[I].Length() >= 155 && Line[I].Length() <= 310);
        for (int J=0; J<I; ++J)
            MinGap = std::min(MinGap,(Line[I]-Line[J]).Length());
    }
    std::printf("On-point minimum bot spacing %.1f cm, center distance %.1f cm\n",MinGap,Line[0].Length());
    std::fflush(stdout);
    assert(MinGap > 125);
}

static void GuardPressure(float Sign,int Lane,bool Turn)
{
    Point Here{228*Sign,0}, Target{}, Facing{Sign,0};
    int Bypassed=0;
    for (int Tick=0; Tick<16; ++Tick)
    {
        if (Turn) Facing=Here.Unit();
        const auto Tangent=GuardStep(Here,Target,Facing,Lane,true);
        if (Tangent.Length()<.1f) ++Bypassed;
        const auto Step=Engage(Here,Target,&Target,1,{},Tangent);
        Here=Here+Step*34;
        assert(Here.Length()>=185.f && Here.Length()<=300.f);
        if (!Tick) assert(Here.Y*Sign*(Lane==3 ? -1 : 1)>30);
    }
    std::printf("Guard lane %d mirror %.0f turning %d bypass decisions %d/16\n",Lane,Sign,int(Turn),Bypassed);
    if (Turn) assert(Bypassed==0);
    else assert(Bypassed>=5);
}

static void DecisionTiming()
{
    for (const int Hz : {30,45,60,64,96,120,128,144,240})
    {
        double Deadline=0;
        int Decisions=0;
        for (int Frame=0; Frame<Hz*60; ++Frame)
        {
            const float Now=200.f+float(Frame)/Hz;
            if (!DecisionDue(Deadline,Now)) continue;
            const double Lag=Now-(200.+.1*Decisions);
            assert(Lag>=-.0001 && Lag<=1./Hz+.0001);
            assert(!DecisionDue(Deadline,Now));
            ++Decisions;
        }
        assert(Decisions==600);
    }
    double Deadline=0;
    assert(DecisionDue(Deadline,0.f));
    assert(!DecisionDue(Deadline,.097f));
    assert(DecisionDue(Deadline,.12f));
    assert(DecisionDue(Deadline,.20f));
    assert(DecisionDue(Deadline,2.39f));
    assert(!DecisionDue(Deadline,2.4f));
    assert(DecisionDue(Deadline,2.49f));
    Deadline=0.;
    assert(DecisionDue(Deadline,2.50f));
}

int main()
{
    for (float Sign : {-1.f,1.f})
    {
        const Point Here{220*Sign,0}, Axis{Sign,0};
        const auto Left=RecoveryStep(Here,{},Axis,1,.4f);
        const auto Right=RecoveryStep(Here,{},Axis,2,.4f);
        assert(Left.Y*Sign<0 && Right.Y*Sign>0);
        assert(Engage(Here,{},nullptr,0,{},Right).Y*Sign>.9f);
        assert(RecoveryStep(Here,{},Axis,0,.4f).Length()==0);
        assert(RecoveryStep(Here,{},Axis,1,.1f).Length()==0);
        assert(RecoveryStep(Here,{},Axis,1,.6f).Length()==0);
        assert(RecoveryStep(Here,{},Point{0,1},1,.4f).Length()==0);
        assert(RecoveryStep(Here*1.3f,{},Axis,1,.4f).Length()==0);
        assert(RecoveryStep(Here*.6f,{},Axis,1,.4f).Length()==0);
    }
    DecisionTiming();
    for (float Sign : {-1.f,1.f}) for (int Lane : {3,4})
    {
        GuardPressure(Sign,Lane,false);
        GuardPressure(Sign,Lane,true);
    }
    assert(GuardStep({220,0},{},{1,0},3,false).Length()==0);
    assert(GuardStep({220,0},{},{1,0},2,true).Length()==0);
    assert(GuardStep({350,0},{},{1,0},3,true).Length()==0);
    assert(GuardStep({220,0},{},{-1,0},3,true).Length()==0);
    const Point Peer{220,103};
    assert(Engage({220,0},{},&Peer,1,{},{0,1}).Y<.6f);
    const Point Rim{0,590};
    assert((Rim+Engage(Rim,{220,590},nullptr,0,{},{0,1})*65).Length()<=Radius);
    assert(Guide({0,0}).Length()==0 && Guide({514,0}).Length()==0);
    assert(Compass({1,0},0).Y==-1 && Compass({-1,0},0).Y==1);
    assert(Compass({0,1},0).X==1 && Compass({1,0},1.5707963f).X<-.999f);
    for (int Lane=0; Lane<StressSize; ++Lane)
    {
        auto P = Entry(0,Lane,true);
        Point Here{P.X,P.Y};
        for (int Tick=0; Tick<60 && Here.Length()>=Radius; ++Tick)
        {
            const Point Route = Guide(Here);
            assert((Route+Guide(Here*(-1.f))).Length()<.001f);
            const Point Next = Here+Route*34;
            assert(Clear(Here,Next,42));
            Here = Next;
        }
        assert(Here.Length()<Radius && Guide(Here).Length()==0);
    }
    int Starts = 0;
    // The larger point absorbs previous off-point samples. Retain every
    // 25 cm start and check both half steps on a 12.5 cm grid.
    for (float X=-1750; X<=1750; X+=12.5f)
        for (float Y=-1250; Y<=1250; Y+=12.5f)
        {
            const Point Spawn{float(X),float(Y)};
            if (Spawn.Length()<Radius || !Clear(Spawn,Spawn,42)) continue;
            ++Starts;
            for (float Stride : {11.33f,22.6f,34.f,45.2f})
            {
                Point Here = Spawn;
                for (int Step=0; Step<300 && Here.Length()>=Radius; ++Step)
                {
                    const Point Direction = Guide(Here);
                    const Point Next = Here+Direction*Stride;
                    assert(Direction.Length()>.99f && Clear(Here,Next,42));
                    Here = Next;
                }
                assert(Here.Length()<Radius);
            }
        }
    std::printf("Guidance reached point from %d starts at four strides\n",Starts);
    assert(Starts>10000);
    CheckSpacing(1);
    CheckSpacing(-1);
    assert(Pillars().size() == 14);
    for (float Sign : {-1.f,1.f})
    {
        Point Here{0,0}, Close{110*Sign,0}, Hold{205*Sign,0}, Far{280*Sign,0};
        Point Wing{0,108*Sign}, Behind{-104*Sign,0};
        assert(Engage(Here,Close,nullptr,0).X*Sign < 0);
        assert(Engage(Here,Hold,nullptr,0).Length()==0);
        assert(Engage(Here,Far,nullptr,0).X*Sign > 0);
        assert(Engage(Here,Hold,&Wing,1).Y*Sign < 0);
        const Point Evade = Engage(Here,Close,&Behind,1);
        assert(std::abs(Evade.Y) > .6f);
        assert((Behind-Evade*50).Length() >= 90);
        assert((Close-Evade*34).Length() > Close.Length());
        // A direct runner should draw lateral footwork. A retreating player
        // should still be pursued. Both behaviors must mirror across ends.
        const auto Cross = Engage(Here,Far,nullptr,0,{-425.f*Sign,0});
        assert(std::abs(Cross.Y)>.65f);
        const auto Chase = Engage(Here,Far,nullptr,0,{340.f*Sign,0});
        assert(Chase.X*Sign>.95f);
        const Point Shielded{0,100.f*Sign};
        const auto OpenSide = Engage(Here,Far,&Shielded,1,{-425.f*Sign,0});
        assert(OpenSide.Y*Sign<-.65f);
        const Point Edge{480*Sign,0};
        const auto Escape = Engage(Edge,{355*Sign,0},nullptr,0);
        assert((Edge+Escape*65).Length() < Radius);
    }
    for (int Side=0; Side<2; ++Side)
        for (int Lane=0; Lane<StressSize; ++Lane)
        {
            const auto P = Entry(Side,Lane,true);
            const Point Origin{P.X,P.Y}, Aim = Point{P.Forward,P.Right}.Unit();
            assert(!Clear(Origin,{},0)); // Keep cover from the point centre.
            assert(Clear(Origin,Origin+Aim*510,54));
            for (int Other=0; Other<StressSize; ++Other)
            {
                if (Lane==Other) continue;
                const auto Q = Entry(Side,Other,true);
                Point ToPeer{Q.X-P.X,Q.Y-P.Y};
                const float Along = std::clamp(ToPeer.Dot(Aim),0.f,510.f);
                assert((ToPeer-Aim*Along).Length()>84);
            }
        }
    int Missed = 0;
    for (const auto& Box : RouteBoxes())
        for (float S : {-1.f,1.f})
        {
            if (!Recover(Box.Center+Point{S*(Box.Half.X+43),0})) ++Missed;
            if (!Recover(Box.Center+Point{0,S*(Box.Half.Y+43)})) ++Missed;
        }
    std::printf("Cover recovery %d/64\n",64-Missed);
    std::fflush(stdout);
    assert(!Missed);
    for (bool Return : {false,true})
        for (bool Blocked : {false,true})
        {
            const float West = Wave(0,Return,Blocked);
            const float East = Wave(1,Return,Blocked);
            std::printf("Full wave return=%d blocker=%d west=%.2fs east=%.2fs\n",Return,Blocked,West,East);
            std::fflush(stdout);
            assert(West < 10 && West == East);
            for (int Interval : {6,7,8})
                for (bool Boosted : {false,true})
                {
                    const float A = Wave(0,Return,Blocked,Interval,Boosted);
                    const float B = Wave(1,Return,Blocked,Interval,Boosted);
                    std::printf("Interval %d rally %d W %.2f E %.2f\n",Interval,Boosted,A,B);
                    std::fflush(stdout);
                    assert(A < 10 && A == B);
                }
        }
}
