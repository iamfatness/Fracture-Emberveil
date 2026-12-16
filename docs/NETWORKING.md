# Network boundary

Web/host.js requires the existing INVITE and same-origin WebSocket upgrades. A room receives its own v14 namespace. The server selects slots, advances combat and returns authoritative snapshots. Clients send intent around 30 Hz, interpolate display positions and anticipate cast feedback. For the local camera they replay up to 100 ms of movement and jump inputs from the last acknowledged pose. This stops after 150 ms without a snapshot. Walls and nearby players constrain the preview. The server still owns every collision, hit, movement ability and score. There is no hit rewind. Acknowledgments echo only that client's timestamp and measure time to the latest accepted input, including snapshot scheduling.

The clock schedules the next 1/60 s step from integer tick credit and sends a snapshot every second step. A late callback catches up by at most 150 ms and publishes only the newest state. The final result goes out immediately. A small input burst allowance accepts up to four intents arriving together, replenishing one allowance per 20 ms. Input expires after 450 ms. One-shot actions are cleared after one tick. Persistent overload still loses time. Test disconnects, packet jitter, stale inputs, reconnects and region latency before hosting.

## Local verification

From Ops run npm ci, then node smoke.mjs. DURATION_MS=60000 selects the longer scenario. Miniflare uses ephemeral random credentials. All twelve sockets must receive the full human-slot state and damage must occur. The earlier 50 ms scheduler in a local minute produced 59.999 Hz and at least 1,157 snapshots per peer, with 13,824 echoed samples at 21 ms median and 37 ms P95. These results exclude internet transport.

## Deployment

scripts/Worker.ps1 defaults to staging smoke and dry run. Production targets only emberveil-fracture. Check account, deployed binding, routes, latest version and rollback before using -Environment production -Publish. Preserve INVITE, never print the invite URL, and leave staging offline until it has a separate secret and room store. No change to fracture.iamfatness.us was made during this pass.

## Browser integration

After npm ci in Ops, run .venv/Scripts/python Tests/room.py from the repository root with Chrome installed. Two isolated clients connect to a local TLS Worker, check opposing slots, movement and guard replication, leave and rejoin. The test rejects replay exports containing its temporary key. Test contexts accept the local self-signed certificate and serve Three.js from the Forge install. Production settings are unchanged.

## Delayed delivery after preview 3

Run .venv/Scripts/python Tests/room.py --delay to vary client send and receive delay between 40 and 59 ms per direction. The test pauses incoming delivery for over 300 ms, preserving message order. It verifies forward prediction, fallback to the last confirmed position, a delayed-sync indicator after 200 ms and recovery without rejoining. Ring occupancy in the HUD uses the last confirmed position even while the camera moves ahead. Tests/render.py checks both sides of the boundary.

Two short local runs produced replay ACK P90 values of 41 ms normally and 394 ms with the forced interruption. These 8 and 10 frame exports are smoke checks, not representative latency distributions. The fixture can emit CertificateUnknown during initial TLS negotiation. No certificate is installed and production trust settings remain unchanged. This setup excludes WAN routing, loss and server congestion.

## Preview 6

The private domain served the v0.13 script before the update. On 2026-12-16 UTC the 63506ac bundle was uploaded as a version of emberveil-fracture, preserving the 2026-01-01 compatibility date, migration tag v1, existing Court namespace and INVITE. The deployment API set this version to 100% after binding comparison. A subsequent content check found the v14 room prefix and revised pier code. Anonymous requests to / and /play and an invalid key returned 403. A valid production session was not opened. For rollback use the preceding version 77bb5d55-2bce-4b08-a655-c1ee0a797802 after checking the active deployment. Leave triggers and secrets untouched.

Local tests with the production compatibility date served the exact generated HTML under a temporary credential and rejected missing and invalid credentials. Twelve local clients received at least 197 snapshots each in ten seconds. The simulation averaged 59.90 Hz with 21 ms median and 37 ms P95 echo. These results exclude WAN latency. The CLI warns about the missing live exports declaration. No migration or change to the existing remote class was attempted.

## Preview 6 input patch

On 2026-12-16 UTC the 6727f30 Web bundle replaced 63506ac on the private playtest. The script and bindings were checked again after deployment. The previous version 6a3a54a4-da4a-4e3c-aea0-ee8203f6a8d3 can capture the pointer on hero selection. Prefer the patched version 2eacd01c-7ec1-4eb9-a900-744dba00b715 for rollback. Reload the invite, select a hero and click the focused game to aim. Esc releases the pointer.

A 60-second local run with 12 clients measured 59.98 Hz, at least 1,165 snapshots per client, 13,932 echoes, median 20 ms and P95 36 ms. The first Windows regression run passed. A repeat timed out leaving the software-rendered pose inspector. No local browser test was repeated after the pointer confinement report.

## Temporary invite

The private Worker version e8143571-131f-4441-b777-64a8cf8ba5a3 adds a single optional GUEST_DIGEST binding. Its SHA-256 input includes the expiration in milliseconds and 32 random bytes encoded as hex. Expiration applies to each new page request and WebSocket upgrade. Existing sessions can finish. The original INVITE remains required for the service. Removing GUEST_DIGEST or rolling back to the input patch revokes new guest connections. Preserve existing bindings during later code uploads. Never put a live link in version control.

The initial guest URL returned 200 with no-store and the expected pointer guard. Missing and altered codes returned 403. Twelve local clients using a mix of both invite types joined one room. Local checks also rejected expired keys, overlong validity and missing configuration. A subsequent live check used two WebSocket clients in an isolated 5v5 room. They observed the same round identifier, distinct slots, ten players and echoes of their own inputs. No human gameplay was evaluated.

## Timing candidate cab41b9

Press P online for SIM (simulation ticks per second on the host clock), NET (snapshots per host second) and P95 (95th percentile receive interval on the client clock). The window holds up to 91 snapshots. ACK shows age of the latest echoed intent, which may supersede earlier inputs. It does not measure the time to every individual button press. Stalls over 200 ms trigger a waiting indicator.

New clients request wire version 1 for the socket only. Common player fields occupy fixed positions in an array. Additional fields travel on the same row as a keyed object. Each packet is self-contained. Preserve column order for this version. Existing clients continue receiving keyed JSON. The server serializes at most one payload per format per broadcast. Tests/wire.cjs compared 900 decoded snapshots across both arenas and all formats. From Ops use MIXED_WIRE=1 to alternate formats during the socket test.

The client uses three ticks (50 ms) of display history for other players. It corrects the playback clock gradually, keeps health and decisions authoritative, and avoids blending across deaths, hero changes or large displacements. A gap above 150 ms discards history. The local player keeps the separate prediction path. The camera can still correct abruptly on collisions. No interpolation algorithm can reconstruct a missed event from unavailable data.

### Local twelve-client results

One minute per scenario, same machine running Miniflare, no added transport delay. KiB/s counts application payload bytes before protocol overhead. The simulation target is 60 Hz. Short samples and snapshot endpoints introduce measurement error.

| Scenario | Simulation Hz | Updates/s | P95 gap ms | P99 gap ms | Worst gap ms | KiB/s per client | P95 echo age ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prior 50 ms callback | 59.983 | 19.37 | 52.65 | 53.07 | 54.26 | 135.53 | 35 |
| Individual tick deadlines, keyed JSON | 60.000 | 29.98 | 34.80 | 35.47 | 37.78 | 209.12 | 35 |
| Individual tick deadlines, wire 1 | 60.000 | 29.98 | 34.74 | 35.16 | 36.13 | 104.38 | 35 |

Tests/smooth.cjs compares the old exponential filter and the tick timeline on the same 30 Hz input stream. A constant 3 m/s target receives 8, 0, 19, 5 and 14 ms of cyclic added delay. P95 absolute speed error after warmup changed from 1.868 to 0.090 m/s at 60 Hz, 1.723 to 0.090 at 144 Hz and 1.774 to 0.090 at 240 Hz. This is synthetic movement. It excludes rendering, human perception, physical display timing and internet variability.

The cab41b9 Windows transport job ran the mixed-format twelve-client check at 59.91 Hz over ten seconds. P95 delivery gap was 47.44 ms and P95 echo age was 51 ms. A separate two-browser test used the classic renderer, injected 40 to 59 ms delay in both directions and held incoming messages for a short interruption. Prediction, stale freeze, recovery, team slots, rejoin and linked replay privacy checks passed. This validates browser transport and excludes 3D performance.

### Private site measurements on December 16 UTC

Two scripted WebSocket clients on one PC joined unique Basalt rooms with eight bots. Each test excluded its first second. Across two 20-second samples, observed update frequency rose from 20.02 to 30.08 per second and payload per client fell from 120.33 to 96.02 KiB/s. P95 client gap fell from 64.17 to 55.17 ms. P95 echoed input age increased from 88 to 100 ms and the longest gap increased from 99.53 to 440.60 ms. The new host sent at intervals no longer than 34 ms during that sample. There is no host-clock measurement for the prior version. These short sequential runs cannot isolate network conditions.

A longer attempt hit an incorrect 30-second harness timeout and was excluded. After correcting the harness, 60 seconds on cab41b9 measured 60.00 simulation Hz on the host clock. All 3,602 measured intervals spanned two ticks. Publication P95 and maximum were 34 ms. Receive P95, P99 and maximum were 47.85, 72.38 and 108.76 ms. Thirty gaps exceeded 75 ms. Echo age median, P95 and maximum were 45, 95 and 282 ms. Payload averaged 96.63 KiB/s per client. This measures one route, with no human players or frame presentation.

