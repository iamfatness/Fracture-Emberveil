#pragma once
#include <cmath>
#include "VaelRules.h"

namespace FractureRules
{
    constexpr int TeamSize = 5;
    struct Roster
    {
        bool Occupied[2][TeamSize]{};
        bool Human[2][TeamSize]{};
        int Players[2]{};

        bool Add(int Side, int Lane, bool IsHuman)
        {
            if (Side < 0 || Side > 1 || Lane < 0 || Lane >= TeamSize || Occupied[Side][Lane])
                return false;
            Occupied[Side][Lane] = true;
            Human[Side][Lane] = IsHuman;
            if (IsHuman) ++Players[Side];
            return true;
        }

        int JoinSide() const
        {
            const int Side = Players[0] > Players[1] ? 1 : 0;
            return Players[Side] < TeamSize ? Side : -1;
        }

        int FreeLane(int Side, bool ReplaceBot) const
        {
            if (Side < 0 || Side > 1) return -1;
            for (int Lane = 0; Lane < TeamSize; ++Lane)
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
