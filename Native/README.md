# Native Dominion development target

UE 5.9.0 CL 61469031 on Windows compiled FractureEditor and Fracture with MSVC 14.44 and Windows SDK 10.0.26100. The loopback test runs the editor in dedicated mode and two offscreen clients. The standalone FractureServer target needs a source engine. Native human play, input feel, audio and graphics quality remain open.

## Build and smoke test

From the repository root in PowerShell run the independent C++ tests. With a licensed UE5 installation set UE_ROOT to its directory containing Engine, then build the editor target. Record the successful engine revision before locking a team version.

~~~powershell
./Native/Build.ps1 Rules
./Native/Build.ps1 Editor
./Native/Build.ps1 Drill
./Native/Build.ps1 Host
./Native/Build.ps1 Join
~~~

Use Drill after Editor for an offline standalone session. For multiplayer use separate terminals for Host and each Join. Host runs an editor server on UDP 7777. Keep testing on loopback or an isolated test network. This prototype has no invitation checks. Join defaults to loopback. Use Game for a Development client compile, Server for a source-engine dedicated target, and Package to cook Entry and archive the Windows Development client under Saved/WindowsDev. Only run packaging after a successful editor build. Host and Join request trace channels for Insights. The server cap is 64 Hz. Check measured cadence separately.

Interactive clients open with the pointer free. Up and Down select an option. Left and Right adjust sensitivity (0.01 to 0.50), horizontal field of view (80 to 110 degrees) or vertical inversion. Home restores 0.12, 96 degrees and normal look. With the game focused, press Enter to save and enable mouse look. Escape or loss of focus opens the panel again. Offline play pauses while the panel is open. Online play continues.

For a desktop playtest, check that you can move the cursor outside the client at launch. After Enter, try Escape and switching apps separately while moving and holding Sweep. Verify the pointer is free, actions stop and returning to the game requires Enter again. Relaunch to check saved settings. The automated command `python -B Native/capture.py output/verified39 --review --controls` runs offscreen and sends keys directly to Unreal. It checks standalone pause, adjustments, resume, Escape, reset and disabled capture and lock at five checkpoints. Desktop focus, physical input and settings persistence require separate verification.

1. Start Drill, press Enter and check that Sun has four bots plus the local player and Moon has five bots. In a separate Host session join twice. Verify the second client takes a Moon bot with its existing position, health, charge and defeat timer. Confirm each HUD shows four bots on each side and matching scores. Disconnect one client, verify the bot count returns to nine, then disconnect everyone. The next client should start a fresh round.
2. Move with WASD, look with mouse, jump with Space. Test the overlook steps on each flank. Check pawn blocking at each approach pillar. Verify the 1.25 s revival shield ends on a successful cast or leaving the protected area. Confirm that only the attacker sees the hit count and the defeated player sees the final damage and range.
3. Hold LMB for Close Sweep. Confirm 39 damage to each visible rival inside the cone, zero through cover. E activates Silver Veil, R activates Rally and X spends full charge on Dawn Wall. Check the half-second warning, four-second field and mitigation precedence. Try acting during defeat and rejoining the point on the next wave.
4. Confirm tied occupancy stalls, a contested majority earns 1.25 per second and uncontested control earns 3. At 100 verify scoring and combat stop. Check the final scores, time on the point while alive, damage after mitigation, final blows and defeats. On a server the next match starts after ten seconds with the same teams. Offline the pointer should be free and the result should remain until Enter starts a new round or Q quits. Confirm that entering another round resets charge, point scores, stats and player positions.
5. Capture server and client traces separately, including corrections during Rally, death and respawn. Inspect frame times and replication cost before tuning.

### Offline round and replay

Run `python -B Native/capture.py output/verified44 --review --round` against the extracted Development game. Add `--moon` for the other side. The unattended player uses the same scripted opening as the short fight, then stays idle while the other nine pawns play to 100. No score is injected. The probe records the result, checks it again after 360 paused HUD frames, sends Enter directly to the viewport and verifies that all ten pawns reset together and charge begins building again. It saves three views showing the fight, result and new round.

Outside the point, the blue arrow below the score shows the next turn on a ground route. The number is straight-line horizontal distance to the center. The arrow does not account for other players and disappears while on the point or defeated.

Build 45 adds `--drive-return` alongside `--round`. This variant moves forward for 38 fixed frames after the first respawn, then steers toward center and uses Sweep. From build 47 the probe follows the route indicated by the HUD. Interactive play always leaves steering to the player. It verifies at least 510 cm of forward travel with no more than 15 cm of sideways displacement and saves two extra views. Both variants support `--moon`. For a screenshot check run `python -B Native/capture.py output/verified48 --review --round --drive-return --check-guide`. This uses ffmpeg to check the cyan shape starts upright and points right before the first turn. Add `--moon --height 1080` for the opposite spawn at 1080p. The pointEntryFrames array reports time from each observed respawn to first living point entry at 30 steps per second. Compare its length with respawns to count missing entries.

Run `python -B Native/online_round.py output/verified45` to test a complete networked match with a packaged listen host and one remote client on loopback. Both run unattended using null RHI. Only the Moon client receives simulated input, leaving distinct personal records. The judge compares the final Moon record on both processes, checks that no Sun snapshot was logged on Moon and waits for both scoreboards to clear after the intermission. Evidence is saved to round.json in the smoke directory. This is a functional replication test. For timing use the full court load test.

Only the server accumulates individual statistics. Each player's final snapshot is replicated to its owner. On-point time includes contested and stalled occupancy. Final blows count the last damage event and do not include assists. A player taking a bot's slot starts a fresh personal record. A scripted Enter tests the control path and cannot establish voluntary replay interest.

## Optional local Basalt court review

In an isolated Development project with the combined static mesh at `/Game/Review/Basalt/BasaltCourt.BasaltCourt`, add `-CourtReview` to Drill or Join. Both open an interactive window. The switch works alongside `-VaelReview`. The default yaw is 0 degrees. For a sideways import try `-CourtReviewYaw 90` or `-CourtReviewYaw -90` in PowerShell. The equivalent direct engine flag takes an equals sign, for example `-CourtReviewYaw=90`.

The client checks for a populated mesh, assigned non-default materials, quarter-turn orientation, a centered footprint, and a base within 50 cm of zero. Rotated dimensions should be about 3916 × 2916 × 903 cm, within roughly five percent per axis. A failed check leaves the graybox visible. Dedicated servers skip the visual load. With a successful load the original gameplay boxes remain as blockers for movement and traces, and the scoring ring stays visible. The art contributes no collision or navigation.

Bounds cannot detect reversed team ends, mirrored layouts or local cover mismatches. Compare a review client against a default client at both spawns, the steps, point edge and each pillar. Check movement, occlusion, hit confirmation and scores. The 135 cm perimeter art has a taller 350 cm gameplay boundary behind it. Test jump containment and keep all playable targets inside that boundary. Engine compilation, lighting, material appearance and alignment still need verification.

## Optional local Vael review

After the editor import via `Forge/pipeline/ue_review.py`, use `./Native/Build.ps1 Drill -VaelReview` or add `-VaelReview` to Join for each client under review. Both actions open an interactive game window. The local Development client reads `Saved/VaelReview.json` only with this flag. Dedicated servers skip the review. Keep the manifest and imported assets local.

The JSON `mesh` path must point to `/Game/Review/vael_<revision>/Vael.Vael`. The `clips` object maps Idle, Walk, Run, Jump, Guard and Sweep to sibling objects such as `Idle.Idle`. All six must have positive duration and share the mesh skeleton. A missing or invalid kit or a mesh outside 150-235 cm keeps the cube. The capsule and first-person arm remain unchanged.

Check the log for a successful kit load. Observe a second pawn starting, running, slowing, jumping and landing. Sweep takes priority over Veil guard, then airborne poses, then locomotion. Check defeat and revival for a body swap or visible cube. Compare facing against movement and foot height against the floor. The mesh starts at the capsule base with -90 degrees of yaw. Override with `-VaelReviewYaw 0` in the script if the import already faces forward. Repeat without the review switch to verify the cube fallback.

The standalone tests cover pose choice and timing. The engine path still needs compilation and visual review. Clips switch directly without blending. Material quality, foot sliding and network smoothing remain unverified.

## Scope and known gaps

The authority fills each side to five Vaels after the first human enters. Human counts determine which side receives the next join, with Sun winning ties. At ten human players the mode assigns no further pawn. If a disconnect destroys the player pawn a fresh bot is created. Otherwise the unpossessed pawn switches to bot control. The last disconnect clears the drill. There is no reconnect identity or reservation.

Bots use a 10 Hz decision loop, five mirrored lanes, cover-aware steering and the same server ability checks as human players. They prefer nearby visible enemies, defend when hurt and avoid stacking a nearby Dawn Wall. They steer around nearby players but cannot plan coordinated flanks. Dynamic crowds may still block a route. This Vael mirror drill is for checking movement and combat plumbing. It cannot establish mixed-role balance.

The authority validates inputs, resolves contact from the current pawn pose, advances cooldowns and scores occupancy. GAS grants four server abilities with a defeat tag blocking activation. Character Movement handles normal movement prediction. Combat uses ordered server execution without rollback or simultaneous hit grouping. Speed changes replicate without custom saved moves, so corrections are possible. Steadfast has a tested slow multiplier but there is no slow caster in this mirror match.

The runtime graybox mirrors the browser Basalt 5v5 cover, stepped flanks and 625 cm point radius. Compare with the latest browser map before promoting it. Cubes, HUD labels and an arm arc are development aids. The textured review adds team materials, animation blending and Niagara. Production character art, Control Rig, MetaSound content, native role selection, session security and deployment remain open.

The build script now looks for a single complete UE5 Epic Launcher installation when UE_ROOT is unset. The standalone MSVC checks cover wave boundaries, sweep geometry, mitigation, point scoring, score reset and both teams’ shelter boundaries. Native ten-second restart, replication, HUD and spawn control remain source-only until Editor tests run.

## Headless two-client network smoke

First compile the current editor target with `./Native/Build.ps1 Editor`. Run `./Native/Build.ps1 Smoke` with Python 3.10+ available. This starts three hidden UnrealEditor processes on loopback with rendering and sound disabled. The first run may require compiling shaders or populating caches. To change the default 180 second timeout per phase, run `python Native/smoke.py "$env:UE_ROOT/Engine/Binaries/Win64/UnrealEditor.exe" --timeout 600`.

The test observes an empty authority, a Sun client and nine bots, a confirmed bot hit and live objective occupancy with at least one point of score gain on both processes, a Moon client and eight bots, refill on Moon exit and an empty server with zero scores after Sun exits. It checks the locally possessed team and replicated roster on each client. Scores may differ by up to three percentage points to allow one second of uncontested gain. Clients provide no input. No fake hit, teleport or scoring command is injected.

