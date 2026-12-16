#pragma once
#include <cmath>
#include "VaelRules.h"

namespace FractureRules
{
    constexpr int TeamSize = 5;
    constexpr int StressSize = 6;
    // Seat identity survives a bot handoff. Record the current life only.
    struct LifeDamage
    {
        float First = 0;
        int Hits = 0, Sources = 0;
        unsigned Seen = 0;

        void Record(int Lane, float Now, int Limit = TeamSize)
        {
            if (Lane<0 || Lane>=Limit || Lane>=StressSize) return;
            const unsigned Bit = 1u << Lane;
            if (!Hits) First = Now;
            if (!(Seen & Bit)) ++Sources;
            Seen |= Bit;
            ++Hits;
        }
    };

    struct Roster
    {
        explicit Roster(int Size = TeamSize) : Limit(Size==StressSize ? StressSize : TeamSize) {}
        const int Limit;
        bool Occupied[2][StressSize]{};
        bool Human[2][StressSize]{};
        int Players[2]{};

        bool Add(int Side, int Lane, bool IsHuman)
        {
            if (Side < 0 || Side > 1 || Lane < 0 || Lane >= Limit || Occupied[Side][Lane])
                return false;
            Occupied[Side][Lane] = true;
            Human[Side][Lane] = IsHuman;
            if (IsHuman) ++Players[Side];
            return true;
        }

        int JoinSide() const
        {
            const int Side = Players[0] > Players[1] ? 1 : 0;
            return Players[Side] < Limit ? Side : -1;
        }

        int FreeLane(int Side, bool ReplaceBot) const
        {
            if (Side < 0 || Side > 1) return -1;
            for (int Lane = 0; Lane < Limit; ++Lane)
                if (!Occupied[Side][Lane] || (ReplaceBot && !Human[Side][Lane])) return Lane;
            return -1;
        }
    };

    inline float LaneY(int Lane)
    {
        // The gap between the spawn pillars is 550 cm. Keep a clear capsule radius at each edge.
        constexpr float Lanes[] = {0.f, -108.f, 108.f, -216.f, 216.f};
        return Lane >= 0 && Lane < TeamSize ? Lanes[Lane] : 0.f;
    }

    struct EntryPose
    {
        float X, Y, Forward, Right;
    };

    inline EntryPose Entry(int Side, int Lane, bool Returning)
    {
        const float Sign = Side ? -1.f : 1.f;
        if (!Returning && Lane==StressSize-1)
            return {-1580.f*Sign,0.f,Sign,0.f};
        if (!Returning || Lane < 0 || Lane >= StressSize)
            return {-1440.f*Sign,Sign*LaneY(Lane),Sign,-Sign*LaneY(Lane)/1440.f};
        // Aim through the near opening so a forward input clears the spawn pier.
        constexpr float X[] = {1580,1740,1740,1420,1420,1580};
        constexpr float Y[] = {385,-405,405,-365,365,-385};
        constexpr float Slope[] = {.85f,.85f,.85f,1.14f,1.14f,.85f};
        return {-X[Lane]*Sign,Y[Lane]*Sign,Sign,(Y[Lane]>0 ? -1.f : 1.f)*Slope[Lane]*Sign};
    }

    // Keep the ten decisions per second on their original schedule.
    // After a hitch take one fresh decision and drop missed turns.
    inline bool DecisionDue(double& Deadline,float Now)
    {
        constexpr double Period=.10;
        constexpr double Tolerance=.0001;
        if (Now+Tolerance<Deadline) return false;
        if (Deadline<=0. || Now+Tolerance>=Deadline+Period) Deadline=Now;
        Deadline+=Period;
        return true;
    }

    namespace Cass
    {
        constexpr float MaxHealth=215.f, Range=460.f;
        inline bool InsideFan(float Forward,float Side,float Height,float Pitch)
        {
            const float D2=Forward*Forward+Side*Side;
            return Forward>0 && D2<=Range*Range && Side*Side<=D2*.52f*.52f &&
                std::abs(42.f+Forward*std::tan(Pitch)-Height)<=146.f;
        }
        inline float Period(float Current,bool Forge)
        {
            return .36f/(Current<MaxHealth*.5f ? 1.1f : 1.f)/(Forge ? 1.3f : 1.f);
        }
        inline float Damage(int Rank,bool Crucible,bool Guard,bool Field)
        {
            const float Power=Crucible || Rank==0 ? 35.f : Rank==1 ? 17.5f : 0.f;
            return Power*(Guard ? .25f : Field ? .55f : 1.f);
        }
    }

    namespace Sera
    {
        constexpr float MaxHealth=180.f, Range=2200.f, Period=.24f, Radius=400.f;
        constexpr float DayRadius=600.f, DayActive=3.f, DayDuration=DayActive+DawnWarning;
        inline float DaySeconds(float Until,float Now,float Dt)
        {
            // Pay only for the part of this tick inside the active window.
            const float Overlap=std::fmin(Now,Until)-std::fmax(Now-Dt,Until-DayActive);
            // Suppress sub-frame rounding residue at the two boundaries.
            return Overlap>1.e-5f ? std::fmin(Overlap,Dt) : 0.f;
        }
        inline bool Within(float Distance,bool Visible,bool Day)
        {
            return Visible && Distance<=(Day ? DayRadius : Radius);
        }
        inline float Recovery(float Current,float Maximum,float Amount,bool Pressured=false)
        {
            if (Current<=0 || Current>=Maximum || Amount<=0) return 0;
            return std::fmin(Maximum-Current,Pressured ? .7f*Amount : Amount);
        }
        inline float Mend(float Current,float Maximum,bool Pressured=false)
        {
            return Recovery(Current,Maximum,Current<.4f*Maximum ? 36.8f : 32.f,Pressured);
        }
        inline float PulseDamage(bool Guard,bool Field)
        {
            return 17.f*(Guard ? .25f : Field ? .55f : 1.f);
        }
    }

    struct DrillInput
    {
        bool Attack, Defend, RallyTeam, CastDawn;
    };

    inline DrillInput Decide(float Range, float HP, bool OnPoint, bool Returning,
        bool AllyRally, bool AllyDawn, float Charge)
    {
        return {
            Range <= 300.f,
            Range <= 335.f && HP <= 250.f && !AllyDawn,
            !OnPoint && !Returning && !AllyRally && Range > 340.f,
            OnPoint && Range <= 420.f && !AllyDawn && Charge >= 100.f
        };
    }
}
