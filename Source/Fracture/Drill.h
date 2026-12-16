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
        // Sixth stress player starts one row back and returns opposite lane zero.
        if (Lane==StressSize-1)
            return Returning ? EntryPose{-1310.f*Sign,-510.f*Sign,Sign,.5f*Sign}
                             : EntryPose{-1580.f*Sign,0.f,Sign,0.f};
        if (!Returning || Lane < 0 || Lane >= TeamSize)
            return {-1440.f*Sign,Sign*LaneY(Lane),Sign,-Sign*LaneY(Lane)/1440.f};
        // Same five slots as Basalt stageReturn, expressed in centimetres.
        constexpr float Lateral[] = {510.f,-365.f,365.f,-365.f,365.f};
        const float Y = Sign*Lateral[Lane];
        const float Slope = Lane < 3 ? .5f : .4f;
        return {Sign*(Lane < 3 ? -1310.f : -1455.f),Y,Sign,Y > 0 ? -Slope : Slope};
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