Tests/smooth.cjs also reproduces delayed delivery of 16 packets in one render frame. The original playback cursor could lag behind all eight retained samples and produce a negative blend fraction. Repositioning it within the fresh history restores playback after a 441 ms interruption at 60, 144 and 240 Hz. A network freeze remains visible during the interruption.

## Input recovery

The old four-message allowance could apply command four from a burst of twelve and discard the final release. Each socket now reserves its last parsing allowance for the newest pending command before simulation. The queue holds only one unparsed string of at most 260 characters. New browser clients include five most-recent press timestamps for up to 150 ms. The server accepts each timestamp once per action, without changing cooldown, collision, charge or movement checks. Multiple presses of one action during the same stalled tick can merge. Old pages retain movement recovery but cannot recover a press omitted from all parsed inputs.

Tests/burst.cjs reproduces the loss on the old handler, exercises a 1,000-message burst, checks that held states clear after 450 ms and verifies that repeated timestamps cannot reactivate a press. Ops/smoke.mjs checks a twelve-command burst on the loopback socket before measurement. A one-minute local mixed-format run measured 59.9997 Hz with 35.21 ms P95 delivery and 35 ms P95 echo age.

The preceding hosted revision 241e3a3 on Worker cc2f9498-e7e1-4985-9a67-b57be1d28ae2 measured 60 Hz on the host clock over a 20-second private 5v5 sample with two scripted clients. Of 1,202 delivery intervals, 12 exceeded 75 ms. P95 was 46.50 ms, maximum was 145.25 ms and P95 echo age was 101 ms. That check covered the browser payload marker and WebSockets. The recovery behavior itself was tested with synthetic interruptions.

## Private 6v6 timing check

After installing Ops dependencies, pipe a valid private URL on standard input to `node Ops/hosted.cjs --private-6v6`. Run only with authorization for the private site. This creates one fresh room, opens twelve sockets and sends movement and combat inputs for one minute. The command never accepts a host override. It excludes the first second after all slots fill. It retains aggregate timing only. Keep invites out of shell history, logs and CI.

Each server interval is measured once on the first socket, using consecutive Worker timestamps. Delivery and echo distributions include all twelve clients. Echo age includes input sampling, transit, host scheduling, publication and local event dispatch. Several clients can report the same interruption. A playback estimate runs the actual remote movement clock against the first socket's arrival times with ideal display scheduling. A held sample means a constant-speed actor would repeat its position. This estimate excludes rendering stalls and real changes in motion.

### Preview 7 on December 16 UTC

At 75e1580, the private Worker served twelve scripted clients on one PC in a single 6v6 room. Over 59.97 seconds the host averaged 60.001 Hz with 30.001 updates/s. Host P95 and maximum publication gaps were both 34 ms. Across 21,588 client intervals, median, P95, P99 and maximum were 33.20, 38.97, 57.07 and 227.89 ms. There were 90 intervals over 75 ms. Median and P95 echo ages were 45 and 65 ms. Average payload was 104.02 KiB/s per client. The local ten-second run measured 60.003 Hz with 35.31 ms P95 delivery and no intervals over 75 ms. These measurements cover one route and exclude human play and GPU presentation.

A second minute measured 60.000 Hz, 30.00 updates/s and 34 ms worst host gap. Delivery P95 was 43.67 ms and the maximum was 238.51 ms. Of 21,600 intervals, 104 exceeded 75 ms. Echo age P95 was 74 ms. On socket zero the modeled 60, 144 and 240 Hz displays repeated 35/3538, 106/8491 and 197/14152 positions respectively. No reversals occurred. The longest modeled holds were 166.7, 180.6 and 183.3 ms. A stable host alone cannot prevent these pauses.

### Buffer experiment

A third private minute measured 60.0003 host Hz and a 34 ms maximum publication interval. Client P95 was 39.56 ms and maximum was 274.96 ms. On one socket, replaying identical timings with a variable extra delay of zero to one tick reduced held positions from 35 to 28 at 60 Hz, 102 to 96 at 144 Hz and 182 to 169 at 240 Hz. Worst holds remained 200, 222.2 and 220.8 ms. The experiment computed the extra ticks as the larger of the previous reserve decayed by 0.5 tick per second and the arrival phase error in ticks minus one, clamped to [0,1]. The measured benefit did not justify adding up to 16.7 ms to opponent presentation by default. Preview 7 retains the original three-tick target.

### UE 5.9 editor server, December 16 UTC

The first offscreen Development session averaged 59.723 Hz across 1,841 intervals. P95 was 17.49 ms and maximum was 20.28 ms. The server and clients reported 5,665 log lines about unsupported static mesh references or discarded movement corrections. The floor belonged to a locally spawned actor whose runtime components had no stable network identity. This invalidated the movement portion of that run despite successful possession and score checks.

The next build placed named static collision components on the replicated GameState and marked them net addressable. It also used a 64 Hz net driver cap and removed the test-only 60 FPS override on the server. Both clients retained a 60 FPS cap. The 30.817 second sample with two connected clients and eight bots measured 63.602 Hz across 1,960 intervals. P95 was 16.41 ms, P99 16.66 ms and maximum 17.33 ms. No interval exceeded 25 ms. A separate scan of all three completed logs with the new movement check returned zero matching warnings. This does not isolate the timing impact of the individual changes. Clients were stationary and bots exercised combat and scoring. No internet latency, input quality or rendered frames were measured.

### Textured native review on December 16 UTC

The cooked review client and listen host ran on one PC with rendering disabled. Two player slots plus eight Vael bots held 5v5. The session passed possession, objective progress, bot contact, replicated scores and disconnect refill checks. With an explicit test cap of 64 FPS, the host recorded 1,954 intervals in 30.532 seconds, averaging 63.999 Hz. P95 was 15.907 ms, P99 was 16.055 ms and the worst interval was 16.298 ms. Neither log contained an unsupported static mesh base or ignored movement correction. The editor dedicated-mode result above is a separate test. Neither represents a standalone production server, ten remote players or cross-state network conditions.

An independent extraction of Fracture-Win64-Basalt-014-08.zip (SHA-256 78d1f291752713a863f471670eee2c33aebef56df9fbd3b990643c5074009871) passed three rendered screenshot checks and a separate offscreen listen test. The latter recorded 63.982 Hz across 1,969 intervals with 15.915 ms P95 and 18.392 ms maximum. Logs passed the movement reference checks. Tests launched the game binary directly under Binaries/Win64, excluding the desktop bootstrap and prerequisite installation.

### Moving clients and update cadence on December 16 UTC

UE 5.9 editor dedicated mode, two offscreen clients capped at 60 FPS, eight active bots, 40 ms injected delay each direction on each client. Each run includes 30 seconds of local Enhanced Input driving. The server cap stayed at 64. Each pair lists Sun then Moon.

| Server configuration | Mean tick Hz | Server P99 ms | Moving opponent Hz | Median gap ms | P99 gap ms | Gaps over 50 ms | Median receive B/s |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Default randomized scheduling | 63.60 | 16.68 | 38.13 / 38.33 | 33.26 / 33.21 | 49.95 / 49.95 | 5 / 5 | 8,182 / 7,641 |
| net.DisableRandomNetUpdateDelay=1 | 63.62 | 16.69 | 59.88 / 59.85 | 16.66 / 16.67 | 33.44 / 33.36 | 0 / 0 | 11,704 / 11,237 |

Default NetDriver scheduling can add up to one server frame of delay before an actor is eligible again. Disabling this on the small native court improves cadence and costs about 3.5 kB/s more inbound per client in these samples. The new peak counters reached 17,462 and 17,452 B/s with median uploads of 4,954 and 5,492 B/s. Connection counters cover the whole match connection, sampled every quarter second from 3 to 29 seconds. The baseline harness initially rejected the added counter columns. The table uses the saved raw samples reprocessed by the updated parser. A separate earlier pair without counters showed 38.39 / 38.01 and 59.82 / 60.00 Hz respectively.

With the project setting enabled, measured median client ping was 116.04 / 116.57 ms. Largest local position corrections were 7.08 / 3.09 cm after separating one 19.4 m wave return confirmed by server defeat and spawn positions. Corrections are logged client adjustments, including small changes that smoothing can hide. No server interval exceeded 25 ms.

Gaps are between consecutive OnRep_ReplicatedMovement notifications for a living remote player moving at least 1 m/s on both samples. Multiple deliveries in a frame count separately. These values exclude stationary intervals, measure no presented frames and do not establish human input feel. Matches can differ in deaths and time moving. This setting applies across actors so recheck bursts with ten real connections, more actors, bandwidth limits, jitter and loss before production.

### Native review build 09

The private internal Fracture-Win64-Basalt-014-09.zip was created from 7f6b4ba. SHA-256 ed62cb7487a9267a170bc903187b3a21b032aa98b84a7d93b167c887d2a4178d. The independently extracted Development binary passed three offscreen screenshot checks with the Basalt materials, ten Vael meshes and their six clips loaded. The desktop launcher and prerequisites were outside this test.

