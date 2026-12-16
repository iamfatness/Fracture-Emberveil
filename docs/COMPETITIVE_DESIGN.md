# Competitive design

## Positioning and one-on-one play

In Basalt 5v5, bots look for visible opponents separated from visible teammates by more than five metres or blocked sight. Dive favors an isolated healer within one engagement, Brawl prioritizes close opportunities within 4.6 m, and Poke damage dealers can switch across the open lane. An unseen ally can still intervene. There is no isolation damage bonus. This changes bot target selection only.

Run node Tests/position.cjs for matched-kit trades, one missed opening, a projectile dodge, a pier sight break and isolated versus supported targets on each side. In human sessions, record whether the losing player could identify the missed action, the nearest safe corner and a teammate able to help.

5v5 fields one tank, two damage dealers and two healers. The 3v3 and 6v6 formats use one and two of each role respectively. Heroes are unique per side. Hold roster and rules constant during route comparisons.

Pair teams across sides. Track control time, failed returns, first elimination conversion and recovery after three deaths. Compare aim and timing interventions with matching untreated seeds. Test whether the losing team can contest after regrouping. Review unreturned deaths alongside completed returns to avoid survivorship bias.
