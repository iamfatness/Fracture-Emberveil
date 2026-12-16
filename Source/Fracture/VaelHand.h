#pragma once
#include <algorithm>
#include <cmath>

namespace VaelHand
{
    inline float Saturate(float V) { return std::fmin(1.f,std::fmax(0.f,V)); }
    inline float Ease(float V)
    {
        V = Saturate(V);
        return V*V*(3.f-2.f*V);
    }

    inline float Pulse(float Age,float Rise,float Hold,float End)
    {
        return Ease(Age/Rise)*(1.f-Ease((Age-Hold)/(End-Hold)));
    }

    // Recover before the fastest repeat with Forge Heart and Bellows.
    inline float FanCut(float Age) { return Pulse(Age,.085f,.107f,.245f); }
    inline float FanSnap(float Age) { return Pulse(Age,.037f,.09f,.22f); }

    struct Pose
    {
        float X,Y,Z,Pitch,Yaw,Roll,Open;
    };

    constexpr float SweepPeriod = .56f/.9f;
    constexpr float BufferWindow = .080f;

    struct SweepBuffer
    {
        float Pressed = -1.f;
        enum Action { Wait, Buffered, Repeat };
        Action Next(float Now,float Ready,bool Held)
        {
            // A queued press owns the next activation even if the release
            // packet is still travelling. Only subsequent cycles can repeat.
            if (Consume(Now,Ready)) return Buffered;
            return Held && Now>=Ready ? Repeat : Wait;
        }
        void Press(float Now, float Ready)
        {
            if (Pressed < 0 && Now < Ready && Ready-Now <= BufferWindow)
                Pressed = Now;
        }
        bool Consume(float Now, float Ready)
        {
            if (Pressed < 0 || Now < Ready) return false;
            const bool Fresh = Now-Ready <= .05f && Now >= Pressed;
            Pressed = -1.f;
            return Fresh;
        }
    };

