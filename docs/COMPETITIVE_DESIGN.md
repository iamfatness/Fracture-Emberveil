# Competitive design

## Positioning and one-on-one play

In Basalt 5v5, bots look for visible opponents separated from visible teammates by more than five metres or blocked sight. Dive favors an isolated healer within one engagement, Brawl prioritizes close opportunities within 4.6 m, and Poke damage dealers can switch across the open lane. An unseen ally can still intervene. There is no isolation damage bonus. This changes bot target selection only.

Run node Tests/position.cjs for matched-kit trades, one missed opening, a projectile dodge, a pier sight break and isolated versus supported targets on each side. In human sessions, record whether the losing player could identify the missed action, the nearest safe corner and a teammate able to help.

5v5 fields one tank, two damage dealers and two healers. The 3v3 and 6v6 formats use one and two of each role respectively. Heroes are unique per side. Hold roster and rules constant during route comparisons.

Pair teams across sides. Track control time, failed returns, first elimination conversion and recovery after three deaths. Compare aim and timing interventions with matching untreated seeds. Test whether the losing team can contest after regrouping. Review unreturned deaths alongside completed returns to avoid survivorship bias.

## Basalt preview 10 | turning and retreat

Silver Veil covers 70 degrees either side of Vael's facing for two seconds in Basalt 5v5. It reduces qualifying damage by 75%. The direction of a travelling hit is evaluated on arrival. Each contact is resolved independently, so two attackers on opposite sides force a facing decision. The crest represents personal protection. Allies behind it remain exposed.

Run node Balance/slice/pier.cjs to sweep retreat start times in a scripted Tala matchup from both sides. Two Talas start seven metres apart beside the pier, at (2, 2.8) and (9, 2.8) or their rotations. The defender strafes to cover while facing the attacker. At 60 Hz the latest surviving start was tick 76 (1.267 s) against continuous tracking, tick 78 with Slipstream on retreat and tick 84 with one missed opening. Each last survivor had 12 HP. These 606 trials bound one angle without healing, return fire, latency or aim correction delay. Retest against people before tuning the very small two-tick movement advantage.

For human pairs, alternate sides and swap who opens the duel. Ask each player to point out the first exposed step and the angle that forced the retreat. Repeat with a healer watching the corner, then with a second attacker splitting the angle. Record whether the right response changed, whether the cue arrived in time and whether either player could explain a loss.

## Converting an opening on Basalt

The paired preview 10 fixtures point to two distinct problems. Against Dive, Brawl scored the first uncontested elimination 72 times in 120 training games and 15 times in 24 reserve games. Brawl converted just 31/72 and 2/15. Against Poke, Brawl conceded first in 117/120 and 24/24 but recovered to win 40/117 and 12/24 of those games. See Balance/slice/veil/exposure.json. Trades are excluded from both opening groups.

Test two responses separately with people. Against Dive, keep one teammate watching the support exit after an opening and compare with pursuing the retreating opponent. Against Poke, stage behind a pier and cross together when Vael turns the guard toward the exposed lane. Compare against holding the open middle. Review the next five seconds for a trade, lost healing sight, point control and safe retreat. Keep first elimination associational. A fixed bot lineup and route can determine both the opener and subsequent fight.
