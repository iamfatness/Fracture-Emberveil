# 5v5 balance trials

## Pilot evidence

Node 24.13 on Windows, 60 simulation steps/s, two isolated CPU workers. The browser, network and human experience are outside this experiment. Compare c941ace with 70f8a1d using eight phases each, both maps, all three distinct pairings and both spawns. Each run has 96 games. The independent candidate holdout uses eight other phases. A 288-game intervention smoke test repeats 24 of the candidate controls. This makes 576 rows, 552 unique engine and scenario combinations, prior to regression checks. Each JSON report in Balance/slice contains the SHA-256 of the loaded world.js bytes. Line endings affect this hash.

| Basalt Court, seconds unless specified | v0.13 | Candidate | Candidate holdout |
|---|---:|---:|---:|
| Mean round |102.23|106.00|107.25|
| Opening contact |1.48|1.68|1.65|
| Opening ring entry |3.62|3.81|4.07|
| First elimination |4.85|4.47|4.57|
| Death to revival |4.46|4.44|4.45|
| Death to renewed contact |5.46|5.58|5.65|
| Death to ring |7.65|7.63|7.67|
| Three down to three on ring |12.76|10.68|11.94|
| Completed team recoveries / breaks |214/258|250/289|242/278|
| West wins / 48 |23|21|24|
| First elimination team wins / 48 |25|20|22|
| Dive wins / 32 |19|20|27|
| Brawl wins / 32 |16|21|14|
| Poke wins / 32 |13|7|7|

Poke's decline reproduced on the holdout. Foundry was unchanged in the matched control, where Poke also won just 8/32. Test the same groups on both sides, first with default plans and then allowing free off-angle choices. Check whether the long-range players can see from cover, return safely and contest without abandoning all range. Human observations should drive the next map revision. The small pilot cannot separate all effects of the simultaneous map, movement and protection changes.

## Repeatable runs

Run at repository root in PowerShell. Use fresh output paths in the local temporary directory. The runner refuses to overwrite data. To reproduce baseline.json, run the same harness with the c941ace Web/world.js in a separate checkout. Use 8 pilot holdout for holdout.json and 2 full train for variants.json.

~~~powershell
node Balance/slice/check.cjs
python -B Balance/slice/test_replay.py
node Balance/slice/run.cjs "$env:TEMP/pilot.jsonl" 8 pilot train
python Balance/slice/report.py "$env:TEMP/pilot.jsonl"
~~~

For a major pass freeze the candidate and record the engine hash. Use 8,640 training games, then 1,728 unseen reserve games. Keep reserve results sealed until decisions are fixed and retire that seed block after inspecting it. Never combine these with the eight exposed pilot holdout phases.

~~~powershell
node Balance/slice/run.cjs "$env:TEMP/train.jsonl" 60 full train
python Balance/slice/report.py "$env:TEMP/train.jsonl"
node Balance/slice/run.cjs "$env:TEMP/reserve.jsonl" 12 full reserve
python Balance/slice/report.py "$env:TEMP/reserve.jsonl"
~~~

## Interpretation

- Each phase gives three matchup pairs per map. The treatment alternates between the two rosters by phase and follows its roster across sides. Use even seed counts. Compare each variant win indicator against its matching reference, excluding timeouts after 720 seconds. Worker scheduling changes line order only. Treat phase as the unit for uncertainty. Two mirrored games are correlated.
- Shared tactics applies Brawl orders to both rosters. Five substitutions replace one slot at a time with the unused same-role hero. Outcomes include hero-specific bot decisions. Inspect raw rows grouped by original composition before attributing a change to an individual hero.
- Noisy DPS adds sinusoidal yaw error to the first DPS. Slow DPS holds its decisions for 200 ms. Team novice combines both effects across all five players. Delayed skills allow signature and secondary commands for 0.5 s every 1.5 s. Staggered ultimates suppress simultaneous team casts. These probes are sensitivity checks. They do not model human skill distributions.
- Contact means dealing a primary hit, receiving damage or landing a direct heal. Opening contact starts at match start. A returning projectile can count after revival. Opening ring entry counts first life only. Back and ring measure time since death to first contact or entry after revival. Unfinished intervals are omitted and sample counts reported. A team break starts with three dead and stays open until three allies occupy the point simultaneously. This is a regroup proxy. No voice coordination is inferred.
- Contacts per shot includes multi-target sweeps and heals. Healing per living minute uses realized recovery including self-heals. It cannot estimate overheal. Elevation and point time are fractions of living ticks. Ultimate overlap counts activations while another ally is active. First-elimination wins exclude simultaneous cross-team trades. Statistics use means and nearest-rank 90th percentiles.

