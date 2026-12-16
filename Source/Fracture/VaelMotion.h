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

    // Compare short and long velocity averages to track a change of weight
    // without amplifying single-frame velocity spikes from simulated proxies.
    struct Balance
    {
        float FastF=0, FastR=0, SlowF=0, SlowR=0, Pitch=0, Bank=0;
        void Advance(float F,float R,float Dt,bool Ground,bool Acting)
        {
            const float Scale = Ground ? 1.f/std::fmax(340.f,std::hypot(F,R)) : 0.f;
            const float Fast=1.f-std::exp(-25.f*Dt), Slow=1.f-std::exp(-7.f*Dt);
            FastF+=Fast*(F*Scale-FastF);
            FastR+=Fast*(R*Scale-FastR);
            SlowF+=Slow*(F*Scale-SlowF);
            SlowR+=Slow*(R*Scale-SlowR);
            const float Follow=(1.f-std::exp(-22.f*Dt));
            const float Amount=Ground ? (Acting ? .25f : 1.f) : 0.f;
            auto Lean=[Amount](float A,float B) {
                return Amount*std::fmax(-.18f,std::fmin(.18f,.065f*A+.22f*(A-B)));
            };
            Pitch+=Follow*(Lean(FastF,SlowF)-Pitch);
            Bank+=Follow*(Lean(FastR,SlowR)-Bank);
        }
    };

    // A signed distance clock retraces the same step on a reversal. Each
    // ankle travels against the body for 36 cm, then lifts and comes back.
    struct SideStep
    {
        static constexpr float CycleCm = 120.f;
        static constexpr float Support = 36.f/CycleCm;
        float Phase=0, Blend=0;
        struct Target { float Width, Height; bool Down; };
        void Advance(float Forward,float Right,float Dt,bool Moving)
        {
            const float Speed=std::hypot(Forward,Right);
            const float Side=std::fabs(Right)/std::fmax(1.f,Speed);
            const float Goal=Moving ? Ease((Side-.72f)/.24f)*Ease((Speed-45.f)/115.f) : 0.f;
            Blend+=std::fmin(8.f*Dt,std::fmax(-8.f*Dt,Goal-Blend));
            if (Moving)
            {
                Phase+=Right*Dt/CycleCm;
                Phase-=std::floor(Phase);
            }
        }
        Target Foot(bool Right) const
        {
            float T=Phase+(Right ? 0.f : .5f);
            T-=std::floor(T);
            const float U=(T-Support)/(1.f-Support);
            // Ramp world velocity up and down during the first and last
            // 21 cm of swing travel. The area under this trapezoid is a
            // complete cycle, with zero world velocity at either landing.
            constexpr float AirCm = CycleCm*(1.f-Support);
            constexpr float Ramp = AirCm*.25f;
            const float D = AirCm*std::fmin(U,1.f-U);
            const float Distance = CycleCm/(AirCm-Ramp)*
                (D<Ramp ? D*D/(2.f*Ramp) : D-Ramp*.5f);
            const float Progress = (Distance-D)/(CycleCm*Support);
            const float Travel = T<=Support ? T/Support : U<.5f ? 1.f-Progress : Progress;
            const float Lift=T<=Support ? 0.f : std::sin(3.14159265f*U);
            return {18.f+36.f*(Right ? 1.f-Travel : Travel),10.f+15.f*Lift*Lift,T<=Support};
        }
    };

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
