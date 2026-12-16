# Basalt playability assessment

Evidence is scripted keyboard play, frame inspection and simulations. No human session has been recorded.

1. **First contact and positioning.** In v0.13 a forward-and-fire run left Tala and Sera on the recap by about five seconds. Vael reached the objective. The new piers initially blocked both outer origins. Entry now faces the point, and fresh screenshots show the ring. All thirty isolated slot, plan and side cases cleared the pier. With allies present, bodies can still obscure aim. Test a staggered support approach.
2. **Composition.** Poke loses disproportionately to Brawl in paired Basalt trials. Compare timing and formation with the same lineup before changing hero damage. See Balance/slice for the measured groups.
3. **Route value.** Vael reached the point in 2.75 seconds directly and 7.48 on the outside stair path. Inspect the shorter staging pocket route. Ask players whether the overhead angle justifies lost control.
4. **Readability.** Bright sky, similar capes and overlapping health bars compete for attention. The two flanks now use a moon arch and gold rays. Check the healer marker, ultimate bearing and shield edge from both teams. Test legibility at 720p and lower saturation.
5. **Motion and sound.** Pose timing, synthetic voices and the review rig still require human evaluation. Inspect Vael guard at each FOV extreme and verify that opponents hear the warning before the ability resolves.

## First human session

Use a private ten-person session. Play both sides with fixed plans and swap positions in the next pair. Save the local replay only with consent. Record role, latency, first confusing death, whether the counter was visible, regroup route, voluntary requeue and reason. Stop if an exit is repeatedly trapped. Treat a request for another game as product evidence separate from bot wins.

## Second preview

After the formation adjustment, 144 Basalt confirmation games averaged 1.64 s to contact, 3.40 s to initial entry, 4.54 s to first elimination and 98.30 s per match. West won 77. Teams with the first elimination won 77 of 143 known cases. Mean revival took 4.45 s, renewed contact 5.52 s and return to the ring 7.44 s after death. Only 6,608 of 7,815 deaths yielded a measured return. Of 859 team breaks, 736 recovered to three on point in a mean 10.85 s with a 21.93 s P90. Study those long waits with human players. The formation result addresses the bot imbalance in item 2 for this sample only.

## Offline package smoke test

The extracted preview 2 archive ran with Chrome networking disabled. Scripted Vael advanced for 3.1 seconds, held primary and tapped E and R. It did not actively steer or reposition after revival. The match ended in 50.35 seconds with a 1–100 HUD defeat. Replay review opened with 253 sampled frames, then Sera started a new match with zeroed scores. Run Tests/roundtrip.py with the extracted HTML path to repeat. This is a flow check and a poor proxy for a human teammate.

## Third preview

The extracted cc25c58 offline build finished 2–100 in 53.37 s using the same minimal Vael inputs. Review opened with 268 frames. A fresh Sera rematch reset the score and trace. The local TLS Worker accepted two Chrome clients on opposing teams, replicated movement and guard, and handled departure and rejoin. Export omitted the ephemeral key. One brief run measured 39 ms P90 acknowledgment delay over loopback.

Straight-ahead capture still shows Tala and Sera on the recap by five seconds. Run node Balance/slice/opening.cjs to compare stopping distances in Brawl versus Poke with twelve paired seeds and both sides. One player holds forward for at most 3.75 s, fires from 1.3 s and never changes aim or casts. The remaining nine use seeded decisions. Counts below are per 24 openings. Contact records a primary connection, including eligible friendly targets.

| Hero | Release forward at | Entered by 5 s | Contact by 5 s | Alive at 5 s | Alive at 8 s |
| --- | --- | ---: | ---: | ---: | ---: |
| Tala | Full advance | 24 | 24 | 0 | 0 |
| Tala | 6 m | 12 | 24 | 24 | 24 |
| Tala | 8 m | 0 | 24 | 24 | 24 |
| Sera | Full advance | 24 | 24 | 0 | 0 |
| Sera | 6 m | 0 | 24 | 24 | 21 |
| Sera | 8 m | 0 | 24 | 24 | 24 |

The stop is measured from point center before braking or displacement. Staying back preserves these openings at the cost of personal capture presence. Test whether players can identify the second line without coaching, then compare a tank-led approach. This probe says nothing about match wins.

Tests/stage.py repeated the 8 m approach in offline Chrome. At 8.02 s Tala had 133 HP and Sera had 90 HP in separate runs. The five-second views show a teammate across Tala’s line of sight and clearer spacing in Sera’s view. After capturing both versions, the stage views and both Blender studies, run python scripts/review.py output/perf3/layered.json output/Basalt-preview3.html --revision cc25c58 to assemble the private comparison.

## Optional post-match feedback

Open [the offline questionnaire](../Playtest/feedback.html) directly in a browser after a completed Basalt Court 5v5 match. Use one private folder per build and round outside the repository. For a first-impression comparison, collect only the first eligible round for each participant. Keep later rounds in separate folders. Count how many people had the opportunity to answer, including those who declined. Do not record names.

1. Allow players to decide whether to continue before discussing balance or suggesting a rematch. Offer the form privately. A player may decline, answer only the first question or add details about enjoyment, their decision, role, first death and return.
2. **Save answers** downloads a small JSON file. The page does not send responses or store them in the browser. Files contain fixed choices and a schema label. They omit timestamps, personal identifiers, invitation links, replays and free text. On shared devices, clear the form and protect previously downloaded files.
3. Collect at most one file per consenting player for this round. Give each file a distinct neutral filename to avoid overwrites. Do not attach a participant list or link answers to replay slots. Small groups and file transfer metadata can still reveal identity. Keep raw files private and out of Git.
4. Run the following from the project root. The first command prints aggregate counts without modifying files. The second runs synthetic checks, including an offline browser download.

~~~powershell
python -B Playtest/aggregate.py "$HOME/FractureReviews/round-01/feedback"
.venv/Scripts/python.exe -B Playtest/test_feedback.py
~~~

The tool reads only JSON files directly in the supplied folder. An empty report or a rejected file produces a nonzero exit. Resolve rejected files before interpreting results. Identical answers from different files count separately and are flagged because unrelated people can make the same choices. The form cannot establish unique participation.

Report the counts and denominators together. **Wants another round** counts yes among all answers, including uncertainty. **Chose another among free decisions** uses only self-reported voluntary continuations and stops. Scheduled rematches, no opportunity, undecided players and skipped answers are separate. **Enjoyment four or five** uses only submitted ratings. A null percentage means no eligible answers. These are self-reports, with no behavioral verification. Keep them separate from match outcomes, input scripts and bot trials.

Look first for disagreement between wanting another round and choosing to continue. Check whether availability or the planned side swap constrained that decision. If players report unclear deaths or difficulty returning, observe those moments in a subsequent consented session before changing balance. Do not infer causes from answer frequencies or generalize a single friends-only session to a larger audience. No human feedback was collected during implementation.

### Native opening spacing

The earlier bots retreated along a runner's path until they hit the objective rim. The revised footwork compares each stride against the approaching opponent's projected path over 0.7 seconds when closing faster than 1.8 m/s within 3.5 m. The desired stationary interval is 2.1 to 2.5 m inside the existing 3.1 m sweep range. Aim, damage values, player collision and objective radius are unchanged.

Fixed-step Development probes used build 21 cooked data with instrumented binaries. Each pair started from the same end, with the same input and simulation step. The 205-frame advance and 320-frame recording cover different durations at each frequency. Compare revisions within a row. Distances are horizontal capsule center separation during live frames. The forward count includes any other living pawn in a 90-degree forward cone closer than 150 cm. It does not measure actual pixel occlusion. Both ends produced the same results for each advance.

| Steps/s | Nearest opponent before / after | Close forward frames before / after | First hit frame before / after |
|---|---|---|---|
| 30 | 84.50 / 199.15 cm | 37 / 0 | 99 / 99 |
| 45 | 84.45 / 173.92 cm | 72 / 0 | 148 / 148 |
| 60 | 136.11 / 179.61 cm | 9 / 0 | 194 / 194 |

The 30 Hz advance ended at 125 HP instead of 203. At 45 Hz both revisions ended down. At 60 Hz the revised player held 47 HP while the original went down. A separate 30 Hz opening fight with guard, rally and repeated sweep ended down on both sides after 224 live frames. Previously Sun survived with 212.75 HP and Moon went down after 224 live frames. The closest opponent changed from 158.98 to 228.15 cm. These few scripted trajectories cannot establish balance or human readability. An experimental target preference based on current facing caused earlier defeats and was removed.

Reproduce with `python -B Native/capture.py $GameFolder --review --measure --advance --hz 45`. Repeat at 30 and 60, then use `--fight` in place of `--advance` at 30. Append `--moon` for the reverse approach.

### Build 22 native defeat recap

The private Windows archive Fracture-Win64-Basalt-014-22.zip has SHA-256 95a91c63a6bb69044ab2ad33cbaa6dd48dc345d342404d43bde2c469cd5147b8. All 44 staged files matched a new extraction. The 320-frame Sun recording included a defeat and 10.67 seconds of stereo audio. The displayed recap showed 14 hits from three opponents in 4.2 seconds, with a 17.8 HP final hit at 2.5 m. The reverse scripted fight matched the timing and distance metrics. The extracted executable also reproduced the revised Sun 30 and 45 Hz advances above. The silent comparison video uses the instrumented baseline and revised probes from before the recap change, frames 74 through 159 at half speed.

A separate 30.99 s ten-seat test used a packaged listen host, nine packaged clients capped at 144 FPS and simulated 40 ms one-way delay. All nine remote clients observed one defeat and one clean reset each. Reports stayed stable while down and showed 9–12 hits from 4–5 opponents over 0.80–11.55 seconds. All 81 views passed the transport budget. Authority rate was 63.996 Hz with 16.47 ms maximum. Median movement delivery was 63.97 Hz and the longest gap across 117,657 intervals was 34.82 ms. Owner logs recorded 181 adjustments above 10 cm after excluding matched wave returns. The largest remaining adjustment was 19.29 cm. No humans participated.

With ±12 ms variation and 1% loss requested each way, all eight observed remote defeats had complete recap data and resets. Both multiplayer runs used null RHI. They test replicated values, while the standalone rendered capture verifies layout. In the impaired run, all 81 movement views and the host pacing check failed. Median movement delivery was 48.39 Hz, with 1,091 intervals over 50 ms and a maximum of 111.06 ms. The host averaged 63.83 Hz but one interval reached 50.44 ms.

### Build 24 native hand

All 44 files in the extracted Fracture-Win64-Basalt-014-24.zip matched staging. SHA-256 was 562b742398540e476c8063322641eaf265faa301d80e1c2f2f43b65b64b09d75. The 320-frame stereo fight loaded the 16-bone hand, reached the point on frame 71, entered range on frame 97 and recorded damage on frame 99. There were 224 live frames. I inspected the rendered hand at Rally and Sweep. The cuff now continues into a sleeve where build 23 exposed a dark end cap. The local comparison shows frames 28 through 134 of builds 22 and 24 at half speed. Close-up character faces and repeated body shapes still need work.

The first mixed rendering test joined ten seats. The rendered player remained stationary because the smoke driver required null RHI. That run failed the motion check and cannot serve as full-court performance evidence.

### Build 29 Dominion and damage direction

The original floor marking is a single translucent plane over the Basalt paving. Its outer rail marks the 515 cm scoring radius. The two rails, twelve diamonds and animated light replace 48 individual white blocks in the review build. The blocks remain available if the material cannot load. This is a local display effect and has no collision. The server sets the objective state using the same player counts as scoring.

The extracted Windows archive matched all 44 staged files. SHA-256 was b69efa212b0c658e6e9e43afaffb4c68799a97efbcb3f4df6253513085e92f5d. A scripted 720p Sun fight with stereo and a separate 1080p Moon approach with F6 enabled reached the objective on frame 71, range on 97 and first damage on 99. Both produced 224 live samples. Inspection found the gold contact marker, red damage bearing, eight health segments and timers readable in selected frames. At a diagonal angle, one side of the red chevron resembled a health bar. The floor lagged the HUD by one frame during the Moon advantage transition. The title turned red on frames 266 through 269 and the floor on frames 267 through 270.

The mixed 1080p 5v5 test passed 81/81 views at 40 ms each way. The server measured 63.97 Hz with a 17.21 ms maximum. The rendered client recorded 143.80 game frames/s and 7.51 ms P99. Across nine clients the logs contained all six objective states and 12 of 16 hit sectors. Every client saw damage and a nonempty objective. Samples are taken every 250 ms and can miss brief transitions.

With 28�52 ms delay and 1% requested loss each way the host held 63.99 Hz and the rendered client recorded 143.97 game frames/s. The HUD sample checks passed but 79/81 remote views missed the movement target. Median delivery was 48.83 Hz with a 97.27 ms maximum gap. Only one client rendered in each test. No one has rated the indicators or played the new build across the internet.

### Build 30 synchronized control display

The Windows review archive Fracture-Win64-Basalt-014-30.zip matched all 44 files on extraction. SHA-256 was 507ab7a9fcfbcec5e59c9801deacc9a1452f79ee186366379f5750eacc3751b0. The capture used 320 frames at 1280 by 720 with stereo audio. The HUD and eastern floor diamond both showed the opposing advantage on frames 266 through 269. This fixed the previous one-frame delay by updating the material when control changes on the authority or when the state replicates. The frame check covers one transition in this standalone camera path. A separate comparison movie puts the build 24 and 30 fights side by side with build 30 audio.

The fixed 40 ms loopback run used a 64 Hz listen host and nine clients capped at 144 FPS. All 81 movement streams passed. The host averaged 63.99 Hz with 16.17 ms P99. The sole rendered client recorded 143.94 game frames/s with 7.50 ms P99. Across nine owners 227 replay adjustments exceeded 10 cm. The eye traces had 40 shifts above that threshold, including a 26.52 cm maximum. The rendered client had none above 10 cm. All nine clients recorded objective changes, damage bearings and cleared state at full health where observed.

With 28�52 ms simulated delay and 1% requested loss both ways all nine remote clients observed all six objective states. The host averaged 63.99 Hz with 16.30 ms P99. The rendered client recorded 143.98 game frames/s with 7.52 ms P99. Only three of 81 remote movement streams met the budget. Median delivery was 49.06 Hz with 945 gaps above 50 ms and a 90.42 ms maximum. The timing failure remains open.

### Build 32 Dawn visibility and mitigation

Two fresh extractions of Fracture-Win64-Basalt-014-32.zip matched all 44 staged files. SHA-256 was 434173ebc7089224d4ac952288d960d0c2c0767c84ac1c2bda1605bfc52674b6. Two standalone sequences used a full charge granted by the capture fixture. The player used the mapped input in one fight and a visible opponent activated Dawn in the other. Both recordings contain 320 frames at 30 FPS with game audio. In the local case the warning lasted 15 frames and the active phase lasted 120. Thirteen protected hits dealt 21.45 each against a normal 39. The opposing field gave the player no protection.

The first version obscured the center of the view. Build 32 attenuates the effect near the reticle and uses thinner bands. The opponent and reticle remained visible in sampled warning and active frames. The two recordings start the ability at different times and show separate fights. Human readability and the appearance of multiple overlapping fields still need review.

In a 48-second 5v5 loopback test all nine remote players earned and used Dawn. The listen host averaged 63.99 Hz with 16.29 ms P99. One client rendered offscreen at 143.98 game frames/s with 7.53 ms P99. The other peers used null RHI. Up to nine fields overlapped. With fixed 40 ms each way all 81 movement streams passed and the longest gap was 34.97 ms. The rendered owner had one camera adjustment above 10 cm.

With variable 28-52 ms delay and 1% requested loss each way, all nine remote players cast again and up to ten fields overlapped. Server timing was 64.00 Hz with 16.36 ms P99 and 16.90 ms maximum. The rendered client recorded 143.94 game frames/s with 7.51 ms P99 and six camera adjustments above 10 cm. Only 3 of 81 streams passed. Median fresh input processing was 48.77 Hz and median movement delivery was 48.83 Hz. Across all views 1,522 gaps exceeded 50 ms with a maximum of 97.23 ms. This run failed the movement regression check.

### Build 36 Vael surface review

The 315733128 byte Windows Development archive Fracture-Win64-Basalt-014-36.zip had SHA-256 06b3883ade871fe90be0b012fec1189dace5daf74ce1311fa9d823c00a59f028. All 44 staged files matched after extraction. Build 35's eye highlights appeared almost white and some warm white hair picked up the metallic finish. The revision fades the eye accent with distance, narrows it near the lids and separates pale hair from gold.

Inspected the Sun approach, close fight and profile in a 320-frame 720p recording with stereo audio. The synchronized score and floor check passed on frames 266 through 269. A second capture from Moon at 1080p showed the face in shadow. Both sides loaded five allied and five rival materials. Both reached the point on frame 71 and took damage on frame 99. The comparison video places builds 30 and 36 side by side with build 36 audio. The new amber eyes remain visible at close range. The shoulder highlights still wash out in bright light and all ten characters share the same model and motion set. These observations are from individual frames. Temporal stability and human readability remain open.

A 31-second fixed 40 ms each-way loopback test passed all 81 movement streams. The listen host averaged 63.995 Hz with 16.19 ms P99. One remote client rendered offscreen at 1080p with 143.97 game frames/s and 7.48 ms P99. The remaining processes used null RHI. The longest moving gap was 34.91 ms. This test does not cover variable-delay delivery. The atlas guard added after cooking generated identical shader code for all six custom expressions on the packaged texture in a mocked material graph test.

### Build 38 expressions and motion

All 44 files matched extraction of Fracture-Win64-Basalt-014-38.zip. SHA-256 was bafd7829029011c2d1394f4699d302e24e988647118a900c730ee3a9e54c76db.

The first pass in build 37 moved the eyelids and head, but several impacts resembled a grin and the squad ran in step. Build 38 reduces jaw opening, lowers the mouth corners and staggers idle, stride and blink cycles. In the Sun recording at 30 FPS, the opponents approached with different legs forward on frame 95. The jaw was less open during contact on frame 106. The character still has a painted face and the same silhouette in every slot. Human review of foot sliding, facial deformation and impact readability is outstanding.

The final capture check found 2,115 evaluated poses, including 28 samples near blink closure, 102 impact samples, 1,132 open samples and 323 partial transition weights after ignoring the first 30 samples for startup. These categories can overlap and count samples across all evaluating pawns. They do not count visible blinks or hits. The stereo fight lasted 320 frames. Objective entry at frame 71, first damage at frame 99 and the Moon control transition on frames 266 through 269 matched build 36.

A 48-second scripted 5v5 loopback test with fixed 40 ms delay each way passed all 81 movement checks. The host averaged 63.995 Hz with 16.21 ms P99. One client rendered at 1080p offscreen with 143.98 game frames/s, 7.47 ms P99 and 7.73 ms maximum. The remaining processes used null RHI. All nine remote players cast Dawn and up to seven fields overlapped. The longest moving delivery gap was 34.88 ms. These results do not resolve previous variable-delay failures.

### Build 39 native camera and pointer controls

All 44 files matched the extraction of Fracture-Win64-Basalt-014-39.zip with SHA-256 6a4a59f80e91520ed1344fb52318b514de37c15bd9a5f8fb0070db5c7f8c6f0f. Six independent native suites and 41 Python checks passed.

The offscreen controls run passed all five checkpoints. The offline panel was visible at launch, settings changed, gameplay resumed, Escape reopened the panel and Home restored the defaults. Capture and locking remained disabled in the unattended process. Physical focus changes, mouse release and saved preferences still need desktop verification. The 720p image showed vertically streaked sky above the eclipse.

A separate 320-frame stereo fight retained the frame 71 objective entry, frame 99 damage and frames 266 through 269 floor transition. It produced 2,115 facial samples, including 28 blink and 102 impact samples.

### Build 40 Basalt sky and 5v5 pacing

All 44 files matched the extraction of Fracture-Win64-Basalt-014-40.zip. SHA-256 was c308f1b73b0294a0298b50360f637b6c58ee2ed54991a456c7e58821f6abb668. The five offscreen controls checkpoints passed again. At 720p, the new star field replaced the stretched columns above the eclipse both on the panel and during play. The upper sky still has a fairly regular pattern. The check covers the starting view.

A 48-second 5v5 listen session with fixed 40 ms delay each way passed 81/81 movement checks. Nine clients used Dawn and eight fields overlapped. The server averaged 63.94 Hz, reached 16.22 ms P99 and peaked at 17.13 ms. The slowest 16 consecutive intervals took 252.25 ms (63.43 Hz). The one rendered client at 1080p offscreen averaged 143.56 game frames/s with 7.59 ms P99 and 8.84 ms maximum. Its slowest 36 intervals took 253.84 ms (141.82 FPS). The worst stream P99 gap was 21.28 ms. The longest individual gap was 35.25 ms. Five steady model steps deviated by over 5 cm. All ten processes ran on one workstation. No real presentation or human testing was involved.