The listen host used a 64 FPS test cap. One remote client was capped at 60 FPS, with 40 ms delay each way. Both players used scripted actions. The host averaged 63.975 Hz for 1,973 intervals. P99 was 16.12 ms and worst 23.38 ms. The remote client saw 63.94 moving opponent notifications per second, P99 gap 16.89 ms, maximum gap 33.38 ms, median ping 117.43 ms, median receive 11,389 B/s and maximum owner correction 3.57 cm. A listen host controls one character directly. Treat this as a separate workload from the dedicated editor tests. Several movement messages can arrive during one display frame.

### High-refresh movement batching

Two 144 FPS clients on the editor dedicated server, 40 ms simulated one-way delay, 64 Hz cap and randomized actor delays already removed. The first attempt stopped on a missing replication check. The saved score and roster samples around shutdown were consistent. The precise cause is unknown. The judge now retries Windows sharing conflicts for up to 20 ms and includes observed rows in the failure. Loss of a player or score disagreement still fails immediately.

| Moving send interval setting | Server Hz | Moving opponent Hz | Median gap ms | P99 gap ms | Peak gap ms | Median send B/s |
| --- | --- | --- | --- | --- | --- | --- |
| 16.6 ms | 63.70 | 45.58 / 45.61 | 20.77 / 20.81 | 34.92 / 34.93 | 41.95 / 47.91 | 5,100 / 5,325 |
| 10.5 ms | 63.76 | 63.66 / 63.83 | 13.93 / 13.93 | 20.99 / 21.04 | 21.14 / 21.17 | 5,888 / 6,077 |

UE checks whether to delay a saved move at client frame boundaries. At 144 FPS, two frame intervals span about 13.9 ms and three span 20.8 ms. The old send interval could therefore require a third frame. The smaller value in DefaultGame.ini allows delivery on the second frame. The default stationary and constrained-link rules stay in place. Compare peers in dedicated mode because the listen host generates its own movement locally.

The adjusted run measured 95.18 / 95.14 ms median ping with server P99 of 16.75 ms. Two corrections on Sun exceeded 10 cm. Maximum correction excluding wave returns was 10.89 / 4.94 cm. The first row failed the 55 Hz movement regression threshold on both clients and the second passed. Repeat across refresh rates, bandwidth limits and frame time fluctuations before choosing final settings.

### Native review build 10

Fracture-Win64-Basalt-014-10.zip at f9c929b, SHA-256 8d9bdaaac3cc4e8064850058c770341067807a6332df6ffbfc95f7c0c67e3beb. An independent extraction passed visual asset loading and three offscreen capture checks. The 144 FPS remote client with 40 ms delay each way measured 95.39 ms median ping, 63.96 moving opponent updates/s and a 20.96 ms P99 gap. Largest owner correction was 5.03 cm. Median received and sent rates were 10,540 and 6,184 B/s. The test-capped listen host recorded 1,972 intervals in 30.82 seconds at 63.99 Hz. P99 was 16.10 ms, worst was 16.78 ms and no intervals exceeded 25 ms.

A separate 240 FPS two-client editor run with the shorter send interval recorded 63.79 Hz on the server with 16.83 ms P99 and 19.29 ms maximum. The clients measured 60.11 / 60.46 moving updates per second and P99 gaps of 33.37 / 33.33 ms. Maximum corrections excluding wave returns were 13.22 / 2.78 cm with median upload of 7,058 / 7,486 B/s. This run overlapped local packaging work. Both tests passed the pacing thresholds. Neither used a rendered viewport for timing. The independent video capture uses a fixed simulation step and cannot demonstrate interactive frame pacing.

### Native review build 15

Internal Windows ZIP Fracture-Win64-Basalt-014-15.zip, source 8576630, SHA-256 f41314d8fe20288ee4ba072d86a2153066aeed53a87ca688d7957c31d4389ca1. All 44 staged files matched the fresh extraction. The extracted executable also matched the compiler output. An earlier local comparison mistakenly unpacked build 12 into a directory marked 14. That run is excluded from evidence for the spacing change. The archiver now takes an optional fresh extraction path and verifies it directly.

A 30.58 s listen-host sample with the new approach and engagement rules held 63.999 Hz for 1,957 intervals. P99 was 16.08 ms and maximum was 16.30 ms. The 144 FPS client with simulated 40 ms one-way lag reported median ping of 94.86 ms. Across 1,382 moving opponent intervals, mean delivery was 63.98 Hz with P99 and maximum gaps of 20.95 and 21.04 ms. The largest position correction measured 4.72 cm. Median traffic counters were 10,938 B/s received and 6,125 B/s sent. Score progression, motion, bot contact, disconnect refill and pacing checks passed. The 64 FPS listen-host cap was explicit. These are loopback timings on the development workstation.

### Native full court, ten packaged clients

Each row is one 31 s loopback trial with a UE 5.9 editor dedicated authority capped at 64 Hz. All ten seats used the same scripted input sequence at a 144 FPS cap. Client-side emulation requested 40 ms one-way delay with the listed variation and loss in each direction. Every run checked objective progress, ten player identities, actions, replacement and empty reset. Each client tracked the nine other moving players independently.

| Variation | Loss | Server Hz | Server P99 / worst ms | Movement Hz range | Worst movement P99 ms | Gaps over 50 ms | Timing |
|---|---|---|---|---|---|---|---|
| none | 0 | 63.87 | 16.93 / 33.34 | 63.73–64.03 | 21.08 | 0 | pass |
| none | 1% | 63.86 | 17.11 / 23.45 | 62.18–62.98 | 34.75 | 1 | pass |
| ±12 ms | 1% | 63.56 | 17.26 / 89.86 | 47.76–49.86 | 55.74 | 1,153 | fail |
| ±12 ms | 0 | 63.91 | 16.98 / 23.17 | 48.50–50.37 | 55.57 | 761 | fail |

Jitter alone reproduced the failure across all 90 views while the authority passed. Incoming movement notifications can be irregular even when Unreal keeps simulating proxies. These gaps do not directly measure visible hitches. In the combined run there was one server interval above 50 ms under concurrent workstation memory pressure. Attribution needs an isolated repeat.

Fixed delay without loss gave 95.5–96.75 ms median ping across players. The median of per-client median counters was 17,093 B/s received and 6,184 B/s sent. Owner logs contained 153 corrections above 10 cm excluding matched wave returns, with a peak of 27.32 cm. Counts cover the whole session including teardown. Synchronized jumps and contact make this a stress case. None of these measurements cover real internet routes or human feedback.

### Proxy displacement under variable delay

With ±12 ms variation in both directions and zero requested loss, the editor server averaged 63.77 Hz. The median movement stream received 49.34 updates/s. Every stream missed the transport target. Across 261,107 qualifying frame pairs, 14,613 capsule displacements and 61 model displacements differed by more than 5 cm from a constant-velocity step. The median stream P99 discrepancy was 9.39 cm for the capsule and 0.84 cm for the model. Peak model discrepancy reached 11.81 cm. Some of the largest errors occurred around a shared stall. Median stream P99 horizontal separation between model and collision was 8.33 cm.

Disabling move combining on the ten clients yielded 49.55 updates/s and a median upload of 8,728 B/s compared with 6,179 B/s in the first run. All 90 streams still missed the target. Model P99 discrepancy was 0.72 cm for the median stream. The worst server interval was 21.48 ms compared with 49.32 ms using defaults. These individual runs differ in scheduling and contacts. Keep move combining enabled.

The diagnostic compares actual horizontal motion to the distance expected at the last tick's velocity over elapsed wall time. It samples proxies at pawn tick, with both endpoints alive, initial speed at least 2 m/s and velocity change no more than 0.1 m/s. It excludes much of the movement through stops and turns. The model had six clips loaded on every client. No pixels were rendered. See Native/README.md for commands.

### Direction of variation

The same 40 ms base delay was held constant in one direction and varied by ±12 ms in the other. No loss was requested. In the upload-only run the server held 63.91 Hz with a 17.61 ms worst tick. Median movement delivery was 49.22 Hz and all 90 streams failed. In the download-only run the server held 63.85 Hz with a 27.03 ms worst tick. Median delivery was 63.86 Hz but 40 views exceeded 35 ms at P99. Each run had five gaps over 50 ms. The rate drop was reproducible with variable upload delay. Both directions affected tail latency.

In the download-only trial the model trailed the local collision capsule by 46.26 cm at one point during a strafe, then caught up on reversal. One stream exceeded 20 cm continuously for 896 ms. Across all views the total was 2,238 ms. These durations count consecutive samples with horizontal speed at least 1 m/s and separation above 20 cm at both endpoints, including changes of direction. The upload-only trial recorded 317 ms total with a longest run of 111 ms. Neither trial measures disagreement with server collision at shot time.

### Shorter location smoothing trial

A 60 ms exponential location smoothing setting replaced the engine default of 100 ms on the simulated player model. This affects presentation on remote clients. Movement speed, server validation and network send rates stay unchanged. In a repeat of the download variation case, median stream P99 model step discrepancy increased from 0.72 to 0.94 cm. Maximum steady horizontal separation was 16.58 cm and no moving frame pair exceeded 20 cm at both endpoints. Twelve streams still exceeded the network P99 gap limit.

