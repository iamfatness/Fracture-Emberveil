#pragma once

#include <algorithm>
#include <array>
#include "Drill.h"

namespace FractureRules
{
    struct Point
    {
        float X, Y;
        Point operator+(Point B) const { return {X+B.X,Y+B.Y}; }
        Point operator-(Point B) const { return {X-B.X,Y-B.Y}; }
        Point operator*(float S) const { return {X*S,Y*S}; }
        float Dot(Point B) const { return X*B.X + Y*B.Y; }
        float Length() const { return std::sqrt(Dot(*this)); }
        Point Unit() const { return *this * (1.f / std::max(.01f,Length())); }
    };

    struct Cover
    {
        Point Center, Half;
        bool Crosses(Point From, Point To, float Padding) const
        {
            // Clip a swept centre line to the expanded pillar.
            float First = 0, Last = 1;
            auto Clip = [&](float Start, float Delta, float Extent)
            {
                if (std::abs(Delta) < .001f) return std::abs(Start) < Extent;
                float A = (-Extent-Start)/Delta, B = (Extent-Start)/Delta;
                if (A > B) std::swap(A,B);
                First = std::max(First,A);
                Last = std::min(Last,B);
                return First < Last;
            };
            return Clip(From.X-Center.X,To.X-From.X,Half.X+Padding)
                && Clip(From.Y-Center.Y,To.Y-From.Y,Half.Y+Padding);
        }
    };

    // Tall Basalt cover in centimetres. The renderer and routing graph share these bounds.
    inline const std::array<Cover,14>& Pillars()
    {
        static const auto Boxes = []
        {
            std::array<Cover,14> Result{};
            int N = 0;
            for (float S : {-1.f,1.f})
            {
                Result[N++] = {{0,1050*S},{165,100}};
                for (float T : {-1.f,1.f})
                {
                    Result[N++] = {{1155*S,435*T},{70,160}};
                    Result[N++] = {{735*S,545*T},{95,195}};
                    Result[N++] = {{475*S,945*T},{72.5f,105}};
                }
            }
            return Result;
        }();
        return Boxes;
    }

    // Only the 36 cm end steps are accessible straight from the floor.
    // Plan around the taller steps so a side approach cannot ram a 108 cm riser.
    inline const std::array<Cover,16>& RouteBoxes()
    {
        static const auto Boxes = []
        {
            std::array<Cover,16> Result{};
            std::copy(Pillars().begin(),Pillars().end(),Result.begin());
            Result[14] = {{0,-Terrace},{280,95}};
            Result[15] = {{0,Terrace},{280,95}};
            return Result;
        }();
        return Boxes;
    }

    inline bool Clear(Point A, Point B, float Padding = 54.f)
    {
        if (std::abs(B.X) > 1800-Padding || std::abs(B.Y) > 1300-Padding) return false;
        for (const auto& Box : RouteBoxes())
            if (Box.Crosses(A,B,Padding)) return false;
        return true;
    }

    // Cost to centre from each visible corner. The two narrow step bypasses need closer corners.
    struct Routes
    {
        struct Corner { Point Position; float Cost; };
        std::array<Corner,65> Nodes{};
        int CountNodes = 1;

        Routes()
        {
            for (const auto& Box : RouteBoxes())
                for (float S : {-1.f,1.f})
                    for (float T : {-1.f,1.f})
                    {
                        const float Margin = Box.Half.X == 280 ? 62.f : 85.f;
                        Point P = Box.Center + Point{S*(Box.Half.X+Margin),T*(Box.Half.Y+Margin)};
                        if (Clear(P,P)) Nodes[CountNodes++] = {P,1.e8f};
                    }
            bool Done[65]{};
            for (int Step = 0; Step < CountNodes; ++Step)
            {
                int Best = -1;
                for (int I = 0; I < CountNodes; ++I)
                    if (!Done[I] && (Best < 0 || Nodes[I].Cost < Nodes[Best].Cost)) Best = I;
                Done[Best] = true;
                const Corner& A = Nodes[Best];
                for (int I = 0; I < CountNodes; ++I)
                {
                    Corner& B = Nodes[I];
                    if (!Done[I] && Clear(A.Position,B.Position))
                        B.Cost = std::min(B.Cost,A.Cost+(A.Position-B.Position).Length());
                }
            }
        }