The 320-frame stereo fight on build 40 reproduced build 39's facial sample counts, objective entry, first damage and scoring transition. These fixed-step frames are for visual review only.

For comparison, reanalysis of the saved build 34 variable delay trace with engine smoothing found a slowest 16 server intervals of 251.00 ms and a slowest rendered 36 client intervals of 251.01 ms. Despite that regular cadence, 0/72 remote-origin streams passed. Their median was 48.82 Hz and longest gap was 104.19 ms. This historical trace used requested 1 percent loss and 28 to 52 ms delay per direction.

### Build 41 remote movement comparison

All 44 files matched extraction of Fracture-Win64-Basalt-014-41.zip. SHA-256 was e8040390e0a81320a6d0b1daa891a9e4c9a3f7de59ff4fae349b11a91d08a54a. Six C++ suites and 43 Python tests passed.

Two 31-second 5v5 sessions swapped the small correction filter between balanced sets of observers. Each group measured 32 remote-origin streams in the same session. The host targeted 64 Hz and clients targeted 144 FPS. Simulated delay was 28 to 52 ms with 1 percent requested loss each way. Each cell below gives the median stream P99 in cm for steady horizontal motion. Step error compares the model's movement with the previous capsule velocity. Step change compares it with the model's own previous step adjusted for frame time. Separation measures horizontal distance between model and capsule.

| Session | Filter | Step error | Step change | Separation |
|---|---|---:|---:|---:|
| First | Engine | 1.60 | 1.29 | 8.70 |
| First | Catchup | 1.29 | 0.71 | 8.34 |
| Swapped | Engine | 1.11 | 1.21 | 7.52 |
| Swapped | Catchup | 0.92 | 0.60 | 8.17 |

Both sessions failed all 72 remote-origin delivery checks. Median rates were 48.42 and 49.38 Hz. In the first, eight clients had frames of 47 to 222 ms ending near 4.78 seconds. The rendered client peaked at 128.94 ms. The cause is unknown. As a secondary check, over seconds 6 to 30 of that trace, step change measured 1.25 vs 0.63 cm and separation measured 7.49 vs 8.18 cm. This retrospective interval does not replace full-run results. The swapped session had no client frame over 25 ms, a 64.00 Hz host and an 83.36 ms longest remote gap.

A third session with fixed 40 ms each way, no requested loss and all nine clients using catchup passed all 81 movement checks. Server mean was 64.00 Hz, P99 16.29 ms, maximum 16.58 ms. The rendered client averaged 143.99 game frames/s, P99 7.58 ms and maximum 8.03 ms. Eight of 206,012 steady steps exceeded 5 cm error. Keep the change experimental. It reduced measured changes in step speed but increased typical high-end separation in the run without stalls. It cannot repair missing movement updates.

### Build 42 native twelve-player load baseline

All 44 files matched extraction of Fracture-Win64-Basalt-014-42.zip. SHA-256 was 3498dbc4ed5dd59215d120a270643f147f6519a330935ef2d515149183adfe4f. The listen host and eleven remote players filled six seats per side. One remote client rendered at 1080p with D3D11. The remaining eleven processes used null RHI. Requested latency was 40 ms per direction with no added jitter or loss. This test simulates combat on loopback using mapped actions in unattended clients.

In 48 seconds the 64.00 Hz host reached 16.29 ms P99 and 16.72 ms maximum. The rendered client averaged 143.99 FPS, 7.59 ms P99 and 7.83 ms maximum. The host's movement passed in all eleven views. All 110 remote-origin streams failed. Their median delivery was 36.85 Hz. The median fresh server input rate was 36.46 Hz. Each remote cast Dawn and nine fields overlapped. The median of client median receive and send counters was 16,452 and 4,940 bytes/s respectively.

Replaying authority samples, all 12 reached the point, median 5.63 seconds, and took damage, median 9.50 seconds from start. All nine defeats led to observed respawns, median 5.00 seconds, and another point entry, median 16.25 seconds from defeat. Seven subsequent lives showed damage received, median 11.25 seconds from defeat. Two ended the trace without a further recorded hit. These figures include scripted strafing, pauses in forward movement and sampling uncertainty near 250 ms.

### Build 43 client movement cadence at twelve players

All 44 files matched extraction of Fracture-Win64-Basalt-014-43.zip. SHA-256 was 64c57809c48a7af796272b8f182786dad53765d2f36c6ffc908c699ccc8ae30a. Compared with build 42, the project now uses the normal movement send interval through twelve players. Low-bandwidth and stationary throttles remain intact. Both 48-second 6v6 sessions used one listen host and eleven remote clients, one rendering at 1080p. Each direction used 40 ms simulated delay with no requested loss or jitter.

| Metric | First run | Repeat |
|---|---:|---:|
| Server mean Hz | 63.70 | 63.98 |
| Server P99 / worst ms | 18.06 / 33.54 | 16.51 / 24.87 |
| Rendered game frames/s | 141.84 | 143.89 |
| Client P99 / worst ms | 9.23 / 89.82 | 7.65 / 12.02 |
| Median remote delivery Hz | 62.96 | 63.85 |
| Remote worst P99 / longest gap ms | 34.77 / 105.26 | 21.10 / 48.90 |
| Delivery passes including host | 121/121 | 121/121 |
| Median receive / send bytes/s | 19627 / 6212 | 19973 / 6199 |
| Overall | Failed client pacing | Passed |

The first run had two rendered client frames above 50 ms. The repeat had none. The repeat included 415 sampled Sweep timestamps across twelve players during the first 29 seconds, eleven client Dawn casts over the full session and up to eleven simultaneous fields. All players entered the point, median 5.38 seconds, and took damage, median 9.25 seconds. All eleven defeats led to observed respawns, median 4.75 seconds, and point returns, median 15.00 seconds from defeat. Ten subsequent lives showed new damage received, median 9.38 seconds from defeat. One had no further hit before recording ended. These measurements depend on the test's movement pattern and 250 ms sampling. They do not establish reaction time, human experience or variable-delay performance.

A default 5v5 regression on the same build with the same emulation passed 81/81 movement checks. Median remote delivery was 63.98 Hz. The longest remote gap was 34.85 ms. The host averaged 64.00 Hz, P99 16.32 ms, maximum 16.81 ms. The rendered client averaged 143.99 game frames/s, P99 7.53 ms and maximum 8.01 ms. All nine clients cast Dawn. Ten players had a median opening point entry of 5.50 seconds and first damage received of 9.25 seconds. All nine defeats were followed by a sampled respawn, point entry and new damage received. Median intervals from defeat were 4.75, 16.00 and 14.50 seconds respectively.

### Build 44 native round results

All 44 files matched extraction of Fracture-Win64-Basalt-014-44.zip. SHA-256 was b0786dcff8f72a9fda39476068b43bf20e3a95be96f713d5fb31fe55eab64df9. All 46 Python checks passed. Two standalone Development runs played to 100 points using the scripted opening, followed by an idle player and nine active bots. From Sun at 720p the scores were 21.658 to 100. From Moon at 1080p the scores were 100 to 27.583. Both player records showed 5.167 seconds on point, 146.25 damage, zero final blows and one defeat.

Both results stayed stable for 360 paused HUD frames. An internal Enter press reset all ten pawns with collision, full health, no charge and cleared stats at their home end. Thirty frames later the local charge was 3. Capture and locking were disabled throughout these offscreen checks. The 720p defeat overlay showed the right team and scores. The view behind it was mostly a pillar at the first wave return. Check spawn facing. Online result replication, desktop pointer behavior and voluntary replay interest remain unverified.

### Build 45 native return and network result

All 44 files matched extraction of Fracture-Win64-Basalt-014-45.zip. SHA-256 was 932e92fcb03c042df15f2559580ea7e188a15db305ef8966693cdef3e1c16984. Six native suites and 48 Python checks passed.

In separate 720p standalone runs on Sun and Moon, the first return from defeat traveled 530.13 cm straight ahead over 38 fixed 30 Hz steps, with less than 0.01 cm measured sideways. The camera yaw did not change. The Sun image showed the open floor and a partial view of the objective alongside the pillar. The scripted player continued toward center after the straight segment. Sun lost 67.284 to 100 in the first run, Moon lost 42.308 to 100 in the second. The Moon result panel displayed 47.7 seconds on point, 1436 damage, two final blows and ten defeats. Both result holds and replay resets passed. These actions are synthetic. A human still needs to judge the first turn out of spawn.

A separate loopback run used a packaged Sun listen host, one Moon client and eight bots. Only the Moon client received movement input. Both processes used null RHI. Moon reached 100 against 73.966 on the server at 98.253 seconds. Across 40 samples each, the server and Moon client agreed on 8.251 seconds on point, 144.5 damage, one final blow and one defeat for the remote player. The server also logged 40 Sun records. No Sun result appeared in the client samples. The next round was observed after 10.001 seconds with clear scores and both players still connected. This verifies sampled replicated state. The online panel appearance and late joins during intermission remain untested.

The 48-second 5v5 listen-host run with 40 ms each way passed all 81 movement checks. Mean server cadence was 64.00 Hz with 16.37 ms P99 and 16.72 ms maximum. The 1080p offscreen client averaged 143.99 game frames/s, 7.58 ms P99 and 8.25 ms maximum. The longest remote gap was 34.88 ms. All six observed defeats led to respawns, median 4.50 seconds. Four reached the point again and three took damage again. Two players who returned at 14.25 seconds continued into the outer lane for the rest of the test. The movement sequence repeats forward and side steps without turning. Do not infer that human players will recover at the same rate. The separate 320-frame Sun recording retained frame 71 point entry, frame 99 damage and the floor transition on frames 266 to 269.

### Build 48 native objective compass

All 44 files matched extraction of Fracture-Win64-Basalt-014-48.zip. SHA-256 was b5baf1136ae779a7e5760db63a4e7f3caeb40bf0592620d4200c78b25d9a8652. All six native suites and 50 Python checks passed. Build 46 prompted a change to the corner selection after 118 failed floor starts in the first simulation. Build 47 used controller yaw and showed an upright arrow one frame too soon during the scripted turn. Build 48 reads camera yaw. At 720p on Sun and 1080p on Moon, the shape check saw a forward cue at the return and a rightward cue after 530.13 cm of forward travel. The 720p view showed 16 m at the return and 12 m after the straight segment.

Both offline matches finished at the score limit and both resets passed. Sun lost 74.233 to 100 and Moon lost 51.034 to 100. The scripted player followed the same direction function as the HUD after the initial straight return. Across both runs, 16 of 18 respawns reached the point, with a median of 93.5 frames (3.12 seconds) among completed returns. The last return in each game was interrupted by the score limit after 0.47 and 3.03 seconds. Reanalysis of build 45 with direct center steering found 17 of 19, median 119 frames (3.97 seconds). Combat and round lengths differed. This comparison cannot establish a human navigation benefit.

The 48-second 5v5 run on loopback with 40 ms each way and no requested jitter or loss passed all 81 movement checks. Median remote delivery was 63.97 Hz, worst stream P99 gap 21.06 ms and longest gap 41.44 ms. The host averaged 63.97 Hz with 16.46 ms P99 and 23.73 ms maximum. Its slowest 16 ticks ran at 59.84 Hz. The 1080p rendered client averaged 143.84 game frames/s with 7.61 ms P99 and 31.28 ms maximum. Its slowest 36 frames ran at 128.31 FPS.

Two host intervals over 20 ms began at 11.940 and 11.980 seconds. Three clients had frames over 30 ms beginning at 11.968 to 11.969 seconds by the same machine clock, including the rendered client. The other two clients with long frames used null RHI. These traces do not identify the cause of the slowdown. The measured rates exclude display presentation and real internet paths.

The separate fixed-step 320-frame recording checked 2,115 evaluated poses, stereo cues and the floor response on frames 266 to 269. First point entry and damage still occurred on frames 71 and 99 respectively.

### Build 48 mixed frame rates and movement batching

Four local packaged 5v5 listen runs used 40 ms delay each way and one offscreen 1080p rendered client. The first used nine clients capped at 60 FPS. All 81 delivery checks passed. Across 72 remote-origin streams the median rate was 60.00 callbacks per second but only 56.07 distinct receiving frames per second. The host streams measured 63.99 and 60.00 respectively. The rendered game thread averaged 60.00 FPS with P99 16.97 ms.

The next three runs used two clients per cap at 60, 120, 144 and 240 FPS plus a rendered 144 FPS client. Each game loop matched its requested cap to one decimal place. The variable runs requested +/-12 ms variance and 1% loss each way. The 96 Hz trial also enabled the 160 Hz pawn scheduling override. These are single observations with different random network draws. Fresh delivery was recomputed from retained callback and frame timestamps for the first two fixed runs.

| Host / delay | Host Hz / P99 ms | Render FPS / P99 ms | Remote passed | Median callbacks / fresh Hz | Worst fresh P99 ms | Median client receive B/s |
|---|---|---|---|---|---|---|
| 64 fixed | 64.00 / 16.35 | 143.99 / 7.52 | 72/72 | 60.35 / 59.93 | 35.03 | 16948 |
| 64 variable | 64.00 / 16.39 | 143.99 / 7.52 | 0/72 | 48.47 / 42.60 | 66.78 | 15752 |
| 96 variable | 95.99 / 11.05 | 143.98 / 7.54 | 0/72 | 53.27 / 45.00 | 66.68 | 20735 |

The original checks use raw callbacks. Host-origin streams passed 9/9, 1/9 and 9/9 respectively. The faster trial saw 1205 remote gaps above 50 ms compared with 1901 at 64 Hz under variation. Median reported inbound traffic rose 32% for about 6% higher fresh cadence. Retain 64 Hz and standard scheduling. A game-thread frame without a new callback can still display interpolated motion. Internet routes, display timing and perceived responsiveness remain unverified.

### Build 49 bounded visual corrections

Windows Development archive Fracture-Win64-Basalt-014-49.zip, 315750375 bytes. SHA-256 6c370e11796391bc0f859da34f6e1c68731e735468ccc6bb8f25663ae56c8741. The verified extraction contained 44 staged files.

Two local 5v5 runs used 40 ms requested lag per direction, +/-12 ms variation and 1% loss. Mixed observer caps were 60, 120, 144 and 240 FPS. Each row below combines four observers and 32 remote streams. Distances are medians of stream P99 values on steady motion segments. Large steps count deviations above 5 cm from velocity-based displacement.

| Split / filter | Frames | Mesh cm | Step change cm | Offset cm | Large steps |
|---|---|---|---|---|---|
| First / standard | 96254 | 1.455 | 1.539 | 8.048 | 26 |
| First / bounded | 95201 | 1.257 | 0.907 | 8.553 | 16 |
| Second / standard | 90660 | 1.355 | 1.468 | 7.983 | 22 |
| Second / bounded | 91204 | 1.208 | 0.968 | 8.564 | 17 |

Pairing the seven common movers seen by each same-cap pair gave 56 comparisons across both runs. The filtered observer had lower P99 step change in 56, lower P99 mesh error in 46 and lower P99 offset in 13. Independent packet draws and frame timing can make differences between clients exceed the filter's 0.5 cm cap on its own local contribution. Both trials held 63.98 Hz authority. Median fresh delivery from other clients was 42.81 and 42.89 Hz. Raw movement checks failed for 80/81 and 81/81 streams. These results do not establish hit registration or perceived visual quality.

At fixed 40 ms each way with the filter on all nine clients, all 81 raw delivery checks passed. Authority 64.00 Hz, P99 16.34 ms. Rendered client 143.99 FPS, game-thread P99 7.56 ms. Remote median P99 step change 0.593 cm and offset 4.757 cm. The separate build 48 standard run measured 0.845 cm and 4.420 cm respectively. Retain the filter as an experiment pending player review.

### Build 50 rendered full-court capture

Fracture-Win64-Basalt-014-50.zip, 315752380 bytes, SHA-256 0bb22272324427dffa91c905942c186a4f05d02ef26d6290aa96ca16519173f9, 44 files verified. Build 49's initial PNG capture averaged just 9.54 FPS by file timestamps, with visible debug lines and severe stalls. Build 50 uses a separate local raw-frame recording mode. The first run reached 59.95 Hz. Its debug overlay and unnecessary repeated frames prompted changes to the Python recorder.

The second capture used ten scripted players, mixed caps, the bounded correction filter and requested 40 ms delay, +/-12 ms variation and 1% loss each way. The 720p offscreen Moon client recorded 731 frames in 12.210 seconds at 59.79 Hz. The longest interval was 33.64 ms. The silent MP4 contains 734 frames at 60 FPS, including ten repeats and seven skipped source frames. Its duration is 12.233 seconds. This run is excluded from performance judgments. Twelve sampled images show the approach and close engagement. In both runs nearby teammates could occlude the reticle and obscure opponents. Group movement and ally visibility require further work. No player acceptance was collected.

### Build 51 friendly sightlines

Fracture-Win64-Basalt-014-51.zip, 315771627 bytes, SHA-256 a246a22e0e2f0751b5a8da753d935033ad70f5ebde8eff5400778e955bf1efec. Verified 44 files. The asset pipeline derives the mask from M_Ally. The rival material and server gameplay remain unchanged.

In the controlled Sun 720p comparison the fractions of center pixels changed were 91.27% for a nearby ally, 0% for a distant ally and 0% for a nearby rival alone. Moon 1080p measured 90.97%, 0.056% and 0%. Visual inspection confirmed the red rival was visible through the center of the close friendly silhouette. The outer cloak and shoulders remained visible. Stippling at the transition and parts of several bodies near each other can still look busy.

One local mixed 5v5 with 40 ms fixed lag each way passed 81/81 delivery checks using standard smoothing. The server averaged 63.98 Hz with P99 16.31 ms. The 1080p offscreen client averaged 143.91 FPS with game-thread P99 7.54 ms. This is a single workstation result.

A separate silent 720p mixed 5v5 recording used +/-12 ms jitter and 1% loss each way. It shows the approach, overlapping allies and the first defeat. The source averaged 59.79 Hz with one 37.29 ms gap. Re-encoding the same 716 source frames with a one-frame tolerance reduced 23 repeats and 21 skips to two repeats and zero skips. Verified 718 decoded frames in Basalt-Sightlines-51.mp4. The visual run is excluded from timing judgments. The delivery problem under variable latency and human readability remain open.

### Build 54 Niagara Close Sweep

Fracture-Win64-Basalt-014-54.zip, 315793687 bytes. SHA-256 61f15f2b0c3c945e1192d356bcd9a07a817c0218f5048deed5565b84de0f6951. Verified extraction of 44 staged files. The editor and Development game compiled with installed UE 5.9. The isolated review generated and saved both materials and both lightweight Niagara systems. The finishing pipeline now includes the generator. A fresh end-to-end rebuild from the original art inputs remains untested for this change.

Build 52 triggered the two systems but produced no visible arcs in the recorded fight. A Niagara dynamic material channel driving a lifetime curve made them visible in build 53. The new pixel check rejected 52 and passed 53 and 54. To reduce glare at center, build 54 lowers the camera-relative sprite by 4.5 cm. Relative to 52 in the same fixed 720p fight, peak pixels brightened by over 45 in any channel within 25 pixels of center dropped from 512 to one among the sampled sweep frames. This comparison includes other scene variation. It is specific to these settings.

The 320-frame Sun recording Basalt-native-54.mp4 includes stereo sound, one cyan miss and six gold contacts. Logged visual triggers matched seven local sweep cues and six local hit cues. The facial pose check sampled 2115 joints, and the HUD and seal switched on frames 266-269. Manual frame inspection confirmed the trail runs right to left below the reticle. The subjective impact remains untested.

A separate mixed 5v5 listen run at 40 ms fixed delay per direction passed 81/81 movement checks. Server 63.99 Hz, P99 16.41 ms. Offscreen 1080p client 143.94 FPS, P99 7.59 ms. The rendered client logged 37 arc triggers including six contacts. All 36 distinct nonnegative swing timestamps from the authority's quarter-second samples were present within 1 ms. One later trigger was beyond the sampled list. The age at activation on the client's estimated server clock ranged from 35.22 to 41.79 ms with median 38.19 ms. Clock estimation, input travel and display presentation limit interpretation. The effect is first person only. Third-person readability, variable-delay responsiveness and human validation remain open.

### Build 57 observer sweep cues