With variable delay and 1% requested loss in both directions, the server averaged 63.53 Hz with P99 of 17.23 ms. A single 151.59 ms server stall started 2.93 seconds into sampling. The largest client pawn tick interval was 11.47 ms. The cause is unresolved. All 90 views missed the timing target with median movement rate 48.69 Hz. The median stream P99 model step discrepancy was 1.17 cm. Maximum steady offset reached 50.02 cm, although the longest continuous moving separation above 20 cm lasted 34.61 ms. Treat the setting as provisional. The runs used randomized delay with differing interactions and machine load. Do not attribute differences in server timing or packet delivery to visual smoothing.

### Packaged 5v5 listen host

A listen host controls one player, leaving nine remote clients with nine views each. UE 5.9 NetDriver.cpp in ServerReplicateActors_PrepConnections applies a per-frame connection budget by default on listen hosts. At 64 Hz the BaseEngine.ini default of 200 client ticks per second normally schedules only three clients. Build 20 sets NetClientTicksPerSecond to 768 to cover nine peers with room for frame variation and truncation. This does not raise the authority tick rate. Both tests explicitly capped the host at 64 FPS and each client at 144 FPS.

| 40 ms per direction | Build 19 | Build 20 |
|---|---:|---:|
| Server Hz | 63.63 | 63.98 |
| Server P99 / max ms | 18.94 / 33.91 | 16.23 / 18.47 |
| Median moving deliveries per second | 21.24 | 63.97 |
| Worst stream P99 gap ms | 61.27 | 21.07 |
| Gaps above 50 ms | 2,428 | 0 |
| Passing views | 0/81 | 81/81 |
| Median per-client receive B/s | 6,130 | 17,004 |
| Median per-client send B/s | 6,205 | 6,201 |

Both runs used verified extractions on loopback. Packaging work overlapped the earlier run. Build 20 collected 122,787 movement intervals. The longest gap was 34.78 ms and median client ping ranged from 95.00 to 97.18 ms. Median stream P99 model step discrepancy was 0.60 cm. Across nine owner logs, 118 corrections exceeded 10 cm after excluding seven matched wave returns. The largest correction was 20.95 cm. These tests disable rendering and audio. Measure upstream capacity and frame times with a real host before relying on this mode.

The internal Fracture-Win64-Basalt-014-20.zip SHA-256 is 3717012d11cf7c2799023c7637ecf7967f2a2d7b7ac66cd8cbade90c0bbad4c2. All 44 staged files matched the extracted archive.

With 28–52 ms simulated delay and 1% requested loss in each direction, build 19 timed out after 90 seconds waiting for the ninth seat to agree across clients. Build 20 seated all ten, scored and refilled successfully in one retry. Its host ticked at 63.997 Hz with 16.36 ms P99 and 16.78 ms maximum. However, 77/81 remote views failed the transport budget. Median delivery was 49.06 Hz, worst P99 gap 55.59 ms and maximum 85.13 ms. There were 827 gaps above 50 ms. Median stream P99 model step discrepancy was 1.19 cm. Repeated join stress and variable-delay testing remain necessary.

### Server movement trace

The full court now samples the movement component's last received and processed client timestamps plus horizontal position on each authority tick. A changed timestamp counts once regardless of how many moves arrived in that tick. The rate measures freshness per moving tick, not packets per second. Adjacent samples must be alive and moving at least 1 m/s. Missing or duplicate ticks invalidate the trace. The local listen host has no incoming moves and is excluded.

Two editor authority trials used ten packaged build 20 clients. No loss was requested. Rates below are medians across players. The observer rate first averages the nine other views of that player.

| One-way delay | Authority Hz | Fresh received / processed Hz | Changed position Hz | Observer Hz | Moving ticks without new processed move |
|---|---:|---:|---:|---:|---:|
| 40 ms each way | 63.77 | 63.53 / 63.53 | 63.53 | 63.59 | 52 / 14,503 |
| 28–52 ms upload, 40 ms download | 63.89 | 49.10 / 49.10 | 49.10 | 49.37 | 3,374 / 14,546 |

The largest per-player difference between position change rate and average observer rate was 0.48 Hz rounded up in the variable run. Sampling predicates operate at different points in time on the two ends. The fixed case passed all 90 views, while all 90 failed with upload variation alone. In this emulation a large portion of the missing updates already appears at server input. More frequent replication alone cannot create fresher inputs. These observations cannot establish how many datagrams were sent, dropped, grouped or rejected.

### Build 21 server timing panel

F6 shows the latest completed frame and authority timing windows. In a packaged listen-host trial with nine remote clients, 40 ms delay each way and a 144 FPS client cap, all 81 views passed. Authority rate was 63.997 Hz and its longest interval was 16.63 ms. Each client received 31 server timing reports averaging 64.00 Hz. Median movement delivery was 63.97 Hz with a 34.92 ms maximum gap.

Repeating with ±12 ms delay variation and 1% requested loss in each direction, the authority measured 63.997 Hz with a 16.69 ms maximum. Clients received 30 or 31 reports apiece averaging 64.00 Hz. Despite those readings, 78/81 views missed the timing budget. Median movement delivery was 49.22 Hz. The 850 gaps longer than 50 ms included a 97.27 ms maximum. Of 13,933 moving intervals across the nine remote players on the host, 3,223 lacked a fresh processed movement timestamp. The median incoming rate of distinct timestamps per tick was 49.11 Hz. The panel measures host tick and local frame timing. It cannot certify freshness of remote movement.

### Build 25 mixed rendering test

A Windows Development listen host and nine packaged clients shared one machine. Each trial ran scripted Enhanced Input for about 31 seconds. The final Moon player rendered the fight offscreen in D3D11 at 1920 by 1080 with the timing HUD. The remaining processes used null RHI. Audio was disabled. In each test the teams filled, the point progressed and the departed player was replaced. The variable tests requested 28 to 52 ms delay and 1% loss each way. Fixed delay was 40 ms each way.

| Metric | Fixed 144 | Variable 144 | Variable 240 |
|---|---:|---:|---:|
| Host Hz | 63.997 | 63.998 | 63.952 |
| Host P99 / worst ms | 16.24 / 17.96 | 16.36 / 16.83 | 16.28 / 30.52 |
| Client game frames/s | 143.98 | 143.99 | 239.62 |
| Client P99 / worst ms | 7.47 / 7.67 | 7.52 / 7.88 | 4.62 / 13.18 |
| Median fresh processed movement Hz | 63.96 | 49.11 | 49.91 |
| Median remote movement Hz | 63.98 | 49.02 | 49.92 |
| Views passing out of 81 | 81 | 3 | 0 |
| Worst movement P99 / max gap ms | 21.05 / 34.88 | 55.59 / 83.39 | 54.20 / 99.99 |
| Movement gaps over 50 ms | 0 | 914 | 1197 |
| Median stream P99 steady model error cm | 0.60 | 1.07 | 0.71 |
| Owner corrections above 10 cm | 97 | 49 | 37 |
| Max owner correction cm | 24.84 | 25.31 | 25.50 |

Host and rendered-client timing passed the initial thresholds in all three trials. The variable tests failed movement delivery. The 240 cap did not restore the missing updates. Correction counts omit matched wave returns. They depend on contact and paths taken. The smaller per-frame errors at higher client rate also cover shorter time intervals. These single runs cannot isolate a causal benefit.

The installed UE 5.9 NetConnection.cpp processes the delayed outgoing queue in order under PktLagVariance. A packet waiting for its scheduled release can hold subsequent packets. The separate PktJitter mode changes that behavior and was off. These results measure gameplay under engine emulation on loopback. Validate real routing, packet arrival timing and display presentation separately.

All 44 extracted files matched staging for Fracture-Win64-Basalt-014-25.zip with SHA-256 73f53bb57abaf94c37f85edbecaf53e02c1bca905a3a251a406c19af307e9b39.

### Build 26 first-person corrections

The owner movement component measures net translation between the first incoming server adjustment and the end of saved-move replay. It applies the opposite offset to the camera component and decays it exponentially with a 23 ms time constant. The residual is capped at 12 cm. A shift over 40 cm, an interval of at least 100 ms or a defeat clears it. Collision, control rotation, movement replay and ability queries continue to use the original rules.

Both mixed-rendering trials used 144 FPS caps. An eye interval is a consecutive pair of living game frames on a remote client. The raw correction is the displacement from applying and replaying the server update. The camera equivalent adds the change in eye offset over that interval, including settling frames. This compares the same underlying trajectory. Large discontinuities are checked for immediate reset and excluded. These are component positions sampled after movement, before final presentation.

| Metric across nine clients | Fixed 40 ms | Variable 28�52 ms with 1% loss |
|---|---:|---:|
| Eye intervals | 36,795 | 35,668 |
| Discontinuities over 40 cm | 5 | 9 |
| Corrections over 10 cm before / after camera offset | 136 / 11 | 181 / 58 |
| Worst correction before / after, cm | 33.76 / 21.76 | 36.59 / 25.38 |
| Summed squared corrections before / after, cm� | 43,495 / 9,020 | 72,744 / 19,496 |
| Host Hz | 63.996 | 63.998 |
| Rendered client frames/s | 143.98 | 143.99 |
| Median remote delivery Hz | 63.98 | 48.80 |
| Transport passes | 81/81 | 3/81 |

