#pragma once
#include <cmath>

namespace FractureRules
{
    constexpr float DawnWarning = .5f;
    constexpr float DawnProtection = 4.f;
    constexpr float DawnDuration = DawnWarning+DawnProtection;
    constexpr float FieldRadius = 500.f;
    inline bool GuardActive(float Remaining)
    {
        return Remaining>0 && Remaining<=DawnProtection;
    }

    constexpr float Radius = 625.f;
    constexpr float Terrace = 765.f;
    static_assert(Terrace-95.f-Radius>=42.f);
    constexpr float Health = 320.f;
    enum Input { Sweep, Veil, Rally, Dawn, Count };

    // Store just the direction at impact. No ongoing attacker tracking.
    inline unsigned char Sector(float Yaw)
    {
        return static_cast<unsigned char>((int(std::round(Yaw/22.5f))%16+16)%16);
    }

    // One owner-only byte. Low four bits are relative sectors at impact.
    constexpr unsigned char FallOnPoint = 16, FallBlocked = 32, FallBypassed = 64;
    inline unsigned char FallSummary(float RelativeYaw,bool Inside,bool VeilUp,bool Blocked)
    {
        return Sector(RelativeYaw) | (Inside ? FallOnPoint : 0) |
            (VeilUp ? (Blocked ? FallBlocked : FallBypassed) : 0);
    }

    inline bool Sheltered(int Side, float X, float Until, float Now)
    {
        return Until > Now && (Side ? X : -X) >= 1260.f;
    }

    inline float WaveWait(float Time)
    {
        return 2.95f + (3.f - std::fmod(Time, 3.f));
    }

    inline float Speed(float SlowFraction, bool Rallying, bool Returning)
    {
        // Steadfast halves incoming slow penalties.
        return 340.f * (1.f - .5f * SlowFraction) * (Rallying ? 1.25f : 1.f)
            * (Returning ? 1.33f : 1.f);
    }

    inline bool InsideSweep(float Forward, float Lateral, float Height, float PitchRadians)
    {
        const float D2 = Forward * Forward + Lateral * Lateral;
        return Forward > 0 && D2 <= 310.f * 310.f && Lateral * Lateral <= D2 * .78f * .78f
            && std::abs(42.f + Forward * std::tan(PitchRadians) - Height) <= 146.f;
    }

    // Only the server supplies the delay. Ignore local traffic and cap the
    // allowance even when a connection stalls.
    inline float SweepLookback(float PingMs)
    {
        if (!std::isfinite(PingMs) || PingMs<20.f) return 0.f;
        return PingMs>=100.f ? .060f : PingMs*.0006f;
    }

    struct SweepHistory
    {
        struct Sample { float Time, X, Y; };
        Sample Trail[16]{};
        int Next = 0, CountUsed = 0;

        void Record(float Time,float X,float Y)
        {
            if (CountUsed)
            {
                const Sample& Prev = Trail[(Next+15)%16];
                if (Time<=Prev.Time || Time-Prev.Time>.040f ||
                    std::hypot(X-Prev.X,Y-Prev.Y)>32.f) CountUsed=0;
            }
            Trail[Next]={Time,X,Y};
            Next=(Next+1)%16;
            if (CountUsed<16) ++CountUsed;
        }

        bool Earlier(float Now,float Delay,float X,float Y,Sample& Out) const
        {
            if (!(Delay>0 && Delay<=.060f)) return false;
            const float At=Now-Delay;
            Sample Newer{Now,X,Y};
            for (int I=0; I<CountUsed; ++I)
            {
                const Sample& Older=Trail[(Next+15-I)%16];
                const float Span=Newer.Time-Older.Time;
                if (Span<0 || Span>.040f || std::hypot(Newer.X-Older.X,Newer.Y-Older.Y)>32.f) return false;
                if (Older.Time<=At && Span>0)
                {
                    const float T=(At-Older.Time)/Span;
                    Out={At,Older.X+(Newer.X-Older.X)*T,Older.Y+(Newer.Y-Older.Y)*T};
                    return std::hypot(Out.X-X,Out.Y-Y)<=24.f;
                }
                Newer=Older;
            }
            return false;
        }
    };

    // Horizontal 140 degree arc. Equality at either edge counts as covered.
    inline bool VeilFaces(float Forward, float Lateral)
    {
        constexpr float Cos70 = .3420201433f;
        return Forward>0 && Forward>=Cos70*std::hypot(Forward,Lateral);
    }

    // Source and ally are in the guarding player's yaw frame, in cm.
    // The incoming segment must cross the active front within its width.
    inline bool ScreensAlly(float SX,float SY,float SZ,float AX,float AY,float AZ)
    {
        if (!VeilFaces(SX,SY) || AX> -45.f || std::abs(AY)>105.f ||
            std::hypot(AX,AY)>220.f || std::abs(AZ)>90.f) return false;
        const float T=SX/(SX-AX);
        return std::abs(SY+(AY-SY)*T)<=85.f && std::abs(SZ+(AZ-SZ)*T)<=90.f;
    }

    // Combine contacts without depending on actor order. A mixed sweep
    // keeps its ordinary hit count instead of attributing one result to all.
    enum Contact : unsigned char { PlainHit=1, VeilReduced=2, DawnReduced=4, VeilBypassed=8 };
    inline Contact ContactType(bool VeilUp,bool Veiled,bool Guarded)
    {
        return Veiled ? VeilReduced : Guarded ? DawnReduced : VeilUp ? VeilBypassed : PlainHit;
    }

    inline bool RecentImpact(float Now,float Stamp)
    {
        const float Age=Now-Stamp;
        return Age>=-.1f && Age<.68f;
    }

    // A 16-sector compass wraps at north. Adjacent notches would overlap.
    inline bool SeparateArcs(unsigned char A,unsigned char B)
    {
        const int Gap=std::abs(int(A)-int(B));
        return Gap>=2 && Gap<=14;
    }

    // Keep one other direction. A bypass stays visible through a burst
    // of frontal hits, without extending the original warning lifetime.
    inline void RememberImpact(float Now,unsigned char Incoming,float LastAt,
        unsigned char LastSector,unsigned char LastKind,float& OtherAt,unsigned char& Other)
    {
        if (!RecentImpact(Now,LastAt) || !SeparateArcs(Incoming,LastSector)) return;
        if (RecentImpact(Now,OtherAt) && (Other>>4)==VeilBypassed &&
            SeparateArcs(Incoming,Other&15) && LastKind!=VeilBypassed) return;
        OtherAt=LastAt;
        Other=static_cast<unsigned char>((LastKind<<4)|LastSector);
    }

    inline float SweepDamage(bool Veiled, bool Guarded)
    {
        return 39.f * (Veiled ? .25f : Guarded ? .55f : 1.f);
    }
}