Fracture-Win64-Basalt-014-57.zip, 315809781 bytes, SHA-256 380622b57517ba112ea0fa2f00cf514f8dbe6b57c9e09353402e576d964c2654. Verified 44 files. Build 55 was invalid despite a successful Unreal cook because a shader used a reserved word. Replaying the cook output against the new package check rejected 55 and accepted 54. Corrected materials compiled in 56. Build 57 fades the effect as it crosses the reticle.

Compared with the 54 baseline, the downsampled frame 102 had 158 strongly changed red or cyan pixels within 13 pixels of screen center in 56 and zero in 57. Both team fixtures confirmed that only the two 370 cm subjects triggered visible rings. The 120 cm ally had no ring but showed a distracting gap through the head. The 320-frame fight passed the stereo, face, seal and first-person sweep checks. It logged 9 ally and 40 rival triggers. Triggers can occur outside the camera view.

Mixed 5v5 fixed 40 ms each direction passed all 81 movement checks. Server 64.00 Hz, P99 16.35 ms. Offscreen 1080p client 143.95 FPS, P99 7.58 ms, with 23 ally and 92 rival triggers. No player evaluation or variable-delay verdict from this run.

### Build 58 close ally fade and 6v6 load

Fracture-Win64-Basalt-014-58.zip, 315809826 bytes, SHA-256 1a802536f4451b5d8ec9b83f4e0be0d5339823ac5cd1e3938cd23b9e4bb8bfc8. Archive extraction verified 44 files. The previous mask produced an abrupt hole through the head and shoulders of a nearby teammate. The broader gradient keeps the inner reticle clear while blending the outer body. Stippling is still visible and the nearest teammate is very faint. The two signal fixtures passed. The close ally comparison changed 89.82% of the Sun 720p center and 90.24% of the Moon 1080p center. The distant ally changed less than 0.07% in each, and the rival alone remained unchanged.

The 5v5 network recording used scripted mixed frame caps, requested 40 ms delay with +/-12 ms variation and 1% loss per direction. Basalt-network-58.mp4 decoded to 717 frames over 11.95 seconds at 720p with zero encoder skips or repeats. Inspection showed opponents visible through a teammate during the opening fight. The silent video has no timing verdict.

A separate twelve-player 31 second listen test used fixed 40 ms lag per direction with one 1080p offscreen client. The 463 recorded sweeps and seven defeat recaps occurred during a round with score progress. All 121 movement checks passed. Server 63.90 Hz, P99 16.57 ms, maximum 24.50 ms, slowest 16 ticks 59.80 Hz. Client 143.51 FPS, P99 7.70 ms, maximum 23.37 ms, slowest 36 frames 128.27 FPS. The worst remote gap was 48.72 ms and worst remote P99 was 23.27 ms. This machine did not sustain 60 Hz and 144 FPS in every short window. Human response and real network routes remain untested.

The separate 720p Sun fight passed first-person sweep, stereo, face and objective checks, with nine ally and forty rival cues. The initial FFmpeg export returned success after a PNG decoder error and contained 319 of 320 frames. The revised encoder uses a single thread for PNG decoding and fails on decoding errors. The final count check rejected the first clip and verified all 320 frames of Basalt-Vael-58.mp4 after re-encoding the retained source frames. The two-channel audio track runs 10.666 seconds. The same check verified the 717-frame network recording.

### Build 59 - first-person sweep preparation

Verified 44 files in the extracted Windows Development archive, SHA256 cb2e6eb7c8ef016fdabdfe257922b4e3f9b4d515859a6847c26f7dfa52fb50eb. All six native suites and 61 Python judge tests passed. Local windup, suppression during cooldown, confirmed blending and unconfirmed recovery were exercised at 30, 60, 144 and 240 FPS.

Two 31 second packaged listen 5v5 runs used paired 60/120/144/240 FPS clients and a 144 FPS offscreen rendered observer. All ten players were scripted on one PC. The figures below measure game-thread updates from mapped input, with 40 ms of simulated delay per direction.

| Added conditions | Host Hz | Host P99 ms | Observer FPS | Completed eligible presses | Wrist median / max ms | New swing median ms | Movement checks passed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed | 63.996 | 16.33 | 143.97 | 8 | 7.04 / 7.24 | 90.62 | 81/81 |
| +/-12 ms and 1 percent loss each way | 63.998 | 16.38 | 143.98 | 6 | 7.24 / 7.38 | 118.55 | 1/81 |

All sampled presses crossed the local 2.5 mm threshold before a newer swing arrived. The variable run failed the movement gate. All 72 remote-origin streams failed with median delivery 48.97 Hz and longest gap 100.07 ms. Only one of nine host-origin streams passed. The fixed run had a longest remote gap of 35.20 ms. The sample is small, excludes hardware and display latency, and cannot establish player preference or exact input-to-hit time. No human signoff.

### Build 59 - localizing remote motion gaps

The same packaged mixed FPS test kept 40 ms base latency each way. Variable legs added +/-12 ms. All variable trials requested 1 percent loss in both directions, including the leg with fixed delay. Each row represents one 31 second match. The first two rows reuse the windup runs above. The new concurrent gap metric was calculated from the original traces for the first four rows and emitted by court_load.py in the final run. All 62 Python judge tests passed.

| Variation | Host Hz | Fresh server moves Hz | Received Hz | Client upload B/s | Remote gaps >50 ms | Same origin | Same observer | Neither |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed, no loss | 64.00 | 60.80 | 60.88 | 6252 | 0 | - | - | - |
| Both | 64.00 | 49.08 | 48.97 | 6237 | 1833 | 21.32% | 24.74% | 6.53% |
| Both, separate moves | 63.89 | 49.56 | 49.36 | 8801 | 1746 | 21.19% | 26.40% | 7.49% |
| Upload | 63.99 | 48.99 | 48.78 | 6379 | 599 | 27.88% | 8.12% | 1.39% |
| Download | 63.97 | 59.89 | 59.37 | 6232 | 350 | 7.05% | 28.92% | 1.42% |

Rates for fresh server moves, received movement and upload are medians across remote players, remote-origin streams and per-client medians respectively. At the midpoint of each long moving interval, percentages measure the fraction of other concurrent moving intervals also exceeding 50 ms. Only remote origins count. Comparisons can share an incident. See Native/README.md for the sampling method.

Upload variation coincided with fewer fresh moves at the server and more concurrent gaps across viewers of one player. Download variation more often grouped gaps on one screen. Separate moves cost 41 percent more upload than the both-directions baseline. All four variable trials failed all 72 remote-origin delivery checks. Keep the existing move combining setting. Gameplay, loss, timing and contacts vary across matches. This experiment cannot isolate every gap or demonstrate a smooth internet match.

### Build 60 - centered remote character correction

Windows Development extraction matched all 44 files. SHA256 120168cd2d9a7130fce08a5c866cb65c0d52710e857b69aa463603584fca6efb. Six native suites and 62 Python judge tests passed. The centered option subtracts the recent correction rate and halves the additional displacement limit to 2.5 mm. It is available only in the offscreen experiment. Reproduce with both mixed FPS --split-remainder commands in Native/README.md plus --centered --require-windup.

Two local 31 second listen 5v5 sessions used 40 +/-12 ms delay and 1 percent loss per direction. Each pair of observers shared seven remote origins and the same FPS cap. The second trial swapped assignments. Lower counts compare filtered versus standard P99 in 28 comparisons per run. Signed trailing change is the median of the 28 differences in time-weighted mean trailing distance. It is a separate measurement from total horizontal separation.

| Filtered seats | Host Hz | Rendered FPS | Lower step change | Lower step error | Lower offset | Signed trailing change cm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,4,5,8 | 63.60 | 141.72 | 21 | 15 | 6 | +0.012 |
| 2,3,6,7 | 63.93 | 143.65 | 27 | 22 | 8 | +0.008 |

Median stream P99 step change fell from 1.626 to 1.466 cm and 1.475 to 1.205 cm. Median stream P99 offset increased from 7.891 to 8.452 cm and 7.714 to 8.014 cm. Different packet arrivals and frame timing can produce group differences larger than the per-frame displacement cap. Seat 9 used engine smoothing and recorded a 67.23 ms hitch in the first run, failing client pacing. The repeat peaked at 17.63 ms. Both failed all 72 remote-origin delivery checks.

Reprocessing the two archived build 49 variable trials gave +0.063 and +0.062 cm signed trailing change. That filter lowered P99 step change in 56/56 comparisons. The centered variant showed less average trailing bias across separate runs but won fewer step comparisons. Neither variant has established human preference. Retain engine smoothing for normal play.

### Build 61 - moving combat poses

The verified Windows Development archive matched 44 staged files. SHA256 cfe6246d965fe8a061c227744cbfb36d2f8543a46283f360e1bc54a31ed9d714. The animation proxy now blends the pelvis and six leg joints on an independent timeline during movement. Sweep and Guard keep their upper-body poses. Neither gameplay collision nor replication changed.

The standalone Sun opening passed --require-stride, --require-face, --check-seal and --check-sweep. The 320-frame stereo clip Basalt-native-61.mp4 included 232 evaluated lower-body overrides at 87 distinct sample times rounded to 10 ms. All seven joints resolved. In 227 samples at least one joint differed by more than 0.15 radians from the full-body action. The face check counted 2115 evaluations and 323 blended poses. All 63 Python judge tests passed.

Compared the same camera frames against build 58. Frames 103, 107 and 112 show a changed stance through the approach and arm extension. The shield and neighboring copies of Vael still crowd this angle. Forward locomotion clips cannot accurately represent strafing or backpedaling. No foot-lock or player acceptance claim.

The mixed FPS packaged listen 5v5 check passed all 81 streams at fixed 40 ms per direction. Host 63.997 Hz with 16.29 ms P99. Offscreen client 143.98 FPS with 7.54 ms P99 and 10.19 ms maximum. Eight eligible presses produced a median 7.10 ms wrist response. This test excludes jitter and loss. Moon 1080p sightline comparisons changed 90.23 percent of the central region for a close ally, 0.065 percent for a distant ally and zero for a close rival.

### Build 62 - steering the legs while aiming

Verified 44 files from the Windows Development ZIP. SHA256 0ebc99eebb3af578bd7954e926c727fbb953acac0518f52492630d12436c0a78. The review animation proxy uses local velocity and AnimationCore two-bone IK to redirect the imported steps for lateral and backward motion. Heading changes ease over 55 ms. The animation does not change actor position, capsule collision, aim or movement packets.

Six native suites and 64 Python judge tests passed. The isolated scripted shuttle captured 548 evaluated ankle samples per side, including 104 steady retreat, 138 left and 144 right samples. Sun 720p and Moon 1080p recorded maximum ankle height changes of 0.1164 and 0.1925 cm and sole rotation differences of 0.0031 and 0.0034 radians. The 320-frame Vael-steps-62.mp4 shows side steps with a high knee lift and the arm extending independently. This is procedural use of the forward gait. Planted-foot sliding, direction-specific performance capture, and ground contact still need work. The normal opening passed the face and stride checks.

The first mixed FPS 5v5 packaged run used fixed 40 ms per direction, with no requested loss. All 81 streams met the existing delivery checks, yet 23 remote gaps exceeded 50 ms and the longest was 66.65 ms. The host averaged 63.91 Hz and peaked at 27.27 ms. The rendered seat averaged 143.41 FPS with a 32.56 ms peak. Six client stalls began within 4 ms of each other around 16.54 seconds on the shared PC. No cause was isolated.

An unchanged repeat passed all 81 streams with no gaps over 50 ms. The longest was 35.08 ms. No remote client logged a frame over 25 ms. The host averaged 64.00 Hz with a 16.63 ms maximum. The rendered seat averaged 143.97 FPS and recorded a 7.18 ms median local windup across seven presses. This result does not resolve the previous hitch or variable latency failures.

### Build 64 - reducing ankle drift and abrupt reversals

The first experiment in build 63 mixed hidden characters into the trace and failed the clock check. Inspection of the isolated part of that trace also found a 49 cm raised ankle displacement in a single reversal frame. Build 64 marks the test subject explicitly, limits heading changes, and leads a descending ankle slightly before holding it against the previous world position. Corrections affect the visual pose only. Six native suites and 65 Python judge cases passed. Verified 44 files in the extracted Windows Development archive, SHA256 5ea6bec1767d10618a212bb4c6f5ce832b03fcc8dbb545b03051891b6bbf5e67.

The paired ankle check compared the same pose before and after contact correction, with the new heading limit active for both. At 30 FPS each shuttle recorded 620 ankle positions, with 296 low intervals and 322 other intervals. Distances in cm per frame.

| View | Low mean before / after | Low P95 before / after | Other mean before / after | Other peak after |
| --- | ---: | ---: | ---: | ---: |
| Sun 720p | 6.42 / 5.73 | 10.69 / 9.47 | 8.84 / 9.08 | 17.85 |
| Moon 1080p | 6.44 / 5.84 | 10.75 / 9.71 | 8.84 / 9.03 | 18.63 |

The contact adjustment reached the 9 cm cap. The Sun clip Vael-steps-64.mp4 passed the 320-frame verification and matched the Sun measurements. Inspected sampled frames of the turn and retreat. The knees still lift high, recovery travel increased slightly and considerable drift remains. An ankle within 14 cm of the mesh origin in height is a proxy for ground contact. The fixture uses scripted movement on level ground and cannot establish traction or human preference.

The packaged mixed FPS listen 5v5 run passed 81/81 movement streams at fixed 40 ms delay per direction. Host 64.00 Hz, P99 16.35 ms, peak 16.60 ms. The rendered seat averaged 143.98 FPS with an 8.85 ms peak frame time. Movement gaps peaked at 35.11 ms. Eight eligible presses showed 7.22 ms median preparation time. This session had no requested jitter or packet loss.

### Build 66 - lighting and team visibility

The first lighting trial (65) gave the distant walls a cooler haze but drove the fraction of nearly black pixels in the Moon fight crop from 7.40 to 12.08 percent. Build 66 reorients the warm key across the lane, restores sky fill, and adds two opposing unshadowed lights restricted to character meshes and the glove. Reduced bloom, ambient occlusion and distance fog are configured in the review scene. The lighting change does not modify map collision.

Verified all 44 Windows Development archive files. SHA256 2e0633aadeac5240a3a84988db20305caff05ca7f4d29d68d5eea9cb8d56c553. All 66 Python judge tests passed. Matched frame 150 comparisons from Native/lighting.py used the same deterministic fight and one build with two light settings.

| Spawn | Mean face brightness old / new | Nearly black scene pixels old / new | Nearly white scene pixels old / new |
| --- | ---: | ---: | ---: |
| Sun | 136.69 / 109.86 | 2.29% / 0.79% | 4.09% / 3.63% |
| Moon | 54.55 / 101.41 | 7.40% / 4.24% | 3.52% / 3.62% |

The fixed face crop differed by 82.14 out of 255 across spawns under the control and 8.45 with the revised lighting. Inspection showed better separation of face and red chest armor from shadow in the Moon fight. Distant fighters are still clustered against a bright eclipse. Results cover one facing and one rival. The 320-frame stereo Basalt-native-66.mp4 passed face and lower-body evaluation, cyan miss and gold contact traversal, and the Moon advantage floor signal. No player preference test yet.

Packaged mixed FPS 5v5 listen trial at fixed 40 ms per direction. All 81 movement checks passed and the longest gap was 35.00 ms. Host averaged 64.00 Hz with 16.33 ms P99. The offscreen 1080p observer averaged 143.97 FPS with 7.60 ms P99 and 10.42 ms maximum. Seven windups had median 7.13 ms. This run had no requested jitter or loss and does not establish GPU cost on other machines.

### Build 68 - Unreal Insights and full-court sampler stalls

Added opt-in CPU and frame tracing for a packaged listen host and the rendered peer. All 67 Python judge cases passed. Both traces were exported locally with Unreal Insights 5.9 in NoUI mode. Timings below are inclusive CPU scope wall times. Insights logged memory tag errors on these traces. No memory analysis is claimed. The raw clock cross-check independently validated CPU frame intervals.

Build 67 captured a fixed 40 ms one-way 5v5 run with all 81 movement streams passing but both frame pacing checks failing. The host's longest sample interval was 145.41 ms, with 141.85 ms inside the CourtState timer callback. The client peak was 102.57 ms, including 100.89 ms in that callback. The intervals overlapped on the shared PC. All 1974 host and 4447 rendered markers matched the raw timing traces within 0.013 ms per interval. The test-only callback appended motion and status synchronously. That scope also includes signal checks and sampling. The original trace did not time individual file writes.

Build 68 records separate sampling and writing scopes and queues owned strings in order on background tasks for FullCourt. The game thread waits for completion only on probe shutdown. The archive SHA256 was ddaae0f39e059373a4fb8599543cc8db1efd6e250b7c9bb1f1484ff1981f9407. All 44 extracted files matched.

The fixed-delay repeat passed server pacing, rendered frame pacing and all movement streams. Host 64.00 Hz, peak 16.62 ms. Rendered observer 143.97 FPS, peak 11.07 ms. All 1984 host and 4463 client markers aligned within 0.021 ms. Both processes recorded 123 complete writes inside the measurement window and zero writes on the game thread. Peak game-thread sampler durations were 0.43 ms and 0.32 ms. This evidence locates a test harness stall and verifies worker execution. It cannot identify the OS cause of the earlier delay or establish that normal play is hitch-free.

The untraced mixed FPS repeat with 40 +/-12 ms and 1 percent loss in both directions passed frame pacing at 64.00 Hz host and 143.98 FPS client, but failed 80/81 movement streams. Remote origins had 48.16 Hz median delivery with 1887 gaps above 50 ms and a 91.64 ms maximum. The sampler change did not resolve jitter.

### Build 69 - single movement packet deferral

Verified 44 files after extracting the Windows Development archive, SHA256 3127d40385e5a3fb485fd2c97bdb6f9ba525665ede8ca2addc99f5ea81362e57. All 68 Python judge cases passed. A non-shipping opt-in offscreen listen host can defer the last eligible steady movement packet in a batch for at most one server frame. No change is enabled in normal play.

Three 31 second mixed FPS local 5v5 trials used a 40 ms base per direction. Variable trials added +/-12 ms and requested 1 percent loss each way. The following measurements cover the 72 streams of other remote players. Gap counts are normalized by summed moving time.

| Conditions | Median delivery Hz | Over 50 ms per moving minute | Worst P99 ms | Longest ms | Checks passed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Variable, stock | 48.87 | 63.39 | 66.66 | 83.40 | 0/72 |
| Variable, deferred | 53.33 | 42.07 | 66.57 | 83.42 | 0/72 |
| Fixed, deferred | 62.49 | 1.01 | 34.87 | 93.86 | 72/72 |

The variable trial held 2583 packets through processing, including 2238 across a frame boundary. One pending packet was canceled and the coverage gate failed. Mean added wait over 24320 arrivals was 1.45 ms and peak wait 16.70 ms. Owner correction events increased from 435 to 524 and median stream P99 step change rose from 1.34 to 1.40 cm. Variable runs both sustained 64 Hz. The fixed trial passed the existing checks but saw 28 long remote gaps. Mean added wait was 0.56 ms across 24448 arrivals and peak wait reached 37.22 ms with a 36.91 ms worst host interval. Timing varied between matches. Keep the experiment disabled by default. A reduction in gap frequency alone cannot establish improved aiming or hit registration.

### Builds 70 and 71 - Personal final blow feedback

Build 70 added a short label below the reticle and a two-note stereo accent replacing the ordinary impact cue on the finishing sweep. The server sends only the latest finish time and number downed in that sweep to its owner. These are transient state, so a very late update can miss the display window. The end-of-round record remains the source of cumulative totals. No extra per-tick RPC or change to damage, health or scoring.

In a 320-frame Sun recording all six successful contacts were ordinary hits with six matching impact sounds and no finish cue. The separate mixed-rate ten-process test saw seven final blows across nine remote seats, including a double. All matched the server on owner, count and timestamp. The host averaged 63.76 Hz with 17.95 ms P99 and 26.13 ms maximum. This run failed overall. One of 72 remote movement streams missed its gate and two CSV appends failed during live polling. Build 71 permits simultaneous read access during the append. The reader only consumes newline-terminated rows. Write errors still fail the test.

