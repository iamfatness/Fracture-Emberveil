#include "../Source/Fracture/VaelMotion.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace VaelMotion;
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
    std::puts("Passed Vael review phase, overlap, landing and speed transitions");
}