In the variable run 980 remote gaps exceeded 50 ms with a 90.29 ms maximum. Smoothing local corrections leaves that failure open. The sole rendered client in that run still had five camera corrections over 10 cm with a 19.60 cm maximum. Eight clients used null RHI. Validate camera comfort, near-cover alignment and hit feedback with people before acceptance.

All 44 staged files matched extraction of Fracture-Win64-Basalt-014-26.zip. SHA-256 was 9cf67371eba49e0c0be29c4792e342c84688f2791c9f8498976612e4eb22376c.

### Close contact and prediction

Using same-frame horizontal centers in the two build 26 traces, 303 of 317 corrections over 10 cm happened within 105 cm of a remote pawn. Measuring separation after a correction can bias that observation. The court report now groups consecutive eye intervals by the **previous** frame's distance to the nearest remote capsule center. The 105 cm band is 21 cm beyond the combined radii. These proxy coordinates omit height and life state, so proximity alone cannot establish collision. The report omits the grouping if the owner frame span and all nine proxy sample counts do not match the engine frame count.

| Run | Large shifts / near intervals | Large shifts / far intervals |
|---|---:|---:|
| Build 26 fixed | 123 / 9,679 | 13 / 27,116 |
| Build 26 variable | 149 / 12,532 | 32 / 23,136 |
| Probe 27 fixed | 245 / 11,453 | 16 / 22,804 |

Probe 27 kept the default collision response. It counted calls to GetPenetrationAdjustment for a pawn hit by an autonomous client during saved-move replay. Zero were observed across the nine owners despite 261 large shifts. The proposed clamp in that path had no opportunity to act and was discarded. Ordinary blocking hits, sliding and disagreement over positions remain plausible. The probe executable is for internal diagnosis only. Build 26 remains the review package.

### Build 32 listen host timing experiment

The 5v5 test now groups movement by who controls the pawn. A listen host sends its own movement directly to nine observers. Each remote player first uploads movement to the authority, then eight other clients receive the result. The host has no upload leg. Mixing the groups obscures the failure affecting every remote player in these variable-delay runs.

One offscreen 1080p client rendered on the test PC. The remaining processes used null RHI. The client cap was 144 FPS. Fixed delay was 40 ms each way without requested loss. Variable delay was 28-52 ms each way with 1% requested loss in each direction. The connection budget request scaled with the host cap. Pawn replication settings stayed unchanged. Results for the first two recordings cover 48 seconds with Dawn and the other three cover about 31 seconds each. Each row is a single trial.

| Host target and conditions | Host Hz | Worst tick ms | Fresh input Hz | Remote delivery Hz | Worst remote P99 ms | Remote passes | Host passes | Client receive B/s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 fixed | 63.99 | 16.56 | 63.97 | 63.94 | 21.04 | 72/72 | 9/9 | 16839 |
| 64 variable | 64.00 | 16.90 | 48.77 | 48.79 | 55.56 | 0/72 | 3/9 | 15466 |
| 96 variable | 95.99 | 11.99 | 54.13 | 54.26 | 55.32 | 0/72 | 9/9 | 21783 |
| 128 variable | 127.74 | 16.22 | 57.22 | 48.91 | 55.60 | 0/72 | 0/9 | 17062 |

Fresh input is the median rate of server ticks with a new processed movement timestamp per moving remote player. Delivery is the median across remote-origin streams. Receive traffic is the median of client medians. At 128 Hz the host's own movement arrived at a median 63.46 Hz compared with 95.04 Hz at 96 Hz. Unreal's default 100 Hz pawn update frequency could make a 10 ms replication interval span two 7.81 ms ticks. Trace actual replication scheduling before attributing the result to that mechanism.

A separate 31-second 64 Hz variable-delay repeat failed both frame timing checks. The server averaged 62.82 Hz with a 416.87 ms worst tick. The rendered client averaged 137.00 game frames/s with a 316.17 ms maximum interval. Zero of 81 views passed. The longest remote gap reached 525.94 ms. A system CPU sample after shutdown reported 100% utilization. This does not establish the cause of the stall. Repeat on an isolated host before comparing rates. Keep the 64 Hz default pending reliable improvements in remote delivery and gap duration.

### Build 33 pawn replication timing

All 44 files matched after extraction of Fracture-Win64-Basalt-014-33.zip. SHA-256 was 40588b1ab7ad43cc5830a52bc299a0611da1913379834771da2ec177a58bb502. The ten packaged players ran on loopback with a 128 Hz listen host, nine clients capped at 144 FPS, one 1080p offscreen view, 28-52 ms delay and 1% requested loss each way. Each trial lasted about 31 seconds. Movement figures here exclude the host's own pawn. The scheduling counter measures PreReplication calls before per-connection delivery. Fresh input is the processed movement timestamp changing on a moving server tick.

| Pawn frequency and input mode | Server Hz | Scheduled Hz | Fresh Hz | Delivered Hz | Median P99 gap ms | Streams at 55 Hz or more | Streams at 35 ms P99 or less | Receive / send B/s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 combined | 127.97 | 64.10 | 57.28 | 48.94 | 55.38 | 0/72 | 0/72 | 15694 / 6236 |
| 160 combined | 127.99 | 128.00 | 57.73 | 57.98 | 48.70 | 72/72 | 0/72 | 24716 / 6205 |
| 160 separate | 127.99 | 127.99 | 57.60 | 57.83 | 48.69 | 72/72 | 0/72 | 24516 / 8756 |

The faster setting brought replication checks up to the host rate. The remaining delivery rate closely tracked fresh upstream input. Sending each move separately increased median upload by 41% without a material improvement in the median P99 gap. All three runs failed the movement check. Retain the 64 Hz test default, normal pawn frequency and move combining. The 160 Hz override is confined to the explicit local test.

Of 874, 792 and 811 remote gaps above 50 ms, respectively 0, 3 and 0 overlapped a single receiving client game frame by at least 25 ms. The second trial also failed client pacing. Its rendered client had one 144.30 ms game frame. All eight observers of that player's movement saw a gap between 138.95 and 166.78 ms beginning 40-54 ms after that frame started. This comparison uses the same Windows machine's performance counter across processes. It suggests an upstream effect from the stalled client. It cannot establish causation or explain most gaps. All gaps still count toward the timing check.

Two 64 Hz trials with default pawn settings, fixed 40 ms each way and no requested loss passed all 81 stream checks. The first failed client pacing with an 87.30 ms frame. Eight of 16 remote gaps above 50 ms overlapped a receiving frame by at least 25 ms. The repeat passed all checks. Server timing averaged 64.00 Hz with 16.22 ms P99 and 16.42 ms maximum. The rendered client averaged 143.97 game frames/s with 7.50 ms P99 and 9.51 ms maximum. The longest movement gap was 34.91 ms. Machine load varied during testing. These observations do not establish stable performance on separate machines or over residential internet.

### Build 34 remote character motion

The SHA-256 of Fracture-Win64-Basalt-014-34.zip was 13427907c61569a06a7403076e802cba9642f6dc9f50c98c300014b3afaf6f76. All 44 staged files matched extraction. An optional spring changes only horizontal mesh smoothing on moving simulated proxies in offscreen tests. A single packaged listen host and nine packaged clients shared one PC. The server target was 64 Hz and clients were capped at 144 FPS. One client rendered at 1080p. All runs lasted about 31 seconds with the default pawn update frequency. Fixed delay was 40 ms each way. Variable delay ranged from 28 to 52 ms with 1% requested loss each way.

Results below cover the 72 views of remote players. The three distance columns are medians of per-stream 99th percentiles in centimeters. Step error compares model motion to capsule velocity. Step change compares it to the preceding model step adjusted for frame length. Offset measures horizontal separation of model and collision capsule. Samples require steady motion at 2 m/s or faster. Counts above 5 cm refer to step error.

| Network / filter | Steady pairs | Step error | Step change | Offset | Above 5 cm | Streams passing delivery |
|---|---:|---:|---:|---:|---:|---:|
| Variable / engine | 199438 | 1.13 | 1.25 | 7.65 | 2 | 0/72 |
| Variable / spring | 202801 | 0.83 | 0.54 | 8.79 | 6 | 0/72 |
| Fixed / engine | 201744 | 0.62 | 0.69 | 4.03 | 4 | 72/72 |
| Fixed / spring | 199334 | 0.54 | 0.50 | 4.76 | 9 | 72/72 |

In the variable trials median remote delivery was 48.82 Hz with the engine filter and 49.03 Hz with the spring. All six large spring errors occurred during frames lasting approximately 6.68 to 7.83 ms and ended with an offset below 11 cm. The largest error was 6.12 cm. The rendered client's trace placed that error one sample before a rapid velocity change. These observations do not establish why it occurred. Gameplay interactions and random delay vary between runs.

Keep the spring experimental. Both the increase in offset and the large errors warrant further evaluation before changing the default. A 57% reduction in the median P99 step change under variable delay measures the continuity of the simulated model on the game thread. It does not establish that aiming feels better or that hits register more accurately.

## Native twelve-player movement threshold

Build 42 exposed a drop in upstream movement cadence in a six-per-side stress session on Basalt. With 40 ms per direction and no added jitter or loss, the authority scheduled moving pawns at 64.00 Hz but processed fresh movement at a median 36.46 Hz. The host's own movement bypassed the upstream leg and arrived at 63.98 Hz. Remote-origin movement arrived at 36.85 Hz.

