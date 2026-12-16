#pragma once
#include <cmath>

namespace VaelMotion
{
    enum Clip { Idle, Walk, Run, Jump, Guard, Sweep, Count };

    struct Pose
    {
        Clip Action;
        float Rate;
        // Time-driven actions sample a normalized pose from replicated state.
        // Negative phase means to let the local locomotion loop advance.
        float Phase;
    };

    inline Pose Select(float Now, float LastSwing, float VeilUntil, bool Airborne,
                       float VerticalSpeed, float Speed, Clip Previous)
    {
        const float Age = Now - LastSwing;
        if (LastSwing >= 0 && Age >= 0 && Age < .56f)
            return {Sweep, 0, Age/.56f};
        if (VeilUntil > Now)
            return {Guard, 0, std::fmax(0.f,1.f-(VeilUntil-Now)*.5f)};
        if (Airborne)
            return {Jump, 0, std::fmax(0.f,std::fmin(1.f,.5f-VerticalSpeed/840.f))};

        // Hysteresis avoids repeatedly restarting a loop at a speed boundary.
        if (Speed < (Previous == Idle ? 12.f : 6.f)) return {Idle,1,-1};
        const bool Running = Speed >= (Previous == Run ? 190.f : 220.f);
        const float Rate = Speed / (Running ? 340.f : 120.f);
        return {Running ? Run : Walk,std::fmin(1.8f,std::fmax(.45f,Rate)),-1};
    }
}
