#pragma once

#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <vector>

// Independent of Unreal so signal generation and panning can be tested offline.
namespace CourtAudio
{
    enum class Cue { Step, Land, Sweep, Veil, Rally, Dawn, Hit, Hurt, Down, Return, Win, Loss, Finish, VeilImpact, Mend, Pulse, Sanctuary, Grace, Daybreak, Fan, ForgeHeart, Temper, Crucible, Count };
    struct Event
    {
        Cue Kind;
        float Pan, Gain, Pitch;
        bool Local;
    };

    inline Event Locate(Cue Kind, float Ahead, float Right, bool Local, bool Friend, bool Covered)
    {
        if (Local) return {Kind,0,1,1,true};
        const float Range = std::hypot(Ahead,Right);
        const float Radius = (Kind == Cue::Dawn || Kind == Cue::Daybreak) ? 2800.f : Kind == Cue::Step ? 850.f : 1550.f;
        const float Falloff = std::clamp(1.f-Range/Radius,0.f,1.f);
        const float Level = Falloff*Falloff*(Covered ? .28f : 1.f)*(Ahead < 0 ? .78f : 1.f);
        return {Kind,.92f*Right/std::max(80.f,Range),Level*(Friend ? .44f : .82f),Friend ? 1.06f : .91f,false};
    }

    // One game-thread producer and one audio-thread consumer. Never block or
    // allocate on the render thread if a device stops consuming events.
    class Mailbox
    {
        std::array<Event,64> Slots{};
        std::atomic<unsigned> Read{0}, Write{0};
    public:
        bool Send(Event E)
        {
            const unsigned W = Write.load(std::memory_order_relaxed);
            if (W-Read.load(std::memory_order_acquire) >= Slots.size()) return false;
            Slots[W%Slots.size()] = E;
            Write.store(W+1,std::memory_order_release);
            return true;
        }
        bool Receive(Event& E)
        {
            const unsigned R = Read.load(std::memory_order_relaxed);
            if (R==Write.load(std::memory_order_acquire)) return false;
            E = Slots[R%Slots.size()];
            Read.store(R+1,std::memory_order_release);
            return true;
        }
    };

    constexpr int Rate = 48000;
    struct Note { float Delay, StartHz, EndHz, Decay, Level; };
    struct Patch
    {
        float Duration, Air, Attack, Tail, Peak;
        Note Low, Mid, High;
    };
    constexpr Patch Score[] = {
        {.18f,.45f,.003f,.024f,.095f, {0,138,56,.042f,.7f},{.012f,475,230,.04f,.13f},{.018f,1950,1680,.021f,.1f}},
        {.31f,.65f,.006f,.044f,.20f, {0,166,47,.078f,.82f},{.021f,310,96,.073f,.19f},{.03f,900,770,.05f,.09f}},
        {.54f,1.1f,.078f,.10f,.21f, {.035f,187,43,.14f,.61f},{.081f,593,533,.12f,.13f},{.09f,890,840,.16f,.08f}},
        {.63f,.36f,.012f,.13f,.19f, {0,278,195,.17f,.46f},{.016f,783,784,.22f,.22f},{.04f,1577,1568,.18f,.07f}},
        {.74f,.17f,.038f,.14f,.18f, {0,290,294,.19f,.35f},{.107f,435,440,.2f,.28f},{.211f,580,587,.21f,.21f}},
        {1.08f,.84f,.12f,.15f,.33f, {0,220,146,.33f,.57f},{.13f,440,294,.38f,.31f},{.48f,1175,880,.18f,.27f}},
        {.18f,.41f,.002f,.015f,.33f, {0,522,141,.038f,.43f},{.005f,1572,1430,.052f,.28f},{.009f,2350,2190,.047f,.16f}},
        {.26f,.95f,.002f,.036f,.34f, {0,201,48,.086f,.76f},{0,506,148,.062f,.28f},{.008f,1230,401,.03f,.13f}},
        {.88f,.39f,.018f,.17f,.30f, {0,147,55,.36f,.6f},{.03f,330,165,.27f,.19f},{.09f,494,247,.25f,.11f}},
        {.65f,.16f,.022f,.12f,.23f, {0,294,392,.21f,.29f},{.09f,587,588,.18f,.23f},{.18f,878,880,.17f,.15f}},
        {1.25f,.22f,.03f,.21f,.26f, {0,294,294,.32f,.44f},{.16f,440,440,.32f,.34f},{.32f,587,587,.32f,.3f}},
        {1.25f,.32f,.03f,.21f,.26f, {0,294,294,.32f,.4f},{.16f,220,220,.32f,.32f},{.32f,147,147,.36f,.4f}},
        {.52f,.35f,.002f,.022f,.36f, {0,522,119,.045f,.58f},{.006f,893,880,.12f,.31f},{.082f,1326,1320,.14f,.29f}},
        {.34f,.24f,.002f,.025f,.25f, {0,321,116,.046f,.44f},{.003f,930,874,.115f,.33f},{.012f,1410,1397,.083f,.19f}},
        {.32f,.07f,.009f,.052f,.105f, {0,392,523,.067f,.34f},{.018f,784,784,.105f,.29f},{.055f,1175,1175,.071f,.18f}},
        {.23f,.28f,.004f,.046f,.14f, {0,645,392,.061f,.48f},{.009f,1175,784,.046f,.32f},{.014f,1568,1175,.051f,.12f}},
        {.85f,.12f,.034f,.14f,.19f, {0,261,262,.28f,.48f},{.082f,392,392,.30f,.3f},{.16f,785,784,.17f,.2f}},
        {.55f,.09f,.012f,.11f,.18f, {0,349,440,.13f,.46f},{.055f,523,659,.14f,.32f},{.11f,880,880,.15f,.26f}},
        {1.21f,.28f,.07f,.24f,.29f, {0,220,330,.32f,.42f},{.22f,440,659,.32f,.26f},{.50f,988,988,.31f,.33f}},
        {.24f,1.f,.015f,.06f,.16f, {0,318,95,.068f,.61f},{.02f,780,510,.08f,.31f},{.05f,1530,1220,.05f,.19f}},
        {.62f,.44f,.015f,.16f,.19f, {0,167,330,.21f,.43f},{.08f,332,660,.15f,.36f},{.14f,660,991,.13f,.26f}},
        {.63f,.24f,.025f,.12f,.19f, {0,330,247,.21f,.47f},{.09f,494,495,.18f,.25f},{.17f,990,741,.14f,.17f}},
        {1.17f,.76f,.044f,.18f,.31f, {0,165,82,.4f,.56f},{.17f,329,660,.32f,.26f},{.50f,1320,989,.24f,.29f}}
    };
    static_assert(sizeof(Score)/sizeof(Score[0])==static_cast<unsigned>(Cue::Count));