Each run creates a new ignored `Saved/Smoke/<run ID>/` folder with process logs, per-process CSV samples and a JSON phase report. CSV columns in order are dedicated server flag, authority flag, player-controlled pawns visible to that process, locally owned team (-1 for none), Sun and Moon totals, Sun and Moon bot counts, living bots on point, bots with at least one recorded hit this round (server only), Sun and Moon score, then server time. Development builds only enable this observer with the command line run ID. A process-specific local quit file requests graceful shutdown. On failure the harness only terminates processes it launched. Keep the logs private.

`python Native/test_smoke.py` uses synthetic inputs to test the evidence checks without Unreal. A passing unit suite gives no evidence of gameplay. A passing headless run still requires separate visual, input, frame pacing and human playtests.

## Returning behind the piers

Opening lanes stay inside the central gap. On revival the server tries the hero’s designated sheltered slot, then the remaining slots in cyclic order if placement fails. Entry positions and facing slopes mirror the planned browser layout. The protected duration still ends at 1.25 seconds or earlier on an action or exit. Bots check a direct line to their lane and otherwise choose a visible waypoint with the lowest path cost to the point. The portable rule checks verify mirrored transforms, initial capsule clearance and shield eligibility. Verify the actual teleport adjustment, owner facing, obstructions and movement corrections in Unreal before relying on these paths.

## Portable route regression

`./Native/Build.ps1 Rules` includes RoutesTest.cpp. The route graph and runtime graybox share 14 pillar footprints. The planner expands those footprints for a 42 cm capsule, avoids the two raised stair sections and checks seven candidate headings against nearby players. A separate recovery check starts a lone pawn 43 cm from each face of each of the 16 obstacles.

The portable simulation advances five pawns together at 60 Hz with acceleration limited to 2048 cm/s², axis-separated collision, and decisions every 6, 7 or 8 ticks. It repeats each side's opening and return with and without a stationary blocker in the main lane and with and without a two-second Rally speed multiplier. All 48 combinations completed with identical mirrored times. All 64 single-pawn recovery checks passed. The table reports the fifth pawn's first point entry at a six-tick decision interval without Rally, timed from placement.

| Wave | Clear | Central blocker |
| --- | ---: | ---: |
| Opening | 3.00 s | 3.50 s |
| Sheltered return | 3.25 s | 3.82 s |

These are deterministic regression fixtures. They exclude death wait, attacks, enemy pressure, moving blockers beyond the five teammates, engine friction, step physics and networking. Run the UE smoke test and review live returns in the editor before treating the estimates as playtest timings.

### Server frame pacing

The non-shipping smoke probe records monotonic timestamps at each game mode tick with two human-controlled slots. The test keeps both clients connected for at least 30 seconds after the replicated duel is detected, with eight bots completing the drill. Timestamps stay in memory until a requested shutdown and are saved under the server process ID with a .ticks suffix. The 65,536-sample cap bounds memory. Other quarter-second CSV writes still contribute overhead.

The JSON serverPacing object includes elapsed seconds, interval count, effective Hz, P95, P99, maximum gap, counts above 25 and 50 ms, and a separate meets60Hz result. A smoke pass checks functionality and evidence completeness. Inspect meets60Hz independently. This measures game mode cadence on a local editor server with rendering disabled. It cannot establish client presentation, packet cadence or dedicated shipping hardware performance. The test checks the logs of all three peers for unsupported static mesh bases and ignored movement corrections.

### Packaged Windows host

After `./Native/Build.ps1 Package`, run the following with Python 3.11 or newer. Use a fresh output filename for each archive.

~~~powershell
python -B Native/smoke.py Saved/WindowsDev/Fracture/Binaries/Win64/Fracture.exe --packaged
python -B Native/archive.py output/Fracture-Win64-local.zip
~~~

The Development game uses a listen host on loopback and a separate client. The host owns Sun, so the empty dedicated-server phases are excluded. The smoke harness caps this offscreen listen host at 64 FPS for the test. The regular game has no such override. The archive checks file hashes against the Windows stage and excludes symbols, staging manifests and runtime saves. Keep the archive private. The native build has no invitation gate.

On December 16 UTC, a 30.79 s listen session averaged 63.92 Hz, with 15.91 ms P95, 16.14 ms P99 and 17.13 ms maximum. No interval exceeded 25 ms. The client joined Moon, both sides saw score gain, bots fought and the vacated slot refilled. No unsupported static mesh base or ignored correction warnings were found. Rendering and audio were disabled. This is a graybox without the isolated asset review content. Manual gameplay may capture the pointer. Alt+F4 exits.

### Internal textured review

In a fresh disposable project prepared by `Forge/pipeline/review_project.py` with both `--court` and `--engine`, run the following from the repository root. Substitute the local paths for the prepared project, engine root and Python containing Blender's bpy. The finishing step also uses FFmpeg and the Node dependencies installed under Forge. It refuses to overwrite existing inputs.

~~~powershell
python -B Forge/pipeline/finish_review.py output/UE7verified D:/Epic/UE_5.9 D:/FractureTools/bpy/Scripts/python.exe
./output/UE7verified/Native/Build.ps1 Package
python -B Native/capture.py output/UE7verified/Saved/WindowsDev --review
python -B Native/smoke.py output/UE7verified/Saved/WindowsDev/Fracture/Binaries/Win64/Fracture.exe --packaged
python -B Native/archive.py output/Fracture-Review-local.zip output/UE7verified
~~~

Only the review project stages the validated kit manifest under Content/ReviewData. Development builds with this marker load the mesh, six clips, court, sky and static gauntlet at startup. The grip freezes the browser model at rest, retaining the native sweep and veil transforms. It has no finger animation. The asset pack is restricted to private internal review. Keep the generated project, logs, binaries and captures outside version control.

The capture command uses the Windows null application with D3D11 rendering, requests three screenshots after startup and exits. It forces a 45 FPS cap to space the frames. It cannot certify GPU frame budgets or input feel. Check the actual images for fallback materials, facing, clipping, occlusion, HUD readability, visual contact and character deformation.

The first textured review used a fresh isolated import under UE 5.9. The first camera pass exposed missing material usage, high contrast bloom over the score and dense health labels. The revised capture uses the sky, the atlas multiplied by vertex colors, a vertex-painted gauntlet, health bars with overlap checks and HUD backing plates. Motion blur is disabled on the Vael camera. Open review items include bright armor, thin trailing cape geometry, mirrored team silhouettes, first-person finger animation and near-wall clipping.

For a fixed-step silent clip add `--movie output/Basalt-native.mp4` to the capture command on a fresh game copy. It requests 320 frames, verifies the complete image sequence, then uses FFmpeg. Keep the local captures and logs private. For an uncapped offscreen profile use `python -B Native/pacing.py output/UE7verified/Saved/WindowsDev`. A 9,000-frame capture is meaningful only on machines that can finish before the timeout. The script omits the first 500 frames and rejects incomplete samples and nonzero exits.

### Moving two-client test

Build the editor and run the following from the repository root in PowerShell. Use a separate run for each delay. The default smoke test retains its stationary clients.

~~~powershell
$editor = "D:/Epic/UE_5.9/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
python -B Native/smoke.py $editor --motion
python -B Native/smoke.py $editor --motion --lag 40
python -B Native/smoke.py $editor --motion --lag 80
~~~

The motion probe needs a smoke ID, offscreen rendering, null RHI, unattended mode and a per-process start file. Both peers inject local Enhanced Input actions after the second possession. The 4 s pattern advances, reverses strafe, jumps, holds and releases Sweep. Veil and Rally have a separate 10 s cycle. It does not inject physical keyboard or mouse events. The test exercises the mapped actions, movement prediction and server ability requests. It cannot verify physical key binding or mouse feel.

The optional one-way delay is applied to both incoming and outgoing traffic on remote clients only. The judge checks that the engine acknowledged all three settings and that measured median ping reflects the delay. Logs contain local and per-process details. Only share aggregate results. Motion evidence includes sampled velocities, horizontal travel, ability timestamps, server tick timing, correction distances and movement notification gaps. A passing functional test is separate from the measured frequency and jitter.

Add `--client-fps 144` to raise the remote process frame cap independently of the server. Add `--check-pacing` to require at least 60 Hz authority, P99 at most 20 ms, zero server intervals over 50 ms, and per remote client at least five seconds of moving samples averaging 55 Hz or better with P99 gap at most 35 ms and positive median traffic counters. These are provisional loopback regression thresholds. Keep separate records for real routes and player feedback.

### Side-by-side team review

The current finish script adds M_Ally and M_Rival after importing the Vael atlas. Use a fresh review project for these assets. The new capture check expects a ten-slot drill with five material assignments per side from the selected viewpoint. It rejects missing assignments and wrong-side colors. It cannot verify the pixels produced by the material.

~~~powershell
python -B Native/capture.py output/UE7verified/Saved/WindowsDev --review --advance
python -B Native/capture.py output/UE7verified/Saved/WindowsDev --review --advance --moon
~~~

Both switches affect only standalone offscreen Development capture. The optional advance sends movement to the local pawn for the first 204 capture frames. It never sends input to the operating system. The optional Moon switch starts on the east side. Compare the score, health display, friendly and opposing armor from both views. Check that the colors remain distinguishable against the eclipse, in shade and during close encounters.

For a verified local extraction, append `--extract output/verified-review` to the archive command. Use a new directory. The archiver reopens its own ZIP, extracts into that directory, then compares every staged file by SHA-256. Use the same directory as the game argument for capture and pacing. The network check takes the game executable under Fracture/Binaries/Win64.

### Native combat sound

Press M in the game to toggle the local mix. The HUD owns a stereo synth component for the local player. No sound events are sent across the network. The local client reads the existing replicated timestamps and health changes, so a delayed update can delay a cue and several simultaneous hits can become one hurt sound. The first sample after possession is a baseline. The hit cue uses the owner's confirmed contact time. Other players' hit confirmations stay private.

The twelve original procedural patches cover a step, landing, sweep, veil, rally, dawn warning, confirmed hit, damage, defeat, return, win and loss. The generator uses equal-power stereo panning with distance falloff, a lower level behind the listener and attenuation when the controller lacks line of sight. This is an approximation of occlusion. Direction is sampled at onset. A step travels up to 8.5 m and the Dawn warning up to 28 m. The other remote cues have a 15.5 m radius. Pitch and gain distinguish allies from opponents.

Six of twenty voices are reserved for local feedback. Other players share a 45 ms cooldown per cue type. Within an audio block the loudest remote event of a given type wins. A bounded 64-event queue avoids blocking when audio output stalls. The game thread creates the sound bank once per HUD. The render callback reads the bank and has no world or actor references.

For a fixed-step audio review, set the game directory to a fresh extraction and use an unused video name.

~~~powershell
python -B Native/capture.py $GameFolder --review --fight --sound --movie output/Basalt-fight.mp4 --check-seal
~~~

The capture uses the same generator and a 48 kHz stereo buffer with 1,600 sample frames per image. The test disables device output and drives mapped actions in a standalone offscreen Development process. It checks the image sequence, event log, buffer size, peak, average power and channel difference before muxing AAC. Playback through the Windows sound device, speaker orientation, headset intelligibility, perceptual timing and the live mix under network load need separate checks.

