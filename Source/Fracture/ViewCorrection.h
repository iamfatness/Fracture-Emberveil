#pragma once
#include <cmath>

namespace CourtView
{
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
        double X = 0, Y = 0, Z = 0;

        void Advance(double Dt, double Dx, double Dy, double Dz)
        {
            // Never trail a teleport, respawn or long stall.
            if (!(Dt > 0 && Dt < .1 && Dx*Dx+Dy*Dy+Dz*Dz <= 40.*40.))
            {
                *this = {};
                return;
            }
            const double Decay = std::exp(-Dt/.023);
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