Build 71 SHA-256 5c1e699184ae017e23e86bd41008502a77b0cc3106f63c9a12779ffe345d8250, 44 files verified after extraction. Run Native/court_load.py against the packaged executable with `--render --mixed-fps --require-eye --require-hud --require-windup --require-finishes`. The fixed-delay rerun passed for 30.98 seconds. Host 63.97 Hz, 16.33 ms P99, worst 20.30 ms. All 72 remote and nine host movement streams passed, longest remote arrival gap 38.27 ms. The 1080p offscreen client averaged 143.92 Hz with 7.60 ms P99. Six presses produced six glove windups (median 7.15 ms) and six observed sweeps (median 94.14 ms). Seven remote final blows matched the owner records with no sample write errors. No claim of causation for movement changes across runs. The file sharing change affects the test harness.

The same build and settings with `--jitter 12 --loss 1` failed on 79 of 81 movement streams. The host held 64.00 Hz with 16.44 ms P99 and 16.83 ms maximum. Five remote final blows matched. Local windup took 7.20 ms median and observed sweep took 104.47 ms median over eight presses on the rendered peer. Median remote movement delivery fell to 48.47 Hz with 1849 gaps over 50 ms and a 99.84 ms worst gap. No sample write failures occurred. Sustained tick rate alone does not establish smooth play. The separate network movie is a visual sample only, 717 frames with no skipped or repeated frames. That observer earned no final blow.

A separate 320-frame packaged Sun fight with `--dawn --sound` showed eight ordinary local hits, one finishing contact at 8.90 seconds, one local finish cue and zero remote finish cues. Inspected frame 276 with FINAL BLOW below the crosshair. The offline probe starts with charge supplied for Dawn. This verifies rendered feedback in that scenario only. Human audio and readability review remain open.

### Build 72 - Remote visual continuity

Development archive 724647f223273a58ab6c52d704182eaec21dcc397f8199f0001bd807c9b2bb80. See Native/README.md for the opt-in test. Each comparison below uses the recorded correction to reconstruct the unadjusted horizontal mesh position on the same frames. Frame times and packet arrivals are common to both values. Statistics cover 72 remote-origin streams observed by other remote clients. Human visibility and hit accuracy remain unverified.

Under 40 +/- 12 ms per direction with 1 percent loss, the host averaged 63.98 Hz. The network test failed for 80 of 81 streams including all remote origins. Worst arrival gap was 104.12 ms. Across 211151 steady frames the number of model steps deviating over 5 cm from continuation at the reported velocity fell from 44 to 29. Median stream P99 change in step fell from 1.416 to 0.666 cm. Median P99 distance to the capsule increased from 7.924 to 8.880 cm. Of 13878 sharp velocity transitions, 1935 had over 0.5 cm of extra travel when the previous correction cleared. The maximum extra step was 1.50 cm. This trial stays disabled in regular play.

With fixed delay the host averaged 63.99 Hz and all 81 streams passed. Over 198722 steady frames the same comparison yielded 26 to 12 deviations over 5 cm, 0.872 to 0.514 cm median P99 step change, and 4.503 to 4.848 cm median P99 offset. Of 11763 transitions, 434 had more than 0.5 cm of extra travel. The rendered peer averaged 143.95 Hz. No timing run captured video.

### Build 73 - Release the adjustment during velocity transitions

Development archive 16c07bd5d3f021857b2d4e2c3faf122e8d5b254088f501ecc245564531250416. The experimental filter now eases its prior position adjustment on a sharp turn or slowdown. The same test reports extra travel over the subsequent 50 ms to detect a delayed jump. The build 72 follow-up counts below were measured from its saved visual and shift traces with the updated evaluator. Transitions and following samples are counted separately. Individual matches differ in movement and packet timing.

With jitter and loss, 9/13490 transition frames had more than 0.5 cm extra travel, compared with 1935/13878 in build 72. Subsequent frames showed 571/57670 versus 613/60746. Within build 73, median P99 step change declined from 1.449 to 0.682 cm and deviations over 5 cm fell from 29 to 18. Median P99 offset increased from 7.875 to 8.767 cm. The host ran at 63.97 Hz. The test failed on 80 of 81 delivery streams. Remote origins had median delivery of 48.13 Hz and the worst gap was 104.18 ms.

The fixed-delay run passed all 81 delivery checks with six gaps over 50 ms and a worst gap of 58.57 ms. Host 63.88 Hz, P99 16.72 ms and maximum 25.72 ms. Of 11819 transitions, zero gained more than 0.5 cm and 135/39431 subsequent frames did, compared with 434/11763 and 119/39426 for build 72. Median P99 step change went from 1.011 to 0.690 cm, median P99 offset from 4.613 to 5.014 cm and deviations over 5 cm from 45 to 27. Keep the correction opt-in for offscreen evaluation. Further work needs to address delivery separately and validate visual targeting during turns with players.

### Build 74 - Individual sweep comparison

Archive 97d7ea22c3f7db72df05807fc48806823128fd1196dbaba468c8fedefc05b798. Add --taps to the 31 second packaged mixed FPS court test to issue 38 separate single-frame Enhanced Input presses per seat at 800 ms intervals, starting at 400 ms. The harness matches remote player ID and input order between clients and listen host. It rejects unmatched, repeated, misdirected and malformed records. FPlatformTime timestamps are comparable only on this workstation. The capsule estimate uses the attacking pawn transform. Both model estimates include the owner's eye displacement and the target mesh XY position. All three share the local vertical extent, eligibility and visibility checks. None measure an actual pixel under a human crosshair. The authoritative list comes from damage applied in ExecuteAction. No new replicated fields or client hit claims.

With --continuity --jitter 12 --loss 1 and 40 ms base one-way delay, all 342 remote presses matched to server requests. Median input transit 56.06 ms and maximum 80.86 ms. The server rejected 21 while down, with one life state disagreement. On 321 swings the capsule predicted 90 of 97 contacts with nine extra and seven missing. The model predicted 89 with ten extra and eight missing. Exact target sets including empty swings matched on 304/321. The optional adjustment changed zero predicted contacts in this sample. The host averaged 64.00 Hz but all 81 delivery streams failed the timing checks. This experiment cannot establish human accuracy, latency compensation quality or behavior at untested angles.

### Builds 75 to 77 - Vael movement and contact

Build 75 introduced faster starts and reversals, active ground braking, a faster checked swing on confirmed contact, and a lower recovery path on both hits and misses. These changes are in the native game. The attack rate, collision radius, damage, jump velocity and run speed are unchanged. Air control compensates for the acceleration change. The initial movement fixture detected a 425 cm/s Rally boost from a bot added after the first draw. Build 76 isolates the fixture from those late arrivals. Comparing old and new settings through Enhanced Input gave the following results.

| Fixed simulation Hz | To 90% speed ms | Reverse to 90% ms | Travel before reversing cm | Brake travel cm |
| --- | --- | --- | --- | --- |
| 60 | 150 to 100 | 233 to 133 | 6.71 to 2.98 | 6.59 to 5.62 |
| 144 | 153 to 90 | 229 to 139 | 9.11 to 5.22 | 9.10 to 7.84 |
| 240 | 150 to 92 | 229 to 142 | 9.81 to 5.90 | 9.78 to 8.57 |

Top speed was 340 cm/s in all six runs. Jump apex remained 90 cm and airtime stayed the same within each pair. These are fixed simulation steps, not hardware frame rates. A second variable-delay tap test on build 76 matched all 342 presses, including 43 rejected while down. The model estimate matched 288/299 accepted swings exactly. It predicted 87/90 actual contacts with eight extra and three missing. Owner corrections numbered 445 versus 441 in build 74. The host ran at 63.97 Hz and all 81 delivery streams failed. The matches differed in crowding and survival, so changes in contact counts cannot be attributed to acceleration alone.

Build 77 archive a007c61df02a3880ea5ad1f0d9c4bcdd601d958cdeea501fd2b3be937f97e927. Faster movement turned the old first miss into a hit. Only the paired recording starts input nine frames earlier. The first cyan effect crossed the right side one frame later than the old fixed sample. Inspected the frames and updated the verifier to use actual swing timestamps and accept the right-side sample on offset two or three with the same brightness, travel and fade requirements. An enemy shield crossed the old floor sample. The test now checks the HUD over the full Moon advantage and an exposed floor stripe in both transition windows. The same captured frames passed the revised checks for one miss, five hits, audio, face and legs. The 320-frame stereo movie was encoded and verified. Crowding is still evident in the straight rush. Vael went down after 185 living frames.

A full scripted Sun match ended 95.87 to 100 for Moon with 1252.7 damage, four final blows and ten defeats. All nine wave returns reached the point in 90 to 101 frames at 30 Hz. Results, the return guide and the next round reset passed. In a separate 31 second held-attack mixed FPS run at fixed delay the host averaged 63.66 Hz and the rendered peer averaged 142.33 Hz. Four of 81 movement streams missed the timing checks on the rendered peer. Worst arrival gap 66.58 ms.

An unchanged fixed-delay repeat passed all 81 streams. The host averaged 63.99 Hz with 16.38 ms P99, and the rendered peer averaged 143.93 Hz. One remote gap reached 50.08 ms. All eight local presses showed a windup and confirmed swing. This does not invalidate the prior four failures. Both runs used the standard engine proxy path. Human review of speed, contact timing and targeting remains open.

### Build 78 - Browser footwork and Vael impact

A diagonal step against another player used to cancel both axes during local prediction. Project the step along the contact, recheck walls and other players, and leave authoritative snapshots intact. The 100 ms test at 60, 144 and 240 Hz preserves 25.36 cm lateral travel in the 5v5 enemy case. Tests include teammates, two contacts, pier and both directions. Vael's trail changes from cyan to gold on confirmed contact, with a short wrist reaction and lower recovery path. A double finish in one snapshot counts both. No change to damage, collision rules on the server or turn speed.

20 Node suites and 20 Forge tests passed. Local 12-client loopback averaged 60.00 Hz over 10 seconds, 29.9 snapshots/s, p95 echo age 35 ms, no delivery gap above 75 ms. This does not measure internet play or human feel.

### Build 79 - Snapshot arrival during a browser frame

When a WebSocket callback ran between the browser's animation timestamp and drawing, the arrival-time check could show the unpredicted pose for a single frame. Replaying from the echoed input removes this jump. In Tests/frame-arrival.cjs a one-second walk at 3.4 m/s with 60 ms echo age and 1.5 ms arrival offset produced 26, 11 and 26 backward steps after warm-up at 60, 144 and 240 Hz. The fixed replay produced zero at each rate, peak step error below 0.001 cm. This is controlled timing, not field telemetry. The stale snapshot and death guards remain.

All 21 Node suites, 20 Forge tests, Worker dry run and 12-client loopback passed. 60.00 Hz host over 10 seconds, 29.9 snapshots/s, p95 echo age 35 ms and zero gaps above 75 ms.

### Private browser preview 8 - a18fcff

Private CI run 49791693548 passed regression, transport and offline archive. The optional court views job was skipped. The extracted offline HTML matched Forge/build byte-for-byte. Draft v0.14.0-dev.8 ZIP SHA-256 e525673a92c1b09781a49eae73523ae54432a81cfbb0693eb1660d368377e264. The automated Vael match lost 2 to 100, reviewed and restarted. The scripted input is not a balance test.

Worker 080d3051-f7c9-4e17-a8cd-465593273347 replaced 9a3c0824-2b60-4553-98ab-a849661418bd. Missing and invalid invitations returned 403. The existing guest shortcut returned 200 with the sliding and frame arrival changes. The first hosted 12-client sample overlapped local compilation. It recorded 60.00 Hz server and 30.00 snapshots/s in 59.96 s. Delivery p95 36.7 ms, p99 45.09 ms, 46 of 21588 gaps above 75 ms, worst 187.69 ms. Input echo age p95 59 ms. Modeled motion had no backward frames but a hold as long as 131.9 ms. Recheck without simultaneous builds before interpreting the tail.

The second 12-client hosted test without a simultaneous build recorded 60.00 Hz and 30.00 snapshots/s for 60.01 s. Delivery p95 37.24 ms, p99 46.05 ms, 25 of 21600 gaps above 75 ms, worst 420.98 ms. P95 echo age 61 ms. The host interval never exceeded 34 ms on the first peer. A steady host alone does not ensure steady delivery.

### Native builds 80 to 82 - Follow-up presses

One server-side slot holds a sweep press during the last 80 ms of recovery. Releasing a quick tap preserves that one action. Death, round restart and bot change cancel it. Late activation beyond 50 ms after readiness is discarded. The existing ability checks and current server aim apply. The client can begin preparation but never declare a hit.

The offscreen 5v5 pair test drives 19 pairs of single-frame presses per seat, separated by 580 ms. Build 80 consumed 181 released follow-ups across ten seats but the rendered observer submitted only 19 windups and five of 81 delivery streams missed the timing checks. Build 81 passed 81 streams but even allowing half of reported ping for animation left 19 windups. The pair test now requires more confirmations than the number of first presses.

Build 82 uses elapsed time since local input for a recent confirmed follow-up, bounded by the age of the replicated strike. At fixed 40 ms each way, 38/38 rendered windups were confirmed. Median time to the first measured glove displacement 7.17 ms, maximum 7.80 ms, median observation of the authoritative strike 114.87 ms. These are engine submissions, not display latency. Server consumed 179 released taps across ten seats at median 2.785 ms past readiness. 64.00 Hz over 30.99 s, p99 interval 16.36 ms, rendered peer 143.99 Hz. All 81 delivery streams passed with zero moving gaps above 50 ms. Six C++ suites and 73 Python tests passed. Verified Windows archive SHA-256 c838ed0000b5870b7ea7084e496da4b8e3b6b670d5dcbab4ca19656f3f1becae.

### Hosted 5v5 - Private preview 8

Ops/hosted.cjs now accepts --private-5v5 and --private-6v6, with the invitation still read only from stdin. A separate 10 ms timer checks for long local scheduling intervals. Each delivery gap above 75 ms samples overlapping long gaps on other sockets at its midpoint. Counts are per connection and do not represent distinct incidents.

The 60.02 s private 5v5 run recorded 60.00 Hz host and 30.01 snapshots/s. Delivery p95 37.0 ms, p99 47.89 ms, echo age p95 60 ms. Of 18010 intervals, 58 exceeded 75 ms. At 50 of their midpoints all ten sockets were in a long delivery gap and at two only one was. No long gap had a reported host interval over 75 ms or a local timer interval over 25 ms covering its midpoint. The worst gap was 237.62 ms across all ten with a 34 ms host interval. The single test location and shared client network cannot isolate the delayed hop or establish cross-state playability.

### Build 82 - Stress and visual checks

With 40 ms one-way delay, 12 ms variation and 1 percent loss, the host held 64.00 Hz with p99 16.42 ms. The rendered client confirmed 38 of 38 inputs, median preparation 7.27 ms and median observed strike 118.45 ms. The server processed 170 released taps. The run FAILED movement delivery on 80 of 81 streams. The 72 remote-origin streams had a median 48.59 Hz, with worst p99 gap 66.67 ms. Median p99 change between consecutive visible movement steps rose from 0.93 cm to 1.44 cm. The thresholds remain 55 Hz and 35 ms p99.

Separate scripted 720p capture passed stride, facial pose, stereo, sweep and floor warning checks. Sampled frames show cyan on miss and gold on contact. The first-person glove and large shields overlap nearby bodies and all participants still share the same Vael model in this drill. Reviewing the footage cannot establish feel, impact satisfaction or human readability.

A separate --continuity stress run failed 81/81 delivery streams. On the same recorded frames, experimental smoothing lowered median p99 change in movement step from 1.522 cm to 0.695 cm. Median p99 offset from collision rose from 8.31 cm to 9.26 cm. The rendered peer logged and confirmed 33 windups out of 38 scheduled presses. The log does not distinguish all reasons for a missing windup. Keep the adjustment restricted to offscreen tests.

### Build 83 - Matched movement observers

Windows development archive 55f828fbb59c749c7f4ac69c07a0dd9d3e99d97e46fb470774ca2aa597848c30. Compare normal 60 ms smoothing to 42 ms plus the bounded 1.5 cm adjustment. Two offscreen 5v5 pair runs swapped observers within each frame cap under 40 ms delay, 12 ms variation and 1 percent loss. Each observer pair sees seven common remote origins. Across 56 such comparisons, 40 had lower p95 distance to the latest host sample. Step change is the p99 departure in cm from continuing the preceding visible step during steady movement, summarized by the median across the seven origins.

| FPS | First default / adjusted | Swapped default / adjusted | Fixed delay default / adjusted |
| --- | --- | --- | --- |
| 60 | 4.253 / 3.899 | 4.169 / 3.733 | 2.198 / 2.006 |
| 120 | 1.661 / 1.061 | 1.740 / 1.068 | 1.017 / 0.639 |
| 144 | 1.322 / 0.796 | 1.357 / 0.791 | 0.711 / 0.537 |
| 240 | 0.725 / 0.460 | 0.706 / 0.461 | 0.446 / 0.392 |

Across the two jitter runs the 32-stream group median p99 distance from the local collision capsule increased 8.18 to 8.80 cm and 8.01 to 8.67 cm. Both rendered observers confirmed 38/38 paired presses. Delivery FAILED on 80 and 78 of 81 streams. The fixed-delay test passed all streams with 24/28 lower p95 distances to the host. Of 342 isolated tap inputs 320 triggered sweeps. Model estimates matched exact target sets on 304, with zero changes between before and after the final visual adjustment. This comparison covers the adjustment alone, since the underlying exponential smoothing window is already shortened on test observers. 74 Python tests passed.

### Build 84 - Default native remote movement

Archive 350a4476c9e42a068a7689f4b0c9430868d3f4da7b5d8ff1d829b8cf1cc73acc. Verified all 44 staged files. Native clients now use the shorter exponential window plus the bounded horizontal mesh adjustment by default. No experimental smoothing switch was passed in these tests. The load harness verified the 42 ms window log and active correction on each remote client. The 60 ms comparison is still available via --baseline. 75 Python tests passed.

* 5v5 mixed FPS with fixed 40 ms one-way delay. 63.98 Hz listen host, p99 16.35 ms. Rendered 143.91 FPS. All 81 delivery streams passed. Rendered owner confirmed 38/38 paired inputs.
* 6v6 with fixed 40 ms one-way delay. 63.71 Hz listen host, p99 17.98 ms, rendered client 142.03 FPS at a 144 cap. All 121 movement streams passed the 55 Hz mean and 35 ms p99 limits but the longest remote gap reached 144.11 ms. This single-machine run is not hardware tier validation.
* 5v5 with 12 ms jitter and 1 percent loss. 63.99 Hz listen host, p99 16.46 ms. FAILED 81/81 movement streams. Remote median 48.76 Hz, worst gap 100.06 ms. The visible step change median p99 fell from 1.894 to 0.805 cm on identical frames after the final adjustment. The median p99 distance from local collision rose from 7.29 to 8.44 cm. This is an internal comparison at 42 ms, not the paired 60 ms baseline.
* In the jitter run 342 remote single presses yielded 317 sweeps and 25 down verdicts. Target sets agreed on 304/317, with eight extra and six missing estimated contacts. Subtracting the final visual adjustment changed zero estimated contacts. Input transit median 55.72 ms, p95 70.28 ms, p99 186.12 ms and maximum 320.14 ms. Five presses exceeded 100 ms, one exceeded 200 ms. Percentiles and late counts recomputed from the saved event logs with the updated judge.

Separate silent 720p multiplayer recording at output/Basalt-network-84.mp4 with simulated variation and loss. 655 encoded frames, 3 repeated, 0 skipped. Sampled six frames from approach to point contact. The repeated Vael models still crowd the center and obscure each other in the group approach. This recording is not a performance test.

### Builds 85 and 86 - Reading opponents in a group

The previous fixed-width overhead bars could overlap a nearer head, and the first actor enumerated could suppress a more important indicator. The HUD now prioritizes Dawn, an opponent near the reticle, other status effects and damaged players, with nearer characters winning ties. Visible healthy players without an active status use small team symbols. The emphasized opponent has four 80 HP sections. Labels follow the displayed horizontal pose. The 86 revision lowered markers toward the crown at close range and removed a negative focus score that could drop a centered opponent. No changes to aim, eligibility, damage, range or networking.

Build 86 Windows archive e5e5ac0ad77c7c1c8cbb501ad5c50a43867a9d8331a5731b62870c13e290a37f. Verified 44 extracted files. Six native rules suites and 76 Python tests passed. Native/markers.py rejected build 82 and found a single segmented marker at (640,299), (640,296), (587,205) in original build 86 Sun frames 71, 83 and 97. Six sampled frames show reduced full-health bars and the active status text. Stereo, stride, facial poses, opposing sweep colors and seal warning checks passed. This fixture does not exercise every camera angle, user setting or crowded ability overlap.

