#pragma once
#include <cmath>

namespace VaelMotion
{
    enum Clip { Idle, Walk, Run, Jump, Guard, Sweep, Count };

    inline float Ease(float T)
    {
        T = std::fmax(0.f,std::fmin(1.f,T));
        return T*T*(3.f-2.f*T);
    }

    inline float Stagger(unsigned int Seed)
    {
        return float((Seed*2654435761u)>>16)/65536.f;
    }

    struct Heading
    {
        float Forward = 1, Right = 0;
        void Advance(float F, float R, float Dt)
        {
            const float Speed = std::hypot(F,R);
            const float DF = (Speed>1 ? F/Speed : 1.f)-Forward;
            const float DR = (Speed>1 ? R/Speed : 0.f)-Right;
            // Limit ankle sweep on a hard reversal. Retain the short easing tail.
            const float Weight = std::fmin(1.f-std::exp(-Dt/.055f),
                6.f*Dt/std::fmax(.001f,std::hypot(DF,DR)));
            Forward += Weight*DF;
            Right += Weight*DR;
        }
    };

    // Shorter lateral reach needs a faster cadence to match ground travel.
    // Derive it from smoothed heading so a reversal never resets the phase.
    inline float Cadence(float Base,float Right)
    {
        return std::fmin(1.8f,Base*(1.30f+.27f*Right*Right));
    }

    struct Expression
    {
        float Blink, Flinch, Tension;
    };

    inline Expression Face(float Clock, float HitAge, float Strength, float SwingAge, bool Guarding)
    {
        // Two different intervals per cycle. Never restart a blink on a clip change.
        const float T = std::fmod(Clock,7.9f);
        auto Blink = [](float Age) { return Ease(Age/.064f)*(1-Ease((Age-.088f)/.105f)); };
        const float Flinch = Strength*Ease(HitAge/.048f)*(1-Ease((HitAge-.052f)/.19f));
        const float Effort = Ease(SwingAge/.17f)*(1-Ease((SwingAge-.22f)/.30f));
        return {Blink(T-1.14f)+Blink(T-4.38f),Flinch,std::fmax(Effort,Guarding?.5f:0.f)};
    }

    struct Pose
    {
        Clip Action;
        float Rate;
        // Time-driven actions sample a normalized pose from replicated state.
        // Negative phase means to let the local locomotion loop advance.
        float Phase;
    };

    // Keep allied cues outside the friendly sightline mask and suppress stale swings.
    inline bool ShowCast(float Age, float Distance, bool Rival)
    {
        return Age>=0 && Age<=.14f && Distance>=(Rival ? 150.f : 310.f) && Distance<=1200.f;
    }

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
