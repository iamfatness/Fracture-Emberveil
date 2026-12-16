# Basalt Court 5v5 playtest

The 36 × 26 m floor, 1.42 m eye height and 3.25 m interior cover remain fixed so the new lanes can be compared against v0.13. The 5v5 scoring radius is 6.25 m. This gives ten players 122.7 square metres of floor, 47% more than the previous 5.15 m radius. The nearest stair edge is 6.70 m from center, so defenders on the 1.08 m overlooks must drop to contest. The simulation, renderer and replay share the same cover rectangles through courtBlocks. Foundry and other team sizes retain the original layouts.

## Routes and tradeoffs

- Main is a direct race. The unobstructed 5.5 m opening allows ranged pressure and leaves the central spawn exposed once enemies advance. Fall back around either entrance pillar to break sight.
- The staging pockets between the first two sets of pillars give a team space to wait for allies. Cross behind the inner pillar to reach the stairs. The short passage between the inner and outer pillars has just 1 m of clearance before the wall collision margin, so approach it single file. The wider outside lane bypasses that pinch.
- Both overlooks have 0.36 m steps accessible on foot. They reward Tala but leave players exposed from the opposite stair. The fastest way down is to walk off the inner edge.
- Reviving grants at most 1.25 s of direct damage immunity while on the home side of the 12.6 m line. Primary fire, successful casts or ultimate windup remove it. This does not block displacement, area debuffs or body blocking. Check camping at both exits in human trials.
- Ground acceleration is 48 m/s², rising to 66 during reversals. Same-team separation targets 1.36 m and opposing separation 1.68 m in lineup matches. Four collision passes redistribute blocked pushes. Legacy unplanned bot matches still omit player separation.

## Reproducible travel checks

Run node Tests/basin.cjs at the repository root. With no enemies, jumping or abilities, Vael took 449 ticks (7.48 s at 60 Hz) on each of four mirrored paths via the outer shoulder, stair summit and drop to 4.9 m. This tests accessibility with specific waypoints. It is not a shortest-path estimate.

Run node Balance/tempo/routes.cjs for the direct center run. Vael entered at 2.43 s from opening spawn and 3.17 s after revival. Tala took 1.80 and 1.88 s. The estimated Vael death-to-point time of 7.62 s assumes uniform wave timing and an uninterrupted return. Entry and first damage are different events.

Human validation remains open. Record the route, first contact, life lost, next wave, first return damage and when at least three allies can contest together. Compare both spawn sides. Watch for repeated deaths before reaching the first pillar, shoulder snags, unreadable damage sources, and whether the longer stair route earns enough advantage to justify leaving the team.

## Enlarged point in browser preview 9

All nine heroes reached the point on all three mirrored routes in Balance/slice/lanes.cjs. Vael took 2.43 s through main with uninterrupted sight from center, 4.75 s via the pocket with 0.95 s of continuous cover, and 6.25 s via the terrace with 3.15 s of continuous cover. From 213 of 489 sampled point positions a clear ground ray reached every opposing opening slot. This leaves a spawn pressure risk. The next human test should measure safe exits against a team already holding center.

## Route and revival study on d5a14bf

Run node Balance/slice/lanes.cjs. Each triple gives time to first entry, time with a clear ray from point center and longest continuous cover, in seconds. The paths use Brawl slots, including substitutions, so Tala starts in the outer damage slot here. The earlier tempo script uses Dive slots. All nine heroes completed all three approaches from both sides with identical mirrored timing, without jumps or abilities.

| Hero | Main | Detour behind inner pier | Diagonal stair route |
| --- | --- | --- | --- |
| Vael | 2.75 / 2.75 / 0 | 5.07 / 4.12 / 0.95 | 6.20 / 3.27 / 2.93 |
| Tala | 2.20 / 2.20 / 0 | 3.70 / 2.93 / 0.77 | 3.95 / 1.82 / 2.13 |
| Sera | 2.62 / 2.62 / 0 | 4.33 / 3.47 / 0.87 | 4.73 / 2.17 / 2.57 |

