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

int main()
{
    assert(Pillars().size() == 14);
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
