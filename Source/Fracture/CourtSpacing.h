#pragma once
#include <algorithm>
#include <cmath>

namespace CourtSpacing
{
    // Timing trial only. Preserve immediate movement near collision and
    // avoid holding an input during a potential finishing exchange.
    inline bool ImmediateMove(double DistanceSq,bool Ally,float Health)
    {
        const double Radius=!Ally && Health<=100.f ? 360. : 155.;
        return DistanceSq<=Radius*Radius;
    }

    struct Step
    {
        double X=0, Y=0;
        double Dot(Step B) const { return X*B.X+Y*B.Y; }
        Step operator-(Step B) const { return {X-B.X,Y-B.Y}; }
        Step operator*(double S) const { return {X*S,Y*S}; }
    };

    // The proxy is already about one return trip behind where the server
    // will process this input. Older replay moves need less extrapolation.
    inline double LeadSeconds(double PingMs,double ReplayAge)
    {
        if (!(PingMs>=20. && ReplayAge>=0.)) return 0.;
        return std::clamp(PingMs*.001-ReplayAge,0.,.065);
    }

    inline Step PredictedGap(Step Gap,Step Velocity,Step Wanted,double Seconds)
    {
        const double Speed2=Velocity.Dot(Velocity);
        if (!(Seconds>0. && Speed2>=10000. && Gap.Dot(Wanted)>0.)) return Gap;
        return Gap-Velocity*(-std::min(Seconds,18./std::sqrt(Speed2)));
    }

    // Each nearby player limits only the part of the step toward them.
    // Already inside the interval? Allow any step that opens the gap.
    struct Limits
    {
        struct Plane { Step N; double Room; };
        Plane Faces[12];
        int Count=0;
        void Add(Step Delta,double Z,double Travel,bool Ally=false,Step OtherTravel={},double ApproachSeconds=0.)
        {
            const double Gap=Ally ? 108. : 135.;
            const double D2=Delta.Dot(Delta);
            const double Check=Gap+Travel+(ApproachSeconds>0. ? 24. : 0.);
            if (std::abs(Z)>100. || D2<.0001 || D2>=Check*Check || Count>=12) return;
            const double D=std::sqrt(D2);
            const Step N=Delta*(1./D);
            // Follow a moving player without braking at their old position.
            // Allow at most one step of opening, never push a stationary owner.
            const double Opening=std::clamp(N.Dot(OtherTravel),0.,Travel);
            double Room=std::fmax(0.,D-Gap+Opening);
            // Ease only the closing component. Use a time constant so two
            // half steps preserve the same residual gap as one full step.
            if (ApproachSeconds>0. && D>Gap)
            {
                Room=Opening+(D-Gap)*(-std::expm1(-ApproachSeconds/.045));
                if (Room>=Travel) return;
            }
            Faces[Count++]={N,Room};
        }
        bool Allowed(Step S) const
        {
            for (int I=0;I<Count;++I)
                if (Faces[I].N.Dot(S)>Faces[I].Room+1.e-7) return false;
            return true;
        }
        Step Slide(Step Wanted) const
        {
            if (Allowed(Wanted)) return Wanted;
            // The closest legal point is on an edge or at an intersection.
            // Check both in the original coordinates so iteration order is immaterial.
            Step Best;
            double Error=Wanted.Dot(Wanted);
            auto Consider=[&](Step S)
            {
                const Step Diff=Wanted-S;
                const double E=Diff.Dot(Diff);
                if (E<Error && Allowed(S)) { Error=E; Best=S; }
            };
            for (int I=0;I<Count;++I)
            {
                const auto& A=Faces[I];
                Consider(Wanted-A.N*(Wanted.Dot(A.N)-A.Room));
                for (int J=0;J<I;++J)
                {
                    const auto& B=Faces[J];
                    const double Det=A.N.X*B.N.Y-A.N.Y*B.N.X;
                    if (std::abs(Det)>1.e-7)
                        Consider({(A.Room*B.N.Y-B.Room*A.N.Y)/Det,
                                  (B.Room*A.N.X-A.Room*B.N.X)/Det});
                }
            }
            return Best;
        }
    };
}