        Point Next(Point Here, Point Goal, float Padding=54.f) const
        {
            if (Clear(Here,Goal,Padding)) return Goal;
            float Cost = 1.e8f;
            Point Waypoint = Here;
            for (int I = 0; I < CountNodes; ++I)
            {
                const auto& Node = Nodes[I];
                const float Distance = (Here-Node.Position).Length();
                if (Distance > 18 && Distance+Node.Cost < Cost && Clear(Here,Node.Position,Padding))
                {
                    Waypoint = Node.Position;
                    Cost = Distance+Node.Cost;
                }
            }
            return Waypoint;
        }
    };

    // Outer lanes split around an active guard when a teammate is already
    // contesting the front. Favor the nearer edge, break central ties by lane.
    inline Point GuardStep(Point Here,Point Target,Point Facing,int Lane,bool Supported)
    {
        const Point Offset=Here-Target;
        const float Side=Facing.X*Offset.Y-Facing.Y*Offset.X;
        if (!Supported || (Lane!=3 && Lane!=4) || Offset.Length()>330.f ||
            !VeilFaces(Facing.Dot(Offset),Side)) return {};
        const float Sign=std::abs(Side)>15.f ? std::copysign(1.f,Side) : (Lane==3 ? -1.f : 1.f);
        return Point{-Offset.Y,Offset.X}.Unit()*Sign;
    }

    // Wings leave the front during recovery, then plant for the next swing.
    // Stop at the shoulder instead of orbiting an opponent indefinitely.
    inline Point RecoveryStep(Point Here, Point Target, Point Facing, int Lane, float Remaining)
    {
        const Point Offset=Here-Target;
        const float Range=Offset.Length();
        if (Lane<1 || Lane>4 || Remaining<.22f || Remaining>.55f ||
            Range<170.f || Range>265.f || Facing.Dot(Offset)<.40f*Range) return {};
        const float Side=Facing.X*Offset.Y-Facing.Y*Offset.X;
        const float Sign=std::abs(Side)>22.f ? std::copysign(1.f,Side) : (Lane%2 ? -1.f : 1.f);
        return Point{-Offset.Y,Offset.X}.Unit()*(Sign*.55f);
    }

    // On the point, keep space for the sweep animation. Preserve facing
    // independently of footwork so a sidestep never changes the aim cone.
    inline Point Engage(Point Here, Point Target, const Point* Neighbors, int N, Point TargetSpeed = {}, Point Tangent = {})
    {
        const Point Delta = Target-Here;
        const float Range = Delta.Length();
        const Point Forward = Delta.Unit();
        const Point Right{-Forward.Y,Forward.X};
        // When a runner is bearing down, step across their path instead of
        // backpedalling at exactly their speed until pinned at the point rim.
        const bool Closing = Range < 350 && TargetSpeed.Dot(Forward)<-180;
        const Point Travel = TargetSpeed.Unit();
        auto Cost = [&](Point P)
        {
            const float D = (P-Target).Length();
            const float Error = D-std::clamp(D,210.f,250.f);
            // One stride of tangential progress can outweigh a small range
            // adjustment, but never a blocked path or leaving the point.
            float Penalty = Error*Error + 90.f*(Tangent.Dot(Tangent)*34.f-(P-Here).Dot(Tangent));
            if (Closing)
            {
                const Point Relative = P-Target;
                const float Along = std::clamp(Relative.Dot(Travel),0.f,TargetSpeed.Length()*.70f);
                const float Shortfall = std::max(0.f,175.f-(Relative-Travel*Along).Length());
                Penalty += 2.f*Shortfall*Shortfall;
            }
            for (int I=0; I<N; ++I)
            {
                const float Shortfall = std::max(0.f,155.f-(P-Neighbors[I]).Length());
                Penalty += Shortfall*Shortfall;
            }
            return Penalty;
        };
        // Compare a short stride to standing still. Require a meaningful gain
        // before changing position to avoid shuffling at the preferred range.
        float Best = Cost(Here)-100.f;
        if (Best <= 0 || Range < 1.f) return {};
        Point Heading{};
        for (float Angle : {0.f,3.14159265f,.7854f,-.7854f,1.5708f,-1.5708f,2.3562f,-2.3562f})
        {
            const Point Dir = Forward*std::cos(Angle)+Right*std::sin(Angle);
            const Point Next = Here+Dir*34;
            const Point Brake = Here+Dir*65;
            if (Brake.Length() > Radius-15 && Brake.Length() > Here.Length()) continue;
            bool Blocked = false;
            for (int I=0; I<N; ++I)
            {
                const Point Peer = Neighbors[I]-Here;
                if (Peer.Dot(Dir)>0 && (Peer-Dir*50).Length() < 90) Blocked = true;
            }
            if (Blocked) continue;
            const float Score = Cost(Next);
            if (Score < Best) { Best = Score; Heading = Dir; }
        }
        return Heading;
    }

