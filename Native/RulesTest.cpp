#include "../Source/Fracture/VaelRules.h"
#include "../Source/Fracture/Dominion.h"
#include <cassert>

int main()
{
    using namespace FractureRules;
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
    assert(SweepDamage(true, true) == 9.75f);
    assert(SweepDamage(false, true) == 39.f * .55f);
    assert(WaveWait(0) > 5.9f && WaveWait(2.99f) < 3.f);
}