In the installed UE 5.9 source, UCharacterMovementComponent::GetClientNetSendDeltaTime in Components/CharacterMovementComponent.cpp uses the regular interval when the connection speed exceeds the configured minimum and the player array count is at or below ClientNetSendMoveThrottleOverPlayerCount. BaseGame.ini sets this limit to ten. The throttled branch chooses the larger of 22.2 ms and the bandwidth-derived interval. Frame boundaries and move combining affect actual delivery.

Build 43 sets that limit to twelve in Config/DefaultGame.ini, keeping the existing 10.5 ms regular interval. Low-speed and stationary conditions still apply. This setting changes the client send decision. It does not raise either the server tick cap or the 100 Hz pawn scheduling target. The offline configuration check covers the player threshold and enough connections per second for eleven listen clients. Verify actual movement with the packaged twelve-player test in Native/README.md.

## First-person sweep response

The remote owner can begin drawing the wrist back and closing the fingers on a fresh Enhanced Input press while alive and approaching the end of recovery. From build 82 a recent confirmed press can also use locally elapsed time to begin preparation within the final 80 ms, with at most 160 ms allowance for the age of the replicated swing. The existing reliable input and release path still drives the server ability. No new packet or replicated state is required. Holding attack leaves subsequent swings on the replicated timeline. The listen host takes the existing local authority path.

The local load reaches 65 percent after 47 ms. Without a newer swing it fades from 160 to 300 ms. A newer LastSwing releases that load at a fixed rate while the larger of the two wrist and grip weights wins. Only the server timeline can extend the hand across the screen, trigger the arc, or register contact. A late update can still skip part of the authored strike. Local preparation cannot correct remote motion gaps. Reproduce the two timing measurements with --require-windup in Native/README.md.

The native server can remember one new press during the last 80 ms before the next sweep becomes legal. Releasing the button ends continuous fire while preserving that single press. Activation still goes through the ability with current aim and visibility. A defeat, round reset, bot handoff or delay more than 50 ms past readiness clears the request. The browser prototype uses its own input handling.

## Remote movement in build 84

For simulated pawns on native clients, exponential smoothing uses a 42 ms location time during the smoothing call. The final horizontal mesh adjustment follows the previous visible position at the current velocity, with a 16 ms decay constant and at most 1.5 cm of extra displacement. A turn or stop releases the adjustment. A gap of 60 ms or more or a large discontinuity resets it. The engine's original offsets are restored after updating the visible mesh. Authority, locally controlled pawns, collision and input replay keep their existing paths.

The 42 ms value is a smoothing parameter. It is independent of the server tick rate and the arrival interval between movement updates. Compare the default with the engine-only 60 ms baseline via the paired observer protocol in Native/README.md. Track visual step changes, position relative to local collision, distance to the latest sampled authoritative position and raw delivery separately. The last measure continues to fail under variable delay and loss.

## Separating simulated upload and download jitter

Native 100, ten local seats, mixed frame caps, one rendered observer, nominal 40 ms and requested 1% loss each way. Only variation changes. Each row is one run. Values in the last three columns cover client-origin players as viewed on other clients.

| 12 ms variation | Host views passing | Other views passing | Median delivery Hz | Worst gap ms | Gaps over 50 ms per moving minute |
| --- | --- | --- | --- | --- | --- |
| Upload | 9/9 | 0/72 | 48.78 | 116.70 | 20.80 |
| Download | 0/9 | 0/72 | 60.14 | 83.50 | 12.86 |
| Both | 1/9 | 0/72 | 47.93 | 97.43 | 65.96 |

The listen host averaged 64.00 Hz rounded in all three. Download variation batched 15,550 client-origin updates versus 805 for upload variation. Upload variation alone reduced the rate even with a stable return path. Separate the upstream sampling and downstream presentation problems when evaluating changes. These runs cannot attribute a specific stutter to a specific packet.

F6 on native clients now shows the largest held gap in completed movement callbacks across remote human-controlled pawns. Each pawn holds a peak for one second, replaced immediately by equal or larger gaps. A stopped, dead or slow update breaks the interval. Both endpoints must be alive and moving at least 100 cm/s horizontally. Gold indicates over 50 ms. A dash means no recent sample. An ongoing outage is visible only after the next qualifying update. The display includes client scheduling time and can include turns. It measures neither packet transit time nor rendered model displacement.

## Local camera comparison | Native 109

The owning client now eases a replay correction over 62 ms. For an uninterrupted correction the remaining fraction after t seconds is max(0,1-t/0.062) squared. A new correction restarts from the combined residual. The 12 cm cap, 40 cm discontinuity check, defeat reset and 100 ms stall reset remain. The owning camera translates locally. No control rotation, normal movement, collision, remote model or server hit rules change.

In unattended full-court tests only, the movement component also advances the previous 23 ms exponential decay using the same frame deltas and correction vectors. The .eye23 trace holds this reference on exactly the same frame IDs as .eye. The pairedEye section in court.json compares the change in camera offset plus replay displacement, excluding discontinuities. Offset counts measure samples where the camera remained more than 5 cm from the normal camera position. A longer dwell above that threshold is possible despite smaller average offsets. The eye23 tap path applies the old camera offset to the same visible opponent, keeping eligibility and cover common.

Listen host, nine remote clients at mixed frame caps. Counts of camera corrections over 10 cm at fixed 40 ms each way fell from 81 to 56, including 47 to 27 at 60 FPS. At 120/144/240 FPS the respective counts changed from 24/4/6 to 20/4/5. With 12 ms variation and requested 1% loss each way counts fell from 58 to 45, including 31 to 18 at 60 FPS. Other caps had unchanged counts and lower summed squared corrections. Mean offsets fell from 0.514 to 0.451 cm fixed and 0.450 to 0.395 cm variable. Offset samples over 5 cm rose 1173 to 1199 and 948 to 981. No predicted target changes in 316 and 298 swings. Delivery passed 81/81 fixed and 0/81 variable. One additional variable run rejected in the single tap harness. A release crossed the follow-up deadline and server-side repetition went through the press handler. The separate recording averaged 49.65 FPS before encoding with 126 repeated frames. Use only as a visual example.

### Separate server process on this PC

Native 109 ran the UE 5.9 editor in dedicated mode with ten packaged clients on 127.0.0.1. Server and nine clients used null RHI, one client rendered offscreen. This uses the matching local project with the compiled game module, separate from the packaged clients. It is not a packaged FractureServer binary. No port forwarding or internet play. Each client cap was 144 Hz. Each run checked 90 movement streams. Client packet emulation supplied all added delay and loss.

| Delay each way | Host Hz / p99 ms | Median movement Hz | Passing streams | Worst gap ms | Frame gaps over 50 ms in movement | Camera jumps over 10 cm before / after |
| --- | --- | --- | --- | --- | --- | --- |
| None | 63.80 / 17.16 | 63.81 | 90/90 | 35.18 | 0 | 0 / 0 |
| 40 ms | 64.11 / 17.13 | 64.04 | 90/90 | 34.86 | 0 | 25 / 23 |
| 28 to 52 ms, 1% loss | 64.05 / 17.16 | 49.05 | 0/90 | 83.51 | 1098 | 47 / 45 |

The no-delay run failed the separate prep check. One of eight confirmations arrived after 7.625 ms before the glove crossed its local windup threshold. All eight were confirmed. Fixed delay passed the complete check. Variable delay and loss failed movement even when no client hosted. This does not measure the developer's Wi-Fi. Editor initialization, scheduling and contention on a shared machine remain confounders.

Run Native/court_load.py against the matching inner executable with --editor pointing at UnrealEditor-Cmd.exe, --render --require-eye --require-hud --require-windup and either --lag 0, --lag 40 or --lag 40 --jitter 12 --loss 1. When the compiled editor project is a separate local review copy, supply --server-project with the path to its Fracture.uproject. Keep network runs sequential.

## Native 110 dedicated tick comparison

One UE 5.9 editor dedicated server and ten or twelve packaged Development clients on the same PC, bound to 127.0.0.1. Each trial used a 31 second drive, one offscreen 1080p D3D11 client, remaining processes on null RHI, muted audio and 144 FPS client caps. Each direction requested 28-52 ms delay and 1% loss. Each row is a separate trial. Run the Native README command with --lag 40 --jitter 12 --loss 1 and the indicated --host-hz. Add --fast-replication for a 160 Hz pawn target. Omit --taps for held input and add --twelve for 6v6.

| Input | Server/pawn targets Hz | Server Hz | Server p99 ms | Scheduled Hz | Delivery Hz | Fresh Hz | Worst delivery p99 ms | Gaps >50 ms/min | Excess % | Received kB/s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5v5 held | 64/100 | 64.23 | 16.99 | 64.16 | 48.84 | 44.29 | 55.61 | 29.85 | 4.62 | 15.46 |
| 5v5 held | 96/100 | 95.71 | 11.74 | 78.92 | 50.43 | 44.75 | 55.60 | 30.99 | 4.53 | 18.35 |
| 5v5 held | 96/160 | 96.40 | 11.70 | 96.28 | 54.64 | 47.30 | 55.20 | 17.10 | 3.26 | 20.68 |
| 5v5 held | 128/160 | 127.64 | 9.14 | 127.67 | 57.71 | 44.84 | 55.54 | 29.13 | 4.44 | 25.16 |
| 5v5 taps | 64/100 | 63.90 | 17.11 | 63.87 | 48.92 | 44.43 | 55.63 | 31.64 | 4.64 | 16.79 |
| 5v5 taps | 96/160 | 95.85 | 11.89 | 95.80 | 54.65 | 47.30 | 55.48 | 16.21 | 3.17 | 21.19 |
| 6v6 held | 64/100 | 63.52 | 17.49 | 63.52 | 48.55 | 44.10 | 55.61 | 30.23 | 4.69 | 17.91 |
| 6v6 held | 96/160 | 94.90 | 12.13 | 94.87 | 54.13 | 47.12 | 55.26 | 17.74 | 3.29 | 24.43 |

