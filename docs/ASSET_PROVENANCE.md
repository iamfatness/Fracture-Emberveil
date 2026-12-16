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