Separate 5v5 multiplayer recording with jitter and loss, output/Basalt-network-86.mp4, 718 silent frames. The approaching group in frame 504 has one segmented bar and small chevrons. At point-blank range bodies and shields still overlap. Separate fixed-delay mixed FPS run held 64.00 Hz host, p99 16.33 ms, 143.98 FPS rendered peer and passed all 81 movement streams. Rendered peer submitted and confirmed 33 windups out of 38 scheduled presses. The nearest quarter-second HP samples for five scheduled presses were zero during the defeat from approximately 18.25 to 22.25 s. These samples cannot prove the exact input-time life state. No new delivery fix in build 86.

### Builds 87 and 88 - Ground contact trials

Added a server and predicted owner trial to constrain the step toward a nearby player. The nearest feasible step is selected from edges and intersections. Simulated proxies and airborne movement keep their usual paths. Existing wall and capsule collision remain in effect. There is no forced displacement when the gap starts below the requested limit. The floor constraint cannot guarantee a minimum after a jump, correction, wall slide or network delay.

The host samples each live player's nearest living teammate and rival roughly every 250 ms, excluding height differences over 100 cm. Denominators exclude frames with no eligible neighbor on that side. Within 310 cm measures horizontal proximity and does not imply an eligible sweep, sightline or hit. The runs below shared the mixed FPS paired input script and fixed 40 ms delay, with different timing and match outcomes.

| Build and requested interval | Ally under 105 cm | Rival under 105 cm | Rival within 310 cm | Remote corrections over 10 cm |
| --- | --- | --- | --- | --- |
| 86 default | 364/1077 | 37/1076 | 235/1076 | 109 |
| 87 rival 150 cm | 292/1133 | 17/1144 | 271/1144 | 88 |
| 88 ally 116 cm and rival 150 cm | 83/1210 | 26/1210 | 165/1210 | 157 |
| 88 rival 150 cm | 470/1250 | 16/1250 | 142/1250 | 126 |

All four runs passed 81 movement delivery checks each. The last run FAILED the separate final blow coverage check with no remote final blows. The wide teammate trial improved short distances but incurred more large corrections in this sample. Do not infer a causal effect from these individual sessions.

### Build 89 - Narrower intervals and a fixed blocker

Windows development archive 2fb4c31ee88bc2409980ea660bca7de85c4cf55badf2b0525642f4a2bd4752c3, all 44 staged files verified. Six C++ suites and 78 Python tests passed. For the controlled comparison, the moving character starts 290 cm from one stationary player and advances, presses diagonally, strafes then backs away. The original check started testing rest at 1.0 s. The 144 Hz baseline had 2.26 cm left to travel at that point. The judge now reports arrival within 1 cm of the expected separation and checks the final 200 ms before diagonal input at 1.30 s for a stable stop. All distances below are in cm.

| Sim Hz | Mode | Minimum separation | Diagonal lateral travel | Retreat |
| --- | --- | --- | --- | --- |
| 60 | Default | 84.07 | 56.76 | 219.42 |
| 60 | Rival trial | 135.00 | 58.97 | 219.42 |
| 60 | Ally trial | 108.00 | 58.25 | 219.42 |
| 144 | Default | 84.01 | 55.32 | 220.27 |
| 144 | Rival trial | 135.00 | 57.42 | 220.27 |
| 144 | Ally trial | 108.00 | 56.71 | 220.27 |

The default controls produced the same results against either team. These are controlled standalone measurements. They do not establish feel under network prediction.

The first 5v5 combined spacing trial FAILED a motion trace check. On the rendered seat the sampling interval from 14.247 to 14.804 s was followed by a duplicate timestamp. A 387.68 ms client frame overlapped that interval. No other peer had a frame over 18 ms in the 14 to 15 s window. Cause unconfirmed. The repeat with unchanged timing checks passed 81/81 delivery streams, 38/38 paired windups and confirmations, and a 64.00 Hz host. Ally under 105 cm 100/1102, rival under 105 cm 26/1107, rival within 310 cm 233/1107. Remote corrections over 10 cm numbered 146. All nine remote seats and the host exercised the trial.

Same-build control with spacing off passed 81/81 streams. Ally under 105 cm 350/1058, rival under 105 cm 49/1055, rival within 310 cm 236/1055. Remote corrections over 10 cm numbered 135. The spacing trial did reduce crowding but its greater correction count and the isolated hitch mean the fixed blocker result is insufficient to change defaults.

### Builds 90 and 91 - Following a moving player

Build 90 allows up to one step along the positive opening velocity of a neighbor. Only the motion toward that neighbor is limited. The 108 cm teammate and 135 cm opponent intervals are unchanged. Build 91 enabled this for normal ground movement and the local prediction path. Simulated proxy playback, collision capsule size, jumps, physical map boundaries, combat distance, damage and cooldowns are unchanged. Applying floor movement through Unreal still allows wall contact, physics correction or a landing inside the desired space.

| Run | Teammate under 105 cm | Opponent under 105 cm | Opponent within 310 cm | Remote corrections over 10 cm |
| --- | --- | --- | --- | --- |
| 89 capsule control | 350/1058 | 49/1055 | 236/1055 | 135 |
| 90 opening velocity | 84/1135 | 21/1141 | 266/1141 | 72 |
| 90 repeat | 91/1157 | 36/1157 | 248/1157 | 74 |
| 91 default | 91/1154 | 28/1158 | 221/1158 | 83 |

All four packaged runs passed 81/81 delivery streams at fixed 40 ms each way. This is a small set of scripted sessions with differing match outcomes. A lower correction count does not guarantee smaller individual corrections or good delivery under loss.

Build 91 archive 721bec5be7308191cad6b81a39e6eda61764b987ecd99fd9b1ccf8b417758a8e. Two extractions of the same package ran the 320-frame Sun fight at 30 Hz. With spacing the nearest opponent was 166.19 cm, with no sampled rival under 150 cm, compared with 125.70 cm and six samples in the capsule control. First damage moved from frame 96 to 99, point entry stayed on frame 70, and living frames increased from 185 to 224. The old fixed Moon advantage check failed in build 90 as the point remained contested and Sun gained the edge later. Both the floor and title changed to cyan at 266 in build 91. The capsule control retained the red Moon transition at 186 and exit at 228. Only exposed floor patches are checked. The earlier marker check also failed because the first opponent remained centered at frame 97 and the health bar disappeared under the incoming damage indicator in subsequent frames.

### Build 92 - Ground contact and focused health during impact

Win64 Development archive SHA256 1925a505055be4bae1b54c1a330c1dfd6216c98f47c480cddbe75b8d3e7dbbda. All 45 extracted files matched the zip before testing. The same 320-frame fight repeated the build 91 approach, damage and point timing. Extra vertical placement options kept the segmented bar visible at 71, 83 and every frame 97 through 102, moving from x640 to x540. The damage arrow can still cross the opponent's face. Side-by-side video uses the 91 capsule control and 92 default. The stereo clip is the new default. No human playtest.

At 60 Hz with a stationary rival, closest center distance increased from 84.07 to 135 cm and sideways travel from 56.76 to 58.97 cm. For a stationary teammate those results were 108 and 58.25 cm. All four retreats traveled 219.42 cm.

Packaged local 5v5, mixed client rates, one rendered offscreen. At fixed 40 ms each way, paired presses, server 63.98 Hz (p99 16.40 ms), rendered client 143.81 Hz (p99 7.67 ms). 81/81 delivery streams passed, longest remote gap 39.68 ms. Teammates under 105 cm in 112/1156 host samples and rivals in 27/1159. 96 corrections above 10 cm. Rendered glove feedback 38/38 windups with 7.25 ms median and 38 confirmed with 115.90 ms median, 139.30 ms p95 and 142.22 ms worst.

With 12 ms jitter and 1 percent loss, single taps, the delivery test failed. Server 63.97 Hz (p99 16.64 ms), rendered client 143.75 Hz (p99 7.80 ms), 0/72 remote and 3/9 host streams passed. Median remote update rate 48.13 Hz, longest remote gap 104.13 ms. Rendered seat 31/31 local windups and confirmations with medians 7.26 and 98.18 ms, confirmation p95 124.98 ms, maximum 132.56 ms. Different press patterns and samples prevent attributing timing differences to jitter alone. Across nine remote clients, 342 requests, 14 while down, 328 swings, 311 exact target sets. Input arrival p95 69.78 ms, p99 74.89 ms and worst 204.23 ms. A steady host tick does not guarantee smooth remote movement. 79 Python tests passed including the new response tail checks.

### Build 92 - Movement at the end of delivery gaps

Joined the saved movement and model clocks for each remote player seen by a remote client. Of 2036 gaps over 50 ms, 1469 returning frames met the steady motion criteria. Pooled p99 deviation from the prior velocity on those frames was 19.54 cm for the capsule and 4.99 cm for the displayed model. Fourteen of those model steps exceeded 5 cm. In the next 50 ms p99 model deviation was 2.38 cm. A local replay using recorded positions and approximate frame times suggested a larger visual allowance could lower arrival p99 to 2.99 cm. No filter change shipped. The effect on targeting remains unknown. 80 offline tests passed.

### Private browser preview 9 - Positioning and equipment

c0ad944 changed 5v5 Basalt to a 12.5 m diameter and placed the two high ground centers at 7.65 m. 844273b added visible isolation as a targeting preference and corrected the first-person Ice Ward angle. All nine heroes now carry distinct third-person items. Vael and Tala gained first-person equipment and Iven's shield rises during Ice Ward. These models are visual. Silver Veil and Ice Ward retain their existing mitigation, without directional interception. The pinned Vael export remains unchanged.

Tests/position.cjs ran on both sides. In a 6 m Tala mirror one 0.09 radian opening error left the other player with 12 HP instead of a trade. Stepping sideways avoided a 34 HP Iven hit. Moving behind a pier blocked a 13 HP Tala hit. Dive and Poke selected the separated healer while Brawl kept the closer target. All three chose the closer enemy after visible help arrived.

Four training seeds, three plan pairings, both sides, Basalt reference rules, 24 bot matches each. The previous court had 6 Dive, 12 Brawl and 6 Poke wins and a 94.43 s mean duration. Geometry alone gave 12, 4 and 8 and 131.01 s. The current targeting plus geometry gave 12, 8 and 4 and 139.61 s. Each plan participates in 16 games. Mirrored games are paired observations. These small training samples cannot establish balance or player skill. A ten-player fixed pose showed equipment can still overlap side opponents. Private CI captured the front trio, flanks, additional groups and full point. These are staged views.

Private CI 49807354789 passed regression, transport and court views for 844273b. Offline archive job skipped. Worker version a45fe4e1-dbce-4b76-ba4f-1a3c3674568e served the matching HTML with Cloudflare's challenge suffix. Missing and invalid keys returned 403, the temporary invite returned 200. A one-minute sample from ten connections on one machine recorded 60 Hz simulation and 30.00 snapshots/s. Delivery p99 47.72 ms, worst 270.76 ms. Of 31 intervals longer than 75 ms, 30 overlapped gaps on all ten seats. Host snapshot intervals stayed at or below 34 ms. This does not locate the stall or establish interstate performance.

### Build 93 - Wide native point

Win64 Development archive dc831f91f64c20563f094fb447e23c92399dd6e3353d804b46a01bb3831634ab. All 44 staged files verified on extraction. The imported court GLB hash starts 18fd0ba0 and the FBX hash starts 32461137. Blender and UE recovered 21 materials and four textures. Native Vael remains on the previous equipment. The 625 cm radius is shared across the native court and its 12-seat load test. A wider point left fewer than 10000 off-point starts on the old navigation grid. Halving the interval to 12.5 cm retained all old eligible starts and tested 37422 starts at four strides. Recovery initially failed at four of 64 cover samples. Directing bots out the near end of the rear corridor restored 64/64. All six MSVC programs and 81 Python tests passed locally.

The 320-frame scripted recording entered at 62 instead of 70 and took damage at 96 instead of 99. Minimum rival distance fell from 166.19 to 135.02 cm with six frames under 150 cm. The original full-bar test failed when a rival took damage during the pass. The new wide check verifies the full quarters through 97 and a reduced strip at 98-100. Advantage changed at 207, 222, 225, 243 and 247. Checked title and floor on the stored frames, excluding two occluded floor frames. The old audio check failed on eight local sweep cues with seven arcs. The final hit cue was followed by defeat one frame later, before arc onset. The updated check requires a living health sample, hit and swing on that frame and zero health with a defeat cue on the next. Stereo peak 0.250. The last strike still lacks a visible arc.

| Packaged listen test | Host Hz | Host p99 ms | Movement streams passed | Largest remote gap ms |
| --- | ---: | ---: | ---: | ---: |
| 5v5 mixed FPS paired input at fixed 40 ms each way | 63.91 | 17.01 | 81/81 | 66.60 |
| 6v6 at fixed 40 ms each way | 63.95 | 16.50 | 121/121 | 41.78 |
| 5v5 single taps with 12 ms jitter and 1 percent loss | 64.00 | 16.47 | 1/81 | 104.14 |

Delivery tests use mean rate and p99, so individual spikes can remain in passing streams. The fixed 5v5 offscreen client averaged 143.46 Hz. Median windup 7.26 ms, confirmation 113.50 ms over 34 presses. Ally under 105 cm 125/1146 samples and rival 20/1146. Under jitter, arrival frame p99 deviation from previous velocity was 18.01 cm capsule and 3.96 cm model over 1462 steady samples. Displayed targets matched the server set on 313 of 324 swings, with six extra and six missing contacts. No human acceptance yet.

### Basalt preview 10 and native 95 | 2026-12-16

The private site was updated to f540d6c after local regression, mixed-wire loopback and run 49810631083 passed. The Worker retained all three bindings and the compatibility date. Missing and invalid invitations received 403. The seven-day link returned 200 with the expected HTML prefix. Local mixed-wire acknowledgements had median 22 ms and p95 37 ms. The remote browser captures show front guard and side exposure. No local browser or desktop input capture was needed.

In 48 paired Basalt games per revision across eight training seeds, preview 9 and 10 both produced Dive 21, Brawl 17 and Poke 10 wins. Eighteen results changed winner. Vael deaths rose from 240 over 53.98 alive minutes to 267 over 54.84 minutes. Mean match length moved from 137.15 to 140.18 s. Small exploratory sample.

Native 95 added the guarded contact sound and logged point state during the fight. The fixed 320-frame Sun run survived with 27.5 HP. All 113 Sun frames agreed with the shown title and floor. This replaces the earlier scripted death outcome. With 40 ms each way the packaged mixed-rate 5v5 trial measured 63.96 Hz server, p99 16.43 ms, 81/81 movement streams, 143.77 Hz rendered and p99 7.55 ms. Displayed and confirmed target sets agreed 308/321 times. With 12 ms jitter and 1% loss each way the server measured 64 Hz, p99 16.46 ms. Correction from the archived report, 2/81 streams passed (0/72 client-origin and 2/9 host-origin). The earlier entry counted the 79 failures as passes. Worst remote gap 108.13 ms, target agreement 286/297 and maximum request delay 206.79 ms across 342 presses. These local scripted network conditions still expose stutters. No human sign-off.

### Native 98 | Sun equipment and directional feedback

Build 96 attached ten carried relics and one owner pair but inherited skeletal unit scale and obstructed the camera. Build 97 fixed that scale and still crossed the target with the relic head. Build 98 turns the relic down during extension and moves the crest toward the lower left. The first-person crest and relic have independent scale for the camera. Third person uses the existing body shield and the new hand socket relic. These procedural studies still have visible grip and clipping issues.

A direct inspection of frames 107-114 showed the gold arc crossing reflective trim. The previous gold detector counted that trim. Equipped captures now select saturated red-channel gold pixels (255 instead of 249-255). Area, travel and decay requirements are unchanged. The obstructed build still fails. A fresh 98 extraction passed all 320 frames with 10+1 attachments, distinct stride and expression samples, stereo sound, both arc colors, the target marker sequence and all 113 scoring frames from 207. Six C++ suites and 82 Python tests passed. Scripted 30 fps capture does not measure real-time performance.

Private offline Windows development archive Fracture-Win64-Basalt-014-98.zip, 315960290 bytes, SHA256 eec81aa9c3973641af7cb16a17a4a1b1b4a21f5b6fd0cc48841c086ebee33019. All 44 staged files checked. Manual play may capture the pointer. No human match result.

### Preview 10 hosted timing | 2026-12-16

The initial ten-seat attempt was incomplete. The probe now reports aggregate completion and seat counts on failure without exposing room or invite data. Two subsequent approximately 60-second sessions on one workstation observed combat, 60 Hz simulation and 30 snapshots/s. The server timestamp interval reached at most 34 ms in each sample.

During overlapping workstation activity, 43 of 18,000 client intervals exceeded 75 ms. Median/p95/p99/max delivery intervals were 33.07/38.07/52.72/526.04 ms. With capture and simulations stopped, 63 of 17,990 exceeded 75 ms. Delivery intervals were 33.15/39.15/65.86/198.76 ms and median/p95 echo age was 42/69 ms. Sixty of those long intervals overlapped across all seats. Neither longest event coincided with a local probe stall over 25 ms. These correlated intervals cannot identify the responsible transport segment. Independent connections in different states remain untested. Avoid masking a half-second stall by adding that much routine interpolation delay.

### Unreal build 99 | final contact

The offscreen Sun probe fell on frame 451 to a 27.5 HP hit. The reviewed panel showed front right, on point, 13 hits from three opponents over 11.8 s. The 320-frame stereo probe separately passed both sweep colors, 10+1 attachments, face and leg motion, marker motion and 113 Sun HUD and floor frames. Six C++ suites and 82 Python checks passed. No human playtest or fresh native network benchmark in this pass.

Fracture-Win64-Basalt-014-99.zip, SHA256 d4bef749b23751d30361cbf1b8dbbc5198777490ffea08b2f73ba0bbf7d3faad. Verified 44 staged files, 315962538 archive bytes.

### Build 99 | local listen trials

One offscreen 1080p rendered peer per test, other seats using null rendering. Fixed delay mixed-rate 5v5 reached 63.98 Hz on the server with p99 16.39 ms. All 81 movement streams passed, the longest remote gap was 43.15 ms. The rendered client averaged 143.83 Hz with frame p99 7.63 ms. Twelve-player stress reached 63.91 Hz with p99 16.70 ms and passed 121 streams. The rendered seat averaged 143.57 Hz with p99 7.75 ms.

Under 12 ms jitter with 1% loss in each direction, simulation held 63.98 Hz at p99 16.44 ms. Three host streams passed, zero of 72 remote streams passed. Median remote cadence fell to 48.67 Hz, worst remote gap 95.92 ms. A separate Unreal lab commandlet started during this stress run. Repeat under isolation before attributing the failures. These throughput and cadence checks do not establish human responsiveness.

The isolated repeat after shutting down the animation commandlets measured 64.00 Hz simulation, p99 16.42 ms. Only 1/81 streams passed. Remote median 48.45 Hz with a worst gap of 100.01 ms. This confirms an unresolved delivery problem under the requested jitter and loss.

### Browser preview 11 and local movement study

Private Worker updated to f2beb23 after 25 Node tests, two balance checks, local Forge build and private CI run 49817152948 passed. Original invitation and temporary digest bindings preserved. Missing and invalid codes returned 403, and the temporary invite returned 200 with the matching HTML. The private browser capture showed a 90 degree left hit bypassing Veil, a blocked healer sightline and the fall marker off point. First exchange samples the next five seconds after the first observed elimination, or to recording end for a partial encounter. An open healer lane only checks cover and range. It cannot establish that the healer had time or aim to intervene.

The isolated Fab study retargeted eight clips to Vael, reloaded them and measured 488 poses. The corrected lower ankle envelope was 8.26 to 12.77 cm with zero net root travel. No marketplace asset or retargeted clip was included in the playable builds. This test did not assess visual quality.

### Build 100 | directional run cadence, 16 December 2026

Selected 100 after reviewing the control and two further experiments. The original run cycle advances 30% faster straight ahead and up to 57% faster laterally, capped at 1.8 times playback. Ground movement, collision and hit resolution retain their original code. The optional local Fab study remains a separate project.

Native/sightline.py with --steps --require-plant captured 620 ankle samples per run at 30 Hz with 240 cm/s scripted travel. Moon used --moon --height 1080. Native/shuttle.py accepts the log paths printed by the probes for a phase breakdown. Each cell is mean / p95 / peak in cm per frame at or below 14 cm ankle height. The number of qualifying intervals varies with cadence. Compare these as pose samples, not matched motion at every frame.