Scheduled is median pawn scheduling. Delivery counts callbacks and Fresh counts distinct receiving game frames with new movement, both medians across moving views. Gaps are normalized by moving time. Excess is freshExcess35Pct recomputed from the saved frame and movement timestamps, with median Fresh checked against each original result. Received is the median of per-client median receive rates in decimal kB/s.

All eight trials failed delivery in every moving view. Each requires at least 55 Hz, p99 at most 35 ms and five seconds of motion. Higher server cadence alone did little for long gaps. At 128/160 the median callback rate cleared 55 Hz while fresh frames stayed below 45 Hz. The 96/160 combination reduced long gaps across all three comparisons at 26-36% more received traffic. Keep 64/100 as the default. Check sensitivity to frame cap and fixed delay before interpreting the 96/160 improvement as transferable to another PC or a real connection. No Wi-Fi traffic was needed for the match.

## Native 111 immediate Sweep contacts

An immediate press from a remote player first uses the existing server geometry. On an arc or distance miss the server can check one earlier horizontal position of the opponent. The lookback is 60% of server-measured round trip time capped at 60 ms, disabled below 20 ms. The attacker supplies neither a timestamp nor a target. No new replicated state. The allowance is experimental and can favor a late press against a retreating defender.

The server samples 16 horizontal positions per pawn. It interpolates between samples without extrapolating. Gaps above 40 ms and jumps above 32 cm break continuity. Spawn clears history and sheltered ticks discard it. The sampled position must be within 24 cm of the opponent's live position. Both positions need clear lines from the current attacker. Height, health, shelter, facing, Veil and Dawn use the current server state. A live in-arc hit blocked by cover stays blocked. Drill bots, the local host, buffered actions and automatic repeats retain the original rules.

This addresses a subset of late misses. A target that enters the arc after local input can still be hit by the live test. Review both directions of disagreement, defender escapes and the incentive to tap instead of hold before adopting a final competitive policy. The standalone pillar check does not exercise historical positions.

## Native 113 incoming directions

The latest impact still controls the damage flash, animation and sound. One additional owner-only timestamp and byte retain another bearing and contact type. The byte stores the 16-way sector in its low bits and contact kind in its high bits. The server captures these at impact with no attacker identity or continuous tracking. The HUD draws both arcs relative to the viewer's current yaw. It reserves marker space for each and hides adjacent arcs less than two sectors apart. A distinct bypass takes label priority over a subsequent frontal block. Each arc expires at its own original impact time plus 680 ms, including network delay. Respawn clears both.

This is a bounded display of recent directions. It can merge nearby events and lose intermediate hits before replication. The incoming diagnostic reports missingAdjacentSameTick as a subset of missing when an observed primary has the same victim, timestamp and outcome and is exactly one sector away, including the wrap between sectors 15 and 0. These events remain missing in the totals. The HUD cannot establish how many attackers were present.

### Predicting Silver Veil displacement | native build 131

Only the authority picks the target and direction. A reliable notification to the autonomous proxy carries the horizontal displacement and the recipient's movement timestamp used on the server. The recipient installs the matching movement source at its current elapsed time. Out-of-window notifications do not start new motion. Simulated proxies keep engine replication. Death clears the local source. The server still decides damage, collision, eligibility and capture.

The native motion begins 85 ms after contact to allow the event to arrive. Travel is 160 cm in free space over the next 240 ms. Each move integrates the difference between two samples of the cubic smoothstep curve. This keeps the distance independent of frame subdivision and leaves ordinary steering active. Server contact does not wait for the client. The timing differs from the browser, where displacement starts immediately.

The usual eye comparison excludes discontinuities above 40 cm to omit respawns. That number alone can be misleading in a fight. The separate pushWindows measurement includes them. When checking a jump, compare the eye file before and after replay to the server move rows at the client's move timestamp. The movement error reported for an older acknowledged move and the visible change after replay need not have the same magnitude.

### Replaying displacement | builds 132 and 133

The movement component now sweeps the displacement after ordinary movement, inside the same Unreal movement update. It uses the server's accepted move timestamp, the autonomous client's current timestamp or the individual saved move's timestamp during a replay. Local players and bots without a remote owner accumulate ordinary simulated time. Each interval contributes only the portion of the 160 cm curve within its timestamps. The last two intervals remain available for replay for up to a second. Death, respawn and a change of bot control clear them.

Grounded motion uses the same player spacing and floor slide as ordinary input. Airborne motion uses capsule collision with a surface slide. The forced displacement does not add horizontal speed to the following movement tick. The receiving client cannot request a push through this path.

Build 133 changes the unattended counter drill's center approach. Clients brake on reaching their side of the ring center and correct lateral drift using movement input. The push report also records planarTravelCm, the net change of horizontal capsule position over the sample window. It includes voluntary movement. Missing endpoints produce a null value.

## Build 150 local comparison

Four single 31-second drives on one PC. UE 5.9 editor dedicated mode on loopback, matching Development clients, one 1080p offscreen client capped at 144 FPS and remaining clients on null RHI. Native/court_load.py used --render --require-eye --require-hud --require-windup --host-hz 64. The 5v5 pair used --taps and the 6v6 pair used --twelve with held inputs. Clean used --lag 0. Impaired used --lag 40 --jitter 12 --loss 1. Compare within each pair. The run order was clean 5v5, impaired 6v6, clean 6v6 and impaired 5v5.

| Case | Server Hz | Worst 60 intervals ms | Windows over 1 s | Moving views passing | Median fresh Hz | Worst delivery p99 ms | Camera steps over 10 cm | Rendered game loop FPS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Clean 5v5 | 63.63 | 989.50 | 0/1913 | 90/90 | 63.15 | 28.44 | 0 | 142.86 |
| Impaired 5v5 | 63.50 | 1109.39 | 14/1925 | 0/90 | 44.09 | 55.65 | 47 | 143.66 |
| Clean 6v6 | 63.50 | 976.24 | 0/1925 | 132/132 | 63.49 | 21.21 | 0 | 143.49 |
| Impaired 6v6 | 63.66 | 953.04 | 0/1930 | 0/132 | 44.35 | 55.69 | 54 | 143.94 |

Both clean runs passed. Both impaired runs failed every moving view, even with steady 6v6 server pacing. The 5v5 impaired run also failed server pacing with a single 198.68 ms interval starting 205 ms into the drive. The server log gives no cause. The clean 5v5 slowest 16 intervals still dipped to 57.65 Hz. Rolling counts and camera bounds were recomputed from stored traces where absent in the original report.

All 101 camera steps above 10 cm in the impaired runs also exceeded 10 cm in minimumGivenPrevious. The vertical component of the required offset was under 5 cm in each case. Investigate horizontal prediction divergence and movement arrivals before adjusting camera interpolation. This does not establish a cause for an individual correction. The camera metric excludes replay discontinuities over 40 cm. No Wi-Fi, human players, native dedicated binary, screen presentation timing or hardware-tier certification was involved.

## Ground spacing trials after build 150

In the two impaired build 150 traces, 44 of 47 large camera steps in 5v5 and 52 of 54 in 6v6 followed frames with another replicated capsule under 135 cm away in XY. This includes allies and opponents. Proximity does not establish which actor caused the correction. The following 5v5 trials use the same 40 ms delay per direction, 12 ms variation, 1% loss, 64 Hz editor authority, 144 FPS clients and tap inputs as the prior comparison.

| Run | Eye steps over 10 cm | Ally samples under 105 cm | Fresh Hz | Result |
| --- | ---: | ---: | ---: | --- |
| 150 default | 47 | 73/1114 | 44.09 | Delivery and server pacing failed |
| 150 opponent spacing only | 46 | 391/1109 | 43.99 | Delivery and pacing failed |
| 153 gradual approach | 27 | 100/1078 | 44.03 | Delivery failed |
| 154 gradual approach | 39 | 65/1091 | 44.39 | Delivery failed |
| 154 default | 63 | 105/1139 | unavailable | Invalid replicated impact |

153 used the newly compiled executable with a fresh extraction of 150 assets after two Zen storage failures. 154 used a verified complete package with the identical executable. The last row uses only data recorded before the impact validation exception. The gradual approach was active on all processes in its two trials. It attenuates closing movement near the existing spacing limits without changing retreat input. The two gradual runs showed fewer large camera jumps, but the runs differ in engagement, spacing and damage histories. No improvement to the delivery gate. Keep the experiment isolated to --ease-spacing until a broader comparison demonstrates a benefit without compromising collision or player control.

## Build 155 owner impact consistency