## Full 5v5 transport test

Run from the repository root after compiling the editor target and packaging the Development game from matching sources. Supply the inner executable and the path to UnrealEditor-Cmd.exe. The editor runs in dedicated server mode on loopback. Omit --editor for a cooked listen host. Allow memory for eleven processes. Keep competing builds and performance tests idle.

```powershell
python -B Native/court_load.py $Game --editor $Editor --lag 40
# For a separately compiled project, use its matching editor build and cooked client.
python -B Native/court_load.py $Game --editor $Editor --server-project $Project --render --require-eye --require-hud --require-windup --lag 0 --taps
python -B Native/court_load.py $Game --editor $Editor --lag 40 --jitter 12 --loss 1
python -B Native/court_load.py $Game --render
python -B Native/court_load.py $Game --render --jitter 12 --loss 1
```

Set `$Project` to the full path of Fracture.uproject when using a separate compiled editor project. Only the server uses that project. Client logs and court.json stay with the cooked game. The default project is the repository copy. Use matching sources for both binaries. To compare local delay profiles, repeat the same command with `--lag 40 --jitter 12 --loss 1` in place of `--lag 0`. Keep `--taps` for individual presses in 5v5 or replace it with `--twelve` for 6v6 held input.

In court.json, `delivery.remote.freshExcess35Pct` measures the share of observed moving time beyond a 35 ms wait between fresh client game frames. For example, a 60 ms gap adds 25 ms to the numerator and 60 ms to the denominator. Multiple movement callbacks in a frame count once. A break in movement resets the interval. Durations are pooled across views. This diagnostic leaves the existing per-stream pass thresholds unchanged.

The script seats ten players, verifies five on each team without bots, injects mapped actions for 31 seconds, checks objective progress and tests disconnect replacement. It defaults to offscreen null RHI with audio disabled. No desktop controls are needed. Lag and requested loss apply in each direction on clients only. The client cap defaults to 144. See the reported local evidence directory for court.json, logs and per-process samples. A failed timing threshold makes the command fail even with correct gameplay. Keep raw evidence private.

With --render, use a packaged review build from build 25 onward. The last remote player renders the fight offscreen at 1920 by 1080 using D3D11. The ten processes share the test machine. Each has a four-core limit. The new mode requires an unattended, muted offscreen game client with CourtRenderTest and a local drive signal. It uses Enhanced Input within the game. The test checks the final resolution metadata, graphics API, ten review meshes, animated hand and one trace per remote player for every sampled game frame.

The client timestamp comes from the first remote pawn sampled on each engine frame. The initial regression thresholds require at least 95% of the selected frame cap on average, P99 no longer than 1.5 frame periods and no gap above 50 ms. The separate server and remote movement checks still apply. Use real monitor and input tests to measure display pacing and physical response.

For build 26 onward add --require-eye to the court_load commands. This requires a first-person trace on every remote client, rejects camera offsets beyond 12 cm, verifies immediate reset on shifts over 40 cm and compares summed squared displacement from prediction corrections before and after camera smoothing. It fails if no measurable correction occurred or the aggregate failed to improve. The recorded camera component position precedes final presentation. Each .eye file contains engine frame number, capsule XYZ, eye XYZ and the net displacement XYZ introduced by applying and replaying a correction, in centimeters. Capture pauses during defeat. Keep the traces local.

Build 42 adds a twelve-player stress test on the same Basalt court. The normal roster remains five a side. Only unattended, offscreen Development processes with the smoke ID and the full court and motion flags can request the sixth slot. It starts 140 cm behind the center player and uses the opposite outer return lane on a wave. From the repository root run the following.

~~~powershell
$game = "output/verified43/Fracture/Binaries/Win64/Fracture.exe"
python -B Native/court_load.py $game --twelve --render --require-eye --require-hud --dawn
~~~

This launches a packaged listen host and eleven local clients. The last client renders at 1080p. The other processes use null RHI. Check for 12 unique authority records, 11 client records and 121 movement streams. The same motion, delivery and timing checks apply to 5v5 and 6v6. Remove `--twelve` for the standard ten players. The comparison groups used by `--split-catchup` are defined for 5v5 only.

Each authority record now includes lives sampled roughly every 250 ms. Times are seconds since the drive signal. Start is the first living sample, point is the first living sample inside the 625 cm scoring radius, damage is the first observed health loss and defeat is the first zero-health sample. Null means the event was not observed within that life. For a return, subtract the prior defeat from the next start, point or damage time. Report missing events separately. Damage received does not establish when a player first saw an opponent or dealt damage. The scripted strafe sequence intentionally interrupts forward travel.

Both editor dedicated and packaged listen hosts accept `--host-hz 64` (default), `--host-hz 96` or `--host-hz 128` in court_load.py. Higher settings request a matching driver cap and a per-second connection budget of twelve times the target through process-local overrides. Check the measured serverPacing in court.json. Pawn update frequency stays unchanged. Use the standard duration at 128 Hz. The extended twelve-player run at this rate would exceed the authority trace buffer. Higher rates raise the mean server requirement in proportion to the target. All per-stream thresholds stay fixed.

Build 33 adds two columns to each server .moves row. The first counts calls to PreReplication on that pawn. The second records its configured update frequency. For adjacent moving samples, scheduledHz counts intervals with one or more new calls per second and passesHz counts all new calls per second. The judge retains support for older traces. An actor considered for replication may have no changes for some or all connections. Only the receiving clients' movement callbacks count toward the delivery thresholds.

For the packaged 128 Hz comparison, run the same court command twice with `--host-hz 128 --jitter 12 --loss 1`. Add `--fast-replication` on the second run. This requests a 160 Hz pawn update frequency on the authority when the local drive starts. It requires a Development build, a full offscreen test, and the local drive file. The judge verifies the value on every recorded remote pawn. The change lasts for the life of the test process. Check medianCadence, delivery, serverPacing and per-client receiveBytesPerSec in both reports.

Each stream with frame evidence includes frameOverlap. It counts movement gaps above 50 ms sharing at least 25 ms with a single game frame longer than 25 ms on the observer. It also records the largest shared interval and the largest gap above 50 ms without that overlap, in milliseconds. These timings use a single process clock. The timing thresholds include every gap regardless of overlap.

The delivery section separates the nine views of the host from the 72 views of other clients. On an editor dedicated server all 90 views come from remote clients. Each stream needs five seconds of movement, at least 55 updates per second and a P99 gap at or below 35 ms.

For a bandwidth comparison, add `--uncombined` to disable client move combining for this test only. The judge checks console acknowledgements on every client. A client receiving nine streams must supply nine matching model traces. The `steady` section measures horizontal displacement relative to the previous velocity times elapsed wall time. It includes adjacent frames where the initial speed was at least 200 cm/s and velocity changed by at most 10 cm/s. Each stream needs at least 100 qualifying pairs.

Build 41 adds a second experiment. Use the following from the repository root in PowerShell. Each invocation launches one listen host and nine unattended clients. The variable delay cases can return a failing exit code. Inspect each court.json and preserve the failure.

~~~powershell
$game = "output/verified41/Fracture/Binaries/Win64/Fracture.exe"
python -B Native/court_load.py $game --render --require-eye --require-hud --jitter 12 --loss 1 --split-catchup first
python -B Native/court_load.py $game --render --require-eye --require-hud --jitter 12 --loss 1 --split-catchup second
python -B Native/court_load.py $game --render --require-eye --require-hud --catchup
~~~

The first split assigns seats 1, 2, 5 and 6 to the experimental filter. The second swaps in 3, 4, 7 and 8. Each group has two players per side and observes 32 streams from remote players. Seat 9 uses standard smoothing in both splits and renders offscreen. It remains in the overall delivery checks and is excluded as an observer from the filter comparison. Each client log must agree with its assigned setting. For an all-client run use `--catchup` alone. The filter flags are mutually exclusive.

The experiment smooths the rate at which a remote character's visible model returns to its collision position. Below 8 cm it uses a 90 ms correction time and a 12 ms exponential average of correction velocity. Between 8 and 14 cm, it gradually discards history and reduces the correction time to 40 ms. It clears offsets over 40 cm and clears on stalls of at least 60 ms. Slow movement, the local player and ordinary gameplay keep the normal engine settings.

For a matched build 34 comparison use the same court flags with and without `--spring`. This switches horizontal smoothing on simulated client pawns moving at least 1 m/s to a critically damped spring with a 33 ms time constant. It limits the filtered translation to 18 cm. It clears horizontal smoothing on an incoming residual above 40 cm or a frame lasting 60 ms or more in that path. Slow movement uses the engine filter. Offscreen Development court tests verify activation separately on every client. Regular play, movement replication, the owner's eye and the server collision capsule retain their prior settings.

The modelMotion report includes only views of remote players. The stepChange measurement uses three consecutive samples spanning two qualifying steady movement intervals. It measures horizontal distance between the current model and where the previous model step would have placed it at constant speed and direction, allowing for different frame lengths. The mesh measurement instead compares the step against the prior capsule velocity. Each reported median is across per-stream 99th percentiles. Large errors above 5 cm count individual frame pairs across streams. These are game-thread samples before display. They cannot establish aiming accuracy or alignment with the authority at the instant an ability is evaluated.

The capsule and skeletal mesh are sampled together during pawn ticks. The offset is their horizontal separation. These metrics can show smoothing of position changes and how far the model trails or leads collision. They exclude most turns, starts and stops. They cannot measure animation pose quality, display timing, owner camera movement or agreement with authoritative hit detection. Check `reviewMeshLoads` before interpreting skeletal results on a graybox package.

Use `--variation upload` or `--variation download` with `--jitter` to vary delay in only one direction. The other direction keeps the fixed one-way lag. Loss still applies in both directions.

## Timing overlay

Press **F6** to toggle timing or pass `-CourtStats` at launch. To check the panel without a desktop window use `python -B Native/capture.py $GameFolder --review --advance --stats` on an extracted internal review package.

- The first line identifies offline or host play. Remote clients show Unreal's player-state ping estimate once available.
- Local FPS and peak frame interval use elapsed wall time between HUD draws. This includes stalls. It does not measure scanout or hardware input latency.
- The online server line measures GameMode tick intervals on the authority. Each report covers at least one second, including the interval that crosses the boundary. Gold warns below 60 Hz or above 25 ms peak. A missing reading or one older than 2.5 seconds shows dashes. Offline play has no server line.

When a full-court test drives players, each remote process logs the timing reports it receives. The judge requires at least 25 valid updates with no gap larger than two sequence numbers. Rebuild both sides together after the replicated state change.

For a network preview use `python -B Native/online_capture.py $GameFolder` on a fresh extraction. This launches a null RHI listen host and a rendered D3D11 client on loopback, with no desktop window or sound. It records PNGs at 720p and requests 40 ms delay each way. Saving every frame has a large cost and distorts ping. Use these frames only for visual inspection.

