#pragma once

namespace CourtAim
{
    struct Settings
    {
        int Sensitivity = 12;
        int Fov = 96;
        bool Invert = false;

        void Clamp()
        {
            Sensitivity = Sensitivity<1 ? 1 : Sensitivity>50 ? 50 : Sensitivity;
            Fov = Fov<80 ? 80 : Fov>110 ? 110 : Fov;
        }
        void Adjust(int Row,int Direction)
        {
            if (Row==0) Sensitivity += Direction;
            if (Row==1) Fov += Direction*2;
            if (Row==2) Invert = !Invert;
            Clamp();
        }
        float Look(float Delta,bool Horizontal) const
        {
            // SceneViewport already negates screen Y, so positive MouseY means up.
            return Delta*(.01f*Sensitivity)*(!Horizontal && Invert ? -1.f : 1.f);
        }
    };
}
