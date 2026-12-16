# Private asset register

The baseline is c941ace. No commercial clearance or final art approval is recorded here.

| Input | Evidence | Status |
| --- | --- | --- |
| Web/vael.webp | Portrait described in Forge/VAEL.md, SHA-256 c5fb13590ab94351d671664f39aba1b61840566cd680c34199de200aface1d87 | AI-assisted reference. Original model and terms unverified |
| Forge/assets/vael-sun.jpg | SHA-256 834f187e39fc9013b5effae594eac11d1308e74452f83c617609a3113c7f0b40 | Development atlas. Retain original layers if recovered |
| Forge/assets/vael.glb | Forge/pipeline/reference.json | Procedural development fixture, 19,964 triangles, 28 bones, six clips, one 1024² atlas |
| Forge/motion | Forge/motion/READMEFIRST.txt and Forge/VAEL.md | CMU captures converted by Bruce Hahne. Confirm downstream terms before distribution |

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. Idle uses 111_28, Walk uses 02_01, Run uses 02_03, Jump uses 02_04 and Sweep adapts 02_05. Guard layers an authored pose over idle.

For each replacement copy Forge/pipeline/reference.json and assign a unique revision, author, source, tools, rights status and SHA-256. Include parent revision, prompt, model version, seed, cost, consent references and license evidence where applicable. Keep sensitive records outside Git and reference them by internal ID. Allowed rights labels are unverified, internal-review and documented. All three produce review-only packages. Recheck the actual source evidence before external distribution.

## Vael expression and hand study

Forge/assets/vael-study-014.png was generated on 2026-12-15 using OpenAI image generation from Forge/assets/reference.jpg. The brief requested neutral, rally and pain expressions plus an orb cast and inner shield grip, in the existing silver, ivory and gold palette. The tool did not expose a seed or exact model revision. SHA-256 42b811e3a04fb2f51a686ef3065621fdb4d697af11a0caaedc8e1240206acc28. Internal concept review only. Verify finger count, handedness, grip and straps before modeling.

The first-person spell ornaments in Web/focus.js use generated geometry and the existing game palette. Web/sound.js synthesizes cast buffers at runtime from numeric parameters and deterministic noise with no external samples. Browser speech uses system synthesis with original short lines. It is excluded from the recorded game mix.

## Court and regalia studies

Generated on 2026-12-15 with the built-in OpenAI image generator. The two original prompts are in Forge/art/court-014.txt and Forge/art/regalia-014.txt. No third-party image inputs. Both outputs are original development textures for internal review. Model revision, seed and external distribution clearance are unverified. The PNG sources remain local. FFmpeg encoded the full square images as WebP at quality 91 and 88 respectively.

| Usage | PNG SHA-256 | WebP SHA-256 |
| --- | --- | --- |
| Web/court.webp, paving, stone, two reliefs | daae400cfd0e23cd232682aea852c2247ed3f140fd0eea99dd7eee8fb6f7bebf | 988dbbc1281460e2b5167cef0bb92c2699a0dd8cea1a827a4e7f56358b93c170 |
| Web/regalia.webp, six armor sets | 306609436e6d4632d0f3d28b5cc07b21a6c56f4d5f576e17f1eafb9e036a9981 | f726d7e2570ff5a358ef048198f6b7f81f1e3f7f0b3d76147bc5869e31278a05 |

The color maps contain painted shading. The renderer reuses their luminance for shallow surface variation. They remain review assets pending authored normal, roughness and metallic channels.

### UE 5.9 internal review

The December 16 UTC isolated import reused the pinned Vael 014-06 candidate, the existing Web sky and the audited Basalt export. The character atlas is the original embedded JPEG. The gauntlet uses the existing Web/scene.js plate and finger builders at a fixed pose. Its 16,200 triangles were exported as one vertex-colored FBX via Blender. The dome shader uses a mirrored arc to place the same eclipse over both approaches. The character material multiplies the atlas and imported vertex colors. The collision checks count the simple shapes on the visual mesh separately from the runtime court proxies. The packaged review has 21 court material slots, four referenced court textures and a 204.15 cm Vael with six clips. The isolated import and screenshots permit internal evaluation only. The character, sky and textures retain their earlier provenance and commercial clearance limitations.

The team materials in Forge/pipeline/ue_livery.py derive from the same 014-06 atlas and vertex-painted sections. No new third-party input was added. The masks assume the current UV quadrants, white atlas vertices and colored accessory vertices. Verify them again if the rig or atlas changes. M_Ally and M_Rival are generated only in the disposable review project. The base atlas remains available as a fallback. The same internal-use restrictions apply.