Use `python -B Native/online_capture.py $GameFolder --profile` for a separate uncapped 1080p run with the timing panel enabled. This records a 9,000-frame Unreal CSV without image output. It checks possession, team materials, the scene and host pacing, then summarizes 8,500 frames after warmup. Both players hold their spawn views while eight bots contest the point.

### Native HUD tests

Add --require-hud to court_load.py with a build 29 or newer executable. The test checks point status, sampled hit bearings and timestamps alongside health on remote clients. Full health requires a cleared direction and time. Each seat must observe activity on the point. This validates the data feeding the display. Inspect the rendered indicators separately. Native/capture.py --height 1080 requests 1920 by 1080. Its default is 1280 by 720. The script checks the dimensions of every new PNG in either case.

The current --review check requires both the animated hand and the Dominion seal. Use a fresh extraction of the latest native review for --check-seal. This test inspects the score label and one fixed patch of floor during a recorded transition in the 720p Sun fight. Build 77 checks the full HUD transition from frame 186 up to frame 207 (228 with --check-sweep) and the floor stripe in two 11-frame windows where its edges are visible. Changes to camera framing, HUD layout, combat timing or the material may require inspection of both regions and a revised test.

### Vael expression checks

Run on a fresh extraction of the native review.

```powershell
python -B Native/capture.py $LocalFolder --review --fight --require-face --measure --check-seal --sound --movie output/Vael-fight.mp4
```

The review mesh uses a native Unreal animation instance to sample the original six clips. An 85 ms transition blends from the last sample of the previous clip. Idle and gait clocks advance separately. Walk and run share normalized phase. Combat and airborne poses still use the phase selected from gameplay. The first cycle phase varies by team and lane on the authority and by local object ID on clients. These cosmetic offsets can differ between observers.

The facial pass replaces baked eyelid translations with two staggered blinks per 7.9 seconds. It adds brow, jaw, mouth and head movement in response to visible health reductions. Damage is inferred from consecutive health observations. Several changes between updates can produce one reaction. No extra RPC or authoritative hit data is sent.

The offscreen fight records evaluated left eyelid spacing after the local pose changes. The capture check compares it to the rest gap and allowable closure for that expression. At least one open, blink, flinch and partial blend sample is required across the fight. The counts span all evaluated pawns, including any evaluated outside the frame. They do not count distinct events or prove that eyelids fully occlude the painted eyes. Check close shots separately.

### Dawn checks

Use fresh extracted directories for the two standalone movies. Both are offscreen Development probes. The first fills the player's charge once before pressing X via Enhanced Input on frame 77. The second fills a visible enemy bot's charge and asks its normal ability system to cast on frame 60. Both shortcuts run only through the standalone capture path. They do not test natural charge accumulation.

~~~powershell
python -B Native/capture.py $LocalFolder --review --fight --dawn --measure --sound --movie output/Dawn-local.mp4
python -B Native/capture.py $RivalFolder --review --fight --rival-dawn --measure --sound --movie output/Dawn-rival.mp4
python -B Native/court_load.py $Game --render --require-eye --require-hud --dawn
~~~

The 48-second court_load run uses normal charge gain. Scripted players press X once they are alive, fully charged and at least 33 seconds into the moving portion. The 48-second mode supports 60, 120 or 144 FPS caps within the existing proxy sample buffer. The extra log samples record remaining field and guard times, visible components and charge at quarter-second intervals. They can miss brief events. Inspect images separately to check pixel coverage and team tint.

### Mixed client frame rates

Run the packaged listen test with the same executable as the other court tests.

```powershell
python -B Native/court_load.py $game --render --require-eye --require-hud --mixed-fps
```

Seats 1-8 form Sun/Moon pairs at 60, 120, 144 and 240 FPS respectively. Seat 9 uses --client-fps (144 by default) and renders offscreen with --render. This mode covers the short 5v5 run because the high frame rates can overflow the longer capture. Compare each client's fpsCap with gameLoopHz in court.json.

deliveryByFps groups streams by source cap then observer cap. Host movement skips the upload path. medianHz counts every movement callback. medianFreshHz counts intervals between distinct game-thread probes that received movement during a continuous moving run. Additional callbacks between the same two probes count toward batched. worstFreshP99Ms is the largest stream P99 between these occupied probes. These diagnostics retain the existing delivery thresholds. A frame can still show predicted movement without receiving a new sample. The probe does not measure monitor presentation.

### Paired visual correction trial (build 49)

```powershell
python -B Native/court_load.py $game --render --require-eye --require-hud --mixed-fps --jitter 12 --loss 1 --split-remainder first
python -B Native/court_load.py $game --render --require-eye --require-hud --mixed-fps --jitter 12 --loss 1 --split-remainder second
```

The first run applies the visual filter on seats 1, 4, 5 and 8. The second run swaps in seats 2, 3, 6 and 7. Seat 9 runs standard smoothing and renders offscreen. Use --remainder without a split to include every remote observer. The visual flags are mutually exclusive. This experiment is limited to non-shipping FullCourt offscreen clients.

Read pairedMotion in court.json for seven common remote players per pair. Each medianChangeCm is the median of per-player differences in P99 displacement, filtered minus standard. The lower count gives the number with a smaller filtered P99. Separate network draws and observer frame timing still vary between paired observers. Delivery and pacing failures continue to return a failing exit code.

### Full court film (build 50)

```powershell
python -B Native/court_load.py $game --mixed-fps --jitter 12 --loss 1 --remainder --film output/network.mp4
```

Use an unused output filename and a drive with at least 4 GB free. This runs ten local scripted players with a 60 FPS cap on the recording client. Without --mixed-fps the other clients also use 60 FPS. The offscreen 1280x720 client records about 12 seconds after all ten players join. The Unreal screenshot delegate writes raw BGRA and a monotonic time trace into the isolated smoke directory. Up to 900 raw frames occupy 3.32 GB. After the match ffmpeg keeps consecutive video frames until a capture gap reaches two video frames or timing drift reaches one 60 Hz frame, then realigns to the nearest timestamp. The report lists skipped and repeated frames. Raw data remains available in the run directory.

Capture includes game UI and excludes audio. Frame readback and file output affect the game loop. This mode has no performance verdict. Use a separate run without --film to assess timing, input and camera behavior.

### Friendly sightlines (build 51)

```powershell
python -B Native/sightline.py output/verified51
python -B Native/sightline.py output/verified51 --moon --height 1080
```

Each command starts two standalone offscreen runs with the same fixed 30 Hz poses. The first uses solid allies. The second uses the default review material settings. The three views show an ally at 120 cm with an opponent behind, an ally at 410 cm and an opponent alone at 120 cm. This fixture disables bot movement and collision for composition. It cannot test hit registration. The center square spans one sixth of the screen height. A pixel counts as changed if any RGB channel differs by more than 24. Inspect the resulting images too, since a changed pixel alone cannot identify the subject it reveals.

The close ally mask uses camera depth in centimeters. Within 170 cm, the central 3.8% radius of screen height is clear. The mask fades the rest of the body gradually, reaching 24% nominal coverage at a radius of 17% and restoring normal coverage at 76%. The mask tapers out in depth by 310 cm. All layers share screen-space dithering. Enemy materials and world geometry stay opaque.

### First-person Close Sweep

Build the disposable review editor before running finish_review.py. SweepAuthoring uses UE 5.9 Niagara and NiagaraShader internal headers in the editor target to create the lightweight emitters. Recheck these includes and the emitter template on engine upgrades. The packaged game uses the cooked systems. The editor factory does not run during gameplay.

```powershell
python -B Native/capture.py $GameFolder --review --fight --sound --measure --require-face --check-seal --check-sweep --movie output/Sweep.mp4
```

Use a fresh extraction. The 720p Sun opening checks the cyan miss and gold contact in nine frames per swing starting one frame after the server swing timestamp. It measures the horizontal motion of bright colored pixels below the reticle. The audio check compares local cue counts with the logged arc activations when available. Both tests are specific to this scripted opening. Review the original frames when changing the scene, the animation or its timing.

The effect uses the replicated LastSwing and owner-only LastContact and LastCount. A single 240 ms sprite plays after the server confirms a swing. Activations older than 240 ms are skipped. Only the controlled player's view creates components. The first-person arc does not indicate the reach or the exact intersection of a target. The server still checks the sweep volume and line of sight.

### Observer sweep signals (build 57)

```powershell
python -B Native/sightline.py output/verified57 --signals
python -B Native/sightline.py output/verified57 --signals --moon --height 1080
```

The standalone fixture checks for one allied and one rival cue. It poses the same unshielded hand at three distances and relations. Look for no ring on the 120 cm ally and cyan and ember rings respectively on the 370 cm ally and rival. These screenshots test presentation. Use the separate normal fight and network runs for actual simulation. The package script also checks the cook log for project shader fallback. Treat any resulting archive as invalid when this check fails.

### Remote owner's first sweep

Run `python -B Native/court_load.py $game --render --mixed-fps --require-eye --require-hud --require-windup` on a packaged development build at the default 40 ms one-way delay. The rendered seat reports eligible presses, local windups and observations of a newer LastSwing in court.json under sweepResponse. Require a loaded glove, a windup within two frame budgets for every completed sample and at least one observed swing. Use a separate run for film. Omit the windup requirement for zero-delay experiments where an authoritative swing can arrive before the windup.

Timing starts in the Enhanced Input Started callback. Prep time ends on the first game-thread arm update with at least 2.5 mm of local wrist displacement (the length of the load vector times the prep weight). A newer replicated swing ends the observation, with a 300 ms timeout. These are independent timestamps from the same press. Death clears pending measurements. Repeated swings during a hold and presses during known cooldown do not start measurements. There is no input sequence echoed by the server, so a newer swing is a timing proxy. This test excludes hardware sampling, render queue and monitor latency.

### Concurrent movement gaps

For local Windows court runs, court.json includes sharedGaps alongside the unchanged delivery verdict. Each remote-origin moving interval over 50 ms contributes one probe at its midpoint. For every other remote-origin stream that brackets that time with two moving samples, count whether that interval also exceeds 50 ms. Compare sameOrigin (different observer), sameObserver (different origin), and neither. Fractions pool moving comparison intervals. A single incident can generate multiple probes. With no moving comparisons the fraction is null. Host-origin views are excluded.

Use a single machine with the shared performance counter. Independent clocks from different machines cannot be compared with this method. Simultaneous gaps can reflect shared frame stalls, play patterns, packet batching or shared network paths. To compare directions, repeat the mixed FPS command with --jitter 12 --loss 1 and add --variation upload or --variation download. Both directions still simulate 1 percent loss. Keep these trials separate from recording.

### Centered visual correction (build 60)

