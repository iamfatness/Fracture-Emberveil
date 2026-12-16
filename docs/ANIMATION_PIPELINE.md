# Vael interchange rehearsal

Use trusted internal assets only. The tools produce isolated review copies. Neither a validator result nor an import promotes a candidate to production.

## Intake

From the repository root after npm ci in Forge, use a fresh destination outside OneDrive. The supplied record pins the tracked c941ace fixture. npm run build can regenerate different bytes. If the checksum differs, extract the original with Git archive or create a new provenance record for the regenerated candidate after inspecting it.

~~~powershell
python -B Forge/pipeline/test_intake.py
$review = Join-Path $env:LOCALAPPDATA FractureReview
python Forge/pipeline/intake.py Forge/pipeline/reference.json Forge/assets/vael.glb $review --blender blender
~~~

Omit --blender for structural checks alone. The validator checks embedded resources, skinning, joints, animation names and geometry limits. The optional Blender step reuses Forge/tools/blender.py, packs the scene, exports one skeletal mesh and six animation FBXs, then reopens each. The final review.json records file hashes. A failed attempt leaves its directory for diagnosis. Choose another revision for a retry.

## Unreal rehearsal

Use a disposable Development copy of Fracture with the Python Editor Script Plugin enabled and the legacy FBX importer selected. Set `VAEL_REVIEW` to the full revision directory before starting the editor. Run `Forge/pipeline/ue_review.py` via Execute Python Script. Keep the intake script and Forge contract beside it in their repository locations. The script checks the candidate against its provenance, the contract version, the revision, and the hashes of the provenance file, packed blend and seven FBXs before and after import. Hashes detect changes relative to the local review record. They cannot establish ownership or authenticate the record itself.

For revision `vael-reference-013`, the expected mesh object path is `/Game/Review/vael_reference_013/Vael.Vael`. The six clips use the same directory and their exact names, such as `Idle.Idle`. The importer requires a fresh skeleton shared by every clip and [mesh bounds](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SkeletalMesh?application_version=5.6) 150–235 cm high. This catches gross axis or unit errors around the 192 cm gameplay capsule. Check the actual fit by eye. The reference takes last 4.0, 1.1, 0.75, 0.7, 1.6 and 0.56 seconds respectively for Idle, Walk, Run, Jump, Guard and Sweep. The 0.05 second tolerance allows for frame rounding at 30 Hz.

The revision directory receives `unreal-result.json` with clip paths and durations. Development playback reads `VaelReview.json` in the [project Saved directory](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Paths?application_version=5.6). Its `mesh` string and `clips` name-to-string map contain object paths. Keep both files and generated assets private. Publication requires a filesystem supporting hard links and refuses to replace either file. An existing target asset directory also stops the import. A failure may leave partial assets or an import report. Preserve those for diagnosis and use a fresh revision and disposable project for a retry.

Material import is disabled for this skeleton test. The Python tests simulate the Editor API. Actual Unreal import, visual alignment and playback remain unverified.

## Artist and animation passes still required

1. Preserve sculpt, retopology and UV layers. Route deformation loops around eyelids, mouth, elbow and shoulder. Keep hair, cape, rigid armor and shield separable. Bake base color, normal, occlusion, roughness and metallic maps. Compare skin and plate response under the same light.
2. Author shoulder twist, hand grips and shield sockets. Retain the nine named facial controls. Test blinks, asymmetrical brows and mouth corners. Validate a one-meter reference, root orientation, bind pose and capsule in Unreal.
3. Review source takes and performer permissions. For the pilot, run python tools/retarget.py from Forge with NumPy and SciPy. Compare planted feet and shield alignment against the source. Keep translation authoritative in gameplay. Use IK Rig chains, an IK Retargeter and Control Rig correction for a new skeleton.
4. In an Animation Blueprint blend direction and speed, then layer guard, impact and sweep. Keyframe dedicated first-person arms. Check center reticle clearance on startup, contact and recovery. Animation events must follow simulation timing and never decide damage.
5. Start with three tiers. Reduce cape folds, secondary hair and hidden armor faces before reducing the shield contour. Inspect all transitions while advancing and retreating. Capture a crowded twelve-player scene and record frame times before setting production budgets.


