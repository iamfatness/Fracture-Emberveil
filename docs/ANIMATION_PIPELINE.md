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

Use a disposable project with the Python Editor Script Plugin enabled and the legacy FBX importer selected. Set VAEL_REVIEW to the revision directory before starting the editor. Run Forge/pipeline/ue_review.py via Execute Python Script. It verifies FBX hashes and writes under /Game/Review in a new folder. It saves the mesh, imports each clip against the same skeleton and records paths and durations in unreal-result.json. Failed imports may leave partial assets. Check the log before retrying in a clean project. Material import is deliberately off for this skeleton test. The UE script has not been exercised in the editor.

## Artist and animation passes still required

1. Preserve sculpt, retopology and UV layers. Route deformation loops around eyelids, mouth, elbow and shoulder. Keep hair, cape, rigid armor and shield separable. Bake base color, normal, occlusion, roughness and metallic maps. Compare skin and plate response under the same light.
2. Author shoulder twist, hand grips and shield sockets. Retain the nine named facial controls. Test blinks, asymmetrical brows and mouth corners. Validate a one-meter reference, root orientation, bind pose and capsule in Unreal.
3. Review source takes and performer permissions. For the pilot, run python tools/retarget.py from Forge with NumPy and SciPy. Compare planted feet and shield alignment against the source. Keep translation authoritative in gameplay. Use IK Rig chains, an IK Retargeter and Control Rig correction for a new skeleton.
4. In an Animation Blueprint blend direction and speed, then layer guard, impact and sweep. Keyframe dedicated first-person arms. Check center reticle clearance on startup, contact and recovery. Animation events must follow simulation timing and never decide damage.
5. Start with three tiers. Reduce cape folds, secondary hair and hidden armor faces before reducing the shield contour. Inspect all transitions while advancing and retreating. Capture a crowded twelve-player scene and record frame times before setting production budgets.


## Blender verification on Windows

The 2026-12-15 run used Python 3.11 with bpy 4.5.18 and numpy 1.26.4. Use --bpy-python with the absolute path to that interpreter instead of --blender for module mode. The local v0.13 candidate exported a packed blend, a rigged FBX and six individual animation FBXs. Blender imported each FBX into a fresh scene and checked bones plus either skin binding or a nonempty action. Check pose fidelity and root orientation manually. Unreal import remains open. The normal Forge build now writes generated/vael.glb so it preserves the pinned reference.