    struct Motion
    {
        float Step = 0, Blend = 0, Landing = 0, Fall = 0, Lean = 0;
        float Lift = 0, Impact = 0, FastForward = 0, SlowForward = 0, FastSide = 0;
        // The owner can wind up locally. Only replicated swings drive the strike.
        float PressAge = 1.f, PriorSwing = -1.f, Prep = 0.f;
        bool Begin(float Now, float LastSwing)
        {
            // Use local elapsed time for a follow-up to a confirmed press.
            // The replicated swing can be younger by a full network round trip.
            const float Open = SweepPeriod-BufferWindow;
            const float Age = Now-LastSwing;
            const bool Follow = PressAge >= Open && PressAge < .75f &&
                LastSwing > PriorSwing && Age >= Open-.160f;
            if (PressAge < .32f || (LastSwing >= 0 && Age < Open && !Follow)) return false;
            PriorSwing = LastSwing;
            PressAge = 0;
            return true;
        }
        Pose Update(float Dt, float Now, float Speed, float Side, bool Air, float Vertical,
                    float LastSwing, float VeilUntil, float RallyUntil, float DawnUntil, bool Contact=false, float ForwardSpeed=0.f)
        {
            // Local movement shifts the glove, never the camera or the aiming transform.
            const float Follow = 1.f-std::exp(-12.f*Dt);
            if (Air) Fall = std::fmax(Fall,Saturate(-Vertical/420.f));
            else if (Fall>0)
            {
                Impact = Fall;
                Fall = 0;
            }
            // Resolve the load over several frames, including when air velocity
            // resets to zero on contact. Only the carried equipment moves.
            const float Quick = 1.f-std::exp(-32.f*Dt);
            Lift += Quick*((Air ? std::clamp(Vertical/420.f,-1.f,1.f) : 0.f)-Lift);
            Landing += Quick*(Impact-Landing);
            Impact *= std::exp(-12.f*Dt);
            const float Forward = std::clamp(ForwardSpeed/340.f,-1.f,1.f);
            FastForward += Quick*(Forward-FastForward);
            SlowForward += (1.f-std::exp(-8.f*Dt))*(Forward-SlowForward);
            FastSide += Quick*(std::clamp(Side/340.f,-1.f,1.f)-FastSide);
            Blend += Follow*((Air ? 0.f : Saturate(Speed/340.f))-Blend);
            Lean += Follow*(std::clamp(Side/340.f,-1.f,1.f)-Lean);
            if (!Air) Step = std::fmod(Step+Dt*Speed*.032f,6.2831853f);
            const float Stride = std::sin(Step)*Blend;
            const float Bob = std::cos(2*Step)*Blend;
            const float Breath = std::sin(Now*2.6f)*(1.f-Blend);
            const float Age = LastSwing<0 ? 10.f : Now-LastSwing;
            PressAge = std::fmin(1.f,PressAge+Dt);
            if (LastSwing > PriorSwing || PressAge >= .32f)
                Prep = std::fmax(0.f,Prep-Dt/.07f);
            else
            {
                // Start the local wrist response on the first input frame,
                // including when the server can reply by the next frame.
                const float Rise=.10f+.90f*Ease(PressAge/.047f);
                Prep=.65f*Rise*(1.f-Ease((PressAge-.16f)/.14f));
            }
            const float Load = std::fmax(Prep,Pulse(Age,.052f,.056f,.14f));
            // A glancing miss carries through. A confirmed sweep checks the wrist
            // at extension, rebounds, then drops back under the outbound arc.
            const bool Hit = Contact && LastSwing>=0;
            const float Sweep = Hit ? Pulse(Age-.035f,.112f,.186f,.475f)
                                    : Pulse(Age-.045f,.145f,.214f,.505f);
            const float Recoil = Hit ? Pulse(Age-.151f,.054f,.070f,.185f) : 0.f;
            const float Recover = Pulse(Age-.19f,.13f,.18f,.36f);
            const float Fist = std::fmax(Prep,Pulse(Age,.07f,.27f,.53f));
            const float Guard = Pulse(Now-VeilUntil+2,.14f,1.82f,2.f);
            const float Rally = Pulse(Now-RallyUntil+2,.18f,.25f,.62f);
            const float Dawn = DawnUntil>0 ? Pulse(Now-DawnUntil+4.5f,.32f,.5f,.98f) : 0;
            const float Cast = std::fmax(Rally,Dawn);
            const float Brace = Guard*(1.f-Fist);
            const float Raise = Cast*(1.f-Fist);
            // Lag the torso on acceleration and carry through on release.
            // Leave the authored contact and guard silhouettes intact.
            const float Free = (1.f-std::fmax(Fist,Cast))*(1.f-Guard);
            const float Surge = Free*(SlowForward-FastForward);
            const float Bank = Free*(Lean-FastSide);
            return {
                43.f + 4.f*Surge + .65f*Bob - 3.f*Load + 10.f*Sweep + 4.f*Raise - 4.2f*Recoil - 2.2f*Recover,
                23.f + 1.8f*Bank + 1.15f*Stride - 1.6f*Lean + 3.f*Load - 32.f*Sweep + 3.2f*Recoil - 4.f*Brace + 3.f*Raise,
                -19.f + 1.7f*Surge + .55f*Bob + .35f*Breath - 2.1f*Lift - 4.6f*Landing - 2.f*Load + 3.f*Sweep + 1.8f*Recoil - 3.4f*Recover + 6.f*Brace + 9.f*Raise,
                5.f*Surge + 1.6f*Bob - 4.f*Lift - 10.f*Landing + 6.f*Brace + 10.f*Raise - 12.f*Sweep + 8.f*Recoil - 5.f*Recover,
                2.f*Stride + 6.f*Load - 48.f*Sweep + 8.f*Brace - 12.f*Raise,
                -6.f*Bank + 3.f*Stride + 4.f*Lean - 10.f*Load + 27.f*Sweep - 11.f*Recoil + 9.f*Recover - 22.f*Brace + 20.f*Raise,
                Saturate((.5f+.035f*Breath-.08f*Blend+.28f*Brace+.55f*Raise)*(1.f-Fist))
            };
        }
    };
}