## Blender verification on Windows

The 2026-12-15 run used Python 3.11 with bpy 4.5.18 and numpy 1.26.4. Use --bpy-python with the absolute path to that interpreter instead of --blender for module mode. The local v0.13 candidate exported a packed blend, a rigged FBX and six individual animation FBXs. Blender imported each FBX into a fresh scene and checked bones plus either skin binding or a nonempty action. Check pose fidelity and root orientation manually. Unreal import remains open. The normal Forge build now writes generated/vael.glb so it preserves the pinned reference.

## Deformation and LOD review

From the repository root, use a new output location for each intake.

~~~powershell
$py = "D:/FractureTools/bpy/Scripts/python.exe"
$folder = "output/review-lod/vael-reference-013"
python Forge/pipeline/intake.py Forge/pipeline/reference.json Forge/assets/vael.glb output/review-lod --bpy-python $py
& $py Forge/pipeline/lod.py $folder "$folder/tiers" --render
~~~

Module-mode intake automatically writes pose.json. Standalone Blender users can run pose_check.py with a bpy interpreter, the review folder and a fresh JSON output path. The check reimports each FBX with frame offset zero and compares all 28 world-space bone origins and rotations at 30 Hz. It rejects clip duration or bone mismatches, non-finite transforms, displacement above 1 mm or rotation error above 0.25 degrees. Sample endpoints follow the rounded frame convention of the exporter.

The armature-only v0.13 export lost the scaled head bind transform on Blender reimport. Sweep showed 16.49 mm of facial joint drift. Each animation FBX now includes the skin to retain bind information. All six clips passed across 267 sampled frames with worst displacement below 0.001 mm on bpy 4.5.18. Import Vael.fbx once in Unreal, then leave mesh import off for each animation, as in ue_review.py. The clip files are larger. Only Blender reimport has been measured.

The LOD script decimates each source mesh before armature deformation. It writes two packed Blender files, two mesh FBXs, lod.json and optional Cycles review PNGs. It checks for missing weights, invalid values, more than four influences and weight sum errors above 0.0001. Both directions of vertex-to-nearest-triangle distance are pooled by pose within corresponding mesh objects. Only one midpoint per clip is sampled. This misses material seams, topology defects and unsampled motion.

| Tier | Triangles | Maximum influences | Worst pose p95 | Largest sampled deviation |
| --- | ---: | ---: | ---: | ---: |
| LOD0 | 19,964 | 2 | Reference | Reference |
| LOD1 | 12,375 | 3 | 1.511 mm | 16.602 mm |
| LOD2 | 7,185 | 3 | 4.939 mm | 46.645 mm |

Worst weight sum error was below 0.00000013. In the rendered stills the shield barely moves between Idle and Guard, the cape extends almost horizontally during Run, and LOD2 shows small dark artifacts on the forearm. Revisit shield coverage, cape weighting and edge preservation before any game integration. The reductions are review candidates with no native import, switching-distance or human acceptance result.

## Vael brace study

The vael-brace-014 development fixture uses the same rig, six clips and 19,964 base triangles as vael-reference-013. The new guard rolls the shield across the chest, reduces cape lift while running and increases clearance between the sleeve and cuff. Gameplay timing and collision remain unchanged.

Compare the two tiers directories using the identical Cycles camera and lights in lod.py. Blender measurements at Guard frame 24 place the shield bone 14.6 cm from the centerline, down from 48.6 cm, and 117.8 cm above the floor, up from 101.2 cm. At Run frame 11 the vertical drop from cape origin to the lowest evaluated vertex with tip influence above 0.9 increased from 62.2 to 111.6 cm. In LOD2-Idle the dark speck on the ivory forearm is gone. Small edge artifacts remain on the knee and shoulder. The cape still needs collision and contact review through complete clips.