## Human evidence

With consent, export a local replay and run python -B Balance/slice/replay.py followed by one or more local file paths. The tool prints only aggregate local-slot data, rejects controller and hero changes and labels partial rounds. Sample spacing and late joins affect durations. Check that the local slot belonged to a real participant. Keep raw files out of Git. Record map, build, team, input device, latency, confusion at first death, preferred route and willingness to replay separately. No human results were supplied for this pilot.

## December 15 major pass and formation experiment

The first development preview at 652707c used engine SHA-256 21d58c8f7cdab7614447ca2d4444c67acc7a61def0a3a569a4f02b41c103dc7c. Six workers completed all 8,640 training and 1,728 reserve games with no timeouts. See train.json, reserve.json and matchups.json. The 10,368 total includes interventions across both maps. It does not represent 10,368 independent baseline games. The training seeds include pilot phases.

On Basalt the original Poke roster won 60/240 training and 10/48 reserve games. Against Brawl alone it won 20/120 and 2/24. Shared tactics gained 39 wins while losing 14 previously won Poke games among 120 matched training interventions. Reserve gained seven and lost three among 24. Both teams changed tactics in that diagnostic.

Run node Balance/slice/formation.cjs to isolate the Poke setback using new phases 3100001 + 37j for j from 0 through 23. The default 1.5 m offset outside the radius yielded 18/96 wins. Zero yielded 35/96. A 0.85 m inward offset yielded 46/96. These are formation targets along the approach axis, subject to lateral spacing, drift and other behavior. Damage and healing were unchanged. See formation.json.

The second preview uses the inward offset for Basalt 5v5 alone. The confirm split starts at 5100001. Run node Balance/slice/run.cjs output/fresh.jsonl 24 pilot confirm then python Balance/slice/report.py output/fresh.jsonl. The resulting 288 games include 144 per map. Basalt wins were Dive 47/96, Brawl 52/96 and Poke 45/96. Foundry retained its own behavior and Poke won 36/96. No timeouts. See confirm.json. Retire all observed seeds when making further decisions. Another major pass should use new seed blocks. The major.ps1 script currently reproduces the historical seed schedule in a new output folder.

## One online round from multiple clients

Ask consenting players to choose Review round and Export JSON before starting another match. Place only exports from one 5v5 round in a private folder outside the repository. Use at least two different player slots. Start a new folder for every rematch. Do not send invitation links with exports. Run locally from the repository root.

~~~powershell
$files = (Get-ChildItem -LiteralPath "$HOME/FractureReviews/round-01" -Filter '*.json' -File).FullName
python -B Balance/slice/session.py @files
python -B Balance/slice/test_session.py
~~~

The report uses the shared server tick at 60 Hz. A repeated world sample counts once. Each local slot contributes at most one acknowledgment per tick. Shared frames count all extra copies after removing within-file repeats, including duplicate local samples. The duplicate counts overlap. Contradictions in metadata, shared state, repeated local samples, cumulative scores or counters stop analysis. Rerun with the known matching exports. No file names, player names, invitation keys or arbitrary metadata appear in the report.

Current online exports include an independent random identifier renewed on the first join after the room empties. The analyzer requires matching identifiers and overlapping recordings. It omits the identifier from reports. A conflicting or missing identifier in a tagged set is rejected even with --same-round. Matching identifiers are for grouping only and cannot authenticate edited files.

Legacy untagged traces must connect through at least two shared matching ticks by default. Even a matching opening cannot prove that two exports came from the same match. If client sampling offsets prevent overlap on exact ticks, verify the round independently with participants before adding --same-round to the command. This permits offset sampling across overlapping recording windows. It cannot bypass contradictory evidence. The tool never shifts timestamps to force agreement.

- Check firstSecond, lastSecond, completed and skippedSeconds before comparing rounds. Intervals over half a second are excluded. Shorter intervals use the earlier snapshot. Late joins and short events between samples limit precision.
- Human slot-seconds count the time each server seat had a human controller flag, including death waits. Multiple clients can share the same seat over time. Exporting slots, human-controlled seats and unique people are different quantities. Team totals include the role subtotals. Controller flags cannot distinguish automation or inactivity. Team plans describe the chosen strategy and may include hero substitutions.
- A missed return means another death before reaching the ring. Gaps, controller or hero changes and the end of a recording censor an outstanding return. Only observed completed intervals contribute to means and nearest-rank p90. Team regroup includes bots and measures a transition to at least three dead followed by at least three on point. A break underway at the first sample has no measurable start.
- Sampled ACK is elapsed client time since the echoed input stamp. It includes server processing and snapshot scheduling. It covers exporting slots only. Use replay.py for a local player's interaction timing. Session tests exercise the real capture function using simulated clients and do not count as human feedback.

