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