| Build | Sun | Moon |
| --- | --- | --- |
| 99 control | 5.72 / 9.08 / 12.25 | 5.78 / 9.65 / 11.17 |
| 100 cadence | 4.85 / 9.51 / 12.50 | 4.73 / 9.02 / 11.76 |
| 101 wider leading step | 4.75 / 9.89 / 13.79 | 4.59 / 9.95 / 14.04 |
| 102 earlier contact with slower cadence | 5.50 / 10.43 / 12.65 | 5.60 / 10.42 / 12.65 |

Build 100 reduced mean low travel on both sides. Sun p95 rose, both low peaks rose slightly and Sun raised peak increased from 18.34 to 20.07. The extra reach in 101 worsened the worst movements. Build 102 retained more slide. Inspect the side-by-side half-speed footage for high knees and residual sliding. No acceptance claim.

Builds 99 and 100 matched within 0.01 on all Native/footwork.py measures at each fixed simulation rate (60 and 144). At 144 the time to 90% speed was 90.28 ms and a full reversal to 90% took 138.89 ms. These exclude input device and display delay. The 320-frame stereo fight passed markers, leg and facial animation, equipment, cyan and gold arcs and 113 scoring frames. The selected build passed six native suites. The Python judge passed 82 tests. No new throughput result or human assessment.

Verified 44 staging files in Fracture-Win64-Basalt-014-100.zip (315965979 bytes, SHA256 c96726682ab4d272fb12055b1925e00584a9bd4ca869731b42ab4c7b441dd85f).

## Native 103 | F6 remote movement gap

UE 5.9 Win64 development archive verified 44 staged files. All six C++ suites and 82 Python tests passed. Mixed-rate scripted 5v5 with fixed 40 ms one way passed 81/81 movement streams at 63.98 Hz host and 16.37 ms p99. Remote-origin worst gap was 40.26 ms. Separate offscreen movie with 12 ms variation and 1% requested loss each way shows 64.0 Hz server and 83.3 ms gold gap at five seconds. Source averaged 59.68 fps, four output frames repeated and none skipped. Visual inspection covers the timing panel. No human playtest or WAN validation. See NETWORKING.md for build 100 directional experiments. The F6 change measures delivery and leaves smoothing untouched.

## Ground acceleration experiment | Native 104

Build 103 used 3400 cm/s squared. Build 104 tried 4400, keeping the same top speed, walking brake settings and compensating air control. Simulated right to left input through Enhanced Input at 60/144/240 Hz reached 90% reverse speed in 116.67/111.11/112.50 ms compared with 133.33/138.89/141.67 in 103. Travel before reversing fell 0.72/0.72/0.75 cm. The first negative step still took 50 ms at 60 Hz. Teammate and opponent slide and retreat tests passed at 60 and 144 Hz.

Local scripted listen 5v5, one rendered peer, mixed frame caps, --taps --require-windup --require-hud --require-eye and 40 ms one way. Jitter adds 12 ms variation and 1% requested loss each way. Correction and camera columns count events over 10 cm. Camera counts are replay displacement after local smoothing over sampled live intervals. Corrections use the engine log, including unmatched returns. A 3349.7 cm correction in the first 103 run began at the last dead position and ended in the spawn area past available authority samples. It is included because the return was unconfirmed. Agreement compares shown and authoritative target sets for actual swings including misses.

| Build and trial | Server Hz | Passing streams | Median / p95 reversal ms | Corrections | Camera | Agreement |
| --- | --- | --- | --- | --- | --- | --- |
| 103 fixed | 64.00 | 81/81 | 97.6 / 117.0 | 93 | 46/33220 | 279/293 |
| 104 fixed | 63.94 | 81/81 | 83.3 / 153.1 | 151 | 41/37300 | 316/329 |
| 104 jitter | 63.89 | 0/81 | 83.2 / 167.3 | 89 | 64/37094 | 312/324 |
| 103 jitter | 63.97 | 0/81 | 97.6 / 139.4 | 42 | 40/37074 | 304/318 |
| 104 fixed repeat | 63.99 | 81/81 | 83.2 / 100.0 | 60 | 30/35120 | 284/298 |
| 103 fixed repeat | 64.00 | 81/81 | 100.1 / 133.9 | 89 | 47/36661 | 300/312 |

Rejected the acceleration increase. Median reversals improved, but the jitter trial saw more camera jumps and a longer p95 transition. Fixed repeats show significant variability. Only one jitter trial each, with different paths and match outcomes. No human feedback.

In 104 the hero died and returned at logged frame 270. The cyan recap border crossed the old floor test region and the ring moved up after the respawn. Sampling the exposed right stripe during death and the ring at the recorded rear spawn matched all 75 Sun frames and all intervening contests. All 320 source frames and the encoded movie decoded with FFmpeg under -xerror after a PNG warning in the original capture. The wide marker test failed. At frames 98 and 99 the focused opponent still had full HP. The health strip then disappeared at frame 100 while the team chevron remained.

## Ground friction experiment | Native 105

Kept 3400 cm/s squared and raised ground friction from 12 to 18, adjusting the brake multiplier to preserve the product 16.8. Compared to 103, reversal to 90% took 116.67/131.94/129.17 ms at 60/144/240 Hz and overshoot fell 1.66/1.60/1.56 cm. Start timing was unchanged. Contact tests passed at both 60 and 144 Hz for both sides.

The 40 ms one-way tap run passed 81/81 movement streams with a 63.94 Hz host. The rendered client failed pacing with a 57.55 ms frame. It was also a poor run for corrections with 183 over 10 cm and 81 camera shifts over 10 cm across 36,373 live intervals. Matched target sets on 303/312 swings. The jitter run passed only 1/81 with the host at 63.90 Hz. It recorded 67 large corrections, 70 large camera shifts in 37,724 intervals and 309/326 matching target sets. Retain normal movement settings at 12. The scripted film exposed a close pass just beyond the initial 220 cm retention distance and a model crossing the camera during the death recap. Three expected Sun samples were obscured on the right while the left stripe remained visible.

## Native 106 | Keep focus through close passes and clear the downed view

Restored build 103 movement in normal play. Extended previous marker retention for visible opponents within 255 cm with a large projected height. A newly targeted opponent takes priority. The client excludes passing models within 125 cm of the downed camera from its own render list. The boundary can cause a visible pop and needs human review. No hit rules changed.

UE 5.9 development archive 86e4b6217b6a81454e3c86fa3b15cecce5d2f11e03e02690e67090e4a5b9f976 verified 44 staged files. Six native suites and 84 Python tests passed. Two 320-frame offscreen recordings passed the stride, equipment, face, sweep, sound, wide marker and point tests. The regular and close-pass runs respectively matched all 113 and 110 Sun frames. The close-pass fixture uses the experimental friction only in the unattended capture. The damaged focus strip tracked from x542 through x500 to x452 at frames 98-100. Visual inspection at 7.60 and 9.94 seconds showed no model through the downed camera where 105 had equipment and hair covering the view.

Mixed-rate tap runs as above. Fixed lag passed 81/81 movement streams, host 63.99 Hz p99 16.45 ms, rendered client 143.90 Hz p99 7.62 ms, maximum movement gap 37.60 ms, target agreement 300/310. The 964 qualifying observer reversals had median transition 97.22 ms. Jitter failed 79 of 81 streams, host 64.00 Hz p99 16.46 ms, worst movement gap 100.05 ms and agreement 294/308. No human playtest, dedicated server or internet validation. Browser build unchanged.

## Native 108 | Guard feedback and pillar encounter

The attacking owner now sees VEIL or DAWN in cyan for damage reduction and FLANK in gold when bypassing an active Veil without Dawn. No damage, angle or cover rules changed. A single replicated outcome byte combines contacts. Mixed sweeps keep the total hit count. Six native suites and 86 Python tests passed. Win64 development archive 4b24a905ad9bb7723b2fe5e6eca1f09edbad6346e90f60408a082315582afba7 verified 44 staged files.

Build 107's isolated opponent kept regaining bot control and damaged the local hero. In 108 the fixture holds its decisions and checks the attacker stays at 320 HP. The 320-frame standalone corner recording showed no marker or hit through the pillar before and after exposure at 254.02 cm. Part of the model can extend beyond cover despite the blocked center. Between those positions four swings from 300.71 cm lost the opponent 9.75, 39, 21.45 and 39 HP. Inspected all six outcomes visually. The script sets positions and timers and directly calls the normal action. It cannot prove natural input or internet play.

Scripted ten-seat mixed-rate tap runs with 40 ms one way and one rendered client. Under fixed lag the host held 63.93 Hz with p99 16.41 ms. Rendered 143.67 Hz p99 7.66 ms. All 81 motion streams passed. Shown and server target sets agreed on 303/313 swings. All 41 owner contact summaries matched the server including 7 Veil reductions. Adding 12 ms variation and 1% requested loss each way yielded 63.90 Hz p99 16.67 ms and 327/337 matching swings. All 35 summaries matched including 11 Veil and one mixed. Neither multiplayer run produced a pure flank or Dawn result. Movement FAILED on 80/81 streams with a 97.24 ms maximum gap. Matching summaries describes observed peer state, not reaction speed or human perception.

## Native 109 and 110 | Local authority and first-person response

Ran ten packaged players against the matching UE editor in dedicated server mode on 127.0.0.1. Native 109 passed all 90 movement streams at both zero added delay and fixed 40 ms one way. At zero delay one confirmation preceded the windup threshold. Variable latency and loss failed all 90. See NETWORKING.md for camera comparisons and server timing.

Native 110 starts the local prep with a small wrist movement. Queued presses get one scheduled activation regardless of whether the release has arrived. Held cycles no longer enter the press handler. The original anomaly was a reliable press received near the cooldown boundary followed by the server assigning a second press number to the scheduled swing. It was not evidence of two hits. The judge associates deferred hits with the original press and still rejects unexpected repeats. The unit tests exercise both release orders and the judge's deferred association. The exact release race was not seen again during the 110 tap trial.

UE 5.9 Win64 development zip ada2f2634e8bf287dd9e6a0e8c308fc27f46807407e76a94deb5bb0125d855fb verified 44 files. Six native suites and 86 Python tests passed. Native 110 dedicated local, zero added latency, all 90 movement streams passed. Host 64.01 Hz p99 17.05 ms. Rendered client 143.96 Hz. Longest gap 34.81 ms. All seven rendered presses showed local preparation on the input frame and server confirmation at median 14.29 ms. This excludes monitor latency.

Separate mixed-cap 5v5 listen runs. With 40 ms one-way delay the pairs trial passed with 162 queued activations, all 34 rendered presses confirmed. Same-frame camera steps over 10 cm fell 60 to 40. With 12 ms jitter and 1% loss each way, 80/81 movement streams FAILED. Camera steps over 10 cm fell 82 to 63, offset samples above 5 cm rose 1001 to 1027. All 37 owner strike outcomes matched. No old versus new camera target changes on 308 swings. Shown and server sets agreed 296 times. One rendered confirmation took 222.43 ms. Separate no-added-lag listen movie Camera110.mp4 averaged 59.26 fps before encoding, included 9 repeated frames and one 56.66 ms frame. Inspected the seven-second view. These are local scripted observations only.

## Build 110 local dedicated input and tick trials

UE 5.9 editor server, separate matching cooked clients on loopback. A direct run from the repository with --server-project, --lag 0 and --taps passed 90/90 moving views at 64.16 Hz server mean and 17.04 ms server p99. Longest movement gap 27.89 ms. All 380 press records joined to server decisions. 336 swings, 335 exact shown/server target sets, 59/59 owner contact reports. The rendered observer confirmed 31/31 with a median of 14.50 ms and a maximum of 28.47 ms. No monitor or human timing measured.

All eight variable delay and loss trials failed movement. See NETWORKING.md for the complete table. Both dedicated 5v5 tap trials joined 380 presses each. At 64/100 the shown target set agreed on 346/360 swings versus 345 for the earlier camera comparison. Observed 49/49 contact reports and 38 rendered confirmations, median 104.54 ms, maximum 125.75 ms. At 96/160 the shown set agreed on 348/357 swings. Observed 51/51 contact reports and 37 rendered confirmations, median 104.27 ms, maximum 236.52 ms, two over 200 ms. Reliable feedback does not establish that the server and the player's view agreed at input time. Separate scripted matches can differ in combat and packet timing.

88 Python tests passed. Test tooling and documentation only. No new client binary, visual review or human validation for this comparison.

## Build 111 bounded Sweep history

Win64 Development SHA-256 6868d8f8a08192aa1e8245bef272b2ed44a75556eec883251753220c5208fdfe. All 44 staged files matched extraction. UE 5.9 editor and packaged builds succeeded. Six C++ suites and 88 Python tests passed. The editor dedicated server and ten packaged clients shared one PC, one offscreen 1080p rendered observer, muted audio and 144 FPS caps. All three local trials joined 380 individual presses each to authoritative decisions.

| Client / delay | Server Hz | Passing movement views | Swing count | Exact sets excluding additions | Exact sets with history | Added contacts shown locally | Owner reports |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 110 / variable | 64.01 | 0/90 | 349 | 331 | 335 | 4/4 | 53/53 |
| 111 / none | 64.18 | 90/90 | 330 | 330 | 330 | none | 46/46 |
| 111 / variable | 64.15 | 0/90 | 326 | 310 | 312 | 2/2 | 45/45 |

All three used server 111. The first comparison reprocessed the saved input and verdict logs. Variable requested 28-52 ms and 1% loss per direction. Exact sets are within-match comparisons. The six additions across both stressed runs matched local geometric checks. Small sample and no evidence yet on defender perception. The second variable trial still had seven local-only and nine server-only targets. Worst stream p99 was 55.62 ms. Rendered median confirmation 104.94 ms under stress and 21.07 ms without added delay. No human validation.

The separate scripted Corner111.mp4 passed the six expected losses in order (0, 9.75, 39, 21.45, 39, 0 HP). Inspected frames 40, 93, 143 and 193. The pillar hides the opponent's center while some equipment remains visible. Veil, flank and Dawn confirmations appear near the reticle. This standalone shot does not exercise remote history.

## Native 112 defender feedback

UE 5.9 editor and Win64 Development builds succeeded. Archive c2c80154ba80cc51de162300270cdd394fa39aa68e114093013b7248721ed347 matched all 44 staged files after extraction. 89 Python tests passed. The owner now receives the latest contact kind in place of the Veil flag. The health panel temporarily displays the server's mitigation or flank result.

Defense112.mp4, standalone scripted pillar check. Injected a 60 ms position trail at a current distance of 316 cm and an earlier distance of 302 cm. With the live ray obstructed the loss was zero. With only the earlier ray obstructed it was also zero. When both were clear, frontal Veil lost 9.75 HP, turned Veil 39, Dawn 21.45 and no protection 39. The attacker and defender codes agreed. Inspected the full frontal frame and HUD crops at frames 142, 192, 242 and 292. The gold Veil, orange flank and cyan Dawn labels were legible, with no special label on ordinary damage. The panel check also passed on the original uncompressed frames. This capture sets poses and timers directly.

Local editor dedicated server with ten matching packaged clients, 40 ms fixed simulated delay each way, no added variation or loss. One offscreen 1080p D3D11 client. 63.81 Hz server mean, 17.24 ms p99, all 90 movement views passed, longest gap 38.73 ms. 380 presses, 325 swings, 315 exact target sets and zero extra contacts from history. 39/39 attacker confirmations matched. The rendered owner confirmed 31 presses at median 104.50 ms. This trial did not independently match remote defender labels. Variable delay delivery, rapid successive hits and human readability remain open.

## Build 113 incoming crossfire

UE 5.9 Win64 Development SHA-256 0ea0694427868cf66a06f810f28225820a30bf98a82d5e6bb0bd6b051f155e32. All 44 staged files matched extraction. Editor and Windows targets compiled. Six C++ suites and 90 Python tests passed.

Crossfire113.mp4 standalone. The late press behind each side of the pillar remained blocked. A 39 HP flank at frame 185 preceded a frontal 9.75 HP Veil hit by 100 ms. The earlier sector 6 and newer sector 11 remained visible together. Inspected the red side arc, gold frontal arc and FLANKED panel at frame 192. Automated pixel checks on the saved frames found both at 192, then only gold at 207. The earlier single-opponent 112 control correctly failed the new check with zero gold pixels. This capture controls the poses, clocks and attacks.

Two loopback runs with editor dedicated server, ten matching packaged clients and one muted offscreen 1080p observer. Fixed 40 ms each way gave 63.81 Hz host, 90/90 passing movement views and 38/38 matched attacker confirmations. 83 defender events gave 81 distinct keys, 77 received as latest and 16 retained, all 16 also seen as latest. With 28-52 ms requested delay and 1% loss each way the host averaged 63.95 Hz, 0/90 views passed, worst p99 gap 55.58 ms, longest 97.14 ms. 26/26 matched attacker confirmations. Of 66 distinct incoming states, 62 were seen as latest and 18 retained, including two seen only in the second slot. Reprocessing both sets of logs showed all six missing distinct contacts across the matches had an adjacent same-tick plain hit. Neither session exercised a network flank. One rendered confirmation took 208.66 ms. The remote evidence covers replication only. Human readability remains unverified.

## Native 115 Silver Veil

Build 114 used warm luminous bands. Its matched 720p fight failed the existing gold Sweep motion and decay check. The first sample already contained 2543 qualifying pixels. Build 115 reduced the glow and separated the hues. The unchanged Sweep test passed with a cyan miss and gold contact, starting the contact window at 133 qualifying pixels. The gold center moved from column 819 to 422 within the sampled area. Inspected six frames from the 320-frame Basalt115.mp4 opening fight. Faces and the reticle remained visible. Multiple nearby guards can still overlap. Equipment, stride, facial pose and stereo checks passed.

Corner115.mp4 verified the six existing pillar contacts and 311 visibility samples. Active rival lighting appeared on frames 63-110. The sampled crimson band covered 0, 172, 166 and 0 columns on captured frames 35, 79, 107 and 131. The older 111 control had zero on all four. Checked Veil115.png for the covered, frontal, turning and flanked poses. These were scripted 30 Hz standalone clips.

UE 5.9 Win64 Development archive SHA-256 db608fb33b7eec964c5e3d4ec7361062a6642b5b61870f3e9887b28ad802efb8 matched 44 staged files. 91 judge tests and 25 pipeline tests passed. Imported Veil into the existing review copy, retaining the previously authored Dawn asset. Verified the Dawn shader source was unchanged. A clean end-to-end rebuild of all art was not performed.

One editor dedicated 5v5 loopback run at 40 ms each way without added jitter or loss. Server 63.99 Hz, p99 17.23 ms. One offscreen D3D11 1080p client averaged 143.93 Hz with a 144 cap, p99 7.60 ms, worst 13.71 ms. Nine peers used null RHI. 90/90 movement views passed. Worst stream p99 21.09 ms. 30/30 attacker reports matched, 8/90 distinct defender impacts missing, all adjacent same-tick events. No real connection, isolated GPU delta, networked flank or human acceptance claimed.

## Native 117 supported flanks

Win64 UE 5.9 Development archive 1ae00e2e08d2d4aa83c559662a6ba5641ca44bbaa176022c2f129239b3ef9542 matched all 44 staged files. Six native suites and 93 Python tests passed. Isolated steering from 228 cm at 100 ms intervals reached an unguarded angle on 7 of 16 decisions against a fixed facing, zero against a tracking defender, for both outer lanes and both ends.

Each row below compares one offscreen scripted 5v5 opening per setting, same build, input schedule and spawn. A disables the side preference and B enables it. Both teams contribute bot hits against active Veil. Associated counts use the same attacker and opposing lane within 1.5 seconds of a qualifying decision. Guard rotation can change the outcome independently. Each trace contained exactly 320, 480 or 640 samples for 10.67 seconds.

| Spawn | Hz | Frontal hits A/B | Bypasses A/B | Associated bypasses A/B | Player alive seconds A/B |
| --- | --- | --- | --- | --- | --- |
| Sun | 30 | 31/26 | 4/4 | 0/2 | 10.67/6.87 |
| Moon | 30 | 33/27 | 4/4 | 0/2 | 7.37/9.47 |
| Sun | 45 | 41/32 | 2/4 | 1/3 | 6.04/6.04 |
| Moon | 45 | 41/33 | 2/3 | 1/1 | 6.04/6.04 |
| Sun | 60 | 29/21 | 0/4 | 0/2 | 6.82/6.82 |
| Moon | 60 | 29/23 | 0/6 | 0/6 | 6.82/6.82 |

First point entry and first damage matched within each pair. First damage ranged from 3.18 to 3.33 seconds. At 30 Hz Sun, close frontal occupancy below 1.5 m dropped from 32 frames to six. All other pairs were unchanged on this measure. Survival and bypass counts vary by simulation rate. These fixed steps are local simulation rates, not network benchmarks. No conclusion about human win rates. Inspected six frames of Basalt117.mp4 including the defeat recap. Equipment, leg and face evaluation, stereo and Sweep checks passed.