Append --centered to both --split-remainder trials above or to a full --remainder run. The harness verifies activation on the assigned seats. The centered variant removes a 30 ms exponential average of correction velocity before applying the 12 ms visual filter and reduces its added horizontal displacement limit from 5 to 2.5 mm. Both variants leave the capsule and subsequent network prediction untouched. The filter clears on a 60 ms hitch, a large separation or a transition out of eligible movement.

Read meanTrailingCm in each stream's steady section alongside P99 offset. It is the time-weighted projection of capsule minus model position along the previous horizontal velocity over steady intervals. Positive values place the model behind its capsule, negative ahead. medianTrailingCm summarizes the per-stream means across a group. Neither measure estimates the distance to the server's current position.

### Combat locomotion (build 61)

Run `python -B Native/capture.py output/verified61 --review --measure --fight --require-face --require-stride` against the extracted build. Use --moon --height 1080 for the opposite view. The offscreen fight samples the animation proxy after blending the pelvis, hips, knees and feet independently of the upper-body action. The judge requires all seven joints, varying clip sample times and at least ten evaluated poses with a joint rotation change above 0.15 radians from the action-only pose.

The movement clip retains the walk/run phase through consecutive actions. Airborne actors sample jump from vertical velocity. Stationary actions keep the original full-body stance. A separate 85 ms transition blends the lower body on starts, stops and changes of locomotion. This check cannot measure ground contact or rule out skating. Sideways and backward movement still use forward clips.

### Directional feet (build 62)

Run `python -B Native/sightline.py output/verified62 --steps --movie output/Vael-steps-62.mp4` with a fresh extraction. Omit --movie to repeat the measurement or use --moon --height 1080 to reverse the camera. The standalone fixture places one rival on a 240 cm/s shuttle. It assigns velocity and position, triggering sweeps during the two lateral passes and retreat. It bypasses player controls and collision. Use the regular court test separately for networked movement.

The animation proxy smooths local travel direction over 55 ms and redirects ankle reach using AnimationCore two-bone IK after the lower-body blend. This procedural adaptation uses the original walk and run clips. It preserves sole orientation and limits inward steps. The judge reads the final joint hierarchy and checks component-space rotation, changes in ankle height, lateral clearance and how the step follows travel. It excludes transition samples from direction counts. These checks do not measure world-space foot sliding, terrain adaptation or player preference.

### Ankle motion during a step (build 64)

Run `python -B Native/sightline.py output/verified64 --steps --require-plant` and repeat with --moon --height 1080. Use --movie with an unused path and fresh extraction to record the isolated shuttle. This fixture uses a fixed 30 FPS simulation. The camera and scripted heading transitions are independent of live player input.

Only the marked subject logs Court plant. The two positions per foot and evaluation share the mesh transform, animation clock, and direction correction. The baseline precedes the contact adjustment. The second point comes from the final ankle transform. Low intervals require both adjacent samples at most 14 cm above the mesh origin before adjustment. The other set includes lift, descent and transitions. The check requires lower mean horizontal travel for low intervals, under 30 cm peak for other intervals and a bounded adjustment. Per-frame distances depend on frame rate. They do not measure skin contact against geometry.

Build 64 also caps the local direction vector's rate of change at six units per second before both samples. The before/after data cannot isolate that change. During grounded travel, the contact correction follows the previous low ankle position in world space, limits horizontal offset to 9 cm, protects leg length and releases on lift. It does not query terrain or control collision. Check for visible drift and transitions separately.

### Basalt lighting comparison (build 66)

Use an extracted Windows Development archive with ffmpeg on PATH. Choose unused output paths.

```powershell
python -B Native/lighting.py output/verified66 output/sun66.png
python -B Native/lighting.py output/verified66 output/moon66.png --moon
```

Each sheet shows the old light on the left and the eclipse lighting on the right. The script captures the same approach, fight and recap with the fixed 30 FPS offline driver. The control switch is restricted to offscreen FractureCapture. The central 1280 by 500 region excludes the score and bottom HUD but still includes the crosshair and any recap. The mean and near-white and near-black percentages use an 8-bit weighted RGB brightness estimate. The 42 by 38 face crop is fixed to the rival at frame 150. Recheck its location if framing, poses or timing change. These figures are image comparisons and cannot establish fairness or preference.

### Local Unreal Insights analysis

Use the packaged Development executable from a fresh extraction on Windows. Keep raw traces, logs and exports local because they may contain paths and computer metadata. The export command requires a run directory without whitespace. In PowerShell set $run to the local evidence folder printed by court_load.py. The trace reader can analyze a run that failed its pacing checks.

```powershell
python -B Native/court_load.py $game --render --mixed-fps --require-eye --require-hud --require-windup --insights
python -B Native/insights.py D:/Epic/UE_5.9/Engine/Binaries/Win64/UnrealInsights.exe $run
```

The opt-in trace records CPU and frame events for the listen host and the last rendered seat. The exporter runs without a UI. It first checks every host and rendered-frame marker against the raw timing logs, then exports the game thread around the longest interval per process. Read insights.json beside court.json. peakClock is the common Windows performance counter in seconds. traceWindow is relative to that process's trace. The trace reader rejects missing samples and interval discrepancies above 1 ms. The selected CPU scopes use inclusive wall times and can nest or include waits. Do not sum them or interpret them as GPU cost.

Build 68 moves the full-court sampler's append operations into a worker task chain. Check Fracture_WriteSample, gameThreadWrites and Fracture_SampleDrill for evidence of remaining stalls. File checks for local control signals and the actual measurement still run on the game thread. The writer drains on the quit signal. Retain an untraced control because diagnostics change resource usage. These probes are disabled for ordinary play.

### Single queued movement packet (build 69 experiment)

Run each command on a fresh local packaged session. Include the stable-delay control when evaluating the extra latency.

```powershell
python -B Native/court_load.py $game --render --mixed-fps --require-windup --require-eye --require-hud --jitter 12 --loss 1
python -B Native/court_load.py $game --render --mixed-fps --require-windup --require-eye --require-hud --jitter 12 --loss 1 --burst
python -B Native/court_load.py $game --render --mixed-fps --require-windup --require-eye --require-hud --burst
```

Only the offscreen null-RHI authority receives -CourtBurst. Both packaged listen and editor dedicated modes support this experiment. The first arrival per frame goes straight to Unreal. A later packet can wait if its input flags, movement mode, acceleration, view and base meet the steady-ground checks. An old move or root motion transition bypasses the experiment. The next arrival, input action or following movement tick drains the one slot through Unreal's normal validation. Invalid owners, disabled movement or defeat cancel the hold and the test reports a failure. Packet counters measure receipt through the end signal, including join time. nextFrame counts holds crossing a frame boundary, meanAddedMs divides completed wait time by all arrivals, meanHeldMs uses only the completed holds, and maxWaitMs is the worst completed wait. A stalled frame can exceed the tick budget.

Use --open-burst in place of --burst to bypass the hold within 155 cm of a living pawn, extended to 360 cm for opponents while the moving player has at most 100 HP. These are horizontal center distances. Use the same executable, --editor and --server-project as the baseline with --render --require-eye --require-hud --require-windup --taps --host-hz 64 --lag 40 --jitter 12 --loss 1. Check server.log for the -CourtOpenBurst command line and all ten per-player burst reports. Any cancellation fails coverage.

The server timestamp probe samples in GameMode before some movement component ticks. Use the receiving stream rates for delivery and separate them from how often the timestamp changed at this probe. Neither indicates how closely the displayed character matches the server during a hit. No change to normal movement is enabled.

### Remote model motion from build 84

On a native client, other players use a 42 ms exponential correction window followed by a horizontal adjustment bounded to 1.5 cm. The adjustment leaves the owner's view and movement and the server's simulation alone. This setting does not increase the update rate. The default packaged court test verifies both the window and the correction. It passes no smoothing switch to the game. Use `--baseline` for the previous 60 ms engine-only behavior or `--continuity` for the earlier 60 ms trial with the same final adjustment. These two diagnostic switches are mutually exclusive. When testing earlier packages choose the corresponding mode explicitly.

### Earlier 60 ms remote model continuity trial

Run a packaged Development build (72 or later) with the following command. Repeat without the last two options for fixed delay.

```powershell
python -B Native/court_load.py $game --render --mixed-fps --require-eye --require-hud --require-windup --require-finishes --continuity --jitter 12 --loss 1
```

This offscreen trial applies a small horizontal adjustment to simulated players after Unreal's movement step. It leaves server movement, network prediction data, collision and the owner's camera unchanged. It projects the last displayed position along the current velocity and exponentially attenuates the difference from the engine pose over 16 ms. At most 1.5 cm can be added and less when the engine offset approaches 20 cm. Build 73 eases the existing adjustment toward zero at up to 60 cm/s, capped at 0.45 cm per frame, when velocity changes by over 40 cm/s or speed drops below 100 cm/s. A hitch, defeat, large separation or discontinuity can still clear the adjustment immediately.

In court.json compare referenceMotion with modelMotion. The reference subtracts the recorded shift from each displayed frame. It estimates the underlying engine pose for the same packets and timestamps. It cannot establish CPU cost or substitute for a separate stock run. Per-stream continuity counts transitions with velocity changes above 40 cm/s and steps below 40 cm. largerSteps counts those where the adjustment added over 0.5 cm to that frame's travel. following counts subsequent frames within 50 ms of the most recent transition, excluding new transitions and steps of 40 cm or more. largerFollowing counts extra travel above 0.5 cm on those frames. Check these alongside distance to the capsule. Packet arrival and frame timing checks remain active.

### Ground control and single presses

From build 76, run `python -B Native/footwork.py $GameFolder` to compare the previous movement settings against current settings at 60, 144 and 240 fixed simulation steps per second. Each offscreen standalone run isolates Vael from other pawns and Rally, then injects a right strafe, left reversal, stop, run and jump through Enhanced Input. Times start on the injection frame and end on the first sampled threshold. Speed is in cm/s. This measures simulation response only. It cannot measure display latency or hardware FPS.

Use `python -B Native/court_load.py $game --render --mixed-fps --require-eye --require-hud --taps` for separate presses in a packaged 5v5 listen test. Add `--jitter 12 --loss 1 --continuity` for the offscreen visual trial under variable delay. Every seat attempts 38 single-frame presses over 31 seconds. The test checks 342 remote requests and compares the predicted target identities to damage on each accepted swing. An empty swing can match. Read the extra and missing contact totals alongside exactSwings. A downed player's rejected input is counted separately. The protocol adds no network messages. Keep the normal held-attack test for sustained combat.

From build 77, --check-sweep starts the recorded attack earlier to exercise a miss before contact. The verifier checks for these two server outcomes and locates the Niagara effects from their actual swing timestamps. Normal play and the standard fight capture retain the same input handling.

### Follow-up tap test

Run `python -B Native/court_load.py $game --render --mixed-fps --require-eye --require-hud --pairs --require-windup` against an extracted Development package. This offscreen 5v5 test schedules 19 pairs per seat, 580 ms between presses and 1.6 seconds between pairs. The second press normally arrives near the end of the 622 ms sweep cycle. The server keeps one press in the last 80 ms, rechecks the ability at execution with current aim, and drops it if more than 50 ms overdue. Holding continues through the existing repeat path. Death, round reset and controller handoff clear the buffer.

