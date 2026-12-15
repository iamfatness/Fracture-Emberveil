# Vael • Dawn Keeper | 0.05

Open Emberveil-Forge.html after extracting the review ZIP. Drag around Vael, click the concept sheet to enlarge it and scrub each clip from the side. Open Vael-A.glb to compare the wider shield. Reload to restore B. Forge-Playtest.html runs offline with bots and the exported clips. Choose Tala to see Vael. Cloudflare instead layers the motion at runtime so the guard can blend into a run.

## F04 • Two local variants
Both derive from assets/reference.jpg and the same code-built mesh. The reference shows a silver-haired elder, a sunburst clasp, a pale trailing mantle and a long pointed shield. Both keep the existing shield socket on the character's right. The brief for the AI-assisted atlas was to preserve the face and render ornate bronze-gold armor, ivory fabric and the radial shield as separate surfaces. The source tree preserves the JPEG and runtime WebP. No paid sculpt service was used. Image model revision, seed, exact generation cost and duration were not recorded.

A.png shows the wider shield close to the chest. It conveys mass but obscures the clasp and part of the breastplate. Inspector.png shows B with the shield at 81% width and 94% height, held farther out until guard. B is the playtest choice. Collision and skill range remain identical. Both share one topology, so an independent sculpt comparison remains open. The face relies on a texture, the boots are rounded and the layered skirt and hair need more sculpting. Materials still need separate normal and roughness maps.

## F05 • Motion review
The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. BVH conversion by Bruce Hahne. See READMEFIRST.txt. BVHs came from https://github.com/una-dinosauria/cmu-mocap/tree/09a07f54f3bbb58797325f009282d0b2048a2871/data in directories 002 and 111.

Idle uses 111_28. Walk, Run, Jump and Sweep use 02_01, 02_03, 02_04 and 02_05 respectively. Sweep adapts the recorded strike to the free arm. Guard uses a custom defense pose over captured idle. First-person hands have their own poses. Jump leaves vertical travel to the game. The rig has 19 bones and no finger or facial capture. The embedded atlas is 1024 square. See report.json for validation and the exact GLB hash.

Compare an opponent running across the point with and without legacyPose=1 appended to the private URL. Check planted feet during reversals, wrist contact at full guard and cape clearance during jump. Record the arena, hero, browser and timestamp for any pop or slip. Motion tests verify sample hashes, loop endpoints, finite transforms and socket position. They cannot certify natural foot contact or eliminate mesh intersections. Final art review, foot locking, deformation cleanup and native engine validation remain open.
