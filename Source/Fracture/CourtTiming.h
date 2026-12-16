#pragma once

namespace FractureTiming
{
    // Integrate a fixed displacement over movement timestamps. Replaying
    // an old move must yield the same fraction, independent of render time.
    constexpr float PushDuration=.325f;
    inline double PushProgress(double Age)
    {
        if (Age<=.085) return 0.;
        if (Age>=.325) return 1.;
        const double T=(Age-.085)/.240;
        return T*T*(3.-2.*T);
    }
    inline double PushStep(double Age,double Seconds)
    {
        return Seconds>0 ? PushProgress(Age)-PushProgress(Age-Seconds) : 0.;
    }
    inline float MoveAge(float Stamp,float Start,float Period)
    {
        const float Age=Stamp-Start;
        return Period>0 && Age<-.5f*Period ? Age+Period : Age;
    }

    // Hold a completed gap for a second unless a larger one arrives.
    struct MoveGaps
    {
        double Last = -1, PeakAt = -1, Peak = 0;
        double RecentMs(double Now) const
        {
            return Now >= PeakAt && Now - PeakAt < 1. ? Peak * 1000. : 0.;
        }
        void Receive(double Now, bool Moving)
        {
            if (Now < Last || Now < PeakAt) *this = MoveGaps{};
            if (Moving && Last >= 0 && Now > Last && (Now - Last >= Peak || Now - PeakAt >= 1.))
            {
                Peak = Now - Last;
                PeakAt = Now;
            }
            Last = Moving ? Now : -1.;
        }
    };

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