The report counts activations after release. An input held through the ready time uses normal held fire and does not enter that count. Defeats and network variation can change how many pairs qualify. The rendered client's response log counts local windups that started, so compare its count with 38 scheduled inputs. With `--require-windup`, more than 19 of the 38 scheduled inputs must show a confirmed response so first presses alone cannot pass. Use the separate `--taps` run to compare target sets at longer intervals.

### Matched motion comparison

Run `python -B Native/court_load.py $game --render --mixed-fps --pairs --split-continuity first --jitter 12 --loss 1` and repeat with `second`. Build 83 uses 42 ms exponential smoothing plus a bounded visual adjustment on four test observers and the rendered client. The other four observers retain the 60 ms default. The two assignments exchange observers. The rendered ninth seat is excluded from group comparisons. A delivery failure still returns a nonzero exit after writing the report.

Run `python -B Native/pose_alignment.py $directory` on each saved local evidence directory. For each observer pair the tool compares the same seven remote players, using matching frame caps. It reports the horizontal distance of the visible mesh from the latest preceding sampled host position on the same workstation clock. Both observed speeds must be at least 100 cm/s. It skips missing samples, intervals more than 50 ms after the host sample, and frames outside the host trace. Percentiles are per player, then summarized by their median. The two observers see the same match through separate emulated connections. This is a position estimate and cannot establish hit accuracy or display latency.

### Overhead marker check

For builds 86 through 89 use the 720p Sun capture with `--review --measure --fight --sound --check-seal --check-sweep` and a fresh movie path. Run `python -B Native/markers.py <extraction>/Fracture/Saved/Screenshots/Windows` on that capture. The check reads three original frames. It requires one four-section opponent health bar over the center at first and farther left during the pass. The test depends on the 720p color and layout fixture. It does not measure human target recognition.

The HUD uses a downward chevron for a rival and a diamond for an ally. Only one visible rival near the reticle can have the four-section bar. Scoring favors proximity to aim, nearer players and the previous selection. This never steers the view or decides who is hit. Other players have compact health strips when damaged or showing a status. Placement reserves space for faces, damage direction, the reticle, the score panel and the current finish cue. Dawn takes priority if several markers compete for space. A marker can be omitted when no clear placement is available.

### Ground contact test

In a packaged build 91 or newer extraction, run `python -B Native/footwork.py $game --contact rival --hz 60 144` and repeat with `--contact ally`. The offscreen fixture holds one character stationary 290 cm ahead. It drives the owner forward from 0.35 s, adds right input at 1.30 s, releases forward at 1.55 s and retreats from 2.00 s. It checks the final 200 ms of the straight approach for a stable stop, the diagonal segment for lateral travel and the retreat for freedom to back away. It measures horizontal center distances. It never uses desktop keyboard or mouse events.

On builds 89 and 90 add `--spacing` to the mixed FPS 5v5 court test for opponents only or `--ally-spacing` to include teammates. Build 89 tries 135 cm against rivals and 108 cm between teammates. An already closer player can move away or across the front. The floor step never forcibly separates a pair. Airborne characters, world collision and sweep eligibility use their existing paths. Compare court.json crowding, ownerView, corrections, modelMotion and delivery against an unchanged run. Raw crowding counts are per live sampled player, so a pair can contribute twice. A missing final blow fails coverage even if all movement streams pass.

### Default ground contact from build 91

The owner's ground movement and authoritative movement account for up to one step into space another player is opening. The normal mixed FPS 5v5 command uses both intervals without any spacing flags. To reproduce the earlier solid collision behavior use `--capsule-only`. To test only opponent spacing use `--spacing`. These diagnostic modes are offscreen only.

For build 92 with its original capture script, test the default Sun fight with `--review --measure --fight --sound --check-sweep --check-sun-seal --movie <unused.mp4>` on Native/capture.py. Check its original frames with `python -B Native/markers.py <extraction>/Fracture/Saved/Screenshots/Windows --spaced`. This follows the bar while the frontal damage arrow is visible. Test the earlier Moon advantage independently on a fresh extraction using `--capsule-only --check-seal` in place of `--check-sun-seal`, then run Native/markers.py without --spaced. Use a different unused movie path. The two scripted fights have different scoring timelines.

For build 93 use the default Sun command above on a fresh extraction and run Native/markers.py with --wide. The capture checks five changes in point advantage and follows the damaged bar during the pass. The audio comparison checks for a confirmed final strike interrupted one frame later by defeat. A vanished arc while still alive remains a failure. The current court art is the output of Forge/tools/court.mjs using the browser sources at 844273b. Do not mix the 6.25 m scoring logic with an older stair mesh.

## Directional Veil equipment review

In an isolated copy of the larger review court with the hand material installed, create a fresh output directory and run the following from the repository root with Forge dependencies installed. Set $python to the Blender Python interpreter with bpy and $editor to UnrealEditor-Cmd.exe. Set $project to the absolute .uproject filename of that copy.

```powershell
$env:COURT_EQUIPMENT=(New-Item -ItemType Directory output/SunStudy).FullName
node Forge/tools/equipment.mjs $env:COURT_EQUIPMENT
foreach($name in 'SunEdge','SunCrest'){
    & $python Forge/pipeline/gauntlet.py "$env:COURT_EQUIPMENT/$name.json"
    if($LASTEXITCODE){throw 'Equipment conversion failed'}
}
$script=(Resolve-Path Forge/pipeline/ue_equipment.py).Path
& $editor $project -run=pythonscript "-script=$script" -unattended -nop4 -nosplash -nullrhi -nosound
```

Import once into an unused /Game/Review/Equipment directory before cooking. Build with the current C++ sources. On a fresh verified extraction run Native/capture.py with --review --measure --fight --sound --require-stride --require-face --require-equipment --check-sweep --check-sun-seal --movie <unused.mp4>. Run Native/markers.py on the resulting screenshots with --wide. Inspect first person occlusion and remote hand placement separately. Attachment counts alone missed a severe inherited skeletal scale issue in build 96.

The court manifest uses terraces(false,5). This corrects the recorded stair positions. Both exports produced identical Basalt.glb bytes (SHA256 18fd0ba0263105e54d31ebc352890c6b21bca00a3553ab79484e099a9deba89a).

## First defeat in build 99

Run python -B Native/capture.py output/verified99 --review --fall. The 30 Hz standalone probe uses the scripted approach for 300 frames, then waits at the player's position until a defeat. It checks the recap data and saves one offscreen view. Add --moon for the opposite side. Direction is relative to facing when struck. The last contact's side, point membership and Veil result are recorded once before the effects end. These bits replicate to the owner and clear on respawn. The native drill fields Vael on both teams and has no healer sight report.

### Seeing a reversal

The packaged court report includes a reversals section computed from every observer's saved remote mesh and velocity frames. A qualifying reversal links two horizontal speeds of at least 200 cm/s, at least roughly 150 degrees apart, within 250 ms. The transition spans the last fast frame in the old direction to the first fast frame in the new one. It can include interaction with another player. The new direction must sustain at least 100 cm/s for 50 ms after that frame. Samples spanning a capsule jump of 40 cm or a 60 ms frame gap are excluded.

Response starts on the first frame of continuous travel at least 100 cm/s along the new direction. Zero means at least 0.5 cm of visible progress on that very frame. A missing response is counted separately. Backward excursion measures the largest retreat from the furthest projected position since the frame just before response starts. The reference subtracts the local visual adjustment on identical frames, retaining Unreal smoothing. Counts represent observer events and can include many views of a single turn. None of these values measure the time from input to display.

### Close-pass and recap regression

For native build 106 or later, run the normal wide Sun fight in a fresh extraction. Repeat in a second fresh extraction with --close-pass added. This switch recreates the offline build 105 ground friction experiment. Use the default extraction for playable settings and performance tests.

```powershell
python -B Native/capture.py $game --review --measure --fight --sound --movie $movie --require-stride --require-face --require-equipment --check-sun-seal --check-sweep --close-pass
python -B Native/markers.py "$game/Fracture/Saved/Screenshots/Windows" --wide
```

The damaged focus strip should remain visible at frame 100. Inspect frames 228, 298 and 299 for equipment crossing the downed camera. Other players' primitives within 125 cm of the downed view are omitted for this view only. Normal visibility resumes as soon as the local pawn is alive. The tradeoff is an abrupt disappearance at the boundary while downed. Evaluate that transition and the information visible during the recap with human players.

### Pillar and guard check

Run `python -B Native/capture.py $game --corner --movie $movie` in a fresh extraction of build 108 or later. This standalone encounter uses the real east pillar and normal authoritative Sweep resolution. The capture controls positions, facing and timers. It calls the action directly, so this fixture cannot validate network input or natural guard timing.

At frames 35 and 285 the opponent is within sweep range but behind the pillar. Neither swing should damage the opponent or show a confirmation. Frame 85 faces Veil, frame 135 passes outside its arc, frame 185 encounters Dawn and frame 235 has no protection. Expect 9.75, 39, 21.45 and 39 HP losses respectively. Check the reticle for VEIL, FLANK, DAWN and an ordinary hit. The fixture also checks that the opponent remains untargeted during the covered holds and that the attacker takes no damage.

In normal play the caption lasts 450 ms from the authoritative impact. Cyan marks reduced damage. FLANK in gold means Veil was active but faced away and Dawn did not reduce the damage. It gives no bonus damage. Multiple contacts of one kind carry a count. Mixed hits show only the total. With --taps the court harness matches contact time, count and outcome bits by owner when the packaged host emits contact diagnostics. Look for the contacts field in court.json. Old builds without those diagnostics provide no evidence for this check.

## Native 111 Sweep history

For Basalt 5v5, run the matching Development client and dedicated editor server with --taps. Compare --lag 0 and --lag 40 --jitter 12 --loss 1. Read tapComparison.history in court.json alongside paths.shown and contacts. The added count comes from server contact records linked by player, press and opponent. The shown count is the subset inside the attacker's locally sampled sweep with valid health, shelter and visibility. The liveExact count removes these added contacts from the same swings and checks complete target sets against that local sample. This comparison holds the actual match state fixed. It cannot reconstruct how an earlier hit affected later movement or deaths.

The historical path only runs on immediate remote presses with at least 20 ms of server-measured ping. A zero-addition trial alone cannot establish whether history was available. Check the server build and run a delayed trial before drawing conclusions. The standalone --corner movie exercises ordinary cover and mitigation only.

## Defender feedback and historical cover

Run `python -B Native/capture.py output/verified112 --defense --movie output/Defense112.mp4` with a fresh extraction and unused destination. A 320-frame, 720p standalone capture injects a 60 ms trail and resolves a direct late Sweep from the opposing pawn. Current distance is 316 cm. Historical distance is 302 cm. The pillar blocks the current ray at frame 35 and the earlier ray at frame 85. Neither should do damage. Both rays are clear at 135, 185, 235 and 285. Expect Veil reduction, a flank, Dawn reduction and plain damage. The capture compares both sides' contact codes and checks panel contrast, lettering presence and tint on three uncompressed frames. Inspect the actual words visually.