The pocket is a place to wait for a wave. A solo detour there adds exposure. For Tala the diagonal stair path spent less time exposed to center than main while trading 1.75 s of entry time for elevation.

Run node Balance/slice/returns.cjs and .venv/Scripts/python Tests/slots.py for a separate revival experiment. Sample 341 positions at half-metre intervals inside the point. The center slot is visible from every sample in the current layout. From 177 positions an opponent can see all five. The alternatives move the wave behind existing piers, with the tank 1.5 m farther back. In each condition eight seeds, three lineups and both sides supply 48 waves. The same exit steering applies to all layouts. The probe stops at the first death, the third distinct arrival or six seconds. The harassment case uses a stationary Tala at the near rim, perfect aim toward the lowest-health visible unshielded target and no return fire or abilities from the wave.

| Lateral offset | Mean slots visible | Positions seeing any | Quiet shield mean | Third arrival, quiet | Third before loss under fire |
| --- | ---: | ---: | ---: | ---: | ---: |
| Current | 4.501 | 341 | 0.541 s | 2.910 s | 2/48 |
| 3.60 m | 1.026 | 255 | 0.919 s | 3.179 s | 10/48 |
| 4.15 m | 0.358 | 109 | 0.998 s | 3.283 s | 10/48 |
| 4.65 m | 0.129 | 44 | 1.069 s | 3.366 s | 6/48 |

All 192 quiet waves achieved three arrivals. The 4.15 m candidate hides the group from center. Fixed camera views show the tank partly exposed from the near rim and the route indicator pointing right at revival. Deeper cover alone does not resolve exit pressure. Preserve current live rules while evaluating split exits and active defense in whole rounds. The static camera study excludes movement, other players and active ability effects.

## Sheltered wave revision

Basalt 5v5 with team plans keeps its starting slots. After defeat, the west team returns at (-13.1, 5.1), (-13.1, ±3.65) and (-14.55, ±3.65). East mirrors both axes. The first camera heading aims diagonally past the pillar. Holding forward alone can reach the ring. The camera never auto-steers afterward. Cover can still be flanked. Firing or casting ends the revival shield.

Run node Tests/waves.cjs for 31 nonempty wave subsets across three plans and two sides. All 480 returning slots reached the point with forward input alone within 215 ticks (3.58 s), absent opponents and abilities. Vael took 3.58 s from the new rear approach compared with 2.33 s in the old open lane. The earlier direct-route measurements are historical. The current tempo script uses the revival heading when the new slots are active.

Run node Balance/slice/revival.cjs 64 9900001 open,split,sheltered in a checkout with an empty output destination for this seed. See Balance/slice/return-study.json. The comparison uses 64 matched phases, three composition pairings and both sides per layout. Split uses a 3.25 m offset. Sheltered uses 3.65 m. Inputs are reevaluated every six ticks. The three layouts produced 1,152 complete games with no timeout.

| Measure | Open | Split | Sheltered |
| --- | ---: | ---: | ---: |
| Revivals | 19,088 | 18,519 | 18,709 |
| In view and range of an enemy primary at revival | 88.6% | 35.6% | 6.9% |
| Hurt within one second | 21.5% | 17.7% | 15.6% |
| Died again before arrival | 6.7% | 7.4% | 7.5% |
| Completed return mean | 3.00 s | 3.04 s | 3.14 s |
| Completed group recovery mean | 11.44 s | 11.13 s | 11.47 s |
| P90 group recovery | 22.13 s | 21.48 s | 22.55 s |
| West wins | 193 | 200 | 192 |

