#include "../Source/Fracture/CourtAudio.h"
#include <cassert>
#include <cstdio>

using namespace CourtAudio;

int main()
{
    const Bank Sounds;
    for (unsigned K=0; K<Sounds.Clips.size(); ++K)
    {
        const auto& S = Sounds.Clips[K];
        assert(S.front()==0 && S.back()==0);
        float Peak=0;
        for (float V : S)
        {
            assert(std::isfinite(V));
            Peak = std::max(Peak,std::abs(V));
        }
        assert(std::abs(Peak-Score[K].Peak)<.00001f);
        for (unsigned I=0; I<K; ++I) assert(Sounds.Clips[I]!=S);
    }
    const auto Pan = [](float X) { return Locate(Cue::Sweep,0,X,false,false,false); };
    assert(Pan(180).Pan>0 && Pan(-180).Pan<0);
    assert(Pan(300).Gain < Pan(100).Gain && Pan(1600).Gain==0);
    assert(Locate(Cue::Step,900,0,false,false,false).Gain==0);
    assert(Locate(Cue::Dawn,1800,0,false,false,false).Gain>0);
    assert(Locate(Cue::Step,0,20,true,true,false).Pan==0);
    assert(Locate(Cue::Sweep,0,180,false,false,true).Gain<Pan(180).Gain);
    for (float RateHz : {44100.f,48000.f,96000.f})
    {
        Mailbox Left, Right;
        Mixer A(RateHz), B(RateHz);
        // Two actors start the same cue in opposite orders. Both channels
        // must retain the louder one, even when the quieter one was first.
        assert(Left.Send(Pan(800)) && Left.Send(Pan(-180)));
        assert(Right.Send(Pan(180)) && Right.Send(Pan(-800)));
        float L[1024]{}, R[1024]{};
        double Loud=0, Quiet=0;
        for (int Frame=0; Frame<180; ++Frame)
        {
            A.Render(Sounds,Left,L,512);
            B.Render(Sounds,Right,R,512);
            for (int I=0; I<1024; I+=2)
            {
                assert(L[I]==R[I+1] && L[I+1]==R[I]);
                Loud += L[I]*L[I];
                Quiet += L[I+1]*L[I+1];
            }
        }
        assert(Loud>Quiet*10 && Quiet>0);
        for (float V : L) assert(V==0);
        for (int I=0; I<64; ++I) assert(Left.Send({Cue::Hurt,0,1,1,true}));
        assert(!Left.Send(Pan(0)));
        A.Render(Sounds,Left,L,512);
        assert(Left.Send(Pan(0)));
        for (float V : L) assert(std::isfinite(V) && std::abs(V)<1);
    }
    std::printf("%zu distinct cues, pan symmetry, attenuation, sample rates, headroom and bounded queue passed\n",Sounds.Clips.size());
}