The defender sees the latest outcome for 680 ms from impact. Gold VEIL -75%, orange FLANKED and cyan DAWN -45% temporarily replace the guard status above health. Plain damage has no special label. Dawn takes priority over a bypassed Veil when the field mitigates damage. Incoming direction, sound and hand response use the server result. Use matching binaries for network tests because the owner-only Veil boolean became an outcome byte. A later hit can replace an earlier one before replication.

## Incoming hits from multiple directions

Build 113 adds --crossfire to Native/capture.py. Use the same command as --defense with a fresh extraction, a new movie path and --crossfire in place of --defense. One opponent bypasses Veil at frame 185. A second opponent attacks the front at 188. Check the orange FLANKED panel and red side arc together with the gold front arc. The second contact must not extend the first one's 680 ms lifetime.

During --taps the incoming object in court.json compares server damage events with the states received by their owners. The sent count excludes a listen host. Distinct keys use victim, server time, sector and contact type. Identical events within a tick count once in distinct. Primary counts distinct hits seen as the latest hit. Retained counts those also available in the second direction while still recent at the latest contact. Recovered is the subset seen only in that second direction. Missing counts distinct events absent from both. A replicated state can arrive too late for display. These counts measure replicated state, not visibility or human reaction.

## Silver Veil in 5v5

Fresh review projects generate both M_Dawn and M_Veil with Forge/pipeline/ue_dawn.py. An existing review project with Dawn already installed can run just the veil() function in the Unreal Python editor against an unused /Game/Review/Veil folder. The Development client loads this optional effect for nearby guarded rivals in 5v5. It uses the replicated guard timer, local facing and center visibility checks, plus ordinary scene depth. The last 120 ms fade out. The display has no collision and adds no network messages. The first-person guard, overhead text and authoritative damage logic remain independent.

Run `python -B Native/capture.py output/verified115 --corner --require-veil --movie output/Corner115.mp4` with an unused extraction and destination. The six losses and sightline checks still apply. Guard activation begins behind cover. Check the logged front and cover states on every frame from 10 through 320 and compare the uncompressed rail across four poses. Run a second fresh extraction with --review --fight --measure --sound --check-sweep --require-stride --require-equipment --require-face and a new --movie destination. Check that the cyan miss and short gold contact remain distinct during overlapping guard effects.

## Supported flanks in the 5v5 drill

Build 117 retains the normal nearest-visible target selection. An outer-lane bot facing an active Veil inside 3.30 m can sidestep around it if both fighters are on point and a living teammate already contests the same front within 3.10 m. The bot needs sight of that teammate and the teammate needs sight of the target. The side with less turning wins. The two outer lanes choose opposite directions on a central tie. The existing peer clearance and point-edge checks still apply. Losing support, rotating Veil away or leaving range ends the extra lateral preference. No ability, damage or movement speed parameters change.

Use `python -B Native/capture.py output/verified117 --review --fight --measure --hz 30` on the unpacked Development game. Repeat with --straight-guard to remove the lateral preference in the offscreen comparison. Repeat both from --moon and at 45 and 60 Hz. The six pairs should each reach 320, 480 or 640 samples according to rate. FightRate maps the original 30 Hz action sequence onto simulated steps for the same 10.67 second duration. Frame numbers need dividing by the selected rate for time comparisons. Movies and Dawn fixtures still use 30 Hz. The --advance probe is unchanged.

Guard contests counts bot contacts against a live Veil on both teams. Opportunities are decision samples, including repeated decisions on a single approach. flankAfterOpportunity counts a bypass by the same attacker on the same opposing lane within 1.5 seconds of such a sample. A turn by the defender or changing traffic can also produce a bypass. Compare this count alongside all flanks, frontal reductions, player survival and sightline obstruction.

## Bot decisions across simulation rates

Build 118 anchors each bot's decisions to the first decision of its life at 100 ms intervals. A delay of a full period or more skips missed decisions and starts a fresh schedule. This affects the drill AI. Human input, movement speed and ability cooldowns are unchanged.

Run `python -B Native/capture.py output/verified118 --review --fight --measure --hz 64` on an extracted Development build. Add --sliding-clock for the previous schedule that counted 100 ms from the last actual decision. The comparison flag only works in unattended offscreen standalone fight captures. Repeat both from --moon and at 30, 45, 60 and 144 Hz. The 64 Hz sequence runs for 683 frames and the 144 Hz sequence for 1536. Keep movie capture at 30 Hz.

Decision timing combines complete intervals across the nine bots, excluding respawn waits. maxDriftMs measures accumulated lateness against each life's schedule. longestMs measures a single interval. A run can improve accumulated drift while retaining the same longest interval. These fixed simulation steps do not measure real-time server throughput or client frame pacing.

## Dedicated server comparison of remote models

Build 119 records two candidate positions on each remote client in an unattended offscreen FullCourt run. The client applies the existing 16 ms decay and 1.5 cm limit. A second calculation uses a 20 ms decay with a 2 cm limit on the same engine pose. It writes a .trial file alongside .shift. This calculation cannot affect what the player sees, who takes damage or when the server sends movement. Both calculations retain the same 20 cm separation guard and the same release behavior at stops and turns.

```powershell
python -B Native/court_load.py $Game --editor $Editor --server-project $Project --render --require-eye --require-hud --taps --lag 40 --client-fps 144
python -B Native/proxy_trial.py $Directory
```

Use the local runtime evidence directory printed by the first command. Repeat with --jitter 12 --loss 1. The comparison reads the evidence even when delivery fails. Check court.json separately for pacing, stream delivery, movement warnings and hit agreement. The comparison reconstructs alternate positions by replacing the logged residual on each frame. Mesh and stepChange are horizontal displacement errors and changes in displacement at steady velocity, in cm. Reported percentiles are medians of per-stream p99 values. Reversal response starts at the velocity threshold and ends at half a cm of progress along the new direction.

For a dedicated 5v5 run with --mixed-fps, seats 1 through 8 pair opposing players at 60, 120, 144 and 240 FPS. Seats 0 and 9 use --client-fps. Only seat 9 renders with --render. This assignment preserves the existing listen test where seat 0 is the host. Split continuity experiments still use listen mode.

## Dawn Arc visual review

With the crest and hand material already installed, prepare a fresh folder for the new model. Use the same Blender Python and editor paths as the directional Veil instructions.

```powershell
$env:COURT_EQUIPMENT=(New-Item -ItemType Directory output/ArcStudy).FullName
python -B Forge/pipeline/dawn_arc.py $env:COURT_EQUIPMENT
& $python Forge/pipeline/gauntlet.py "$env:COURT_EQUIPMENT/DawnArc.json"
$script=(Resolve-Path Forge/pipeline/ue_equipment.py).Path
& $editor $project -run=pythonscript "-script=$script" -unattended -nop4 -nosplash -nullrhi -nosound -RenderOffScreen
```

The importer places DawnArc in the unused /Game/Review/Solar folder. Keep SunCrest in /Game/Review/Equipment. Rebuild the Development game and editor, then capture a Sun fight with --review --fight --measure --sound --check-sweep --require-stride --require-equipment --require-face --movie and an unused output filename. Verify ten carried attachments and one owner view. Inspect the approach at frame 28, swing at frames 88-103 and guard at 140. Check the cyan miss and gold impact independently. The pose offset is cosmetic and has no effect on sweep tests against player positions.

## Vael screening and close friendly equipment

In a court with the hand material installed run Forge/pipeline/ue_sightline.py in Unreal with COURT_ALLY_GEAR=1 to author /Game/Review/Livery/M_AllyArc in a fresh slot. finish_review.py performs this step after creating the hand. The friendly carried model and body share screen-space thresholds. The visible owner model and opposing team keep their opaque materials.

Use two fresh extractions for `python -B Native/capture.py <game> --escort front --movie <front.mp4>` and `--escort rear` with a different movie path. The standalone probe forces poses and activation windows on the point. It exercises the actual authority sweep at frames 35, 85, 135, 185, 235 and 285. Check the front player's ALLY COVERED and rear player's COVER labels at frame 90. The last contact sets the guard to five health immediately before the swing.

Run `python -B Native/sightline.py <game> --gear` and repeat with --moon --height 1080. It aligns the carried dial to the camera and compares solid, masked and hidden versions with the body treatment held fixed. The measurements are changed pixel fractions in a central square one sixth of image height. They test a worst-case overlap, not how often it occurs in ordinary combat.

### Silver Veil counter | Win64 Development 125

Block a frontal hit for yourself or a nearby ally behind you in Basalt 5v5. Within 2.4 s hold E and land a centered left click. Release E before attacking to preserve the charge. One opponent can be pushed per Veil. A facing Veil spends the attacker's charge and resists displacement. A hit accepted only on historic position cannot move the defender.

Run `python -B Native/capture.py $Extracted --counter --movie $UnusedMoviePath` in a fresh extraction. The offscreen three-part test checks a released hold, an opposing Veil and an unguarded edge. The server uses additive constant motion for 240 ms, unlike the browser's easing. Steering, collision and existing velocity can change final distance.

### Dedicated counter confirmation | build 126+

Add `--counters` to the dedicated 5v5 `--taps` run above. The ten clients hold E in alternating team windows using Enhanced Input. Each server push between players must appear once at both owners with the matching replicated timestamp. A run with no pushes fails. This checks event delivery. Use the separate stationary duel to measure travel. A moving player may keep steering and collisions can shorten the push.

### Owner motion during Veil push | Win64 Development 131

Use the freshly verified Windows executable and matching dedicated editor project. Run sequentially on loopback so the trials do not compete for resources.

```powershell
python -B Native/court_load.py $Game --editor $Editor --server-project $Project --render --mixed-fps --taps --lag 40 --require-eye --require-hud --counters
python -B Native/court_load.py $Game --editor $Editor --server-project $Project --render --mixed-fps --taps --lag 40 --require-eye --require-hud --counters --push-baseline
```

The center pair runs forward on normal input to meet ahead of the other eight. The comparison flag suppresses only the receiving client's motion source in an unattended offscreen counter trial. Both runs retain the server hit, motion, collision and score. Hit time, receiving player ID and local frame link the player traces. A missing push or a missing owner confirmation fails the run.

Inspect court.json pushWindows. The window extends from 50 ms before the first notification through 450 ms after the last, estimated in frames from the client's configured cap. Slower rendering extends the wall-time window. Age is elapsed character movement time at the recipient when it installs the motion. The reported peaks include all consecutive corrections, even discontinuities over 40 cm excluded from the general camera comparison. Look at missing frames, deaths, collision and raw positions before attributing an outlier to the push. The metric measures replay corrections, excluding the intended travel. It does not measure perceived smoothness or absolute input latency.