## Sheltered returns on Basalt

Run ./Balance/slice/major.ps1 -Workers 6 -SeedOffset 12000000 and pass the resulting directory and 12000000 to python Balance/slice/audit.py. The audit checks current engine bytes, disjoint seed sets, the full multiset of conditions, ten player records and a winner at 100 for every row. Balance/slice/sheltered holds the reports. All 8,640 training and 1,728 reserve games finished. The following subset uses default lineups and tactics.

| Map and split | Matches | West wins | Dive | Brawl | Poke |
| --- | ---: | ---: | ---: | ---: | ---: |
| Basalt training | 360 | 178 | 124/240 | 125/240 | 111/240 |
| Basalt reserve | 72 | 38 | 26/48 | 25/48 | 21/48 |
| Foundry training | 360 | 183 | 125/240 | 159/240 | 76/240 |
| Foundry reserve | 72 | 33 | 28/48 | 22/48 | 22/48 |

Basalt training rounds averaged 94.21 s. The first elimination came at 4.55 s on average and its team won 188 of 359 decisive openings. Mean death-to-respawn, death-to-contact and death-to-ring times were 4.49, 5.72 and 7.60 s among 17,458, 17,226 and 15,419 completions respectively from 18,430 deaths. Of 1,964 team breaks, 1,636 regrouped in the round, averaging 11.56 s with a 23.32 s P90. The reserve recorded 305 completed recoveries averaging 12.26 s. Unfinished events do not contribute durations.

The novice intervention cost 42.2 percentage points on Basalt training and 50 on reserve. Swapping a single tank gained 21.1 and 13.9 points. That treatment picks the first unused tank, so two plans receive Vael and one receives Korr. Foundry’s variable results and the small reserve make a universal hero change premature.

### Tank crossover

Run node Balance/slice/tanks.cjs 32 17000001 with an empty destination for the raw output. The report in sheltered/tanks.json covers 1,728 Basalt matches. Each cell is wins out of 384 appearances across two opposing plans, three opposing tanks and both sides. Every pairing uses the same 32 new seeds. Swapping sides carries the assigned hero with the plan. Other roster slots stay fixed. Mirrors are included. Cells share games.

| Plan | Vael | Korr | Iven |
| --- | ---: | ---: | ---: |
| Dive | 270 | 192 | 258 |
| Brawl | 219 | 178 | 104 |
| Poke | 250 | 113 | 144 |

Vael led each row, narrowly on Dive. Across the plans he won 739/1,152 appearances (64.1%). Korr died 7,629 times against Vael’s 4,412 and Iven’s 3,244. Iven’s survival did not translate to the most wins. Tank identity changes the bot’s range, movement and ability use as well as the kit. Check whether Korr commits too early before tuning survivability. Replay the same situations with human tanks.

### Timing pilot

Run node Balance/slice/timing.cjs for the 864-game Basalt follow-up in sheltered/timing.json. For each tank use the same 12 new seeds across three allied plans, each of the two other default opponent plans, and both sides. Only the treated tank’s E input can change directly. Each row contains three sets of 144 paired games.

| Tank | Default wins / deaths | Never press E | Conditional E |
| --- | --- | --- | --- |
| Vael | 99 / 595 | 40 / 826 | 101 / 584 |
| Korr | 54 / 1,003 | 69 / 810 | 49 / 953 |

Vael’s conditional policy delays guard until at most 200 HP. It gained 31 wins and lost 29 relative to default. Removing guard instead lost 70 and gained 11. Korr’s conditional policy requires a live allied healer within 4 m before charging, without checking sight or the landing position. It reduced casts from 1,276 to 682 and cost five wins overall. Removing charge gained 10 wins on Dive and 11 on Poke but lost six on Brawl. Inspect where Korr lands relative to cover and support range before changing the bot. Withholding E is a diagnostic control. No combat or live bot changes were made in these experiments.

### Rift Crash approach tests

Run node Balance/slice/crash.cjs for the pilot. Follow with 32 22100001 default,approach,entry and 48 26000001 default,candidate. These three batches cover 720, 1,152 and 1,152 games. Each compares Korr on one side against the same nine bot policies with the original timing. The control restores unrestricted decisions. A hit here means a surviving visible enemy within 3 m after that step. Behind means none of those nearby targets is in front. Support means an allied healer in visible primary range. Early deaths are within 120 ticks. Censored counts charges still inside that window when the round ends.

