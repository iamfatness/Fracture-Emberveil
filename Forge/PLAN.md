# Emberveil Forge and Fracture
## 01   Product decision

**Make one tank convincing from both sides of a fight.** Vael is the first complete test of the art, animation and gameplay workflow. A friend playing Vael should read his shield, hands and recovery timing. An opponent should recognize him across the arena and understand when Silver Veil begins and ends.

The shipping target is a native Windows game in Unreal, distributed through Steam. Three.js provides a short feedback loop for friends across states. Keep the existing Go client working as a legacy prototype. Do not maintain a third art pipeline for it.

**Design commitments.** Retain tank, DPS and healer roles. Make dive, brawl and poke viable through mobility, sightlines and resource tradeoffs. Give every role meaningful aiming choices. Keep 3v3, 5v5 and 6v6 in private matches and use 5v5 as the initial competitive test. Preserve hero access across factions.

### Where we stand
The live browser prototype has Vael, Tala, Sera, two Dominion arenas and Cloudflare rooms. The Unreal project has targets and scoring code. It has no playable native level. Forge alpha 1 adds a local interchange test and viewer. The live deployment remains unchanged.

### What would change the plan
If two iterations of a generated face or shield fail a side-by-side review, commission that component. If off-the-shelf motion needs more cleanup time than keyframing, keep keyframes for that action. If a full match misses its frame budget, profile the scene before increasing art density. Hold roster expansion until the first three heroes prove a repeatable workflow.

## 02   Release plan
**Sequence by evidence.** These scopes are planning targets. Each release depends on the previous acceptance test, not a date.

### 0.10 • Forge
A second candidate passes validation, independent playback, Blender round-trip and Windows Unreal import. A reviewer can compare versions, record a decision and revert a private staging release. Verify asset provenance before distribution.

### 0.20 • One complete match
Ship a private Windows client and dedicated server for Basalt Court. Two remote PCs connect, select heroes, play Dominion to 100%, rematch and reconnect. Vael, Tala and Sera each have original full-body and first-person art, two abilities, an ultimate, readable audio and counterplay. Test a full 3v3 with friends.

### 0.30 • Strategic depth
Test Korr, Vael and Iven as tanks, Tala, Kael and Cass as DPS, and Nyra, Sera and Iskar as healers. Run dive, brawl, poke and mixed lineups in all formats. Add Stillwater Harbor escort and a capture-then-escort variant for Foundry Steps. Try the moving control ring as a private ruleset. Keep a fixed capture map as the control.

### 0.50 • Steam playtest
Target twelve heroes and five maps after balance tests. Add parties, friend invites, public test distribution, reconnects, moderation tools, crash reporting and server telemetry. Prove rollback and load capacity before admitting another wave.

### 1.0 • Commercial decision
The ambition is eighteen heroes and eight to twelve maps. Make release depend on repeat play, matchmaking population, stability, content rights and operating costs. Schedule competitive queues only when measured demand supports them.

## 03   Forge execution board
**Delivered • F01–F03.** Export the current Vael as a GLB. Validate geometry and clips. Open the result in a local inspector and swap independently animated copies into a browser match. Reopen the skeletal model and four FBX clips in Blender. These are development fixtures.

### F04 • First replacement candidate
Art lead owns likeness. Freeze the original painting, turnaround, proposed scale and shield side. Generate two comparable draft meshes from the same references, one local and one hosted if authorized. Record model version, seed where available, prompt, rights, time and cost. Keep original outputs. Compare neutral renders before any paid refinement.

### F05 • Animation and rig
Technical artist owns deformation. Retopologize the winner, unwrap and bake materials. Preserve facial planes and cape fastener. Fit the skeleton and author grip sockets. Retarget one cleared motion take and compare it with Run. Reject sliding feet, slipping hands, broken silhouettes or mismatched action timing. Keep first-person poses separate.