    inline Point Approach(Point Here, int Side, int Lane, const Point* Neighbors, int N)
    {
        // Solve both ends in the same reference frame so equal-cost choices mirror.
        static const Routes Graph;
        const float Sign = Side ? -1.f : 1.f;
        Here = Here*Sign;
        // Peel away from the center lane once the last pair of pillars is
        // behind the pawn. Meet the fight on a shallow arc inside the point.
        const bool ThroughGate = Here.X > -585.f;
        const Point Goal{ThroughGate && Lane ? -205.f : -110.f,
                         LaneY(Lane)*(ThroughGate ? 2.f : 1.f)};
        // Displaced pawns can begin inside the planning margin. Exit along the nearest face.
        for (const auto& Box : RouteBoxes())
        {
            const Point D = Here-Box.Center;
            const float X = Box.Half.X+54-std::abs(D.X);
            const float Y = Box.Half.Y+54-std::abs(D.Y);
            if (X > 0 && Y > 0)
            {
                const Point Away = X < Y ? Point{std::copysign(1.f,D.X),0} : Point{0,std::copysign(1.f,D.Y)};
                // In a narrow bypass a full outward stride can hit the opposing pillar.
                const Point Along = X < Y ? Point{0,std::copysign(1.f,-Here.Y)} : Point{std::copysign(1.f,-Here.X),0};
                if (!Clear(Here,Here+Away*60,42))
                {
                    // Between the rear pier and terrace, either wall leads back
                    // to the same narrow corridor. Keep heading to its nearer end.
                    if (X>=Y && std::abs(Here.Y)>Terrace && std::abs(Here.Y)<950.f)
                    {
                        const Point Exit{Here.X<0 ? -1.f : 1.f,0};
                        if (Clear(Here,Here+Exit*60,42)) return Exit*Sign;
                    }
                    if (Clear(Here,Here+Along*60,42)) return Along*Sign;
                }
                return Away*Sign;
            }
        }
        const Point Delta = Graph.Next(Here,Goal)-Here;
        if (Delta.Length() < 18) return {};
        const Point Forward = Delta.Unit();
        const Point Right{-Forward.Y,Forward.X};
        float Best = -.25f;
        Point Heading{};
        for (float Angle : {0.f,.52f,-.52f,1.05f,-1.05f,1.57f,-1.57f})
        {
            const Point Dir = Forward*std::cos(Angle)+Right*std::sin(Angle);
            if (!Clear(Here,Here+Dir*60,44)) continue;
            float Score = Dir.Dot(Forward);
            for (int I = 0; I < N; ++I)
            {
                const Point Other = Neighbors[I]*Sign-Here;
                const float Ahead = Other.Dot(Dir);
                if (Ahead <= 0 || Ahead > 190) continue;
                const float Gap = (Other-Dir*std::min(Ahead,90.f)).Length();
                if (Gap < 94) Score -= 2.f;
                else if (Gap < 104) Score -= .15f;
            }
            if (Score > Best) { Best = Score; Heading = Dir; }
            if (Best > .999f) break;
        }
        return Heading*Sign;
    }

    // Unit heading to the next clear segment. Never consult enemy positions.
    inline Point Guide(Point Here)
    {
        if (Here.Length()<Radius) return {};
        // A lone capsule can use gaps too narrow for the group steering margin.
        // Look beyond short corner segments before recommending a heading.
        static const Routes Graph;
        const Point Way = Graph.Next(Here,{},43.f)-Here;
        const Point Direction = Way.Unit();
        if (Way.Length()>.1f && Clear(Here,Here+Direction*46,42)) return Direction;
        // A player hugging a wall may need to move away from it first.
        return Approach(Here,Here.X>0 ? 1 : 0,0,nullptr,0);
    }

    // Map world heading to HUD right and down, using the view yaw in radians.
    inline Point Compass(Point Heading,float Yaw)
    {
        const float C = std::cos(Yaw), S = std::sin(Yaw);
        return {Heading.Y*C-Heading.X*S,-Heading.X*C-Heading.Y*S};
    }
}
