#include <initializer_list>
#include "../Source/Fracture/VaelRules.h"
#include "../Source/Fracture/Dominion.h"
#include "../Source/Fracture/Drill.h"
#include <cassert>

int main()
{
    using namespace FractureRules;
    assert(Cass::InsideFan(460,0,0,0) && !Cass::InsideFan(461,0,0,0));
    assert(!Cass::InsideFan(-30,0,0,0) && !Cass::InsideFan(200,160,0,0));
    assert(Cass::InsideFan(350,160,0,0) && !Cass::InsideFan(200,0,200,0));
    assert(Cass::Period(107.5f,false)==.36f && Cass::Period(107,false)<.33f);
    assert(std::abs(Cass::Period(100,true)-.36f/1.43f)<.001f);
    assert(Cass::Damage(0,false,false,false)==35 && Cass::Damage(1,false,false,false)==17.5f);
    assert(Cass::Damage(2,false,false,false)==0 && Cass::Damage(4,true,false,false)==35);
    assert(Cass::Damage(1,false,true,false)==4.375f && Cass::Damage(1,true,false,true)==19.25f);
    assert(Sera::Mend(0,320)==0 && Sera::Mend(310,320)==10 && Sera::Mend(320,320)==0);
    assert(Sera::Mend(128,320)==32 && Sera::Mend(127,320)==36.8f);
    assert(Sera::Within(400,true,false) && !Sera::Within(400.1f,true,false));
    assert(Sera::Within(600,true,true) && !Sera::Within(601,true,true));
    assert(!Sera::Within(200,false,true) && !Sera::Within(200,false,false));
    assert(Sera::Recovery(314,320,38)==6 && Sera::Recovery(0,320,38)==0);
    assert(std::abs(Sera::Mend(150,320,true)-22.4f)<.001f);
    assert(Sera::DaySeconds(3.5f,.5f,.03f)==0);
    assert(Sera::DaySeconds(9.333334f,9.366666f,1.f/30)==0);
    for (int Hz : {30,60,144,240})
    {
        float Total=0;
        for (int I=1; I<=Hz*4; ++I)
            Total+=30*Sera::DaySeconds(3.5f,float(I)/Hz,1.f/Hz);
        assert(std::abs(Total-90)<.01f);
    }
    assert(Sera::PulseDamage(true,true)==4.25f && Sera::PulseDamage(false,false)==17);
    assert(std::abs(Sera::PulseDamage(false,true)-9.35f)<.001f);
    for (float Sign : {-1.f,1.f})
    {
        assert(ScreensAlly(150,0,0,-120,Sign*60,0));
        assert(ScreensAlly(150,0,0,-220,0,0));
        assert(!ScreensAlly(150,0,0,-221,0,0));
        assert(!ScreensAlly(150,0,0,-120,106*Sign,0));
        assert(!ScreensAlly(150,0,0,-120,0,91*Sign));
        assert(!ScreensAlly(-150,0,0,-120,0,0));
        assert(!ScreensAlly(150,0,0,10,0,0));
        assert(!ScreensAlly(100,180*Sign,0,-120,0,0));
        assert(!ScreensAlly(100,0,180*Sign,-120,0,0));
    }
    assert(!SeparateArcs(15,0) && SeparateArcs(14,0) && SeparateArcs(0,8));
    assert(!RecentImpact(1,-10) && RecentImpact(.67f,0) && !RecentImpact(.68f,0));
    float PriorAt=-10;
    unsigned char Prior=0;
    RememberImpact(1,11,.9f,6,VeilBypassed,PriorAt,Prior);
    assert(PriorAt==.9f && Prior==0x86);
    RememberImpact(1.2f,9,1,11,VeilReduced,PriorAt,Prior);
    assert(PriorAt==.9f && Prior==0x86);
    RememberImpact(1.6f,13,1.2f,9,PlainHit,PriorAt,Prior);
    assert(PriorAt==1.2f && Prior==0x19);
    RememberImpact(1.6f,5,1.6f,13,VeilReduced,PriorAt,Prior);
    assert(PriorAt==1.6f && Prior==0x2d);
    assert(SweepLookback(0)==0 && SweepLookback(-10)==0 && SweepLookback(19)==0);
    assert(std::abs(SweepLookback(50)-.03f)<.00001f && SweepLookback(900)==.060f);
    SweepHistory Track;
    SweepHistory::Sample Past{};
    assert(!Track.Earlier(1,.06f,0,0,Past));
    for (int I=0; I<40; ++I) Track.Record(I*.01f,I*3.f,-4);
    assert(Track.Earlier(.4f,.055f,120,-4,Past));
    assert(std::abs(Past.X-103.5f)<.001f && Past.Y==-4);
    assert(!Track.Earlier(.4f,0,120,-4,Past));
    assert(!Track.Earlier(.4f,.061f,120,-4,Past));
    assert(!Track.Earlier(.4f,.06f,130,-4,Past)); // over the distance cap
    assert(!Track.Earlier(.44f,.06f,120,-4,Past)); // missing frames
    Track.Record(.4f,220,-4);
    assert(!Track.Earlier(.41f,.04f,220,-4,Past)); // teleport
    Track.Record(.41f,223,-4);
    Track.Record(.39f,217,-4);
    assert(!Track.Earlier(.4f,.02f,220,-4,Past)); // time reset
    assert(FallSummary(-90,true,true,false)==(12|FallOnPoint|FallBypassed));
    assert(FallSummary(360,false,true,true)==FallBlocked);
    assert(FallSummary(450,false,false,false)==4);
    assert(FallSummary(-180,true,false,false)==(8|FallOnPoint));
    assert(Sector(0)==0 && Sector(359)==0 && Sector(-90)==12 && Sector(180)==8);
    assert(Sector(-11)==0 && Sector(12)==1 && Sector(-12)==15);
    for (int A=0; A<=5; ++A) for (int B=0; B<=5; ++B)
    {
        Round Test;
        Test.Tick(1,A,B);
        const auto Status = PointState(A,B);
        if (A==B) assert(Status==(A?Stalled:Open));
        if (A>B) assert(Status==(B?SunAdvantage:SunControl));
        if (B>A) assert(Status==(A?MoonAdvantage:MoonControl));
        assert(Test.Score[0]==(A>B?(B?1.25f:3.f):0.f));
        assert(Test.Score[1]==(B>A?(A?1.25f:3.f):0.f));
    }
    assert(!GuardActive(DawnDuration) && !GuardActive(4.0001f));
    assert(GuardActive(4.f) && GuardActive(.001f) && !GuardActive(0) && !GuardActive(-1));
    assert(std::abs(SweepDamage(false,GuardActive(4.f))-21.45f)<.001f);
    assert(SweepDamage(true,GuardActive(2.f))==9.75f);
    LifeDamage Life;
    Life.Record(-1,0);
    Life.Record(TeamSize,1);
    assert(Life.Hits==0 && Life.Sources==0);
    Life.Record(0,2);
    Life.Record(0,3);
    Life.Record(4,3);
    assert(Life.Hits==3 && Life.Sources==2 && Life.First==2);
    Life = {};
    Life.Record(4,8);
    assert(Life.Hits==1 && Life.Sources==1 && Life.First==8);
    for (int Lane = 0; Lane < TeamSize; ++Lane)
    {
        const auto West = Entry(0,Lane,true);
        const auto East = Entry(1,Lane,true);
        assert(West.X == -East.X && West.Y == -East.Y);
        assert(West.Forward == -East.Forward && West.Right == -East.Right);
        assert(West.Forward > 0 && West.Right*West.Y < 0);
        assert(West.X + 42 < -1225 && West.X - 42 > -1800);
        assert(std::abs(West.Y) + 42 < 1300);
        assert(Sheltered(0,West.X,10,9) && Sheltered(1,East.X,10,9));
        for (int Other = 0; Other < Lane; ++Other)
        {
            const auto Peer = Entry(0,Other,true);
            assert(std::hypot(Peer.X-West.X,Peer.Y-West.Y) >= 136);
        }
        const auto Opening = Entry(0,Lane,false);
        assert(Opening.X == -1440 && Opening.Y == LaneY(Lane));
    }
    Roster Stress(StressSize);
    Life = {};
    for (int Lane=0; Lane<StressSize; ++Lane)
    {
        Life.Record(Lane,1,StressSize);
        for (int Side=0; Side<2; ++Side)
        {
            assert(Stress.JoinSide()==Side && Stress.FreeLane(Side,true)==Lane);
            assert(Stress.Add(Side,Lane,true));
            for (bool Returning : {false,true})
            {
                const auto Pose = Entry(Side,Lane,Returning);
                assert(Sheltered(Side,Pose.X,10,9));
                for (int Other=0; Other<Lane; ++Other)
                {
                    const auto Peer = Entry(Side,Other,Returning);
                    assert(std::hypot(Pose.X-Peer.X,Pose.Y-Peer.Y)>84);
                }
            }
        }
    }
    assert(Life.Sources==6 && Stress.JoinSide()==-1 && !Stress.Add(0,6,true));
    assert(!Roster().Add(0,5,true));
    // Exhaust all 1,024 human occupancy patterns with and without filler bots.
    for (int Mask = 0; Mask < 1024; ++Mask)
    {
        Roster Seats;
        for (int Side = 0; Side < 2; ++Side)
        {
            for (int Lane = 0; Lane < TeamSize; ++Lane)
            {
                if (Mask & (1 << (Side*TeamSize+Lane))) assert(Seats.Add(Side,Lane,true));
                assert(std::abs(LaneY(Lane)) + 42 < 275);
                for (int Other = 0; Other < Lane; ++Other)
                    assert(std::abs(LaneY(Lane)-LaneY(Other)) > 84);
            }
        }
        const int Side = Seats.JoinSide();
        const int Lane = Seats.FreeLane(Side,true);
        if (Mask == 1023) assert(Side == -1 && Lane == -1);
        else
        {
            assert(Side >= 0 && Lane >= 0 && !Seats.Occupied[Side][Lane]);
            assert(Seats.Players[Side] <= Seats.Players[1-Side]);
        }
        for (int Team = 0; Team < 2; ++Team)
        {
            while (Seats.FreeLane(Team,false) >= 0)
            {
                const int Vacant = Seats.FreeLane(Team,false);
                const bool Added = Seats.Add(Team,Vacant,false);
                assert(Added && !Seats.Add(Team,Vacant,true));
            }
            for (int Index = 0; Index < TeamSize; ++Index) assert(Seats.Occupied[Team][Index]);
        }
        assert(Seats.JoinSide() == Side && Seats.FreeLane(Side,true) == Lane);
    }
    const auto Opening = Decide(650,320,false,false,false,false,0);
    assert(Opening.RallyTeam && !Opening.Attack && !Opening.Defend && !Opening.CastDawn);
    assert(!Decide(650,320,false,true,false,false,0).RallyTeam);
    assert(!Decide(650,320,false,false,true,false,0).RallyTeam);
    const auto Contact = Decide(300,210,true,false,false,false,100);
    assert(Contact.Attack && Contact.Defend && Contact.CastDawn && !Contact.RallyTeam);
    const auto Covered = Decide(301,210,true,false,true,true,100);
    assert(!Covered.Attack && !Covered.Defend && !Covered.CastDawn);
    assert(Sheltered(0,-1260,10,9));
    assert(Sheltered(1,1440,10,9));
    assert(!Sheltered(1,-1440,10,9));
    assert(!Sheltered(0,-1440,10,10));
    assert(!Sheltered(1,1259,10,9));
    Round point;
    point.Tick(4, 3, 2);
    point.Tick(8, 1, 5);
    point.Tick(5, 4, 4);
    assert(point.Score[0] == 5 && point.Score[1] == 10);
    point.Tick(40,1,0);
    assert(point.Winner == 0);
    point = Round{};
    assert(point.Winner == -1 && point.Score[0] == 0 && point.Score[1] == 0);
    assert(Speed(.37f, false, false) == 340.f * .815f);
    assert(Speed(0, true, false) == 425);
    assert(InsideSweep(310, 0, 0, 0));
    assert(!InsideSweep(311, 0, 0, 0));
    assert(!InsideSweep(-100, 0, 0, 0));
    assert(!InsideSweep(50, 140, 0, 0));
    assert(!InsideSweep(50, 0, -110, 0));
    for (float Sign : {-1.f,1.f})
    {
        assert(VeilFaces(100,Sign*274));
        assert(!VeilFaces(100,Sign*275));
        assert(!VeilFaces(0,Sign*100));
    }
    assert(!VeilFaces(-100,0) && !VeilFaces(0,0));
    assert(SweepDamage(VeilFaces(-100,0),false)==39.f);
    assert(SweepDamage(VeilFaces(-100,0),true)==39.f*.55f);
    assert(SweepDamage(VeilFaces(100,0),true) == 9.75f);
    assert(ContactType(false,false,false)==PlainHit);
    assert(ContactType(true,true,true)==VeilReduced);
    assert(ContactType(true,false,true)==DawnReduced);
    assert(ContactType(true,false,false)==VeilBypassed);
    assert(ContactType(false,false,true)==DawnReduced);
    assert((PlainHit|VeilReduced)!=VeilBypassed && (PlainHit|VeilReduced)!=DawnReduced);
    assert(SweepDamage(true, true) == 9.75f);
    assert(SweepDamage(false, true) == 39.f * .55f);
    assert(WaveWait(0) > 5.9f && WaveWait(2.99f) < 3.f);
}