### F06 • Native import in parallel with F04
Engine developer imports the current FBX into a clean Windows Unreal project first. Confirm scale, forward axis, reference pose, shield, texture orientation and animation duration. Repeat for the candidate. Save import settings, build log and capture. A failed native test blocks promotion.

### F07–F08 • Private staging
Platform developer adds immutable R2 objects, a reviewed manifest and rollback. QA runs a twelve-character soak, two remote machines and a private rematch. John approves the first art replacement. Repeat the full process for Tala before templating Sera.

## 04   AI production and art review
**Direction.** Honor the basalt citadel and the political conflict over the gates. Vael carries names inside his shield. Tala moves like a rider crossing burning stone. Sera protects people at the threshold. Silhouette, pose and audio should still communicate each role with effects turned down.

### Candidate record
Give every attempt an ID and a parent revision. Save the source references, prompts, tool and model identifiers, settings, exported files and checksums. Track generation spend separately from artist hours. Retain editable source. Exclude unverified training outputs, borrowed game assets and recordings without performer permission from releases.

### Scoring rubric • proposed first pass
Score each area from 0 to 5, then divide by five and apply the weights. Likeness and proportions count 30 points, combat readability 25, deformation and contact 20, materials 15 and cost to finish 10. Test the same poses, camera distance and lighting for all candidates. A score of 80 qualifies for review only when likeness and readability both score at least 4. Rights, validation and runtime tests are mandatory regardless of score.

### Review sequence
Compare a neutral head turn, shield up and down, silhouette at 3, 10 and 20 meters, then a close first-person sweep. Review in both maps. Ask five players to identify the tank and call the defensive window without labels. Record confusion, visibility and discomfort. Use the results to choose one revision at a time.

### Responsibility
AI can generate variations, prepare builds and flag differences. Humans approve identity, performance, recording consent, licensing and spend. No external generation service, purchase or production upload is authorized by this plan alone.

## 05   Asset and animation contract
**Current pilot.** Forge/contract.json defines Vael contract version 1. The inspector reads trusted local GLB files. It runs structural checks. The command-line gate additionally runs the Khronos validator and checks embedded image dimensions.

### Geometry and naming
Use meters, Y up, character forward along positive Z in the browser. Supply indexed or non-indexed skinned triangles, normalized weights, palette-safe joint indices and embedded materials. Use one self-contained GLB 2.0 with no external URIs or required decoder extensions. Proposed ceilings are 16 MiB, 80,000 triangles, 160 unique joints and 2,048 pixels per texture dimension. Tune after profiling.

### Skeleton and clips
Required nodes are pelvis, torso, head, hand_R, hand_L, foot_R, foot_L and shield. Require one named Idle, Run, Guard and Sweep clip each. In-place motion leaves translation to the server. The pilot plays the four clips with independent mixers and short fades. Add strafe blends, starts, stops, jump, landing, defeat, hit reactions and contact markers before production.

### Authoring and conversion
Keep high-resolution sculpt, clean topology, UVs, material layers and source takes. Bake normal, roughness, metallic and occlusion maps. Produce lower-detail variants, separate first-person hands and shield, and a reviewed texture set for Unreal. Export skeletal FBX plus one FBX per clip. Test against a one-meter cube and the character collision capsule. Never infer Unreal scale from an FBX filename.

### Pilot limits
The current 810-pixel atlas and procedural armor are a baseline. They do not meet the final art requirement. The four clips are scripted, with no motion capture. The FBX reopen test verifies skeleton and animation presence. Unreal shading, visual fidelity and retargeting still require native review.

## 06   Runtime and delivery spec
**Authority.** Keep hit tests, healing, ability state, team assignment and point scoring on the server. An asset change must never change collision dimensions or decide a hit. The display applies local feedback and blends snapshots. Validate game rule changes separately.

### Browser and Windows
The offline pilot bundles Three.js, GLTFLoader, the embedded GLB and the browser simulation. It clones Vael with a separate mixer per actor. Other heroes remain procedural. The full runtime should cache model bytes once, clone animated instances, preload required clips, retain a fallback and release geometry after the last user exits. The Unreal client uses its own animation blueprint and imported assets.