### Record a movement comparison

From the repository root, use a fresh extraction for each film. Both commands render offscreen with scripted Enhanced Input and encode 720p at the requested simulation rate. The second camera is available in Windows Development 135 and later for this isolated drill only.

```powershell
python -B Native/footwork.py $firstPersonGame --hz 60 --movie $firstPersonMovie
python -B Native/footwork.py $chaseGame --hz 60 --chase --movie $chaseMovie
```

The opening three seconds cover a strafe, reversal, stop, run, jump and landing. The chase view adds two seconds to retreat and return while facing the objective. It keeps the local body opaque and hides the first-person rig. Check the numeric displacement and the rendered pose independently. The chase camera follows even the vertical capsule motion and has no collision handling. Keep normal play in first person. Use Native/sightline.py with --steps --require-plant on the extracted game to measure ankle drift from the front.

### Sera support drill

Launch the packaged Windows Development executable manually with -CourtSupport. This opt-in standalone variant uses one Sera in lane four and four Vaels per side. The local player remains Vael. It requires Sera review content. The standard drill and network matches retain the original lineup. Interactive play can capture the mouse. The development camera and automated captures are separate.

Sera prioritizes the lowest visible ally health ratio within 22 metres. A pulse restores up to 32 HP or 36.8 below 40 percent. When no visible teammate needs help, she can hit one target for 17 before guard and field reductions. Sanctuary restores up to 23 HP per second within 4 metres for 3 seconds, including Sera herself. Her basic health and speed are 180 HP and 390 cm/s. The bot can aim directly at visible targets. It does not simulate human accuracy, target interception or latency. Secondary, ultimate, human control, network handoff and full roster composition remain open.

Use a fresh extraction for each side and add --moon for the second trial.

```powershell
python -B Native/capture.py $game --review --fight --support --sound --require-equipment --require-face --require-stride --movie $movie
```

The check requires both teams to heal, damage and apply Sanctuary. It checks the direct health deltas, activation timing, range, staff seat assignments, eight Vael equipment sets, the local pair and all three new sound event types. Face and leg counts are aggregate overlap checks. Inspect Sera separately in the resulting film.

### Moving player comparison

Add `--weave` to the support movie command above for a separate 30 Hz run. Repeat with `--moon` in another clean extraction. Keep the unmodified command for the fixed-heading control. Starting at frame 108 the moving script alternates A/D with opposing MouseX deltas and smaller MouseY deltas at default sensitivity and inversion for three cycles. It uses Enhanced Input and never reads targets or sets player transforms. The test records both signs of actor yaw change and lateral velocity. Each delay counts simulation frames from an input change to exceeding 100 cm/s in the requested direction, including the initial start. Collisions and active buffs can affect the result. These measurements exclude physical input latency, display latency and network transport.

### Network spacing trial

For a matched local comparison use Native/court_load.py with the inner Windows Development executable, --editor, --server-project, --render --require-eye --require-hud --require-windup --taps --lag 40 --jitter 12 --loss 1. Repeat with --ease-spacing. Each trial must use matching host and client source. The extra switch enables a 45 ms exponential approach to existing player spacing limits during offscreen FullCourt testing only. It affects both authority and prediction. Moving away, moving tangentially and following an opening gap remain possible. The switch is mutually exclusive with the other spacing controls.

eyeSpacing135 partitions consecutive live camera samples by whether the previous frame had another replicated capsule within 135 cm horizontally. The above10Cm counts measure replay-induced eye translation. previousSpacing still measures capsule corrections using its original 105 cm threshold. Neither measurement attributes causality. Missing trace alignment yields no proximity result.

### Play Sera locally

In the private Windows Development review use Fracture.exe -PlaySera. Enter enables mouse look, Escape frees the pointer. Aim and hold left click for a pulse on the first living player capsule under the reticle within 22 m. A teammate receives Mend, an opponent takes damage subject to protection. A full-health teammate intercepts the pulse without healing. E activates Sanctuary for three seconds within four meters, including the caster. The cooldown from cast to cast is eight seconds. This option is standalone only. -CourtSupport still puts you in Vael's seat. On builds with Cass installed, interactive 5v5 adds one Cass bot per side in place of a Vael. The isolated unattended support fixture retains four Vaels and one Sera per side.

Run python -B Native/capture.py GAME_DIRECTORY --review --fight --play-sera --sound --require-equipment --require-face --require-stride --movie FILE.mp4 on a fresh extraction. Repeat with --moon. The offscreen camera aims via scripted input at nearby opponents and wounded allies and attempts a second Sanctuary during cooldown. This targets skill validation only. Live players aim manually. The capture checks direct hits, actual healing, area recovery, owner equipment, all three local cues and a single Sanctuary activation.

### Choose a hero in the Windows review

In a standalone 5v5 Development build with the Sera review assets, launch Fracture.exe and press 1 for Vael, 2 for Sera or 3 for Cass when installed. Enter starts mouse look. Escape pauses and releases the pointer. Confirming a different hero resets the round and replaces the bots. Keeping the same hero preserves the match. The cards use keyboard selection only. Network games keep the existing controls menu.

Run python -B Native/capture.py GAME_DIRECTORY --hero-menu --movie FILE.mp4 on a fresh extraction. This checks selection before confirmation, both changes of possession, health capacity, human and support counts, equipment initialization and pause state. It runs offscreen without pointer capture.

### Compare hero proportions

Run python -B Native/sightline.py GAME_DIRECTORY --lineup in a textured Windows review with Sera installed. The unattended fixture holds two opponents at matching depth, turning the same pose to show front, side and rear views. The check uses mesh-relative joint heights in world centimetres. Inspect all three frames for skin distortion and equipment overlap. The head socket is below the crown. Repeat with --steps --diagonal --require-plant in place of --lineup to check moving Vael. Neither test measures visible geometry against the collision capsule.

### Sera's support abilities

In the standalone textured review, press R for Grace. It immediately restores up to 38 HP to the caster and visible living teammates within 4 m. The one-second indicator is cast feedback. Grace is ready again eight seconds after use. X at full charge starts Daybreak. Its 0.5 s warning gives opponents time to respond before three seconds of recovery at 30 HP per second. Daybreak moves with Sera. Teammates must stay visible within 6 m. The field removes healing pressure before applying its own healing. Cass applies this debuff in the mixed drill. Mercy increases direct Mend from 32 to 36.8 below 40 percent health.

For the packaged regression run python -B Native/capture.py GAME_DIRECTORY --review --fight --support-kit --sound --require-stride --require-equipment --require-face --movie FILE.mp4 on a fresh extraction and repeat with --moon. This uses the normal Sera player bindings. It attempts X before charge, supplies a full meter at frame 174, injects 1.25 seconds of healing pressure on the caster at frame 187 and retries each cooldown. Keep --play-sera for the unassisted charge and basic pulse test. The fixture changes apply only in the unattended offscreen recording.

### Mixed Brawl review

After installing Sera, run python -B Forge/pipeline/support_review.py PROJECT ENGINE BPY_PYTHON --cass on the disposable review, then package. Uses the existing Web rig, face and armor artwork. The conversion requires node with Forge dependencies, Blender Python and FFmpeg. The command verifies the shared Vael skeleton hash before and after import. The 5v5 hero menu starts the mixed drill automatically when Cass is present. Cass occupies lane 3 for both sides. Press 3 then Enter to play Cass when her fan is installed. Changing heroes restarts the offline round.

On a fresh extraction use python -B Native/capture.py GAME_DIRECTORY --review --fight --brawl --sound --require-stride --require-equipment --require-face --movie FILE.mp4. Add --weave for Vael's turn and strafe drill. For Sera add --play-sera, then compare with --play-sera --close-field to hold forward another half-second. Repeat with --moon. The field coverage check requires actual health recovery. Record failed coverage when nobody wounded stands close enough. The mixed fixture never supplies free charge or simulates pressure.

### Cass first person review

After installing the mixed roster, set COURT_EQUIPMENT to a new directory. Run python -B Forge/pipeline/cass_fan.py DIRECTORY followed by Forge/pipeline/gauntlet.py with Blender Python once per generated JSON file. Run Forge/pipeline/ue_equipment.py with UnrealEditor-Cmd on the disposable review using -run=pythonscript -unattended -RenderOffScreen -nop4 -nosplash -nullrhi -nosound and the absolute script path. Confirm both FanHub and FanLeaf in /Game/Review/Fan before packaging.

For the scripted Cass test replace --brawl with --play-cass in the mixed capture command. This test supplies 100 charge at frame 127 to exercise Crucible and rejected inputs. It cannot measure time to earn the ability. Use --hero-menu --movie FILE.mp4 on another clean extraction to verify switching.

### Camera corrections by team proximity

From the build 177 timing package onward the client writes a .frameids file next to .frames. Each ID records the engine frame of the corresponding proxy sampling pass. This lets Native/court_load.py align a late first or early last owner sample to the correct proxy positions. Missing, duplicated or reordered IDs within that sequence fail validation. Older captures use the previous full-span check.

Use --require-eye with --render. The cameraSpacing section in court.json counts eligible consecutive owner intervals and jumps above 10 cm after camera compensation. Its clear, ally, rival and both groups use the preceding frame's horizontal capsule centers strictly within 135 cm. An unknown interval has insufficient alignment. Check aligned and explicit counts before combining runs. Compare jumps per observed interval in each group. Raw counts alone depend on frame rate and how often players were near one another. Proxy height and health are unavailable here.

### Predicting teammate spacing on clients

Use --follow in place of --ease-spacing with Native/court_load.py on build 178 or later. Use --editor, --server-project, --render, --require-eye, --require-hud, --require-windup, --taps, --lag 40, --jitter 12 and --loss 1. The switch only reaches offscreen clients. Test the same package without --follow for the control.

For a grounded teammate moving at least 100 cm/s, the autonomous owner can project the center used by the spacing solver up to 18 cm in the direction of travel. The owner must be moving toward the teammate. The estimated time uses measured ping minus replay age, capped at 65 ms and disabled for ping below 20 ms. The previous center still defines the physical capsule. The server, remote mesh, camera limit and opponent spacing stay unchanged. The followChanges counters count solver steps differing by over 0.01 cm from the unprojected decision on that same input. Replay steps can repeat.

Run python -B Native/follow.py CLIENT_SESSION SERVER_SESSION --delay-ms 40 with matching Saved/Smoke session folders on this PC. Frame IDs must match. The camera rates count eligible intervals with a nearby ally on the previous frame. The position comparison samples moving teammates within 135 cm and compares their observed and projected centers with a server sample nearest the selected time offset, allowing at most 12 ms of mismatch. Repeat at 28 and 52 ms. This estimate uses median ping and includes movements in all directions. It cannot recover a specific input's arrival time, replay state, grounded state or the actual collision result. Opening and closing refer to the teammate's radial velocity relative to the owner's sampled position. Crossing includes radial speeds of at most 100 cm/s in either direction.
