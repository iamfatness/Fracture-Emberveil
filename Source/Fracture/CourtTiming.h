#pragma once

namespace FractureTiming
{
    // Non-overlapping wall-clock windows. Include the crossing interval even on stalls.
    struct Window
    {
        double Last = -1, Start = -1, Peak = 0;
        unsigned Count = 0;
        float Rate = 0, WorstMs = 0;

        bool Sample(double Now)
        {
            if (Last < 0 || Now < Last)
            {
                *this = Window{};
                Last = Start = Now;
                return false;
            }
            if (Now == Last) return false;
            const double Gap = Now - Last;
            if (Gap > Peak) Peak = Gap;
            ++Count;
            Last = Now;
            const double Elapsed = Now - Start;
            if (Elapsed < 1.) return false;
            Rate = float(Count / Elapsed);
            WorstMs = float(Peak * 1000.);
            Count = 0;
            Peak = 0;
            Start = Now;
            return true;
        }
    };
}