### Proposed asset registry
Store builds at heroes/vael/{sha256}/vael.glb. Record hero ID, revision, parent, checksum, byte count, texture sizes, clip durations, author, tool versions, contract version, rights, approval and target platform. Separate draft, validated, approved, staged and released states. Only a reviewed transition can promote a revision.

### Cloudflare staging
Keep R2 private. Let the Worker check the invite before serving the active manifest and allowed files. Keep credentials outside client code and source archives. Pin the manifest revision for the lifetime of a match. Stage a new pointer only after checking object hashes. If a download fails, use the last valid revision or the procedural fallback. Roll back the pointer, restart one private room and confirm the old checksum.

### Native hosting boundary
Use Cloudflare for web sessions and asset delivery. Plan a dedicated Unreal server on regional compute for the Windows game. Compare actual latency between friends before selecting a region. No new infrastructure has been provisioned.

## 07   Verification and launch criteria
**Development result.** The first fixture has 11,938 triangles, 19 joints and four clips. The inspector can switch actions, show bones and wireframe, scrub time and load another local GLB. Browser tests cover corrupt input, recovery and two separately animated instances.

### Required before a live art change
Test clean startup, cold download, interrupted transfer, bad hash, missing clip, independent instances, rematch cleanup and rollback. Compare the same camera path for the current and replacement model. Review contact sheets and gameplay side by side. Record machine, GPU, driver, resolution, build revision and arena for every result.

### Proposed performance targets
Measure 1080p across a complete 6v6 fight. Use a 60 FPS target on a declared baseline PC and a 144 FPS target on a declared competitive PC. Track the 95th and 99th percentile frame times, loading stalls, graphics memory and bytes transferred. Begin with 16.7 ms and 6.94 ms as frame budgets. Neither target has been proven. Test the native simulation at 60 ticks per second.

### Competitive experiments
Run matched seeds with side swaps, comparable bot skill and asymmetric lineups. Log objective time, deaths, healing, fight length, hero swaps and win rate by map and format. Start with 100 paired seeds per matchup. Expand uncertain results and reproduce outliers with human players. Current deterministic smoke tests cannot establish balance.

### First friends session
Ask six players to complete three rounds and swap roles. Record which effects they could read, which defeats they could explain and whether they want another round. The first release decision is whether to improve responsiveness, readability or roster depth next.

### F04.5 • Competitive readability and performance

The browser test defaults to Competitive. Vael keeps the captured movement and sun silhouette. Broader shoulders, grouped hair, fewer halo rays and navy armor panels are the first style pass. The face and engraved surfaces still need a stylized paint pass. The current three mesh tiers are distinct from the longer-term four gameplay tiers. Add a fourth only after measuring a representative outdoor sightline.

Use the same team colors, hero identities, ability radii, input timing and simulation for every preset. Reduce decorative particles before touching vital cues. Check the edge of Sanctuary with its caster behind the camera. Watch for silhouette pops when crossing a distance boundary in both directions.

Run python Web/build.py, then npm ci and npm run build inside Forge. From the repository root run python Tests/render.py with Playwright Chromium installed. This test measures submitted draw calls and triangles in one synthetic Basalt 6v6 frame. It does not measure hardware speed. The 0.05 baseline was 535 calls and 412,174 triangles. Competitive now uses 343 calls and 105,522 triangles. Different shadow, particle and mesh settings all contribute.

For hardware review open Forge/build/Emberveil-Competitive-v006.html locally. Select 6v6, then press P. The overlay tracks up to 120 recent animation frame intervals and includes both world and first-person draw calls. Compare Competitive and Low after a warm-up on both maps. Record CPU, GPU, refresh rate, preset and 95th percentile frame time during three crowded fights. The initial 60 FPS goal requires 16.7 ms per frame. The 720p test and 540p Low preset do not establish 1080p or native Windows performance.