On the final new seeds the treated team won 298/576 compared with 249/576, gaining 87 and losing 38. Dive went from 89 to 95, Brawl remained 95, and Poke rose from 65 to 108. Casts fell from 5,375 to 3,778. Landings with all nearby targets behind fell from 471 to 168. Deaths fell from 3,969 to 3,505. The new Poke rule requires an unobstructed approach from outside onto the ring. Both Dive and Poke require a target projected in front after landing. Brawl, other maps, player inputs and combat values are unchanged. This isolates one bot on Basalt. It cannot establish the balance of a mixed human lobby.

## Preview 10 | directional Silver Veil

Run ./Balance/slice/major.ps1 -Workers 6 -SeedOffset 31000000 with the Web/world.js from f540d6c, then pass the output directory and 31000000 to audit.py. Run exposure.py with train.jsonl and reserve.jsonl as its two arguments for opponent splits. Balance/slice/veil contains aggregate reports only. All 8,640 training and 1,728 reserve games completed at 100 with unique conditions and zero timeouts. Twelve variants include the reference. Sides are paired. Reserve has 12 independent seeds, so its 72 reference games per map share underlying conditions.

| Reference | Dive | Brawl | Poke | West wins | First elimination converted |
| --- | --- | --- | --- | --- | --- |
| Basalt training | 163/240 | 85/240 | 112/240 | 168/360 | 187/358 |
| Basalt reserve | 36/48 | 16/48 | 20/48 | 38/72 | 28/72 |
| Foundry training | 121/240 | 155/240 | 84/240 | 175/360 | 163/360 |
| Foundry reserve | 22/48 | 33/48 | 17/48 | 32/72 | 34/72 |

Basalt reserve averaged 1.68 s to first contact, 3.10 s to first-life point entry and 4.63 s to first elimination. Completed waits, death-to-contact, death-to-point and regroup averaged 4.44, 5.91, 7.35 and 8.43 s. Open observations at match end are excluded. One damage dealer's aim perturbation reduced treated win rate by 22.8 percentage points in training and 22.2 in reserve. Slower decisions cost 17.5 points in training and zero in reserve. Delayed abilities cost 10.6 and 5.6 points.

Count a surviving Vael once per active damage tick using the strongest post-mitigation contributor. Mixed contacts can hide weaker contributions. Against Dive, bypass accounted for 23.5% of those ticks in training and 20.9% in reserve. Against Poke, it was 29.9% and 29.4%. Foundry had zero bypass. Despite fewer bypasses, Dive beat Brawl 20/24 in reserve while Poke split 12/24. Check backline access and the ability to regroup before increasing shield coverage. These observations cannot isolate map geometry from rule differences or establish human balance. Retire these seeds from future unseen tests.

## First exchanges and Kael's crossing | preview 11

Balance/slice/exchange.cjs takes the directory of the preview 10 JSONL files followed by train or reserve. Disable Kael's new crossing for reconstruction. The script checks every returned field except the updated source digest against the archive, including the full per-player statistics. The passive observer starts at the first elimination and measures the next 300 simulation ticks. In exchange11-*.json, Lead means Brawl got the opening and Behind means their opponent did. Progress compares only the points gained over this window.

All 288 Brawl references matched. Of 72 training openings against Dive where Brawl led, it gained more points in 57 and secured the next elimination outright in 44. Reserve had 12 and 10 respectively in 15. Brawl's eventual losses call for investigating later rotations. Against Poke, all 117 training and 24 reserve openings lost by Brawl involved Kael. The team fell behind on five-second gains in 112 and 21 respectively. Those are distinct problems.

Run node Balance/slice/kael.cjs with train, reserve or confirm. The first two splits compare normal, saving the forward ability for six seconds, and limiting early advances relative to Vael. Holding back unconditionally changed first elimination leads against Dive from 72 to 42 out of 120 in training. Reserve changed from 15 to 8 out of 24. This motivated restricting the response to a visible Iven.

The confirm split uses 24 unused seeds starting at 39100001 in steps of 37, Brawl versus Poke only. With sides paired, 48 games per condition, Kael's first deaths fell from 48 to 2, Brawl openings went from 0 to 27, and the five-second mean score differential moved from -2.14 to +1.41. Brawl won 22 then 21, gaining nine wins and losing ten. Keep the different opening as a playtest candidate. Do not claim an overall win improvement. These are 960 targeted simulation games in addition to the 288 reconstructed references, with no new human responses. The 10,368-game pass describes preview 10.

Preview 11 applies the crossing only to Basalt 5v5 bot orders for Kael during the first six seconds, with Vael on the same team and a living Iven in sight. It preserves facing, lateral and backward movement. It never edits human controls. All aggregate files are under Balance/slice/crossing.
