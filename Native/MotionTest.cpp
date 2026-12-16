#include "../Source/Fracture/VaelMotion.h"
#include "../Source/Fracture/CourtAim.h"
#include "../Source/Fracture/CourtMarkers.h"
#include "../Source/Fracture/CourtSpacing.h"
#include "../Source/Fracture/VaelHand.h"
#include "../Source/Fracture/ViewCorrection.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace VaelMotion;
    assert(ResetMotion(-1,320) && ResetMotion(120,0) && ResetMotion(0,180));
    assert(!ResetMotion(130,180) && !ResetMotion(180,130));
    for (int Hz : {30,60,144,240})
    {
        // The wrist opens before the cut peaks. Both finish by the
        // fastest possible second input, including low-health acceleration.
        const float Repeat=.36f/1.1f/1.3f;
        assert(VaelHand::FanCut(-1)==0 && VaelHand::FanSnap(-1)==0);
        assert(VaelHand::FanSnap(.04f)>VaelHand::FanCut(.04f));
        assert(VaelHand::FanCut(Repeat)==0 && VaelHand::FanSnap(Repeat)==0);
        float Peak=0;
        for (int I=0; float(I)/Hz<Repeat; ++I)
            Peak=std::fmax(Peak,VaelHand::FanCut(float(I)/Hz));
        assert(Peak>.98f);
        for (float Speed : {340.f,390.f,415.f,539.5f})
        {
            GroundStep Run;
            for (int I=0; I<Hz; ++I) Run.Advance(Speed,0,1.f/Hz,true);
            assert(Run.Cycle()>=160 && Run.Cycle()<=200);
            if (Speed==340) assert(Run.Cycle()==160);
            if (Speed>=415) assert(Run.Cycle()>172);
            if (Speed>500) assert(Speed/Run.Cycle()<2.71f);
            int Pairs=0;
            for (int I=0; I<Hz; ++I)
            {
                const auto Before=Run.Foot(true);
                Run.Advance(Speed,0,1.f/Hz,true);
                const auto After=Run.Foot(true);
                if (Before.Down && After.Down)
                {
                    ++Pairs;
                    assert(std::abs(After.Depth-Before.Depth+Speed/Hz)<.002f);
                }
            }
            assert(Pairs>=4);
        }
        Drape Cloth;
        float Dt=1.f/Hz;
        for (int I=0; I<Hz/2; ++I) Cloth.Advance(0,340,0,0,Dt);
        assert(Cloth.Swing.Angle>.17f && Cloth.HemSwing.Angle>.28f);
        Cloth.Advance(0,-340,0,0,Dt);
        assert(Cloth.Swing.Angle>0 && Cloth.HemSwing.Angle>0);
        for (int I=0; I<Hz; ++I) Cloth.Advance(340,0,-400,360,Dt);
        assert(std::fabs(Cloth.Lift.Angle-.32f)<.001f);
        assert(std::fabs(Cloth.HemLift.Angle-.43f)<.001f);
        assert(Cloth.Swing.Angle<-.17f && Cloth.HemSwing.Angle<-.28f);
        for (int I=0; I<Hz; ++I) Cloth.Advance(0,0,0,0,Dt);
        assert(std::fabs(Cloth.HemLift.Angle)<.001f && std::fabs(Cloth.HemSwing.Angle)<.001f);
    }
    assert(Cadence(1,0)==1.30f);
    assert(Cadence(1,1)==Cadence(1,-1) && Cadence(1,1)>Cadence(1,0));
    assert(Cadence(1.6f,1)==1.8f);
    assert(ShowCast(0,150,true) && ShowCast(.14f,1200,false));
    assert(!ShowCast(.141f,300,true) && !ShowCast(-.01f,350,false));
    assert(!ShowCast(.04f,149,true) && !ShowCast(.04f,309,false));
    assert(ShowCast(.04f,310,false) && !ShowCast(.04f,1201,true));
    {
        using namespace CourtMarkers;
        assert(FocusCost(0,0,100,150,false)<FocusCost(0,0,100,600,false));
        assert(FocusCost(0,0,100,130,true)>=0);
        assert(FocusCost(3,0,100,200,true)<FocusCost(0,0,100,200,false));
        assert(FocusCost(90,0,100,200,true)<0);
        assert(FocusCost(200,0,255,180,true)>FocusCost(0,0,100,500,false));
        assert(FocusCost(200,0,255,180,false)<0);
        assert(FocusCost(200,0,255,225,true)>0);
        assert(FocusCost(200,0,255,256,true)<0);
        assert(FocusCost(240,0,255,180,true)<0);
        assert(FocusCost(200,260,255,180,true)<0);
        assert(FocusCost(0,130,100,200,true)<0);
        assert(HealthBar(false,1,false).Width==0);
        assert(HealthBar(false,.3f,false).Width>0);
        assert(HealthBar(false,1,true).Width>0);
        assert(HealthBar(true,1,false).Divisions==4);
        assert(Priority(true,false,false,true)>Priority(false,true,true,true));
        assert(Priority(false,true,false,false)>Priority(false,false,true,true));
    }
    {
        using namespace CourtSpacing;
        assert(ImmediateMove(155.*155.,true,320));
        assert(!ImmediateMove(156.*156.,true,50));
        assert(ImmediateMove(360.*360.,false,100));
        assert(!ImmediateMove(361.*361.,false,100));
        assert(!ImmediateMove(200.*200.,false,101));
        Limits L;
        L.Add({136,0},0,9);
        Step S=L.Slide({5,4});
        assert(std::abs(S.X-1)<1e-6 && S.Y==4);
        L.Add({0,137},0,9);
        S=L.Slide({5,4});
        assert(std::abs(S.X-1)<1e-6 && std::abs(S.Y-2)<1e-6);
        Limits Corner;
        Corner.Add({0,137},0,9);
        Corner.Add({136,0},0,9);
        for (int X=-8;X<=8;X++) for (int Y=-8;Y<=8;Y++)
        {
            Step W{double(X),double(Y)};
            S=L.Slide(W);
            const auto Diff=S-Corner.Slide(W);
            assert(Diff.Dot(Diff)<1e-9 && L.Allowed(S) && S.Dot(S)<=W.Dot(W)+1e-8);
        }
        assert(LeadSeconds(10,0)==0 && LeadSeconds(100,-1)==0);
        assert(LeadSeconds(100,0)==.065 && LeadSeconds(100,.12)==0);
        assert(std::abs(LeadSeconds(100,.09)-.01)<1e-8);
        for (int Hz : {30,60,144,240})
        {
            const double Dt=1./Hz;
            const Step Forward{340.*Dt,0}, Back{-340.*Dt,0};
            const Step Gap{108,0};
            assert(PredictedGap(Gap,{0,0},Forward,.065).X==108);
            assert(PredictedGap(Gap,{340,0},Back,.065).X==108);
            assert(PredictedGap(Gap,{340,0},Forward,.065).X==126);
            assert(PredictedGap(Gap,{-340,0},Forward,.065).X==90);
            const Step Cross=PredictedGap(Gap,{300,400},Forward,.065)-Gap;
            assert(std::abs(Cross.Dot(Cross)-324)<1e-8);
            for (double Speed : {340.,0.,-340.})
            {
                Limits Lane;
                Lane.Add(PredictedGap(Gap,{Speed,0},Forward,.065),0,Forward.X,true,{Speed*Dt,0});
                assert(Lane.Slide(Forward).X==(Speed>0 ? Forward.X : 0.));
                assert(Lane.Slide(Back).X==Back.X);
            }
        }
        Limits Party;
        Party.Add({108,0},0,9,true);
        Party.Add({0,112},0,9,true);
        Step Along=Party.Slide({3,6});
        assert(Along.X==0 && std::abs(Along.Y-4)<1e-6);
        assert(Party.Slide({-5,0}).X==-5);
        Limits Follow;
        Follow.Add({108,0},0,6,true,{6,0});
        assert(Follow.Slide({6,0}).X==6);
        Follow.Add({0,135},0,6,false,{4,2});
        assert(Follow.Slide({3,5}).Y==2);
        Limits Ease,Half,Second;
        Ease.Add({120,0},0,8,true,{},.02);
        const Step Whole=Ease.Slide({7,2});
        assert(Whole.X>4 && Whole.X<5 && Whole.Y==2);
        Half.Add({120,0},0,4,true,{},.01);
        const double First=Half.Slide({3.5,1}).X;
        Second.Add({120-First,0},0,4,true,{},.01);
        assert(std::abs(First+Second.Slide({3.5,1}).X-Whole.X)<1e-6);
        assert(Ease.Slide({-7,0}).X==-7);
        Limits Approach;
        Approach.Add({0,135},0,6,false,{0,-8});
        assert(Approach.Slide({2,4}).Y==0 && Approach.Slide({2,4}).X==2);
        Limits Inside;
        Inside.Add({95,0},0,9);
        assert(Inside.Slide({4,5}).X==0 && Inside.Slide({4,5}).Y==5);
        assert(Inside.Slide({-4,5}).X==-4);
        Inside.Add({0,87},120,9);
        assert(Inside.Slide({0,4}).Y==4);
    }
    CourtAim::Settings Aim;
    assert(Aim.Fov==96 && std::abs(Aim.Look(10,true)-1.2f)<.0001f);
    assert(Aim.Look(10,false)==Aim.Look(10,true));
    Aim.Adjust(2,-1);
    assert(Aim.Look(10,false)==-Aim.Look(10,true));
    for (int Direction : {-1,1})
    {
        for (int I=0; I<60; ++I) { Aim.Adjust(0,Direction); Aim.Adjust(1,Direction); }
        assert(Aim.Fov==(Direction<0 ? 80 : 110));
        assert(Aim.Sensitivity==(Direction<0 ? 1 : 50));
    }
    Aim = {};
    assert(!Aim.Invert && Aim.Sensitivity==12 && Aim.Fov==96);
    assert(Select(0,-1,-10,false,0,0,Count).Action == Idle);
    assert(Select(9,10,0,false,0,8,Idle).Action == Idle);
    assert(Select(9,-1,0,false,0,8,Walk).Action == Walk);
    assert(Select(9,-1,0,false,0,205,Walk).Action == Walk);
    assert(Select(9,-1,0,false,0,205,Run).Action == Run);
    const auto Sprint = Select(9,-1,0,false,0,425,Walk);
    assert(Sprint.Action == Run && Sprint.Rate == 1.25f && Sprint.Phase < 0);
    assert(Select(9,-1,0,false,0,120,Run).Rate == 1.f);
    assert(Select(9,-1,0,true,420,340,Run).Phase == 0);
    assert(Select(9,-1,0,true,0,340,Run).Phase == .5f);
    assert(Select(9,-1,0,true,-800,0,Jump).Phase == 1);
    const auto Impact = Select(10.28f,10,12,true,20,320,Guard);
    assert(Impact.Action == Sweep && std::abs(Impact.Phase-.5f)<.0001f);
    const auto Wall = Select(11,10,12,true,0,0,Sweep);
    assert(Wall.Action == Guard && Wall.Phase == .5f);
    assert(Select(12,10,12,true,-20,0,Guard).Action == Jump);
    assert(Select(12,10,12,false,0,0,Guard).Action == Idle);
    assert(Select(12,12,12,false,0,0,Sweep).Phase == 0);
    for (unsigned int I=0; I<10; ++I)
    {
        assert(Stagger(I)>=0 && Stagger(I)<1);
        for (unsigned int J=0; J<I; ++J)
            assert(std::abs(Stagger(I+7)-Stagger(J+7))>.05f);
    }
    for (int Hz : {30,60,144,240})
    {
        int Blinks = 0;
        bool Closed = false;
        for (int I=0; I<8*Hz; ++I)
        {
            const float Clock = static_cast<float>(I)/Hz;
            const auto Expression = Face(Clock,1.f,1.f,std::fmod(Clock,.56f),false);
            assert(Expression.Flinch==0 && Expression.Blink>=0 && Expression.Blink<=1);
            if (Expression.Blink>.8f && !Closed) ++Blinks;
            Closed = Expression.Blink>.8f;
        }
        assert(Blinks==2);
        assert(Face(0,.05f,.5f,-1,false).Flinch==.5f);
        assert(Face(0,.25f,1,0,true).Flinch==0);
        assert(Face(0,.25f,1,0,true).Tension==.5f);
        assert(Face(0,.25f,1,.20f,false).Tension==1);
        VaelHand::Motion Hand;
        const float Dt = 1.f/Hz;
        VaelHand::Motion Preview, ReferenceHand;
        VaelHand::SweepBuffer Buffer;
        for (bool Held : {true,false})
        {
            Buffer.Press(.94f,1.f);
            assert(Buffer.Next(.96f,1.f,Held)==VaelHand::SweepBuffer::Wait);
            assert(Buffer.Next(1.006f,1.f,Held)==VaelHand::SweepBuffer::Buffered);
            assert(Buffer.Next(1.020f,1.63f,Held)==VaelHand::SweepBuffer::Wait);
            assert(Buffer.Next(1.64f,1.63f,Held)==(Held ? VaelHand::SweepBuffer::Repeat : VaelHand::SweepBuffer::Wait));
        }
        Buffer.Press(.91f,1.f);
        assert(!Buffer.Consume(1.f,1.f));
        Buffer.Press(.925f,1.f);
        Buffer.Press(.99f,1.f);
        assert(Buffer.Pressed==.925f && !Buffer.Consume(.999f,1.f));
        assert(Buffer.Consume(1.015f,1.f) && !Buffer.Consume(1.016f,1.f));
        Buffer.Press(1.95f,2.f);
        assert(!Buffer.Consume(2.060f,2.f));
        Buffer.Press(2.95f,3.f);
        Buffer={};
        assert(!Buffer.Consume(3.f,3.f));
        VaelHand::Motion Remote;
        assert(!Remote.Begin(1.44f,1.f));
        assert(Remote.Begin(2.f,1.f));
        for (int I=0; I<int(.58f*Hz); ++I)
            Remote.Update(Dt,2.f+I*Dt,0,0,false,0,2.10f,0,0,0);
        assert(!Remote.Begin(2.58f,2.32f));
        assert(Remote.Begin(2.58f,2.10f));
        VaelHand::Motion Early;
        assert(!Early.Begin(1.54f,1.f) && Early.Begin(1.56f,1.f));
        assert(!Preview.Begin(1.54f,1.f));
        assert(Preview.Begin(1.7f,1.f));
        assert(!Preview.Begin(1.71f,1.f));
        for (int I=0; I<Hz; ++I)
        {
            const float Time = 1.7f+Dt*I;
            auto P = Preview.Update(Dt,Time,0,0,false,0,1,0,0,0);
            auto R = ReferenceHand.Update(Dt,Time,0,0,false,0,1,0,0,0);
            assert(P.X<=R.X && P.Y>=R.Y && P.Open<=R.Open);
            if (I<=1) assert(std::hypot(P.X-R.X,P.Y-R.Y,P.Z-R.Z)>.25f);
            if (Dt*I>.32f) assert(P.X==R.X && P.Y==R.Y && P.Open==R.Open);
        }
        assert(Preview.Begin(3,1));
        Preview.Update(.06f,3,0,0,false,0,1,0,0,0);
        assert(Preview.Prep>.6f);
        for (int I=0; I<Hz; ++I)
        {
            const float Time = 3.1f+Dt*I;
            auto P = Preview.Update(Dt,Time,0,0,false,0,3.05f,0,0,0);
            auto R = ReferenceHand.Update(Dt,Time,0,0,false,0,3.05f,0,0,0);
            assert(P.X==R.X && P.Y==R.Y && P.Open==R.Open);
        }
        CourtView::ProxyContinuity Candidate;
        Candidate.Advance(Dt,0,0,340,0,0,true);
        Candidate.Advance(Dt,340*Dt+12,0,340,0,5,true);
        assert(std::abs(Candidate.DX+2.)<.00001);
        Candidate.Advance(Dt,680*Dt+13,0,340,0,19.9,true);
        assert(std::abs(Candidate.DX)<=.100001);
        Candidate.Advance(.1,0,0,340,0,0,true);
        assert(!Candidate.DX && !Candidate.DY);
        CourtView::ProxyContinuity Flow;
        Flow.Advance(Dt,0,0,340,0,0);
        assert(!Flow.DX && !Flow.DY);
        Flow.Advance(Dt,340*Dt,0,340,0,0);
        assert(std::abs(Flow.DX)<1e-5);
        Flow.Advance(Dt,680*Dt+10,0,340,0,5);
        assert(Flow.DX<0 && std::abs(Flow.DX)<=1.500001 && !Flow.DY);
        Flow.Advance(Dt,1020*Dt+14,0,340,0,19.9);
        assert(Flow.DX<0 && std::abs(Flow.DX)<=.100001);
        Flow.Advance(Dt,0,0,0,340,0);
        assert(!Flow.DX && !Flow.DY);
        Flow.Advance(Dt,500,0,0,340,0);
        assert(!Flow.DX && !Flow.DY);
        Flow.Advance(.1,502,0,0,340,0);
        assert(!Flow.U && !Flow.V && !Flow.DX && !Flow.DY);
        Flow.Advance(Dt,0,0,340,0,0);
        Flow.Advance(Dt,0,0,0,0,2);
        assert(!Flow.DX && !Flow.DY);
        for (int Turn : {0,1})
        {
            CourtView::ProxyContinuity Release;
            Release.Advance(Dt,0,0,340,0,0);
            Release.Advance(Dt,340*Dt+13,0,340,0,5);
            assert(Release.DX<-1.49);
            double Before=Release.DX;
            for (int I=0; I<Hz/10+2; ++I)
            {
                Release.Advance(Dt,340*Dt+13,0,0,Turn*340,5);
                if (!I || !Turn)
                {
                    assert(!Release.DY && Release.DX<=0 && Release.DX>=Before);
                    assert(Release.DX-Before<=.450001);
                }
                if (!I) assert(Release.DX<-1.);
                Before=Release.DX;
                if (Turn) break;
            }
            if (!Turn) assert(Release.DX==0);
            Release.Advance(Dt,0,0,0,0,-1);
            assert(!Release.DX && !Release.DY);
        }
        CourtView::VisualRemainder Visual;
        Visual.Advance(Dt,3,-4,8);
        assert(std::hypot(Visual.X,Visual.Y)<=.500001);
        assert(std::abs(4.*Visual.X+3.*Visual.Y)<1e-6);
        const double Prev = Visual.X;
        Visual.Advance(Dt,0,0,8);
        assert(Prev>0 && std::abs(Visual.X-Prev*std::exp(-Dt/.012))<1e-6);
        Visual.Advance(Dt,10,12,19.9);
        assert(std::abs(std::hypot(Visual.X,Visual.Y)-.1)<1e-6);
        Visual.Advance(Dt,1,1,20);
        assert(Visual.X==0 && Visual.Y==0);
        Visual.Advance(.061,1,1,0);
        assert(Visual.X==0 && Visual.Y==0);
        for (int Sign : {-1,1})
        {
            GroundStep Steps;
            int Planted=0;
            for (int I=0; I<2*Hz; ++I)
            {
                const auto PriorStep=Steps;
                Steps.Advance(0,Sign*240.f,Dt,true);
                assert(Steps.Phase>=0 && Steps.Phase<1);
                assert(!(Steps.Foot(true).Down && Steps.Foot(false).Down));
                for (bool Right : {false,true})
                {
                    const auto A=PriorStep.Foot(Right), B=Steps.Foot(Right);
                    assert(B.Width>=12 && B.Width<=60 && B.Height>=10 && B.Height<=25);
                    // 240 cm/s travel, peak swing speed 240 * 120/63.
                    const float WorldStep=Sign*240.f*Dt+(Right ? 1 : -1)*(B.Width-A.Width);
                    assert(Sign*WorldStep>=-.001f && std::abs(WorldStep)<=458.f*Dt+.001f);
                    if (A.Down && B.Down)
                    {
                        assert(B.Height==10);
                        assert(std::abs(Sign*240.f*Dt+(Right ? 1 : -1)*(B.Width-A.Width))<.001f);
                        ++Planted;
                    }
                }
            }
            assert(Planted>Hz/2 && Steps.Blend==1);
            const auto Before=Steps;
            Steps.Advance(0,Sign*240.f,Dt,true);
            Steps.Advance(0,-Sign*240.f,Dt,true);
            assert(std::abs(Before.Foot(true).Width-Steps.Foot(true).Width)<.001f);
            for (float Angle : {0.f,.78539816f,-.78539816f})
            {
                const float F=Sign*340.f*std::cos(Angle), R=Sign*340.f*std::sin(Angle);
                for (int I=0; I<Hz; ++I) Steps.Advance(F,R,Dt,true);
                int Contacts=0;
                for (int I=0; I<Hz*2; ++I)
                {
                    const auto From=Steps;
                    Steps.Advance(F,R,Dt,true);
                    for (bool Right : {false,true})
                    {
                        const auto A=From.Foot(Right), B=Steps.Foot(Right);
                        assert(B.Width>=10 && B.Height>=10 && B.Height<=28);
                        if (!A.Down || !B.Down) continue;
                        assert(std::abs(F*Dt+B.Depth-A.Depth)<.001f);
                        assert(std::abs(R*Dt+(Right ? 1 : -1)*(B.Width-A.Width))<.001f);
                        ++Contacts;
                    }
                }
                assert(Contacts>Hz/2);
            }
            for (int I=0; I<Hz/3; ++I) Steps.Advance(0,0,Dt,false);
            assert(Steps.Blend==0);
        }
        VaelMotion::Heading Direction;
        for (int I=0; I<Hz; ++I) Direction.Advance(0,340,Dt);
        assert(Direction.Right>.999 && std::abs(Direction.Forward)<.001);
        Direction.Advance(0,-340,Dt);
        assert(Direction.Right>0 && Direction.Right<1);
        assert(1.f-Direction.Right<=6.f*Dt+1e-5f);
        for (int I=0; I<Hz; ++I) Direction.Advance(-170,-170,Dt);
        assert(std::abs(Direction.Right+.7071)<.001 && std::abs(Direction.Forward+.7071)<.001);
        for (int I=0; I<Hz; ++I) Direction.Advance(0,0,Dt);
        assert(Direction.Forward>.999 && std::abs(Direction.Right)<.001);
        CourtView::VisualRemainder Center;
        for (int I=0; I<Hz; ++I)
        {
            Center.Advance(Dt,80.*Dt,-60.*Dt,5,true);
            assert(std::hypot(Center.X,Center.Y)<=.250001);
            if (I==0) assert(Center.X>0 && Center.Y<0);
        }
        assert(std::hypot(Center.X,Center.Y)<1e-8);
        Center.Advance(Dt,-5,3,19.94,true);
        assert(std::hypot(Center.X,Center.Y)<=.060001 && Center.X<0);
        Center.Advance(.061,1,2,1,true);
        assert(Center.X==0 && Center.Y==0 && Center.RateX==0 && Center.RateY==0);
        CourtView::ProxySpring Spring;
        double X = 6., Y = -8.;
        for (int I=0; I<Hz; ++I)
        {
            const double Old = std::hypot(X,Y);
            Spring.Advance(Dt,X,Y);
            assert(std::hypot(X,Y)<=Old);
            if (I==0)
                assert(std::abs(X-6.*(1.+Dt/.033)*std::exp(-Dt/.033))<1e-6);
        }
        assert(X==0 && Y==0 && Spring.VX==0 && Spring.VY==0);
        X = 24; Y = 32;
        Spring.Advance(Dt,X,Y);
        assert(std::hypot(X,Y)<=18.00001);
        X = 41;
        Spring.Advance(Dt,X,Y);
        assert(X==0 && Y==0 && Spring.VX==0 && Spring.VY==0);
        X = 5;
        Spring.Advance(.1,X,Y);
        assert(X==0 && Y==0);
        CourtView::ProxyCatchup Filter;
        X = 3; Y = -4;
        Filter.Advance(Dt,X,Y);
        assert(std::abs(X-3.*(1.-Dt*(1.-std::exp(-Dt/.012))/.090))<1e-6);
        assert(std::abs(4.*X+3.*Y)<1e-6);
        X = -16; Y = 0;
        Filter.Advance(Dt,X,Y);
        assert(std::abs(X+16.*(1.-Dt/.040))<1e-6 && Y==0);
        for (int I=0; I<Hz; ++I) Filter.Advance(Dt,X,Y);
        assert(X==0 && Y==0 && Filter.VX==0 && Filter.VY==0);
        X = 41;
        Filter.Advance(Dt,X,Y);
        assert(X==0 && Y==0);
        X = 5;
        Filter.Advance(.1,X,Y);
        assert(X==0 && Y==0);
        X = 20;
        Filter.Advance(.05,X,Y);
        assert(X==0 && Y==0);
        CourtView::Correction View;
        View.Advance(Dt,0,0,0);
        assert(View.X==0 && View.Y==0 && View.Z==0);
        View.Advance(Dt,6,-8,0);
        assert(View.X<0 && View.Y>0 && View.Z==0);
        const double Retained=1.-Dt/CourtView::Correction::Duration;
        assert(std::abs(View.X + 6*Retained*Retained)<1e-5);
        CourtView::Correction Prior;
        Prior.Advance(Dt,6,-8,0,true);
        assert(std::abs(Prior.X+6*std::exp(-Dt/.023))<1e-5);
        CourtView::Correction Split, Whole;
        Split.Advance(.012,8,0,0);
        Split.Advance(.008,0,0,0);
        Whole.Advance(.020,8,0,0);
        assert(std::abs(Split.X-Whole.X)<1e-6);
        Split.Advance(.043,0,0,0);
        assert(Split.X==0 && Split.Remaining==0);
        Whole.Advance(.010,-3,0,0);
        assert(std::abs(Whole.Remaining-.052)<1e-6);
        Whole.Advance(.020,0,0,41);
        assert(Whole.Remaining==0 && Whole.X==0 && Whole.Z==0);
        for (int I=0; I<Hz; ++I) View.Advance(Dt,0,0,0);
        assert(View.X==0 && View.Y==0);
        for (int I=0; I<Hz; ++I)
        {
            View.Advance(Dt,15,15,-20);
            assert(std::sqrt(View.X*View.X+View.Y*View.Y+View.Z*View.Z)<=12.0001);
        }
        View.Advance(Dt,41,0,0);
        assert(View.X==0 && View.Y==0 && View.Z==0);
        View.Advance(Dt,0,0,7);
        assert(View.Z<0);
        View.Advance(.2,0,0,1);
        assert(View.Z==0);
        const auto Rest = Hand.Update(Dt,0,0,0,false,0,-1,-10,-10,0);
        assert(Rest.Open==.5f && Rest.Y>20);
        const auto Salute = Hand.Update(Dt,1.2f,0,0,false,0,-1,-10,3,0);
        assert(Salute.Open>.98f && Salute.Z>Rest.Z+7);
        const auto Block = Hand.Update(Dt,4.8f,0,0,false,0,-1,6,3,0);
        assert(Block.Open>.7f && Block.Roll<-18);
        VaelHand::Motion Touch,Miss;
        const auto Checked=Touch.Update(Dt,5.205f,0,0,false,0,5,0,0,0,true);
        const auto Through=Miss.Update(Dt,5.205f,0,0,false,0,5,0,0,0,false);
        assert(Checked.X<Through.X-4 && Checked.Y>Through.Y+3 && Checked.Open==0);
        const auto Settled=Touch.Update(Dt,5.56f,0,0,false,0,5,0,0,0,true);
        const auto Ready=Miss.Update(Dt,5.56f,0,0,false,0,5,0,0,0,false);
        assert(Settled.X==Ready.X && Settled.Y==Ready.Y && Settled.Z==Ready.Z && Settled.Roll==Ready.Roll);
        const auto ImpactHand = Hand.Update(Dt,5.2f,0,0,false,0,5,6,3,0);
        assert(ImpactHand.Open==0 && ImpactHand.Y<0);
        const auto Cast = Hand.Update(Dt,8.4f,0,0,false,0,5,6,3,12.5f);
        assert(Cast.Open>.98f && Cast.Z>Rest.Z+7);
        for (int I=0; I<Hz; ++I)
        {
            auto HandPose = Hand.Update(Dt,14+I*Dt,340,170,false,0,5,6,3,12.5f);
            assert(HandPose.Open>=0 && HandPose.Open<=1 && HandPose.Z<0);
        }
        assert(std::abs(Hand.Step-std::fmod(340.f*.032f,6.2831853f))<.001f);
        VaelMotion::Balance Body;
        for (int I=0; I<Hz; ++I) Body.Advance(0,340,Dt,true,false);
        assert(Body.Bank>.06f && Body.Bank<.07f && Body.Pitch==0);
        for (int I=0; I<Hz/5; ++I)
        {
            Body.Advance(0,-340,Dt,true,false);
            assert(std::abs(Body.Bank)<=.181f);
        }
        assert(Body.Bank<-.09f);
        for (int I=0; I<Hz; ++I) Body.Advance(340,0,Dt,true,true);
        assert(Body.Pitch>.015f && Body.Pitch<.018f);
        for (int I=0; I<Hz; ++I) Body.Advance(340,0,Dt,false,false);
        assert(std::abs(Body.Pitch)<.001f);
        VaelHand::Motion Drop, Drive, Control;
        VaelHand::Pose PreviousDrop{};
        for (int I=0; I<Hz; ++I)
        {
            const float T = I*Dt;
            PreviousDrop = Drop.Update(Dt,T,0,0,true,-420,-1,0,0,0);
            const float Speed = I<Hz/2 ? 340.f : 0.f;
            const auto A = Drive.Update(Dt,T,Speed,0,false,0,-1,0,0,0,false,Speed);
            const auto B = Control.Update(Dt,T,Speed,0,false,0,-1,0,0,0);
            if (I==Hz/15) assert(A.X<B.X-1.f);
            if (I==Hz/2+Hz/15) assert(A.X>B.X+1.f);
        }
        float Lowest = PreviousDrop.Z;
        for (int I=0; I<Hz; ++I)
        {
            const auto Land = Drop.Update(Dt,1+I*Dt,0,0,false,0,-1,0,0,0);
            assert(std::abs(Land.Z-PreviousDrop.Z)<215.f*Dt);
            Lowest = std::min(Lowest,Land.Z);
            PreviousDrop = Land;
        }
        assert(Lowest<Rest.Z-1.8f && Drop.Landing<.001f);
        for (int I=0; I<Hz; ++I) Hand.Update(Dt,16+I*Dt,0,0,false,0,5,6,3,12.5f);
        assert(Hand.Landing<.001f && Hand.Blend<.001f);
    }
    std::puts("Passed Vael review phase, overlap, landing and speed transitions");
}
