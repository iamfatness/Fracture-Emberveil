# Basalt Court 5v5 playtest

The 36 × 26 m floor, 1.42 m eye height and 3.25 m interior cover remain fixed so the new lanes can be compared against v0.13. The scoring radius increases from 4.65 to 5.15 m, giving ten players about 23% more floor area. The nearest stair edge is 5.75 m from center, so defenders on the 1.08 m overlooks must drop to contest. The simulation, renderer and replay share the same cover rectangles through courtBlocks. Foundry and other team sizes retain the original layouts.

## Routes and tradeoffs

- Main is a direct race. The unobstructed 5.5 m opening allows ranged pressure and leaves the central spawn exposed once enemies advance. Fall back around either entrance pillar to break sight.
- The staging pockets between the first two sets of pillars give a team space to wait for allies. Cross behind the inner pillar to reach the stairs. The short passage between the inner and outer pillars has just 1 m of clearance before the wall collision margin, so approach it single file. The wider outside lane bypasses that pinch.
- Both overlooks have 0.36 m steps accessible on foot. They reward Tala but leave players exposed from the opposite stair. The fastest way down is to walk off the inner edge.
- Reviving grants at most 1.25 s of direct damage immunity while on the home side of the 12.6 m line. Primary fire, successful casts or ultimate windup remove it. This does not block displacement, area debuffs or body blocking. Check camping at both exits in human trials.
- Ground acceleration is 48 m/s², rising to 66 during reversals. Same-team separation targets 1.36 m and opposing separation 1.68 m in lineup matches. Four collision passes redistribute blocked pushes. Legacy unplanned bot matches still omit player separation.

## Reproducible travel checks

Run node Tests/basin.cjs at the repository root. With no enemies, jumping or abilities, Vael took 449 ticks (7.48 s at 60 Hz) on each of four mirrored paths via the outer shoulder, stair summit and drop to 4.9 m. This tests accessibility with specific waypoints. It is not a shortest-path estimate.

Run node Balance/tempo/routes.cjs for the direct center run. Vael entered at 2.75 s from opening spawn and 2.33 s after revival. Tala took 2.03 and 1.73 s. The expected Vael death-to-point time of 6.78 s assumes uniform wave timing and an uninterrupted return. Entry and first damage are different events.

Human validation remains open. Record the route, first contact, life lost, next wave, first return damage and when at least three allies can contest together. Compare both spawn sides. Watch for repeated deaths before reaching the first pillar, shoulder snags, unreadable damage sources, and whether the longer stair route earns enough advantage to justify leaving the team.