Separate automated Dominion rounds with guided returns. The 720p Sun player lost 94.732 to 100, with 11 point entries following 11 respawns. The 1080p Moon player lost 68.492 to 100 with nine returns in ten respawns. The final respawn occurred 15 frames before the result, compared with 82-100 frames for its previous returns. Both result holds, pointer release checks, return arrows and ten-pawn replay resets passed. The scripted input is predictable and does not react to the new pressure.

## Basalt 118 - scheduled bot decisions

One scripted 5v5 opening per spawn, clock and fixed simulation rate in the same packaged executable. Nine bots, about 10.67 seconds each. Old measured from the previous actual decision. New advances the scheduled deadline. Each cell lists old / new. Drift is the greatest accumulated lateness in one life across either spawn.

| Step Hz | Sun decisions/s | Moon decisions/s | Drift ms | Sun bypasses | Moon bypasses |
| --- | --- | --- | --- | --- | --- |
| 30 | 9.537 / 10.000 | 9.506 / 10.000 | 700.001 / 0.001 | 4 / 4 | 4 / 4 |
| 45 | 9.000 / 9.997 | 9.000 / 9.997 | 1055.556 / 11.112 | 4 / 5 | 3 / 5 |
| 60 | 9.798 / 10.000 | 9.813 / 10.000 | 283.334 / 0.001 | 4 / 10 | 6 / 8 |
| 64 | 9.143 / 9.991 | 9.143 / 9.993 | 909.375 / 12.500 | 2 / 5 | 5 / 3 |
| 144 | 9.600 / 9.996 | 9.600 / 9.996 | 425.000 / 5.556 | 16 / 4 | 12 / 4 |

At 64 Hz the longest single interval stayed 109.375 ms. First damage moved from 3.22 to 3.16 seconds. Sun survival dropped from 7.55 to 6.14 seconds and Moon from 7.14 to 6.14. At 60 Hz Moon survived the entire new opening after lasting 6.82 seconds with the old clock. The schedule is more consistent while positioning and combat outcomes remain sensitive to simulation rate. No Wi-Fi or network transport in these runs. Six native test programs and 94 Python tests passed including a synthetic 60-second check at nine rates and a missed-deadline check.

Two 30 Hz guided rounds passed route arrows, result, pointer release and replay reset checks. The scripted Sun player lost 73.150 to 100 at 720p, returning to the point after all 11 respawns. Moon lost 71.117 to 100 at 1080p with 12 returns in 12 respawns. Both recorded 12 defeats. The 720p Basalt118.mp4 capture passed stereo, stride, equipment, face and Sweep checks. Six inspected frames show close shields filling much of the lower view and the defeat recap after the opening. No human playtest.

## Build 119 - paired remote model positions

Dedicated editor authority and ten Development clients at a 144 FPS cap, one offscreen 1080p observer. The trial recalculated positions on the same engine steps without applying them. Both tests used 40 ms requested one-way delay. Variable added +/-12 ms and 1 percent loss in both directions. Each pair is displayed / trial.

| Run | Server Hz | Delivery passed | Mesh error cm | Step change cm | Separation cm | Reversals |
| --- | --- | --- | --- | --- | --- | --- |
| Fixed | 63.87 | 90/90 | .529 / .491 | .521 / .505 | 4.140 / 4.220 | 1161 |
| Variable | 63.88 | 0/90 | .985 / .872 | .736 / .648 | 8.217 / 8.404 | 1054 |

Position columns are medians of stream p99 values during steady movement. All qualifying reversals resolved with no backslide over half a centimetre in either calculation. Eight steps exceeded 5 cm error in both variable calculations. The variable run failed delivery with a 55.73 ms worst p99 gap. The candidate reduces typical high errors at the cost of slightly wider separation. It does not address transport, and has no effect on live visuals.

## Build 122 - Vael Dawn Arc

In the Unreal Development court the carried model is 139 cm high at unit scale. The owner sees it at 48 percent scale. For reference the old kit used roughly 108 cm at 85 and 35 percent respectively. In the new capture the log recorded all ten carried meshes and the owner mesh at the expected scales. The crest is unchanged. No change to input, collision, aim or the server sweep.

Build 120 obscured the hit trail. Lowering the wrist in 121 helped but the observed movement of the gold centroid reached 344 pixels and failed the existing 350 pixel check. The revised arc in 122 passed at 403 pixels for gold and 652 for cyan. Stereo, leg motion, facial poses, equipment and movie checks passed in a 320 frame 720p capture. The 96 Python checks include rejecting incorrect counts and a stale owner scale. Checked the idle view, approach, 16 consecutive opening swing frames and raised guard. DawnArc122.png pairs 118 at left with 122 at right. The head moves partly out of frame at extension and high guard. Large props can obscure nearby faces in the mirror match. No human readability claim.

The scripted 118 and 122 openings matched on point entry frame 62, first damage frame 96, 206 live frames and four bypasses. The package was re-extracted and compared with 44 staged files. SHA256 e30cbce58e302e102e1e960547768bef1f96a3d05683b1b94fcba838980d3798.

### Build 122 mixed frame rates

One dedicated editor loopback test with ten packaged clients capped at 144, 60, 60, 120, 120, 144, 144, 240, 240 and 144 FPS in seat order. Nine clients used null RHI. Seat 9 rendered offscreen at 1080p, averaging 143.85 FPS, p99 7.61 ms and worst 15.00 ms. Server average 63.92 Hz. Variable 28-52 ms requested delay and 1 percent loss each way failed all 90 stream delivery checks. Worst stream p99 gap 66.72 ms, longest 116.32 ms.

Steady mesh error in cm, displayed / trial, by observer cap. At 60 FPS 3.327 / 2.988, 120 FPS 1.235 / 1.113, 144 FPS 1.043 / .903, 240 FPS .672 / .594. Overall median stream p99 separation grew from 8.436 to 8.643 cm and steps exceeding 5 cm error dropped from 23 to 18. Both calculations resolved all 1056 qualifying reversals with no backslide over half a cm. The trial remains a diagnostic.

## Native 123 and private browser preview 12 - team cover

Build 123 archive 46491f12beb2a1ab690b8491bff70862be3de53570145d29849574da94fd5a8a verified against 44 staged files. Six native programs and 97 Python tests passed. Both standalone escort movies used the same six scripted sweeps. Rear losses in order were 39 unguarded, 9.75 screened, 39 outside the lane, 39 with guard turned, 39 from the flank and 9.75 on the swing that defeated the guard. Inspected front and rear views at frames 90 and 140. Both received the expected HUD result. Simulated attack and position overrides isolate the interaction. No real network session or human acceptance for this change.

The close carried dial test changed 83.36 percent of the central square at 720p Sun, 84.30 percent at 1080p Moon, under 0.06 percent at distance and zero on close rivals. The two full Vael mirror rounds were unchanged from 118 on score and point returns. Browser coverage includes a moving projectile source, hitscan, personal and field overlap and reversed player array. Private preview 12 at 891edac passed invite checks. The browser now draws the original Dawn Arc geometry in both views.

## Browser preview 13 - Brawl crossing

Run node Balance/slice/screening.cjs and repeat with --holdout. Each run compares the old formation and the new positioning and guard timing together. Ten seeds, both spawns, 20 seconds per opening, first 5 seconds for the bot order changes. Both teams use each setting, so mirror opponents change too. The script counts the first Brawl team's teammates receiving at least one covered hit per tick. It counts first entries on which cover had already occurred, including the entry tick. No inference about human wins.

Development seeds 1-10 produced cover in 0 / 60 openings with previous orders and 28 / 60 with adjusted orders. The guard initially fired at 10 m against every visible opponent. In a shorter timing study Vael averaged 125 health after five seconds against Poke. Waiting until 7 m against a visible Iven left about 202. The final rule still uses 10 m against a visible Korr. Without either threat Vael retains the usual reactive guard. Only bot commands change.

Held-out seeds 101-110. Each pair shows old / new. Health is the mean at five seconds. Entry is mean first point entry time in seconds across 80 non-tank allies per row. All 80 entered under both settings in all matchups.

| Opponent | Openings with cover of 20 | Entries preceded by cover | Cass HP | Vael HP | Allies' entry |
| --- | --- | --- | --- | --- | --- |
| Dive | 2 / 11 | 0 / 11 | 185 / 213 | 309 / 313 | 2.85 / 2.88 |
| Brawl | 0 / 4 | 0 / 0 | 177 / 214 | 292 / 270 | 3.15 / 3.24 |
| Poke | 1 / 17 | 0 / 9 | 96 / 186 | 243 / 206 | 3.38 / 3.50 |

Only 20 of 240 non-tank entries followed a screened hit under the new orders. The position change can alter incoming fire even without a screened hit. Brawl mirrors received no protection before entry. The AI comparison runs in the browser simulation only.

### Basalt browser | Vael push | 16 December 2026

Run node Balance/slice/counter.cjs and repeat with --holdout. Each group compares 60 paired bot openings of 20 s at 60 Hz with counters disabled or enabled for both teams. Brawl from both spawns faces three compositions over seeds 101-110 and 201-210. Mean Brawl score follows.

| Rival | Initial off / on | Holdout off / on | Holdout exits / pushes |
| --- | --- | --- | --- |
| Dive | 16.54 / 14.80 | 16.08 / 16.85 | 12 / 20 |
| Brawl | 5.21 / 8.06 | 6.25 / 5.86 | 17 / 19 |
| Poke | 11.64 / 13.02 | 11.41 / 14.00 | 17 / 22 |

Exits count living recipients crossing out during displacement, including voluntary movement. The blocks field counts observed charges. Only Poke showed consistent scoring gains. A prior automatic trigger reduced the Dive matchup score to 13.44 on initial seeds. Keep manual timing for human testing. These are short scenarios and give no full-match balance estimate.

Headless Chrome staged duel, two live actors. Confirmed the gold countdown, full axe and shield in first person, opposing Vael visible and the contested point becoming friendly. Loopback Worker measured 29.9 snapshots/s, median two ticks per snapshot, p95 delivery 35.02 ms. Internet play and human reactions remain unverified.

### Native Basalt 125 | 16 December 2026

Windows Development archive SHA-256 1695e773fef085037a1d8cd4259f5fddc46002d05ed62da3fe79028eb0b09691. Verified 44 files and captured 320 frames offscreen at fixed 30 Hz. The normal strike kept the charge and did 39 damage. An opposing guard consumed it and took 9.75. An unguarded stationary opponent moved from x 565 to 725.07 cm and Sun gained 3.1 after leaving contested state. The prompt and score change were visible. The open casting hand looked disconnected from the axe while braced. This capture exercises standalone action dispatch, with no remote clients or physical inputs.

### Dedicated local 5v5 | builds 125 and 126

Dedicated editor server, ten packaged clients at mixed frame caps, one rendering offscreen with HUD and eye checks, --taps --lag 0. Both 31 s runs passed the existing checks. Build 125 delivered all 90 remote streams within the test thresholds. The camera moved up to 7.30 cm in a single correction. Build 126 added --counters, alternating holds of E. Two server pushes from two players matched at both sender and recipient by player ID and timestamp. Authority averaged 63.99 Hz with p99 17.12 ms. Eight camera correction steps exceeded 10 cm with a peak of 27.02 cm. Investigate before considering this smooth. Runs differed in actions and fight state, so the cause is unresolved. No WAN or human results.

### First-person grip | native 129 and browser preview 15

Windows Development SHA-256 9e3330ab1ca60df3423f778851f88476b975d5b2981742d0706b8acf26e0a2e6. Verified 44 staged files. Reviewed offscreen guard, swing and recovery frames. The prior release animation spread the fingers. A wrist-only correction left the thumb extended, and an initial clip allowed the handle through several plates. The final equipped pose uses the same grasp center in both clients. The 31-frame test checks curl and joint clearance. The 320-frame native duel again measured 160.07 cm of travel and 3.1 points gained. Browser build, staged local duel, loopback Worker and packaging dry run passed. Pose work is first person only. No human acceptance or remote smoothness claim.

### Push prediction experiment | 16 December 2026

On build 126 the two receiving players had repeated capsule corrections of 21-39 cm during the push. Build 130 installed matching additive root motion on the recipient using the authoritative move timestamp. One loopback event gave 2.79 cm peak camera correction. The comparison run had no qualifying event and failed. With 40 ms of added delay each way a 43.51 cm camera step occurred, verified against the raw eye file. The initial summary excluded steps over 40 cm as discontinuities. The revised push report counts them and tracks missing samples separately.

Build 131 included an 85 ms lead, smoothstep travel and a center opening scripted with mapped inputs. Ten packaged clients, mixed caps, one rendered offscreen, dedicated editor authority and 40 ms each way on loopback. Three approximately 31 second runs.

| Prediction | Server Hz | Tick p99 ms | Center 60 FPS cap peak cm | Later 120 FPS cap peak cm | Passing remote streams |
| --- | ---: | ---: | ---: | ---: | ---: |
| On | 64.01 | 17.07 | 0.85 | 86.93 | 90/90 |
| Off | 64.03 | 17.10 | 64.32 | no later event | 90/90 |
| On again | 63.78 | 17.22 | 2.19 | 14.17 | 90/90 |

The center check is promising. It has only one control and two treatment samples. The later incident at frame 2798 involved a 15.13 cm engine error at the older acknowledged move at 22.802 s and an 86.93 cm capsule jump after replay. Several players were nearby. Causality remains open. The repeat included one 39.99 ms tick, 13 remote gaps over 50 ms and a slowest 16-tick window at 57.89 Hz. All three passed existing aggregate gates. Those gates cannot certify camera comfort, consistent minimum tick rate or internet delivery.

The extracted 131 package passed the separate 320-frame three-phase duel. The unguarded target moved 160.00 cm. Sun held the point and gained 2.8 during the sampled interval, down from 3.1 with immediate displacement. This small timing difference is an intentional cost of the experiment. Verified the closed grip and control label in frame 284. Archive SHA-256 7dacaa7cb5885bc97c3af90db9b4ce82e342b63493e36bff8afb41c0e9871f16.

### Native movement replay | 16 December 2026 | builds 132 and 133

The new character movement implementation keeps the gameplay timing and separates sweep displacement from steering. Six native suites passed, including motion subdivision at 30/60/64/120/144/240 Hz and a clock rollover case. The 100 Python evidence tests passed. Build 132 moved a stationary opponent 160 cm for a gain of 2.8 in the isolated duel. Two dedicated attempts with the old scripted input had no server push. One pair drifted outside the required alignment and the other stopped roughly five meters apart. Build 133 changed the counter drill to brake by position and correct side drift without changing the gameplay angle or range.

The dedicated editor server hosted ten packaged clients with mixed frame caps, one rendered offscreen and 40 ms added each way. Each run recorded one center push received by the 60 FPS seat. The table includes all camera corrections in each push window.

| Condition | Server Hz | Tick p99 ms | Camera peak cm | Net travel cm | Remote streams passed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Steady | 63.82 | 17.34 | 0.84 | 232.40 | 90/90 |
| Jitter 12 ms, loss 1% | 63.88 | 17.38 | 5.60 | 156.08 | 0/90 |
| Steady repeat | 63.94 | 17.22 | 0.84 | 224.48 | 90/90 |

Net travel includes the player's own strafe. The jitter run failed with median movement delivery 48.71 Hz, worst p99 gap 66.61 ms and maximum gap 111.13 ms. Even steady runs showed other camera steps over 20 cm outside the opening. No later crowded push occurred. The varying scripted approach and fight outcomes prevent a causal comparison with build 131. Keep the crowded incident and loss failure open.

Win64 build 133 verified all 44 staged files. SHA-256 5a50f242bfdfe1b8195902ede3445e17c178a20963bde291b45b5e437cc4c02a.

Build 133 repeated the 320-frame standalone capture. The unguarded opponent moved 160.00 cm and Sun gained 2.8 points. Inspected the Sun control label, hand and opponent in frame 285. No human playtest was performed.

## Native 134 | Release and landing

In two 60 Hz fixed-step packaged films using the same Enhanced Input schedule, raising walking brake deceleration from 2550 to 4200 cm/s squared reduced release-to-rest from 66.67 to 50 ms and travel from 5.62 to 3.84 cm. Both reached 90% speed at 100 ms, reversed to 90% in 133 ms, peaked at 340 cm/s and jumped 89.99 cm over 850 ms. The hand now lags starts and follows through on release. The landing load rises over multiple frames. Changes are subtle in simultaneous playback. The camera is unaffected by this layer.

One dedicated local 5v5 run with mixed frame caps, taps and 40 ms each way passed 90/90 remote streams. Server 64.01 Hz, p99 17.12 ms, worst stream p99 gap 34.80 ms. One push window, 3.48 cm peak view correction. Across play the camera still recorded 29 shifts over 10 cm with a peak of 25.02 cm. No attribution of those shifts to braking. No human feel test.

## Native 135 | Shoulder movement and third-person review

The torso now leans into travel and checks against braking using two smoothed local velocity samples. The head partially counters the lean. Guard and sweep reduce that response. The test-only chase camera shows the same local movement and animation rig in a five-second drill. At fixed 60 Hz the first three seconds reproduced the 134 values. Retreat and return both exceeded 180 cm with the body facing forward. The cape obscures most of one leg and much of the carried axe from behind. This is still a forward cycle with directional leg adjustments. The native review remains distinct from browser play.

The dedicated mixed-rate local 5v5 with 40 ms lag, 12 ms jitter and 1 percent loss failed all 90 remote delivery checks. Median stream 48.78 Hz, worst p99 66.66 ms, longest gap 91.58 ms. The server held 63.89 Hz with p99 17.23 ms. The view recorded 47 shifts over 10 cm with a peak of 26.79 cm. Neither of two push windows exceeded 1.12 cm. Different conditions and builds preclude a direct performance comparison with 134. No claim of human acceptance.

The front-view shuttle passed its existing bounds over 568 directional samples and 620 ankle samples. Across 288 near-floor intervals at 30 Hz, mean ankle travel fell from 5.65 cm before the existing foot constraint to 4.85 cm after it, with a 9.51 cm p95 after correction. This compares stages of one pose evaluation, not builds. Near-floor samples include moving feet. Sliding remains visible. The next animation comparison should isolate planted frames and evaluate dedicated lateral starts and stops.

## Native 136 to 137 | Lateral stance trials

Used the same isolated 240 cm/s route, 30 Hz, front view. The signed sidestep clock reversed with the pawn. Build 136 combined the new arc with the old forward foot prediction, reaching 3.43 cm movement in a loaded interval. The sun mean across all low ankle intervals dropped to 3.34 cm but peak rose to 15.63. In 137, limiting the lateral hold to consecutive stance samples brought all 75 loaded intervals on each team to zero movement at logged precision. Both runs still showed p95 12.09 cm across the broader low samples, up from 9.51 in Sun 135. These were rejected experiments. The 1 cm loaded-foot check alone misses drift as a foot lifts.

## Native 138 | Sidestep recovery

The lateral arc now ramps world speed over the first and last quarter of each swing. A wider stance leaves room to accelerate and brake. Six C++ suites plus 101 Python cases passed. Windows Development archive SHA256 4c87042ffcaaed5c2f884e159e00188c19f2b9cfc58f983b1413c0a7c13b0b3f verified against 44 staged files.

| 30 Hz route | Low intervals | Mean cm | p95 cm | Peak cm | Raised peak cm |
| --- | --- | --- | --- | --- | --- |
| Sun 135 | 288 | 4.85 | 9.51 | 12.50 | 20.07 |
| Sun 138 | 284 | 2.93 | 9.67 | 14.64 | 20.07 |
| Moon 138 | 288 | 2.93 | 9.72 | 12.99 | 22.24 |

Each 138 run logged 342 lateral samples, 39 consecutive loaded intervals on one leg and 36 on the other, with no horizontal motion at recorded precision in those intervals. In Sun the mean near-floor movement to the right fell from 5.58 to 2.53 cm and to the left from 5.77 to 1.71 cm. Backpedal rose from 4.00 to 4.62. Forward remained 3.45. The low population changes with the animation. In sampled half-speed footage the stance is wider with less high stepping. Entry into the sidestep, especially after forward travel, still needs attention. No change to the capsule, steering, server tick or browser. No network or human result for this revision.

The separate 60 Hz packaged chase repeated 135 timings including 50 ms stopping, 3.84 cm braking travel, 133.33 ms reversal to 90 percent and 850 ms airborne. The rear view continues to obscure the left leg under the cape.