    struct Bank
    {
        std::array<std::vector<float>,static_cast<unsigned>(Cue::Count)> Clips;
        Bank()
        {
            std::uint32_t Seed = 0x51baf19;
            for (unsigned K=0; K<Clips.size(); ++K)
            {
                const auto& P = Score[K];
                auto& Clip = Clips[K];
                Clip.resize(static_cast<unsigned>(P.Duration*Rate)+1);
                float Fast=0, Slow=0, Peak=0;
                for (unsigned I=0; I+1<Clip.size(); ++I)
                {
                    const float T = static_cast<float>(I)/Rate;
                    Seed = Seed*1664525u+1013904223u;
                    const float Noise = static_cast<float>(Seed)/2147483648.f-1.f;
                    Slow += .045f*(Noise-Slow);
                    Fast += (.16f+.55f*std::min(1.f,T/P.Attack))*(Noise-Fast);
                    float S = P.Air*(Fast-Slow)*std::min(1.f,T/P.Attack)*std::exp(-std::max(0.f,T-P.Attack)/P.Tail);
                    for (const auto& N : {P.Low,P.Mid,P.High})
                    {
                        const float U = T-N.Delay;
                        if (U <= 0) continue;
                        const float Env = std::exp(-U/N.Decay);
                        const float Phase = N.EndHz*U+(N.StartHz-N.EndHz)*N.Decay*(1.f-Env*Env*Env)/3.f;
                        S += N.Level*std::sin(6.2831853f*Phase)*Env*std::min(1.f,U/.002f);
                    }
                    Clip[I] = S*std::min(1.f,(P.Duration-T)/.024f);
                    Peak = std::max(Peak,std::abs(Clip[I]));
                }
                for (auto& V : Clip) V *= P.Peak/Peak;
            }
        }
    };

    class Mixer
    {
        struct Voice { unsigned Clip=0; float Cursor=0, Step=0, L=0, R=0; };
        std::array<Voice,20> Voices{};
        std::array<int,static_cast<unsigned>(Cue::Count)> Cooldown{};
        float OutputRate;
    public:
        explicit Mixer(float Hz) : OutputRate(Hz) {}
        void Render(const Bank& Sounds, Mailbox& Box, float* Out, int Frames)
        {
            for (int& Remaining : Cooldown) Remaining = std::max(0,Remaining-Frames);
            // Keep the most audible remote of each type in this callback.
            // This prevents an early distant step masking a much closer rival.
            std::array<Event,static_cast<unsigned>(Cue::Count)> Nearby{};
            auto Play = [&](Event E)
            {
                const auto K = static_cast<unsigned>(E.Kind);
                if (K>=Cooldown.size() || E.Gain<=.001f || (!E.Local && Cooldown[K]>0)) return;
                for (unsigned I=E.Local ? 0 : 6; I<Voices.size(); ++I)
                {
                    if (Voices[I].Step>0) continue;
                    const float Pan = std::clamp(E.Pan,-1.f,1.f);
                    Voices[I] = {K,0,Rate*E.Pitch/OutputRate,E.Gain*std::sqrt(.5f-.5f*Pan),E.Gain*std::sqrt(.5f+.5f*Pan)};
                    if (!E.Local) Cooldown[K] = static_cast<int>(OutputRate*.045f);
                    break;
                }
            };
            Event Next{};
            for (int I=0; I<64 && Box.Receive(Next); ++I)
            {
                const auto K = static_cast<unsigned>(Next.Kind);
                if (Next.Local) Play(Next);
                else if (K<Nearby.size() && Next.Gain>Nearby[K].Gain) Nearby[K] = Next;
            }
            for (const auto& E : Nearby) if (E.Gain>0) Play(E);
            std::fill_n(Out,Frames*2,0.f);
            for (auto& V : Voices)
            {
                if (V.Step<=0) continue;
                const auto& Clip = Sounds.Clips[V.Clip];
                for (int I=0; I<Frames; ++I)
                {
                    const auto N = static_cast<unsigned>(V.Cursor);
                    if (N+1 >= Clip.size()) { V.Step=0; break; }
                    const float S = Clip[N]+(Clip[N+1]-Clip[N])*(V.Cursor-static_cast<float>(N));
                    Out[I*2] += S*V.L;
                    Out[I*2+1] += S*V.R;
                    V.Cursor += V.Step;
                }
            }
            for (int I=0; I<Frames*2; ++I) Out[I] /= 1.f+std::abs(Out[I]);
        }
    };
}
