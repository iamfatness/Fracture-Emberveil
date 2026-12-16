# Engineering rules

Keep the repository private. Fetch before pushing, retain the v0.13 ancestry and use codex/ branches. Never commit credentials, invitation links, player replays or downloaded SDKs. Use separate worktrees outside OneDrive for independent changes.

Focus on the Basalt 5v5 loop. Preserve other formats in regression tests. Edit Web source files, regenerate the HTML and Worker via python Web/build.py and run ./scripts/Build.ps1. Use -Setup on fresh checkouts. Keep Forge/assets/vael.glb pinned. Review binary provenance before adding LFS assets.

Do not deploy by default. Keep unrelated Workers untouched. Report source, compilation, tests, visual inspection and human feedback separately. Never promote bot performance or generated character studies to human acceptance.