Build 154 default spacing exposed a client impact at timestamp 30.647024 with sector 0 and outcome 0. The authority logged outcome 1 for that same player and time. Five independently replicated properties have been replaced with one owner-only FCourtImpactState using NetSerialize. Both timestamps, primary sector and outcome and retained arc now travel together. Use matching server and client builds. This is a snapshot, so intermediate impacts can still be missed. Added a negative test for a fresh timestamp with zero outcome.

Build 155 Windows archive fc82576cb047331da36411c5dbaaf278c28749840db14695fbac23e4f4713658 verified 44 files. Same impaired 5v5 conditions as above. Both 31-second trials passed the consistency check, and neither passed the movement delivery gate. In the default run, 92 of 98 distinct impacts were primary, two more recovered, four missing with adjacent same-tick events. Gradual spacing had 80 of 85 primary, two recovered, three missing and one adjacent same-tick event among the missing. Two runs cannot rule out other replication failures.

| Spacing | Server Hz | Median fresh Hz | Passing views | Eye steps over 10 cm | Prior gap under 135 cm among those steps | Ally samples under 105 cm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 64.12 | 44.48 | 0/90 | 37 | 37 | 69/1096 |
| Gradual | 64.10 | 44.39 | 0/90 | 30 | 29 | 93/1185 |

Both runs completed all rolling 60-tick windows within a second. The gradual trial had fewer large steps and more close ally samples. Keep standard spacing for play. The experiment is available for offscreen tests only.

## Dedicated input timing trials after build 174

Ten verified build 174 clients, one local UE 5.9 editor authority on loopback with requested 28 to 52 ms delay and 1% loss each way. One rendered offscreen observer, nine null RHI clients, 144 FPS caps. Each trial used a 31-second drive with taps at a 64 Hz server target. Baseline used the original 174 authority. Rebuilt only the editor target for the dedicated burst trial and again for the proximity restriction. The client executable remained unchanged. No normal play override.

The burst experiment holds at most one extra unchanged movement input until the next movement tick or earlier flush. Server sampling can precede that movement tick, so the processed timestamp is an indirect indicator. The delivery and fresh columns use actual callbacks and distinct receiving frames during qualifying movement. Timing includes scheduling. Camera jumps exclude discontinuities over 40 cm.

| Trial | Server Hz | Processed Hz | Median delivery Hz | Median fresh Hz | Worst delivery P99 ms | Gaps over 50 ms per moving minute | Eye steps over 10 cm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 63.98 | 48.78 | 48.57 | 44.00 | 55.63 | 31.66 | 49 |
| Burst | 63.82 | 49.46 | 53.70 | 47.98 | 55.49 | 20.96 | 78 |
| Open lanes only | 63.87 | 49.13 | 50.93 | 45.89 | 55.57 | 27.82 | 33 |

Every trial completed every rolling 60-tick window in one second. All three failed 90 of 90 delivery checks. The first burst trial also failed coverage with two cancellations. It completed 3258 holds across 27228 arrivals, adding 1.66 ms per arrival and 13.87 ms per completed hold with a 34.18 ms peak. Open lanes completed 1285 holds across 27353 arrivals with zero cancellations, adding 0.64 ms per arrival and 13.71 ms per completed hold with a 21.89 ms peak. These times cover movement handling on the server including join time. They do not measure input to display.

The proximity restriction traded away part of the delivery gain. The camera count was lower in that trial, but each setting has only one run and encounters differ. Median steady mesh P99 discrepancy was 0.96, 1.04 and 0.96 cm respectively. Keep normal input processing for play. Neither trial addresses batching on the download leg. Repeat with upload and download variation separated before considering a default change.

## Directional jitter after build 174

Kept the ten build 174 clients and the editor authority containing the proximity restriction. Same taps, frame caps, delay and 1% requested loss each way as above. Used --variation upload or --variation download. Only that direction had 12 ms of variation. The other retained the nominal 40 ms. Tested upload, download, download with --open-burst and upload with --open-burst in that order.

| Variable leg | Hold in open lanes | Server Hz | Median processed Hz | Delivery Hz | Fresh Hz | Worst delivery P99 ms | Batched callbacks | Passing views | Eye steps over 10 cm |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Upload | No | 64.03 | 48.92 | 48.86 | 48.85 | 48.66 | 8 | 0/90 | 50 |
| Download | No | 64.01 | 63.52 | 62.92 | 55.04 | 41.68 | 17122 | 14/90 | 24 |
| Download | Yes | 64.09 | 63.45 | 62.93 | 54.64 | 41.69 | 17530 | 12/90 | 20 |
| Upload | Yes | 64.09 | 49.19 | 50.60 | 50.60 | 48.65 | 0 | 0/90 | 39 |

Every rolling 60-tick window finished within one second. Upload variation reduced the number of server samples with fresh processed movement. Download variation caused multiple callbacks per receiving frame. Open-lane deferral did not resolve either problem. The upload and download trials with deferral both had zero cancellations and added 13.84 and 15.25 ms per completed hold respectively. Keep the override off in play.

Using the previous frame's horizontal positions, large eye shifts occurred in 105 of 74396 intervals with only teammates within 135 cm, 14 of 5820 with both sides, 1 of 4731 with only enemies and 13 of 76543 with neither. One download observer had 3979 unclassified intervals including zero large shifts because the historical eye and proxy spans differed. Pooled teammate exposure had 8.7 times the rate in clear space. Intervals within a run are correlated and these traces do not record proxy height or life status. This is evidence to test following behavior, not a causal estimate. No human or physical network was involved.

## Build 177 frame alignment and move combining

Archive a624a914ab41ebf8a91c822a4ae8ee4da269273094ee38da0acc705b6ba0350e verified 44 staged files. UE 5.9 editor dedicated mode with matching packaged clients. Restored variation in both directions and left movement deferral disabled. Ran --uncombined first, then default combining. All ten clients matched explicit frame IDs in each trial. All 42005 and 39922 eligible eye intervals respectively were classified. Neither run exceeded one second over 60 server intervals. Both failed all 90 views on movement delivery.

| Movement sends | Server Hz | Median callback Hz | Median fresh Hz | Worst delivery P99 ms | Median upload B/s | Eye steps above 10 cm | Of those with nearby ally |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Separate | 63.73 | 48.88 | 44.29 | 55.64 | 8812 | 36 | 30 |
| Combined | 63.91 | 48.55 | 44.18 | 55.68 | 6209 | 42 | 36 |

Upload increased by 42% with separate sends. The fresh-rate difference was 0.12 Hz before rounding the table entries. Keep combining enabled. The proximity finding warrants a controlled test of following a teammate, including stops and direction reversals. These counts do not justify relaxing collision or increasing camera lag.

## Build 178 teammate prediction

Verified 44 staged files from 97d18d12c29e9183f586d08df1c7d5ba3c735e8de9854604f0169080f0322c9c. The optional --follow experiment on offscreen clients advances only the teammate center used in the owner's ground spacing calculation. It caps the lead at 65 ms and 18 cm and subtracts the age of each replayed input. The server receives no flag. Physical collision and camera correction bounds stay fixed.

Run Native/follow.py against both session folders to estimate horizontal position error. In the first prediction run at a 40 ms forward sample, 11418 nearby moving teammate observations were opening. Estimated median error fell from 25.97 to 8.56 cm and P99 from 41.32 to 26.27 cm. The projected position was closer in about 95 percent of opening and crossing observations and 89 percent of closing observations. With forward sample times of 28 and 52 ms, the opening medians were 21.26 to 5.61 cm and 30.69 to 12.70 cm respectively. These are estimates on the shared local clock including samples outside the solver, with no knowledge of when an individual input was processed. No causal conclusion about camera motion follows from this estimate.

All drives used ten build 178 clients and the matching editor authority, 144 FPS caps, one rendered observer, the 31 second taps script and 40 ms delay with 12 ms variation and 1 percent requested loss in each direction. Counts use the previous frame's spacing. The last column normalizes jumps above 10 cm by the number of eligible intervals within 135 cm of at least one teammate.

| Trial in run order | Server Hz | Fresh Hz | Eye above 5 cm | Eye above 10 cm | Near jumps / intervals | Near per 10000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prediction 1 | 64.09 | 44.38 | 79 | 42 | 41/18247 | 22.47 |
| Normal 1 | 64.04 | 44.20 | 170 | 55 | 52/20954 | 24.82 |
| Normal 2 | 64.10 | 44.49 | 89 | 32 | 31/16296 | 19.02 |
| Prediction 2 | 63.75 | 44.05 | 77 | 28 | 27/21771 | 12.40 |

Across the two trials per setting, 68/40018 nearby intervals exceeded 10 cm with prediction and 83/37250 without, or 17.0 versus 22.3 per 10000. All ten client frame ID sequences aligned in all runs. The solver chose a different step in 4809 live movements and 1193 replay movements in the first prediction trial, 5149 live and 1347 replay in the second. These are individual comparisons within an unfolding simulation, including repeated replays.

Every rolling 60-tick window passed. Every trial failed all 90 delivery checks. The second prediction run additionally failed rendered client pacing with a 123.51 ms game frame ending 6.014 seconds into the drive. Its game loop averaged 142.64 Hz and P99 was 7.95 ms. No cause established. The four trials differ in crowding and contact histories. Keep the experimental switch off by default pending more measurements, including lower client frame rates and rapid stops. The camera metric excludes raw displacements above 40 cm. No remote machine, human play or input-to-display measurement was involved.
