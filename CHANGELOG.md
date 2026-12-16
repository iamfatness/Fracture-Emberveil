# Changes

## 0.14-dev

- The browser recap now shows final direction, point position, personal guard and healer sight on Basalt 5v5. Round review marks the fall and plays the opening exchange. The map now draws the correct stair positions.
- Kael can wait behind Vael during the opening crossing when an opposing Iven is visible. The ability and movement rules for human players are unchanged.
- Unreal build 99 records the final direction relative to the player's facing at impact. It retains the personal crest and directional guard from build 98.
- An offline animation lab retargets eight clips from an installed Epic Game Animation Sample to the Vael review rig. These remain separate from the playable packages.


- Native offline results wait for Enter to play again or Q to quit. Players can review damage, time on the point, final blows and defeats. Online matches retain the ten-second countdown.
- Wave spawns now face an open route. A compass below the score indicates the next turn back to the point.

- Native Basalt opens with a free pointer. Enter activates mouse look and Escape opens sensitivity, field of view and inversion controls. The sky now blends above the eclipse.
- Added short-window timing and matched remote smoothing experiments. The new filter remains off in regular play.
- Added an offscreen twelve-player Unreal stress test and corrected the drop in movement send frequency above ten players. Normal Basalt games remain 5v5. See the [build 43 measurements](docs/PLAYTEST_RESULTS.md) for the repeat and the earlier frame stall.

- Basalt 5v5 now has a 12.5 m diameter point, paired staging piers, flank markings, revised separation, reversal acceleration and brief revival protection.
- Added entry facing, aim preferences, threat direction, grouped rapid contacts, distinct callouts, defense motion and GPU timing.
- Added fixed-step host catch-up, acknowledgments, a 12-client test, deterministic paired balance trials, Windows CI and offline captures.
- Added UE5 Vael and graybox source, Blender review round trips and an expression study. Updated esbuild and legacy Go image dependencies.

- The second preview moves the default Basalt 5v5 Poke backline closer to the objective. Hero parameters are unchanged.
- Preview 3 separates the scene and HUD, smooths actor movement, warms the renderer at entry and shows team and critical health markers with cover checks.
- Added bounded online movement prediction, a two-browser room test and replay review of elimination timing and failed returns.
- Added native 5v5 Vael drill source and Blender deformation checks. Corrected facial bind drift and adjusted guard and run poses.

- Preview 4 caches damage and guard overlays to reduce first-use stalls.
- Preview 5 moves Basalt revivals behind cover, differentiates all nine first-person casts and sounds, and adds round IDs for combining voluntary replay exports.
- Added native smoke-test tooling, mirrored revival locations in native source and checked cape clearance across the three review meshes.
- The follow-up build closes the gap above the eclipse and reduces hair extension. The offline archive passed a match, replay and rematch on Windows.

## 0.13

Preserved 17 original commits through c941ace. See Balance/tempo/README.md.

## Internal UE 5.9 Windows review

- Compiled, packaged and captured Basalt Court with the Vael mesh and six clips, imported materials, eclipse, first-person gauntlet and revised health and ability HUD.
- Fixed discarded movement corrections caused by an unresolvable runtime floor and measured dedicated editor and cooked listen host timing separately.
- Added isolated art preparation, packaged network checks, screenshots, footage, archives and frame budget measurements. Review content is restricted to internal use. Human acceptance remains open.
- Removed randomized actor update delays in the native court. Added offscreen moving peers, configurable client frame caps and latency, per-client traffic counters, server correction analysis and an optional pacing regression check.
- Added blue and red team materials, restored the back faces of Vael's cloak and aligned the native score colors to the local player on both sides.
- Widened the native approach after the gate and added bot sidesteps inside the objective. Protected the scoreboard from overhead markers and gave the defeat recap its own panel.
- Added optional full archive extraction verification against staged file hashes.
- Added twelve synthesized native cues, stereo direction and distance falloff, M to mute, a scripted opening fight and verified stereo recording in offscreen review clips.
