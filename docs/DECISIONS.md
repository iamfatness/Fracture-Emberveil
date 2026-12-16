# Decisions on 2026-12-15

- Restored all 17 commits through c941ace and configured the existing empty public remote as private before the first push. Preserve main at the baseline during review.
- Use the supplied Three.js implementation for playtesting and UE5 for native production. Validate the portable rules independently during engine setup.
- Test one 5v5 map. Keep the gameplay revision stable during the paired pass. Separate client view fixes from balance changes.
- Keep the live Worker untouched until multiplayer, art and human readiness have been reviewed. The v14 namespace isolates changed rules.
- Preserve original GLB bytes. Generate into Forge/generated and review exported candidates in new folders.
