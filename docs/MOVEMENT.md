# Movement and sound playtest

Pick Basalt Court, 5v5. Hold Tab for the route tip and both goals. Space jumps, E uses a skill, R uses a secondary, X spends a full ultimate charge and M toggles sound.

## Try the same approach three ways

Face the cyan crescent at Dusk from inside the ring, about 4 m from the plaque. Walk up either side as Vael. Repeat as Kael, running forward and jumping just before the face. Repeat as Tala, holding Space and pressing E on the way up. Have a friend pressure the landing from the opposite stair. Check whether Tala can stay for the high-ground fire bonus or needs Slipstream to get out. Repeat from amber Dawn and swap teams.

The Basalt 5v5 crown is 1.44 m high with 0.36 m steps. Everyone can walk either end. A normal jump plus the 0.4 m step allowance clears the 1.08 m shoulder. The crown sits outside scoring range. Holding it costs a body on the ring. First to 100 wins. Unopposed control earns 3% per second, a contested majority earns 1.25% and equal numbers pause scoring.

Foundry's orange Bellows and gold Kiln have lower 1.08 m tops like the smaller-layout Basalt terraces. Everyone can jump to these with timing. Use the close cover to break sightlines. Compare whether slower supports can rotate there without spending a team buff.

## Movement reference

Speeds are base m/s before buffs. Jump is initial upward speed in m/s. Release Space and land to jump again. Burst travel resolves on the cast tick with no additional recovery lock. Collision can shorten travel and still consumes the full cooldown. Times below start at cast.

| Hero | Speed | Jump | Decision and cost |
|---|---:|---:|---|
| Vael | 3.40 | 5.35 | Take stairs. Rally gives +25% within 5 m for 2 s every 9 s. In Basalt 5v5 it also shoves. Spending it on approach gives up that displacement. |
| Tala | 4.70 | 5.35 | Ash Surge travels 3.24 m every 4 s. Hold jump during ascent to vault. Elevation grants +15% fire rate. Slipstream gives +45% speed for 1.6 s every 7 s. |
| Sera | 3.90 | 5.35 | No mobility cooldown. Follow the tank up the nearer stair and keep allies visible within 4 m of Sanctuary for 3 s, 8 s cooldown. |
| Korr | 4.10 | 5.35 | +12% off point. Rift Crash travels 4.50 m every 6 s. A short landing can waste the 1.2 s slow. Save it to dislodge a formation. |
| Kael | 5.15 | 6.35 | +20% airborne. Jump directly up. Phase Step travels 3.06 m every 4 s and halves damage for 0.55 s. Nightfall adds 20% speed for 3 s after a 0.5 s windup at 100 charge. |
| Nyra | 4.55 | 6.10 | Jump directly up. +15% below half HP. Wind Song gives slow protection and +20% speed within 5 m for 2 s every 9 s. Save it for the group's exit. |
| Iven | 3.45 | 5.35 | No dash. Deny stairs with slowing bolts. Anchor within 3.5 m of allies for Ice Ward, 2.5 s every 8 s. |
| Cass | 4.15 | 5.35 | Forge Heart grants +30% speed and attack rate for 2 s every 6 s. Sprinting too early costs close-range fan attacks. |
| Iskar | 3.85 | 5.35 | No dash. Use the rear stair to maintain long healing lines. Star Blessing cleanses and boosts healing for 3 s every 8 s. |

Vael can hold Shift or right mouse in Basalt 5v5 for up to 4 s of frontal block across 140 degrees at 78% movement speed. Release for 1 s before recharge at 0.8 s per second. Emptying the shield delays recharge to 1.6 s and requires 1 s of reserve before reuse, about 2.85 s total. Attack from two angles to force a turn.

## Listen with headphones

Count nearby enemy steps on the left and right. Elevated steps have a bright second note. Compare takeoff, landing and the E ready tone. Approach each plaque with eyes off the HUD. Dusk and Dawn pulse at 523 and 392 Hz. Bellows and Kiln descend from 147 and 220 Hz. Walls attenuate the sounds.

The generated court-audition.wav plays E, R, ultimate warning and activation in groups of four for Vael, Tala, Sera, Korr, Kael, Nyra, Iven, Cass and Iskar. The last eight cues are empty, friendly control, enemy control, tie, friendly majority, enemy majority, victory and defeat. Occupancy needs 160 ms to settle with 900 ms between tones. Different waveforms still need human recognition tests.

## Mastery and evidence

Each finished round can earn one mark for a hero action and one for cumulative contested time at a tie or a one-player lead. Targets increase with badge rank. Hold targets are 5, 10, 15 and 20 s. Titles advance at 1, 5, 15 and 30 marks. Progress stays in browser storage and grants no combat benefits. Leaving early earns nothing. Match review and exported contribution data include effective ally healing, E time, pivotal ticks, burst count, travel in metres and burst climbs to at least 1 m. Time counters use 60 ticks per second. A climb is a change in terrain under a burst, not evidence that the player survived.

Run node Balance/slice/mastery.cjs for four seeds across six ordered Dive, Brawl and Poke pairings on Basalt 5v5. The 24 bot rounds averaged 164.56 s with 88.9% of elapsed time contested. All 240 players met the introductory hold goal. E uptime is active time divided by alive time. Ally healing excludes overheal and self-heals.

| Hero | Intro kit goals | Highest kit goals | E uptime | Mean ally HP restored |
|---|---:|---:|---:|---:|
| Vael | 16/16 | 15/16 | 19.2% | 0 |
| Tala | 32/32 | 32/32 | 1.5% | 0 |
| Sera | 33/48 | 22/48 | 37.9% | 6158 |
| Korr | 16/16 | 15/16 | 7.0% | 0 |
| Kael | 32/32 | 32/32 | 8.3% | 0 |
| Nyra | 32/32 | 27/32 | 9.4% | 3969 |
| Iven | 16/16 | 15/16 | 21.7% | 0 |
| Cass | 31/32 | 19/32 | 23.6% | 0 |
| Iskar | 16/16 | 16/16 | 34.9% | 4637 |

Bots favor the ring. Tala and Kael met even the highest hit targets every time, while Sera depended heavily on ally positioning. Before raising thresholds, compare human approach choices, time to first contact, survival four seconds after vaulting, missed escape attempts and correct audio callouts with teams reversed. Use replay positions and player reports for these observations. The current sample cannot establish retention, route preference or human balance.
