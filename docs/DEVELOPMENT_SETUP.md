# Windows development

Use PowerShell 7 from a checkout outside OneDrive. Run ./scripts/Build.ps1 -Setup with Git LFS, Python 3.12 and Node 24 on PATH. Repeat without -Setup after edits. Add -Capture on Windows with Chrome and D3D11 to save local JPG, WebM and JSON measurements under output/playwright/v014. Run ./Native/Build.ps1 Rules for the independent C++ checks. See Native/README.md for UE_ROOT, packaging and server launch.

## Local inventory on December 15, 2026

- Intel i7-14700K, 28 logical processors, 31.69 GiB usable memory. NVIDIA RTX 4090, 24,564 MiB, driver 621.47. C had about 35 GiB free and D about 915 GiB. Prefer D for Unreal and caches.
- VS 2022 Build Tools and VS 18 Build Tools and Community have the x64 C++ component. Windows SDK includes 26100 and 28000. VS Code, FFmpeg, Docker Desktop CLI, Git 2.54, Git LFS 3.7 and authenticated GitHub CLI were present. Docker engine operation was not tested.
- Installed Playwright 1.66 and Chromium in the local toolchain. Installed Wrangler 4.173.1 and Miniflare in Ops. Use npm ci there. The standalone Go 1.27.5 toolchain is under D:/FractureTools/go/bin. Add that directory to the session PATH for go test ./... and go build from Windows.
- Blender GUI download was unavailable. A separate Python 3.11 environment under D:/FractureTools/bpy runs Blender 4.5.18 scripts. See ANIMATION_PIPELINE.md. ComfyUI, RenderDoc, Unreal and Insights were not found during the initial audit. Check installations before use. The RTX card is a candidate for local inference, with no local model benchmark or license clearance. Motion capture currently uses recorded CMU data. Test video retargeting only on consented material.

The original Windows experiment is distinct from UE5. GitHub private branch protection returned HTTP 403 on this plan. Use feature branches, review and the Windows checks. Keep production secrets outside Git and player data outside the checkout.

After a successful local build, run ./scripts/Archive.ps1 on a clean committed checkout to regenerate, package, extract and compare the offline files. It launches Chrome with networking disabled for a complete round, replay review and new match. The revision-specific archive remains in output with its local test extraction. Existing archives are preserved. Publication is separate.

## Local gameplay footage

Run .venv/Scripts/python Tests/highlights.py output/highlights on Windows after building. Supply --build with the path to an extracted offline HTML to check that file. Chrome records a composite of the world and HUD plus the Web Audio mix. Operating-system speech, microphone and desktop audio are excluded. FFmpeg concatenates the scripted Vael, Tala, Sera, Iven and Cass openings to Basalt.mp4. Use a different output folder with --drill for a complete offline round driven by the built-in bot decisions, with smoothed camera turning. Capture and performance runs must be evaluated separately.