Selected sheltered for playtesting to reduce exposure at revival. No extra speed was retained. Line of sight ignores aim, cooldown, shields and other players. Incomplete returns include those cut off by round end. Three down followed by three simultaneously on point counts as recovery. 1,776 of 2,116 such breaks recovered in sheltered games. Poke won 110 of 256 appearances versus 133 open. Track Poke, repeat deaths and the tank’s longer approach before accepting this layout. Results are paired bot observations and cannot establish human preference.

## Native point spacing experiment

The opening drill previously sent every engaged bot straight toward the nearest target until the gap fell below 195 cm. Once in reach, a bot could stay motionless even when a player walked into its capsule. The new rule only applies while both participants are inside the circle. At each decision it compares staying put with eight possible steps. It prefers 170 to 230 cm to the target and at least 155 cm between nearby centers. A braking check avoids choosing an outward step near the edge. Aim still tracks the closest visible opponent. Movement outside the circle continues to use the route graph.

The C++ spacing fixture starts five bots at 108 cm lateral spacing, 110 cm in front of a stationary player. The initial radial retreat experiment left the outer pairs 108 cm apart. After adding sidesteps, three seconds of 34 cm steps yielded minimum separation of 149.0 cm. Final target distances ranged from 212.0 to 247.8 cm. Both mirrored starts produced the same measurements. This fixture approximates movement without acceleration, network latency, collision resolution, hit reactions or player counterplay.

Before widening the opening approach, the separate route fixture retained all 64 cover recovery cases. With 100 ms decisions and no Rally, all five arrived in 3.00 s from the opening formation or 3.25 s from revival. A stationary obstruction increased those times to 3.50 s and 3.82 s. These times are for the native route fixture only.

The next approach keeps the narrow lanes through the gate and widens the goals after the final pillars. Outer goals land at 205 cm from the halfway line and 432 cm from the central lane. Both sides still recovered all 64 cover cases in the route fixture. With the same 100 ms decisions and no Rally the full opening wave took 3.18 s and the return took 3.45 s. With the stationary obstruction the times were 3.50 s and 3.83 s. This trades about 0.2 s on an open route for a wider front at contact.

## Native wave exit, build 45

The build 44 first-person view from the center seat's wave spawn faced directly into a pillar. Leave the opening positions alone. For returns, the native Sun positions in centimetres are (-1580,385), (-1740,-405), (-1740,405), (-1420,-365) and (-1420,365). The stress-only sixth slot mirrors the first across the lane centerline. Reverse both axes for Moon. Each view aims inward through the opening.

RoutesTest checks a 510 cm forward segment from every slot with 54 cm of map clearance, separation from each stationary teammate's starting capsule, and blocked center-to-spawn sight. These cover the center ray and stationary neighbors. They cannot rule out exposure from other angles or contact between moving teammates. The browser still uses its previous layout.

With 100 ms bot decisions and no Rally the new complete five-person wave reached the objective in 3.47 s vs 3.45 s previously. With a stationary blocker the time was 3.50 s vs 3.83 s. West and east matched. The opening stayed at 3.18 s clear and 3.50 s blocked. A first candidate took 4.12 s for either return and was discarded. The fixture measures a simulated wave, separate from the packaged first-person exit checks.

## Finding the point from a flank

The first directional cue reused the group steering margin. Following it for up to 120 steps of 34 cm failed to reach the scoring ring from 118 of 10,144 sampled floor positions. Some paths alternated between two corners near the overlook. The revised cue checks whether a solo capsule can reach a visible waypoint with a 43 cm margin, then checks the next 46 cm of motion against the 42 cm capsule radius. If the player is too close to a wall, the cue uses the existing escape direction. The arrow uses camera yaw. The distance is horizontal range to the point center.

The native route fixture samples legal floor positions outside the ring on a 25 cm grid. It reached the point from all 10,144 starts at 11.33, 22.6, 34 and 45.2 cm per step, with a limit of 300 steps for each path. This measures static paths. Other players, acceleration, elevated starts and player response time are outside that test.
