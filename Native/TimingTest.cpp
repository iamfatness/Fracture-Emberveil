#include "../Source/Fracture/CourtTiming.h"
#include <cassert>

int main()
{
    FractureTiming::MoveGaps Gaps;
    Gaps.Receive(10.,true);
    assert(Gaps.RecentMs(10.)==0);
    Gaps.Receive(10.0625,true);
    Gaps.Receive(10.078125,true);
    assert(Gaps.RecentMs(10.5)==62.5);
    Gaps.Receive(10.1,false);
    Gaps.Receive(11.,true);
    assert(Gaps.RecentMs(11.)==62.5);
    assert(Gaps.RecentMs(11.0625)==0);
    Gaps.Receive(11.078125,true);
    assert(Gaps.RecentMs(11.1)==78.125);
    Gaps.Receive(1.,true);
    assert(Gaps.RecentMs(1.)==0);
    FractureTiming::Window Clock;
    assert(!Clock.Sample(10.));
    for (int i=1; i<64; ++i) assert(!Clock.Sample(10.+i/64.));
    assert(Clock.Sample(11.));
    assert(Clock.Rate==64 && Clock.WorstMs==15.625f);
    assert(!Clock.Sample(11.));
    assert(!Clock.Sample(11.5));
    assert(Clock.Sample(12.25));
    assert(Clock.Rate==1.6f && Clock.WorstMs==750.f);
    assert(Clock.Sample(14.25));
    assert(Clock.Rate==.5f && Clock.WorstMs==2000.f);
    assert(!Clock.Sample(0.));
    assert(Clock.Rate==0 && Clock.WorstMs==0);
    for (int i=1; i<256; ++i) assert(!Clock.Sample(i/256.));
    assert(Clock.Sample(1.));
    assert(Clock.Rate==256 && Clock.WorstMs==3.90625f);
}
