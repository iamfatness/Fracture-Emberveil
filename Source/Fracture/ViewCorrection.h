#pragma once
#include <cmath>

namespace CourtView
{
    // Follow the previous visible position at the current velocity, but constrain
    // any departure from the engine's current pose. Never integrate across stops.
    struct ProxyContinuity
    {
        double X=0, Y=0, U=0, V=0, DX=0, DY=0;

        void Advance(double Dt,double MX,double MY,double VX,double VY,double Distance,bool Extended=false)
        {
            if (!(Dt>0 && Dt<.060 && Distance>=0 && Distance<20.))
            {
                *this={};
                return;
            }
            const double A=X+VX*Dt-MX, B=Y+VY*Dt-MY;
            const double Error=std::hypot(A,B);
            if (Error>=20.)
            {
                DX=DY=0;
            }
            else if (VX*VX+VY*VY<10000. || std::hypot(VX-U,VY-V)>40.)
            {
                // On a turn or stop, release only the visual displacement.
                // Never project the previous velocity into the new direction.
                const double Length=std::hypot(DX,DY);
                const double Release=std::fmin(.45,Dt*60.);
                const double Scale=Length>Release ? std::fmin(Length-Release,20.-Distance)/Length : 0.;
                DX*=Scale;
                DY*=Scale;
            }
            else
            {
                const double Memory=Extended ? .020 : .016;
                const double Limit=Extended ? 2. : 1.5;
                const double Weight=Error>0 ? std::fmin(std::exp(-Dt/Memory),std::fmin(Limit,20.-Distance)/Error) : 0.;
                DX=A*Weight;
                DY=B*Weight;
            }
            X=MX+DX;
            Y=MY+DY;
            U=VX;
            V=VY;
        }
    };

    // Carry a small part of the engine's horizontal correction into the
    // next visual frame. Do not feed it back into the network prediction data.
    struct VisualRemainder
    {
        double X = 0, Y = 0;

        double RateX = 0, RateY = 0;

        void Advance(double Dt, double DX, double DY, double Distance, bool Centered=false)
        {
            if (!(Dt>0 && Dt<.060 && Distance>=0 && Distance<20.))
            {
                *this = {};
                return;
            }
            if (Centered)
            {
                // Follow sustained correction without a persistent positional bias.
                // Only the difference from the recent rate needs smoothing.
                const double Weight = -std::expm1(-Dt/.030);
                RateX += Weight*(DX/Dt-RateX);
                RateY += Weight*(DY/Dt-RateY);
                DX -= RateX*Dt;
                DY -= RateY*Dt;
            }
            const double Memory = std::exp(-Dt/.012);
            X = (X+DX)*Memory;
            Y = (Y+DY)*Memory;
            const double Limit = std::fmin(20.-Distance,Centered ? .25 : .5);
            const double Length = std::sqrt(X*X+Y*Y);
            if (Length>Limit)
            {
                X *= Limit/Length;
                Y *= Limit/Length;
            }
        }
    };

    // Suppress frame-to-frame variation in horizontal correction speed.
    // As separation grows, discard velocity history and return to the capsule faster.
    struct ProxyCatchup
    {
        double VX = 0, VY = 0;

        void Advance(double Dt, double& X, double& Y)
        {
            const double Radius = std::sqrt(X*X + Y*Y);
            if (!(Dt>0 && Dt<.060 && Radius<=40.))
            {
                X = Y = VX = VY = 0;
                return;
            }
            const double Weight = Radius<=8. ? 0. : Radius>=14. ? 1. : (Radius-8.)/6.;
            const double Memory = (1.-Weight)*std::exp(-Dt/.012);
            const double Rate = (1.-Weight)/.090 + Weight/.040;
            const double Step = Dt*Rate;
            if (Step>=1.)
            {
                X = Y = VX = VY = 0;
                return;
            }
            VX = VX*Memory + X*Rate*(1.-Memory);
            VY = VY*Memory + Y*Rate*(1.-Memory);
            X -= Dt*VX;
            Y -= Dt*VY;
            if (X*X+Y*Y<.0001) X = Y = VX = VY = 0;
        }
    };

    // Exact critically damped response to horizontal network corrections.
    // Unreal supplies a new offset after each capsule correction.
    struct ProxySpring
    {
        double VX = 0, VY = 0;

        void Advance(double Dt, double& X, double& Y)
        {
            constexpr double Rate = 1./.033;
            const double Radius = std::sqrt(X*X+Y*Y);
            if (!(Dt>0 && Dt<.060 && Radius<=40.))
            {
                X = Y = VX = VY = 0;
                return;
            }
            const double Decay = std::exp(-Rate*Dt);
            const double BX = VX+Rate*X, BY = VY+Rate*Y;
            X = (X+Dt*BX)*Decay;
            Y = (Y+Dt*BY)*Decay;
            VX = (VX-Dt*Rate*BX)*Decay;
            VY = (VY-Dt*Rate*BY)*Decay;
            const double Length = std::sqrt(X*X+Y*Y);
            if (Length>18.)
            {
                X *= 18./Length;
                Y *= 18./Length;
            }
            if (Length<.01) X = Y = VX = VY = 0;
        }
    };

    // World-space camera translation only. Keep the eye inside the 42 cm capsule.
    struct Correction
    {
        static constexpr double Duration = .062;
        double X = 0, Y = 0, Z = 0, Remaining = 0;

        void Advance(double Dt, double Dx, double Dy, double Dz, bool Reference=false)
        {
            // Never trail a teleport, respawn or long stall.
            if (!(Dt > 0 && Dt < .1 && Dx*Dx+Dy*Dy+Dz*Dz <= 40.*40.))
            {
                *this = {};
                return;
            }
            // Ease the current residual to zero over a finite interval.
            // Only new replay corrections restart the clock. Ordinary movement
            // and mouse rotation never enter this filter.
            if (Dx || Dy || Dz) Remaining = Duration;
            const double Fraction = Remaining>Dt ? 1.-Dt/Remaining : 0.;
            const double Decay = Reference ? std::exp(-Dt/.023) : Fraction*Fraction;
            Remaining = std::fmax(0.,Remaining-Dt);
            X = (X-Dx)*Decay;
            Y = (Y-Dy)*Decay;
            Z = (Z-Dz)*Decay;
            const double Length = std::sqrt(X*X+Y*Y+Z*Z);
            if (Length < .01) *this = {};
            else if (Length > 12.)
            {
                X *= 12./Length;
                Y *= 12./Length;
                Z *= 12./Length;
            }
        }
    };
}
