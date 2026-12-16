#pragma once
#include <algorithm>
#include <cmath>

namespace CourtMarkers
{
    // All dimensions are in the HUD's scaled 720p coordinates.
    inline float FocusCost(float X,float Y,float HalfHeight,float Distance,bool Previous)
    {
        const float Radius=std::clamp(.54f*HalfHeight,20.f,138.f);
        const float Side=std::abs(X)/Radius;
        const float Vertical=std::abs(Y)/std::max(28.f,HalfHeight);
        if (Side>1.35f || Vertical>1.f) return -1.f;
        return Side+.45f*Vertical+.00055f*Distance+(Previous ? 0.f : .16f);
    }

    struct Style
    {
        float Width,Height;
        int Divisions;
    };

    inline Style HealthBar(bool Focus,float Fraction,bool Status)
    {
        if (Focus) return {68,6,4};
        if (Fraction<1.f || Status) return {38,4,1};
        return {0,0,0};
    }

    inline int Priority(bool Dawn,bool Focus,bool Injured,bool Status)
    {
        return Dawn ? 4 : Focus ? 3 : Status ? 2 : Injured ? 1 : 0;
    }
}
