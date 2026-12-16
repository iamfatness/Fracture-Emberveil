# Native Dominion development target

Status on 2026-12-15 — gameplay source implemented for an initial UE5 spike. MSVC compiled and ran the standalone rule tests on Windows. Editor preflight could not find a configured UE5 installation. Unreal Header Tool, engine compilation, packaging, multiplayer, graphics, inputs, audio and performance remain unverified.

## Build and smoke test

From the repository root in PowerShell run the independent C++ tests. With a licensed UE5 installation set UE_ROOT to its directory containing Engine, then build the editor target. Record the successful engine revision before locking a team version.

~~~powershell
./Native/Build.ps1 Rules
./Native/Build.ps1 Editor
./Native/Build.ps1 Drill
./Native/Build.ps1 Host
./Native/Build.ps1 Join
~~~

Use Drill after Editor for an offline standalone session. For multiplayer use separate terminals for Host and each Join. Host runs an editor server on UDP 7777. Keep testing on loopback or an isolated test network. This prototype has no invitation checks. Join defaults to loopback. Use Game for a Development client compile, Server for a source-engine dedicated target, and Package to cook Entry and archive the Windows Development client under Saved/WindowsDev. Only run packaging after a successful editor build. Host and Join request trace channels for Insights. A configured server tick cap of 60 is not a measurement of sustained simulation speed.

1. Start Drill and check that Sun has four bots plus the local player and Moon has five bots. In a separate Host session join twice. Verify the second client takes a Moon bot with its existing position, health, charge and defeat timer. Confirm each HUD shows four bots on each side and matching scores. Disconnect one client, verify the bot count returns to nine, then disconnect everyone. The next client should start a fresh round.
2. Move with WASD, look with mouse, jump with Space. Test the overlook steps on each flank. Check pawn blocking at each approach pillar. Verify the 1.25 s revival shield ends on a successful cast or leaving the protected area. Confirm that only the attacker sees the hit count and the defeated player sees the final damage and range.
3. Hold LMB for Close Sweep. Confirm 39 damage to each visible rival inside the cone, zero through cover. E activates Silver Veil, R activates Rally and X spends full charge on Dawn Wall. Check the half-second warning, four-second field and mitigation precedence. Try acting during defeat and rejoining the point on the next wave.
4. Confirm tied occupancy stalls, a contested majority earns 1.25 per second and uncontested control earns 3. At 100 verify scoring and combat stop. After ten seconds verify a fresh round starts with the same connected teams, reset charge and empty scores.
5. Capture server and client traces separately, including corrections during Rally, death and respawn. Inspect frame times and replication cost before tuning.

## Scope and known gaps

The authority fills each side to five Vaels after the first human enters. Human counts determine which side receives the next join, with Sun winning ties. At ten human players the mode assigns no further pawn. If a disconnect destroys the player pawn a fresh bot is created. Otherwise the unpossessed pawn switches to bot control. The last disconnect clears the drill. There is no reconnect identity or reservation.

Bots use a 10 Hz decision loop, five mirrored lanes, direct steering through the main approach and the same server ability checks as human players. They prefer nearby visible enemies, defend when hurt and avoid stacking a nearby Dawn Wall. They have no pathfinding or flanking logic and may stall against cover or other pawns. This Vael mirror drill is for checking movement and combat plumbing. It cannot establish mixed-role balance.

The authority validates inputs, resolves contact from the current pawn pose, advances cooldowns and scores occupancy. GAS grants four server abilities with a defeat tag blocking activation. Character Movement handles normal movement prediction. Combat uses ordered server execution without rollback or simultaneous hit grouping. Speed changes replicate without custom saved moves, so corrections are possible. Steadfast has a tested slow multiplier but there is no slow caster in this mirror match.

The runtime graybox mirrors the browser Basalt 5v5 cover, stepped flanks and 515 cm point radius. Compare with the latest browser map before promoting it. Cubes, HUD labels and an arm arc are development aids. Missing work includes production character art, team materials, animation graphs, Control Rig, Niagara and MetaSound content, role selection, alternate spawn routing, session security and deployment. Plugin declarations only enable the content tools.

The build script now looks for a single complete UE5 Epic Launcher installation when UE_ROOT is unset. The standalone MSVC checks cover wave boundaries, sweep geometry, mitigation, point scoring, score reset and both teams’ shelter boundaries. Native ten-second restart, replication, HUD and spawn control remain source-only until Editor tests run.