## Native 139 and 140 | Straight strides and pivots

Ground travel now uses one axis rotated at up to 7.5 radians per second. Projecting movement onto the axis preserves signed progress when backing up. At full speed the stride covers 160 cm longitudinally or 120 cm laterally. The initial attempt slipped up to 15.08 cm in a single loaded turn despite passing the isolated straight and diagonal math tests. A one-frame disagreement between body and foot direction also left a 7 cm skip on a reversal.

Build 140 pivots on the loaded leg when it can reach the previous contact and lifts the foot for a 120 ms recovery when the new track falls beyond it. Both normal shuttles and a separate angled route passed the 1 cm stance check. The maximum low-ankle interval was 15.98 cm in Sun and 21.77 cm in Moon. During recovery both ankles exceeded 14 cm for up to three consecutive frames. Review these transitions separately from consecutive loaded steps.

## Native 141 | Ground movement and turns

Limited the world travel of the recovering ankle near the floor. Six native suites and 102 Python tests passed. Windows Development archive SHA256 0411ea733cde21a4e709135ee699f24753812d6f57e01e90d25ec5376112ca16, 44 staged files verified.

| 30 Hz shuttle | Low intervals | Mean cm | p95 cm | Peak cm | Loaded intervals |
| --- | --- | --- | --- | --- | --- |
| Sun | 294 | 1.73 | 8.17 | 11.70 | 156 |
| Moon | 293 | 1.71 | 8.14 | 10.26 | 162 |
| Sun angled finish | 293 | 1.75 | 8.17 | 11.70 | 155 |

All three runs matched 620 support records with final ankle transforms. Maximum recorded movement during consecutive loaded frames was 0.0001 cm, near the log precision. Both ankles exceeded the 14 cm cutoff for up to three consecutive frames per run. In the Sun shuttle the mean low backpedal travel was 2.22 cm versus 4.62 in 138. Forward was 1.21 versus 3.45. The right strafe improved to 1.50 from 2.53 and left worsened to 1.92 from 1.71. Low samples change with the pose. The flat fixed-speed fixture and half-speed comparison cannot establish human preference or performance over a network.

A separate 320-frame 5v5 Sun opening with nine scripted bots recorded 346 overlapping leg pose samples, 1917 face samples, ten carried equipment sets, one local pair and stereo peak 0.236. The capture passed the stride, face, equipment and audio checks. Sampled frames show close-range occlusion and repeated Vael silhouettes. It is a single hero drill without roster or human acceptance.

## Native 142 to 144 | Sera in the offline opening

The first cook rejected a reserved shader identifier. Corrected the generated materials and source before packaging. In 143 the Sun film passed and Moon failed audio/arc parity on its last miss. The old cancellation test handled confirmed contact only. In 144 a missed interruption must show an authoritative zero-target event and local swing sound on the same frame, positive player HP then zero HP with a down cue exactly one frame later, and no subsequent arc. Missing confirmation audio alone does not qualify.

The private Windows 144 archive verified 44 staged files, SHA256 a1d11fa0bde8dd87bf7471ee726ed1889b9bcd6aed7c996de9e68dfa9465171f. Six native suites including 17 sound patches, 104 Python tests and 20 Forge tests passed. The Sera FBX round trip retained four meshes and 19 joints. The shared Vael skeleton asset hash was unchanged. The staff uses the shared accessory joint. Development footage shows a distinct silhouette and a stiff arm pose. The temporary material gives the outfit a nearly monochrome team tint. This is not final character art.

Two 320-frame fixed-step films at 30 Hz passed the support checks. Each had eight Vael bodies and two Sera bots. From Sun, the two Seras delivered 59 direct heals and seven damaging pulses. From Moon, 58 and eight. Sanctuary restored approximately 286 and 373 combined HP respectively from rounded samples. Both recordings contain all three directional cue types. The local Vael registered contact on 11 of 11 scripted swings from Sun and one of 11 from Moon. This large difference merits a closer look at targeting and paths. These scripts cannot establish faction balance, human enjoyment or competitive viability. The support option is standalone only. No change to the browser service or network roster.

The original Vael-only fight also passed the packaged build 144 regression run with stride, equipment, face and stereo audio checks.

Build 144 movement comparison. CaptureFight holds forward through frame 104 and never steers or turns. At frames 134 through 286 sampled every 19 frames, both players stood 29.97 cm from center. Moon had a rival 2.06 m away but the nearest pawn within 45 degrees of forward was 4.62 m away. Sun had a rival 2.12 m away and a pawn in that sector at the same distance. Front includes allies. The script leaves Moon facing empty space at close range. Preserve this fixed-heading control and compare against a moving, turning drill before tuning reach or damage.

## Build 145 - wing movement during recovery

In 5v5, Vael wing bots can step toward an exposed shoulder during recovery against a slow opponent. Center holds, guard decisions retain priority, and separation and rim checks still apply. No player input or damage changes. Six native suites and 105 Python tests passed. Windows archive 6043234cac69993f9bfc6a0924cb556c0d72be30477f68a2552794ea45537657 verified 44 files. Both standalone support films passed the 320-frame pose, equipment, face, audio and support checks.

Compared the fixed-heading 30 Hz recordings with 144. Count consecutive live frames with a rival within 310 cm and its nearest range within 1 cm of the first sample in each run. Longest runs were Sun 170 to 120 frames and Moon 162 to 171. This measures range, not identity or lateral travel. Independent leg samples rose from 87 to 295 and 101 to 188 across all visible characters. Moon still faced an empty forward sector in 185 of 201 close frames and connected once. Sun had zero empty close frames and ten confirmed contacts. Sampled footage shows a large foreground obstruction around five seconds on Sun and action outside the Moon view. These results are mixed. Keep the fixed control and add a separate moving, turning player probe. No multiplayer or human acceptance claim.

## Build 149 - player turn gain and strafing

The first moving test in 146 collided with the older CaptureFootwork mode. Build 147 used a distinct CaptureFightWeave switch. Both 147 films measured 7.2 degrees of yaw for all 144 requested 24-unit deltas per side. The settings menu and CourtAim expected 2.88. BaseGame.ini supplied legacy 2.5 yaw and -2.5 pitch multipliers. Disabling legacy scales changes live player look gain and vertical polarity. Check physical mouse direction manually. Existing sensitivity values are retained.

148 failed to cook after a Zen oplog error. 149 used a process-only UE-ZenDataPath on D. Verified 44 files from Windows archive a253790796cf72ff17e57f4b08fd27a6d27380fc482c8b51e4ab5e19d7fb269d. 106 Python tests passed. Both new 320-frame 30 Hz standalone support films passed. Each had 72 turns in each direction, 2.88 degrees yaw and 0.36 degrees pitch per requested frame within 0.01 degrees. Initial lateral speed exceeded 100 cm/s after one frame and after two frames on each of six reversals. These are Enhanced Input samples, excluding device, display and network delays.

Both moving scripts contacted on 11 of 11 swings. The nearest rival range stayed within 1 cm for at most 23 frames on Sun and 10 on Moon. Sun died and Moon ended at 147.5 HP. Input patterns differ from the fixed-heading control, so these results do not isolate sensitivity effects or establish balance. Sampled films show repeated lateral crossings and close silhouettes overlapping the view. The 145 sleeve still crosses the right side on recovery. No arm change here.

## Build 150 - vertical look and the first-person sleeve

149 verified the magnitude of MouseY but its test assumed the wrong default polarity. The installed UE 5.9 SceneViewport.cpp subtracts CursorDelta.Y, so positive MouseY already means up. Normal look now adds positive pitch and the invert option negates it. The trace test explicitly rejects an inverted sequence. Six native suites and 106 Python tests passed. The 30 Hz Moon support weave passed 144 signed yaw and pitch checks with six two-frame lateral reversals. These inputs enter Enhanced Input directly. No desktop mouse capture or human confirmation.

The cuff rose across the right side when the projected wrist direction changed during recovery. A temporary downward bend guide keeps the same grip pivot and endpoint poses. Compared the 720p Sun support control to 145 at PNG indices 164, 183, 202, 221, 240 and 259 plus three frames either side. In the upper-right crop (960,80) to (1260,390) the peak fraction of grayscale values below 48 fell from 82.0% to 46.3%. Six of 42 frames exceeded 60% before and zero after. Visual inspection around 164 confirmed the sleeve flash disappeared. This metric depends on this scene and framing. Both support films passed stride, face, gear and stereo checks. Windows archive ad0da00cf57304a15a5e4ff57214797fabb5cf8d72afcb9f6bb3ff550b64093d verified 44 files.

## Build 160 - proportions and playable Sera

Measured the generated GLB rest meshes using vertices grouped by strongest bone weight. Head vertices spanned approximately 150-182 cm for Vael and 149-178 cm for Sera. Boots begin around zero. Vael's torso group spans about 97 cm horizontally. These are approximate proportions and exclude separate hair and crest groups. The new review mesh scale is 0.94 horizontally and 1.075 vertically, with a relative head joint multiplier of 0.84 before expression animation. The mesh origin, 192 cm tall capsule, camera, 96 degree default view and 625 cm point radius are unchanged. Compare the same Sun Vael opening from 150 and 160 and the same Sera opening from 158 and 160. The silhouettes look taller and the first-person focus is smaller. Armor is still broad and the cast still uses a shared glove and shared third-person motion. Exact visual alignment against the capsule and foot placement during every animation remain unproven.

In 157 Sera ran into the center, took lethal damage before casting Sanctuary and returned at 180 HP. Changed the offscreen player approach to stop behind allies and corrected the expected owner equipment for this role. 158 passed with a gray placeholder focus. 159 rejected a shader keyword. 160 used the corrected M_Pulse material for the orb and beam. Cook verified 44 files from Windows archive d7f9617379006d64a60f08c2ebdbf0ee6ad43d0465130e7817826f956b3523d8. The existing review received the material via a direct commandlet repair. The fresh pipeline wrapper still needs an end-to-end run.

Three 320-frame 30 Hz films passed on 160. Playing Sera from Sun with automated aim produced 12 direct heals, 14 hits and 59.39 HP of field recovery. Moon produced 12 heals, 13 hits, one full-health interception and 101.31 HP of field recovery. Each local caster produced one Sanctuary cue despite two key presses. The Vael owner regression with two Sera bots passed. The aim script is limited to offscreen unattended captures. No human acceptance, network Sera, full ability kit or competitive role composition claimed.

## Build 161 - offline hero selection

Windows archive e9ba11538c540c69b921cf6c5d05579a9020f2fc8667862edeb027e5d4cbae1d matched 44 staged files. The 320-frame unattended menu recording passed six selection and five controls checkpoints. Confirming Sera then Vael restored full health at the correct spawn for each. Each rebuilt roster had ten pawns, one human and a Sera on each side. Reviewed the pending choice warning and both owner views. No interactive mouse test.

Separate 30 Hz fixed-step films for both owners passed stride, face, equipment and sound checks. Sera had 12 direct heals, 14 hits and 59.39 field recovery. Vael showed ten sweep visual triggers. Traced bot decisions averaged 10 Hz in each run. This does not measure server tick or real-time performance. Vael frame 79 still shows similar apparent heights despite the tank's heavier build. The repeated capes obscure leg motion in the Sera view.

## Build 163 - leg proportions and equal-depth comparison

Rejected 162. Its local leg offsets ignored parent scale. Knees separated from boots even though ankle and head positions were plausible. The diagonal shuttle failed. Build 163 measures each segment through the parent transform chain before extending it. Added knee checks to the lineup fixture. The mesh receives 6 cm extra leg reach on Vael and 2 cm on Sera in component space. Sera uses 0.84, 0.89 and 1.035 mesh scale. Gameplay camera, capsule and point radius are unchanged.

Verified 44 staged files from archive 4183b81fb3883027ed7599f2977dae260555d56738f1f97445ae95d029309856. The same held pose seen from three angles showed a head joint height difference of 10.27 cm and a pelvis difference of 8.04 cm. Reviewed front, side, rear and the fighting approach at frame 79. Boots and knees appear connected. The height difference looks smaller during combat. Vael's carried equipment overlaps his face at some angles. Armor and capes still obscure stride.

The diagonal shuttle passed with 568 steering samples and 620 ankle samples. In 293 near-floor intervals the contact correction lowered mean travel from 2.11 to 1.99 cm per frame. The 95th percentile increased from 7.68 to 7.75 cm. Those figures compare the solver input and output on 163, not two builds. The 30 Hz scripted Vael fight with Sera bots passed stride, facial pose, equipment, sound and sweep checks.

The 60 Hz offscreen chase measured 100 ms to 90 percent speed, 133 ms to 90 percent reversed speed and 50 ms to stop. Air time was 850 ms at a 90 cm apex. The cape hides most of the left leg from behind. The reference shows more independent movement between the torso and trailing fabric. The chase camera follows the capsule vertically. This is a motion diagnostic only.

## Build 164 - cape response and healing continuity

The existing cape and tip joints now follow local travel, yaw rate and descent with separate critically damped rotations. The lower joint has 86 percent scale. Healing a living hero no longer clears stride, blending, balance and contact state. Defeat and revival still reset motion. Six native suites passed including the reset predicate and spring checks at 30, 60, 144 and 240 Hz. 110 Python tests passed.

Verified all 44 files in Windows archive 689ce0d0cc698e81327f85c818628fed7a0b38749a4e291e8f848a47c651ec9f. Compared 60 Hz chase recordings from 163 and 164. More boot visibility during strafes and jumps, still a broad sheet in retreat. Applying Native/footwork.py cloth_motion to the 164 trace gave mean lower joint Y relative to the anchor of -10.77 and +8.55 cm in right and left strafes. X moved from -14.04 cm at apex to -27.52 cm in descent and -8.40 cm at rest. These values include torso and clip motion. The test does not check fabric intersections. Stop time 50 ms, air time 850 ms and apex 89.99 cm matched 163. The diagonal plant check passed. Sera's 30 Hz fight passed with 12 direct heals, 14 hits and 59.39 field recovery. No human or network validation.

## Build 166 - Sera's Grace and Daybreak

Build 165 recorded a phantom final tick below log precision. The overlap calculation now ignores the rounding remainder and caps credited time at the frame delta. Moved the test burst earlier because only 0.1 HP was missing from the nearest ally. Verified 44 staged files in archive 92e1e3343844ef1d03e1ec0fda4856660b9f2169ee2a11341877b223625bd63c. Six C++ suites passed including 19 sound cues, range and blocked visibility predicates and integration at 30, 60, 144 and 240 Hz. 111 Python tests passed.

In 320-frame fixed 30 Hz fights, Grace restored 35.167 HP to an ally and 6.267 to Sera from each spawn. Daybreak restored 182.03 HP across three Sun teammates and 212.92 across three Moon teammates. The measured self window was 2.9997 seconds after rounding. The offscreen test supplied full charge once and applied simulated pressure to Sera during windup. Pressure cleared on the first active tick. Both owners had one successful cast and one sound per ability despite retries and an early X press. Reviewed the casting and active HUD, colored boundary and owner prism. These short captures do not test ordinary charge progression, a real pressure source, healing through specific map obstacles or human readability. The boundary shares Vael's Dawn geometry.

The Vael regression with two Sera bots passed and recorded two remote Grace cues. The menu test passed five controls and six selection checkpoints. Inspected the Sera controls line and both cooldown displays in the packaged game.

## Builds 168 and 169 - mixed Brawl and healing pressure

Cass uses Web/rig.js, Web/cass.webp and Web/regalia.webp. Blender verified 8,075 imported vertices, five mesh sections and 18 joints. The Unreal commandlet preserved the review skeleton hash. The existing Sera export also round-tripped through Blender with 11,665 vertices. The pinned Vael GLB remains untouched. Build 167 failed on a shadowed variable. Build 168 verified 44 files in f560ff79b11ec6ed467633f00d2d960c3130a763a7cb996fcaec2128b458b06a. Both menu switches restored one Cass and one Sera per side. Three Vaels per side remain. Cass is bot-only and uses the existing animation clips and sweep sound. No packaged Crucible activation was tested in these short captures.

In 168 the two Cass bots made 70 contacts beyond Vael's 310 cm sweep, including 25 second targets. Vael's center approach took 210 fan damage over 14 contacts and went down at frame 240. The turning run took 122.5 over six contacts and went down at 270. The latter's last swing and hit sounded at engine frame 266, the player was alive at 267 and down at 268, the first eligible visual frame at 30 Hz given the 35 ms minimum. Updated the checker to recognize this sequence with fixed-step, owner, contact and health evidence. Rechecked the recorded mix and encoded the 320 frames. This comparison changes aim and position together. It does not isolate causation.

The original Sera script from both spawns failed field coverage in the mixed roster. Both stayed at 180 HP and cast Sanctuary without healing anyone. Sun recorded 13 direct heals and eight pressured pulses. Moon recorded 14 and four. A direct Mend from 238.93 to 261.33 confirmed the 22.4 reduced amount. Verified pressure timestamps against the opposing Cass's fan contacts.

Build 169 verified 44 files in c49a39f7914f779db0388cf49d919046a88f765586c520ef53e051137fd6d856. Changed only unattended movement and the round reset health check after 168. Holding forward another 0.5 s before stopping moved Sera from about 5.30 m to 2.89 m along the long axis from center. The near run passed from both sides. Sanctuary recovered 144.922 HP across three teammates on each side plus 35.017 on Sera using rounded logged ticks. Sera's minimum health fell to 145 on Sun and 110 on Moon. The two Cass bots recovered 122.325 HP through Temper in the Sun run and 91.35 in the Moon run. The healing penalty and Cass's fan are visible, though stacked allies and equipment still hide the caster. Six native C++ suites and 112 Python tests passed. These are scripted fixed 30 Hz captures. No network, human acceptance or server performance claim.

## Build 172 - playable Cass and approach distance

The direct entry test on 170 spawned Vael even though the menu worked. Initial possession preceded animation loading. Build 171 reapplied the choice after loading. Cass then advanced through frame 91 and died before the scripted Crucible. On 172 the input ended after frame 74. At frame 128 Sun Cass had 174.746 of 215 HP. The third-person model also gained a five-leaf fan. These are scripted observations from separate packages with no human input.

Verified 44 staged files from archive bd7011e2623c23cfa6ea38f7aaf0f33c2047c5a87dbce6f17aa5b0387cc469d1. The 320-frame 30 Hz Sun run registered 25 local contacts including 11 during full fan, and 22.706 HP of Temper recovery. E, R and X each triggered once despite repeated input. The test sets charge once at frame 127. The film includes the captured stereo mix. Reviewed approach, cross-body attack and shield congestion. The fan crosses the center during the cut. Close shields and axes can hide faces. The cast still shares body animation and the carried fan uses a fixed spread. Combat readability, earning Crucible, networking, frame pacing and human feel require separate testing.

Moon Cass registered 27 contacts including 13 during full fan and 22.706 HP of Temper recovery. Reviewed the warning from the other spawn. Cass checks passed. The combined Moon run failed the Sera coverage requirement. Moon Sera recorded 33 heals and no offensive pulse in this interval. Sun Sera recorded 28 heals and five offensive pulses. Keep this failure visible when comparing further runs.

Build 172 passed the scripted menu cycle Vael to Sera to Cass to Vael, including the two Cass selection checkpoints. The local regression run passed 113 Python tests and six C++ suites.

## Builds 173 and 174 - faster strides and Cass's cut

Build 172 used a 560 ms upper-body clip for a repeat interval as short as 252 ms. Build 173 kept the underlying travel clip and applied a 245 ms fan cut. The carried leaves now open during attacks. During the first approach the fan crossed the face at peak extension. Build 174 lowered the cut. Inspected frames 90 through 92 from both revisions. At 92 more of the face is visible in 174, though the leading leaves still obscure the face briefly at 91. The low-detail third-person grip and the common running posture still need work.

The steady straight-run solver now lengthens a fast stride during flight. At 539.5 cm/s the calculated forward cycle drops from 3.37 to 2.70 cycles per second. The motion suite tests the steady target positions and period at 30, 60, 144 and 240 Hz. This does not measure slipping during turns or the real display refresh rate.

Build 174 verified 44 staged files from 080f12607cabed38e3a7fb054334162394dd72d787863c6e555f2be61e84ebbe. The 30 Hz scripted Sun run passed with 161 evaluated arm poses. Comparing 172 to 174 yielded identical logged payloads for 320 owner samples, 320 approach samples, 51 fan hits, six Cass casts, 66 pulses and 344 Sanctuary events. Captured a five-second quarter-speed comparison from frame 78. The run used injected ultimate charge. The earlier Moon support coverage gap is still open. All six C++ suites and 115 Python tests passed.