The regenerated fixture passed 13 Forge tests and the six-clip pose check. LOD2 used 7,183 triangles with maximum sampled deviation of 46.645 mm. This comparison is local and has no human readability rating or native validation.

## Full-clip cape check

The vael-brace-014 Blender mesh intersected the shoulder in Idle frames 70–74, Guard 28–29 and Jump 15. The vael-cape-014 rig moves the outer folds up to 5 mm rearward, tapering to zero at the center fastening. The browser and the generated fixture both use this geometry. The pinned v0.13 GLB stays unchanged.

| Blender mesh | Earlier frames with shoulder contact | Revised frames with shoulder contact |
| --- | ---: | ---: |
| Base | 8 / 267 | 0 / 267 |
| LOD1 | 8 / 267 | 0 / 267 |
| LOD2 | 5 / 267 | 0 / 267 |

The revised cape also cleared the arms and legs and stayed at least 51.66 mm above the floor across the sampled clips. The GLB passed validation with 19,964 triangles and all six exported clips passed pose comparison. LOD2 has 7,184 triangles.

After intake and LOD generation, set $folder to the candidate directory and $py to the bpy Python executable. Use fresh output filenames on reruns.

~~~powershell
& $py -B Forge/pipeline/contact.py "$folder/build/Vael.blend" "$folder/qa-cape0.json" --strict
& $py -B Forge/pipeline/contact.py "$folder/tiers/Vael_LOD1.blend" "$folder/qa-cape1.json" --strict
& $py -B Forge/pipeline/contact.py "$folder/tiers/Vael_LOD2.blend" "$folder/qa-cape2.json" --strict
~~~

The check evaluates the six named clips at integer frames through their rounded endpoints. It selects triangles with nonzero regional bone weight on all three vertices and checks overlaps between the cape and each limb group. It also measures the lowest selected cape vertex against world Z zero. Reports identify the source hash, Blender version and overlapping triangle counts by frame. Strict mode fails on intersections or floor penetration. The earlier base mesh failed as expected. The test excludes the torso attachment, self-intersections, subframe motion, blended gameplay poses and Unreal playback.

## Blended movement and ability check

From Forge, generate the diagnostic GLB separately from the six-clip review asset. Use a fresh destination and the bpy Python environment.

~~~powershell
node tools/fixture.mjs --transitions
& $py -B pipeline/transitions.py generated/transitions.glb ../output/transitions --render
~~~

Three scripted 60 Hz sequences drive the runtime pose function through acceleration, a two-second guard, three sweeps and recovery. The forward case uses level aim and the two strafe cases use opposite 0.3 radian pitches. Each sequence samples 181 poses including both endpoints. Blender evaluates the skinned triangles, tests cape against limb surfaces and shield against the free forearm and hand, and compares cape edge lengths to bind geometry.

The previous isolated-clip pass missed contact with the left shoulder during the final strike at frame 142. The first blended scan found one intersecting pair in Forward and eleven in Right. Edge lengths ranged from 59.3% to 124.5% of rest. Increasing the maximum rear offset to 16 mm and smoothly limiting combined lateral cloth rotation to 0.18 radians cleared both sampled contacts.

| Revised sequence | Minimum hem height | Cape edge range | Contact frames |
| --- | ---: | ---: | ---: |
| Forward | 134.48 mm | 82.6–105.7% | 0 |
| Left | 95.28 mm | 80.2–106.7% | 0 |
| Right | 177.54 mm | 89.7–113.3% | 0 |

The script writes transitions.json, then fails for tested intersections, ground penetration or cape edge lengths outside 75–115% of rest. These are provisional regression limits selected from this study. With --render, inspect Forward-34, Forward-90, Forward-150 and the Right-142 rear shoulder closeup. The running attack still reveals a gap at the bent knee. This base-mesh check omits body self-contact, lower-detail transitions, subframe contacts, other timing and aiming combinations, and engine playback. The six separate clips also passed the original contact check across all three tiers after the revision.

