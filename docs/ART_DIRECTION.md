# Vael • Dawn Keeper

Keep the existing Web/vael.webp portrait and Forge/assets/vael-sun.jpg atlas beside every candidate. The current procedural rig is a scale and timing reference. Final anatomy, materials and facial deformation need artist review.

## Concept brief

Draw a broad-shouldered gate defender in navy plates with warm metal edging and a sun shield. Keep the sun readable in silhouette with a few separated rays. Group hair into large swept locks. Carry the memorial names on the inner face of the shield so the player sees them while guarding. Reserve bright rim light for active defense and preserve team identification under neutral light.

For local generation, use the same reference crop, neutral light and camera for two iterations. Record the actual model, inputs, seed, prompt, settings and elapsed time with each output. Request front, profile and rear orthographic views, a neutral head turn, an open hand and a separate shield study. Reject mismatched straps or mirrored handedness before sculpting. Keep private references local.

## Review

Compare Idle, Guard, Sweep and Run at 3, 10 and 20 m in both arenas with labels hidden. Check the torso, shield and cape remain distinct when reduced to grayscale. Collect identification and defensive-window calls from five players. Apply the weights in Forge/PLAN.md and record failures as well as accepted revisions. No candidate has passed that review here.

## Palette revision

Use Forge/assets/reference.jpg for the ivory cape, silver plate and gilt trim. Navy belongs in underlayers. The new expression study follows that supplied turnaround. The earlier navy-plate brief is an alternate, pending art review.

## Basalt Court art transfer

Use the same checkout for all stages and fresh output paths. The exporter needs the installed Forge dependencies and FFmpeg on PATH. Run the DCC script in a dedicated background process with bpy 4.5.18. It resets the scene in that process. The Vael input below comes from the animation pipeline.

```powershell
node Forge/tools/court.mjs output/court-review7
D:/FractureTools/bpy/Scripts/python.exe Forge/pipeline/court.py output/court-review7
python -B Forge/pipeline/review_project.py output/native6/vael-basalt-014-06 output/UE7 --court output/court-review7
```

The static model uses the 5v5 placement functions from Web. It includes the floor, stairs, trim, piers, parapets, galleries and gate sightlines. Dynamic lights, contact decals, sky, objective and characters are separate. For FBX the exporter folds the two stone tints into their textures in linear space and assigns distinct paths to packed images. Otherwise Blender collapses the embedded images or loses the multiply node on export. The aligned bounds are approximately 39.16 by 29.16 by 9.028 m with the origin at the center of the floor.

On Windows, the Khronos validator reported no errors or warnings. Repeated GLBs had SHA-256 4c35ebcc78ecbdab0962c487fd1ee87486621ef41956f821c86494dcfb25cabd. Blender reimport recovered all 51,458 triangles and 21 material slots. Four distinct packed image hashes matched across all five textured assignments. The source and FBX audits also check bounds and pivot. Other FFmpeg versions may encode the textures differently.

By default the last command only prepares a copy. With an installed licensed engine and legacy FBX import enabled, add --engine "$env:UE_ROOT" using a new destination to build and import. The court importer checks source hashes, dimensions, texture count, project-local materials and absence of simple collision before writing Saved/CourtReview.json. The runtime disables collision on the art component. Native/README.md covers the two review switches, fallback and exterior boundary mismatch. The current combined mesh uses one origin for alignment review. Assess partitioning, lighting, surface response, collision fit and draw cost in Unreal before production use.

## Native team readability study

In the private Vael drill, blue enamel and fabric indicate allies. Red enamel and crimson fabric indicate opponents. The health display names the local team. Sun stays left and Moon stays right on the scoreboard. The score colors follow the viewer, just like the overhead bars. This treatment assumes one local player per viewport.

The 014-06 rig combines an atlas with three vertex-painted sections. The new material recolors pale plate and blue fabric on the atlas and keeps warm trim. Vertex-painted pieces use their own color without sampling the atlas corner. The cape needs a two-sided material because its outward-facing surface uses the back of the cloth mesh. The first test showed only thin strips from behind. The second restored the woven blue field and sun insignia. Check fill cost and overdraw on lower-end hardware.

Identical silhouettes, synchronized attacks, occasional cape intersections and occlusion by nearby characters still need work. Test with players who have difficulty distinguishing team hues. A material assignment check cannot establish recognition speed or acceptable color contrast.

### Dominion and hit feedback

The open court uses gold against the pale paving with dark outlines around the 6.25 m scoring radius in 5v5. The paired rails and twelve compass diamonds distinguish the boundary from floor seams. A tie shifts the ring toward ivory. Friendly control appears cyan and rival control appears red. The text above the reticle names the team and distinguishes an advantage from unopposed scoring. Keep Sun on the left from either spawn. Confirm these signals in motion with players who have difficulty distinguishing the team hues.

The eight health segments represent 40 HP each. A red trail shows the latest loss. The reticle briefly grows four gold diagonal strokes on contact. Preserve the central gap and avoid covering it with overhead bars. Check the 720p and 1080p layouts with F6 visible as well as without the timing panel.