### Follow-up armor review

The Forward-90 view motivated a dark knee lining, overlapping gilt cap with an ivory inset and a glove with opposing thumb, curled fingers and separate knuckle plates. After the change the 543 blended frames again passed the cape and shield checks in Blender 4.5.18. The cap covers the visible gap at that camera angle. The test does not check knee self-intersection. The development mesh has 21,724 triangles at full detail. The original GLB remains pinned.

### Disposable Unreal review project

Run from the repository root in PowerShell. Use a fresh output folder for each run. The first command requires the generated fixture from npm --prefix Forge run build and a Python environment with bpy. Substitute the installed Python path as needed.

```powershell
python -B Forge/pipeline/intake.py Forge/pipeline/basalt-014-06.json Forge/generated/vael.glb output/native6 --bpy-python D:/FractureTools/bpy/Scripts/python.exe
python -B Forge/pipeline/review_project.py output/native6/vael-basalt-014-06 output/UE6
```

The second command prepares an isolated project without launching anything. It checks the candidate against the reviewed record, copies only the input files used for import and checks them again. Python and Editor scripting plugins are enabled only for the Editor target in the copy. The original project, evidence and pinned v0.13 asset stay untouched.

With a licensed UE5 installation and legacy FBX import available, use a fresh destination and append `--engine "$env:UE_ROOT"` to the preparation command. This requests an Editor build and unattended Python import, then checks the playback manifest. See [Epic's Python commandlet guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python). The import process writes to the copied Input and Saved directories. If import fails, keep the logs and use a new destination. For a manual session with the engine configured, run the copied Native/Build.ps1 with Drill -VaelReview. Inspect the other pawns for orientation, contact, ability timing and abrupt clip transitions.

The Preview 6 candidate produced identical GLBs on repeated local exports. All six clips and 28 bones passed Blender reimport across 267 sampled frames with peak displacement below 0.001 mm. Project preparation passed with this candidate. No Unreal build or playback was performed.

### First-person Vael in the native review

The review build bakes a 31-sample pose library from the original finger hierarchy. Release.fbx runs from a fist through the authored grip at 0.5 seconds to a spread hand at 1 second. The local pawn samples the paused clip by pose, so the finger motion follows gameplay at the current frame rate. Movement and landing affect the arm only. The hand has no collision, shadow or replicated pose. Grip remains a fallback.

Run npm --prefix Forge test to check the joints, normals and attachments. Forge/pipeline/finish_review.py now builds Palm and Release alongside Grip in a fresh review project. Blender checks every posed vertex against the source transforms before writing Release. Native/capture.py --review requires the 16-bone hand including the imported root. Inspect the cuff at full extension, the shield overlap and the aim point during Sweep and Rally. The pose library has a single curl parameter. Separate finger timing and hand contact still need art review.

## Local UE 5.9 movement study

Follow Epic's [animation sample guide](https://dev.epicgames.com/documentation/unreal-engine/game-animation-sample-project-in-unreal-engine) for the source and target rig workflow. From the repository root use the following command with local paths for the previously installed sample, commandlet and the imported Vael review project.

```powershell
./Forge/pipeline/StageFab.ps1 -Editor $editor -Sample $sample -Court $court -Lab output/FabVaelReview
```

Use an unused lab directory. The command copies a subset of the installed sample and Vael mesh into the ignored output folder, then runs five unattended Unreal commandlets. The first maps root, torso, head, both arms and both legs. The second creates in-place copies for use with character movement. The third checks 61 poses per clip after reload. Each metrics row lists minimum and maximum pelvis height, minimum and maximum lower ankle height, maximum left and right ankle displacement from the first pose and net root travel, in centimetres.

The raw batch changed Vael's authored root scale from 100 to 1 and moved the root along the source trajectory. The correction restores the reference root, uses the retargeted hip orientation and sets the lower ankle to the reference height at each key. This sacrifices airborne height, pelvic drift and natural flight time. Keep this as an isolated ground-contact study. No clip has been validated for foot sliding, joint alignment, silhouette, cloth, grip, animation blending or gameplay speed. Build 99 still uses the previous clips.

### Directional contact trial

The last two commands create four Stance01 copies and evaluate them after reload. They only change the local lab. The regularised least squares solver offsets the pelvis horizontally by at most 8 cm to reduce travel of the lower feet. Weight tapers from full contact at 10 cm to none at 14 cm. Both endpoints are fixed. Movement speed is 340 cm/s in the character's forward, backward, left or right direction.

The probe samples at 120 Hz. The table reports median horizontal speed in cm/s of ankles below 13 cm over adjacent samples during the second half. The solver sees the entire clip. These are in-sample diagnostics on a level floor, with no collision, blending or game thread.

| Loop | Playback | Original drift | Adjusted drift |
| --- | --- | --- | --- |
| Forward | 1.00 | 134.45 | 57.12 |
| Backward | 1.35 | 126.24 | 104.83 |
| Left | 1.35 | 175.45 | 79.02 |
| Right | 1.35 | 176.62 | 118.20 |

A separate speed-only fit using the first half predicted 1.8x playback for both side steps. That increased second-half drift to 284.2 and 288.5 cm/s. Both pivots changed direction, with roughly 48 and 49 cm ankle jumps across their endpoints. They need transition logic and must not loop. Check hip sway and transitions visually before accepting any of these results. Run python -B Forge/pipeline/test_stance.py independently of Unreal for the numerical checks.

### Equipped first-person hand

Vael uses a fixed grip in palm space. The web wrist carries the axe and the thumb and fingertips oppose each other. The equipped pose in Web/focus.js also supplies the angles used by Forge/tools/gauntlet.mjs --rig --hold. The original release library remains available for open-hand animation.

The fresh review pipeline exports Clasp.json to Clasp.fbx and Hold.fbx and imports only the clip onto the existing Palm skeleton. In an existing private review with Palm but no Hold, generate Input/Clasp.json with the two options, run Forge/pipeline/gauntlet.py with the Blender Python interpreter and run Forge/pipeline/ue_hold.py with the same unattended offscreen commandlet settings as finish_review.py. Rebuild the Windows package. Keep generated review assets outside Git.

Tests/grip.cjs checks all 31 frames for thumb and finger position and the shared browser and Unreal grasp point. It cannot guarantee surface clearance across every pose. Inspect --counter footage at rest, with Veil active, and through the swing. Check the knuckle plates against the handle, the sleeve against the bottom edge, and the opponent under the crosshair.

### Lateral ground contact in the native review

The side step advances with signed actor-local lateral speed integrated over time. Each leg has a 36 cm support interval within a 120 cm cycle, with the two cycles half a period apart. The pelvis lowers for reach and the boot levels as the sidestep blends in. A reversal runs the same curve backward. A planted interval requires two consecutive evaluated frames on the same support arc with the lateral blend fully active. This is an animation label. It does not measure physical sole contact, and the velocity clock can diverge from visual travel during network corrections.

Run python -B Native/sightline.py GAME --steps --require-plant and repeat with --moon --height 1080. Use python -B Native/shuttle.py --require-support SUN_LOG MOON_LOG to match stance samples against the post-IK world ankle traces. The flat 30 Hz shuttle checks that each ankle stays within 1 cm per consecutive stance interval. Inspect the broader 14 cm low-ankle measurements as well. They include entry, exit and reversal frames excluded by the stance label. The original Court step trace measures the directional solve before the lateral layer. Court plant captures both sides of the final contact adjustment. Keep footage and raw traces private.

### Ground stride and pivot review

From native 139 the same signed clock covers straight, lateral and intermediate headings. The direction turns through a corner while the phase can run backward on a reversal. Neutral boot orientation, stride length and hip height are visual. Neither locomotion collision nor the player's camera reads the leg solve.

Use python -B Native/sightline.py GAME --steps --require-plant for the original route. Repeat with --diagonal to replace the last 70 frames with an angled out-and-back followed by another outbound step. Pass the printed log to python -B Native/shuttle.py --axes LOG and add --diagonal only for the angled run. The stricter check expects 620 matching support and ankle records at 30 Hz, both legs represented on each requested axis and no loaded drift above 1 cm including turns. Use --require-support without --axes for the older lateral trace format.

Inspect raisedFrames for the longest consecutive interval with both ankle heights above 14 cm. This is independent of the support labels. Compare low-ankle mean, p95 and peak by direction as well. A lift during recovery ends a stance and can reduce its measured drift while making the visible transition worse.

### Sera review for the offline support drill

Start with a finished private Basalt review using vael_basalt_014_06. With the Forge dependencies installed, run the following from the repository root. Supply a disposable project without an existing Sera folder or input files. Keep all generated files outside Git.

```powershell
python -B Forge/pipeline/support_review.py $project $engine $bpy
```

The Sera fixture exports the original Web/rig.js body and staff to generated/sera.glb. Forge/pipeline/sera.py uses Blender to convert and reimport the four weighted meshes. The 19-joint source references the same limb names and accessory slot as Vael. The Unreal importer shares the existing skeleton and loads the Forge portrait sheet, two team materials and a close-ally material. The helper compares the original skeleton file hash before and after the commandlet. Package with the existing native build procedure and inspect the cooked shader log.

The first local review ran the export, conversion and commandlet separately. The initial material used a reserved identifier, corrected in the generator and in the private generated materials. The packaged shader check passed after correction. The full fresh-project wrapper has yet to be tested end to end. Blender exported explicit normals without FBX smoothing groups and Unreal logged warnings. This is a temporary shared animation rig. Sera needs bespoke casting poses, finger articulation, facial animation and a full material pass.

## Review packaging on the project drive

Two build 151 and 152 attempts lost the Windows cook operation log in Zen. One failed while committing the cooked assets, the other during staging. The generated review project's ProjectPackagingSettings now set bUseZenStore=False, preserving the Review cook directory, staged ReviewData and movement settings. This selects file-based cook output for staging. Derived-data caching remains separate. Build 154 packaged successfully with this setting, and all 44 staged files verified after archive extraction. Windows archive SHA256 8639a94ac88c137883e86ce58dc3eb5afc376739aecf79949383305588083deb. The inner executable matched the previously compiled test executable byte for byte. The existing review copy received the same setting directly. The generation helper was unit tested separately.

### Cass upper body and fast travel

Cass keeps her travel clip while attacking. The animation proxy reads the swing age on the game thread and samples the same cut and snap curves as the camera hand. Component-space rotations move torso, shoulder, forearm, hand and opposite shoulder. The head counters most torso rotation. The five carried leaves pivot below the hand on the game thread. A cut ends at 245 ms, before the shortest 252 ms repeat. This is a procedural layer on the common skeleton. It does not change damage frames.

The step solver extends the airborne part of the stride progressively from 340 to 540 cm/s. It retains the original support distance. At steady speed the planted foot offsets the forward displacement. Native/MotionTest.cpp checks this at four simulation rates. Run python -B Native/capture.py GAME_DIRECTORY --review --fight --play-cass --require-equipment --require-stride --require-face --sound --movie FILE.mp4 on a fresh extraction. Inspect the opposing Cass on screen right around frame 90 for the wrist lead, cut and return.

Run python -B Native/fan_compare.py BASELINE_DIRECTORY NEW_DIRECTORY --movie COMPARISON.mp4 on the resulting game folders. Use one Sun capture per folder at 1280 by 720. The script checks the owner, approach, fan hits, casts, pulses and Sanctuary logs before rendering a quarter-speed crop. The video uses the Windows Arial Bold font, FFmpeg drawtext and libx264. Matching these payloads does not verify the entire simulation.
