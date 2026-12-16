# Performance evidence

Targets are 60, 144 and 240 FPS by tier, with at least 60 simulation steps per second. Frame budgets are 16.67, 6.94 and 4.17 ms. Averages can mask slow frames.

2026-12-15, i7-14700K, RTX 4090 driver 621.47, headless Chrome D3D11, competitive 1280 × 720, unrestricted frame scheduling, video disabled. A local player used scripted movement, primary and abilities against bots. Simulations ran concurrently. Figures cover roughly four seconds per role after startup.

| Run | FPS | P95 ms | CPU draw median ms | GPU median ms | Peak calls | Peak triangles | JS heap MB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vael 5v5 | 239.7 | 5.6 | 3.2 | 0.26 | 323 | 84166 | 42.1 |
| Tala 5v5 | 284.2 | 5.0 | 2.8 | 0.24 | 305 | 80020 | 35.1 |
| Sera 5v5 | 257.2 | 5.5 | 3.2 | 0.15 | 308 | 94596 | 37.3 |
| Vael 6v6 | 241.3 | 5.8 | 3.4 | 0.26 | 262 | 89238 | 42.1 |

CPU measures display preparation through HUD drawing. GPU uses delayed WebGL timer queries around scene and hands, excluding canvas copy and display. Heap is a browser estimate. Calls and triangles count submissions. The v0.13 Vael 6v6 sample was 260.9 FPS and 5.8 ms P95 with different instrumentation. Repeat full rounds on each hardware tier, sample process memory and profile hitches before declaring a target met. See NETWORKING.md for Worker timings.

The table records preview 1, commit 652707c. The subsequent formation change affects visible encounters. Repeat the sample before comparing preview 2.

## Preview 3 on the same workstation

Run .venv/Scripts/python Tests/pacing.py --size 6 --seconds 60. The sampler stops on a completed round and records its actual duration and score. In one 60.323 s sample on cc25c58 it counted 57,465 uncapped headless animation callbacks (952.6/s), P95 1.4 ms, P99 4.1 ms and worst 35.5 ms. 563 intervals exceeded 4.17 ms and one exceeded 16.67 ms. At tick 143 the preceding CPU render took 48.9 ms, so callback intervals alone understate this stall. Initial renderer preparation took 410.3 ms before sampling. Median CPU render was 0.8 ms and WebGL scene and hands 0.128 ms. Peak submissions were 296 calls, 93,290 triangles and estimated JS heap 33.1 MB.

These measurements exclude display delivery and OS process memory. The camera can face away from the fight during stationary scripted play. Repeat with active aim, cold launches and presentation timing before drawing a hardware conclusion. Use --compare and --reverse to vary ordering of the legacy canvas copy and layered presentation.

## Basalt 5v5 follow-up

On d5a14bf, --size 5 delivered 60,143 callbacks in 60.310 seconds on the same headless setup. P95 was 1.4 ms and P99 was 4.3 ms. 614 intervals exceeded 4.17 ms. One exceeded 16.67 ms, a 53.1 ms interval at tick 144 after 60.2 ms CPU render work. The recurring hitch near tick 143–144 spans both team sizes. Median CPU render was 0.7 ms and GPU query 0.115 ms. Peak submissions reached 237 calls, 94,984 triangles and 35.1 MB estimated JS heap. Warmup took 401.1 ms. A separate offline ZIP round on this revision passed review and rematch after 53.37 seconds.

## Cached screen tints

Tests/first_contact.py takes an optional offline HTML file and runs three fresh Chrome processes. Each run measures the maximum CPU time inside draw from two ticks before to eight ticks after the first damage and guard transitions. It delays guard by 0, 200 and 400 ms. Test the old and new files separately, with --output pointing at distinct evidence directories.

| 6v6 sample | First damage peaks, ms | First guard peaks, ms | First second peaks, ms |
| --- | --- | --- | --- |
| d5a14bf | 55.7, 56.3, 49.0 | 43.5, 51.5, 54.2 | 25.0, 24.9, 23.8 |
| Cached tint | 12.9, 8.0, 9.5 | 1.7, 1.8, 2.0 | 30.1, 27.1, 20.2 |

The renderer now reuses a 640 × 360 mask for each color and radius pair and requests software rasterization on these small canvases. Direct gradient fills had coincided with stalls on subsequent WebGL work. The tint hue is uniform through the fade and the additive guard edge has less glow. First-second stalls remain.

The following scripted 5v5 round ended after 54.897 s of sampling. Of 54,803 callback intervals, 546 exceeded 4.17 ms and none exceeded 16.67 ms. P95 was 1.4 ms, P99 4.1 ms and maximum 11.2 ms. Median CPU render was 0.7 ms and median GPU scene and hands query 0.114 ms. Peaks were 239 calls, 94,978 submitted triangles and 39.6 MB estimated JS heap. This run excludes startup, and the two matches had different durations and fights.

## Preview 5 on RTX 4090

Reproduce with .venv/Scripts/python Tests/pacing.py --size 5 --seconds 60 --output output/preview5-perf5 and repeat with size 6 and a fresh output directory. Both samples used 1da8bcc in offline headless Chrome, 1280 × 720 with D3D11, uncapped, after the opening 2.25 s.

| Teams | Seconds sampled | Frames | P95 / P99 / worst ms | Over 4.167 ms | Median CPU / GPU ms | Peak calls / triangles | Peak JS MB |
| --- | ---: | ---: | --- | ---: | --- | --- | ---: |
| 5v5 | 50.57 | 22,867 | 3.5 / 4.1 / 13.8 | 192 | 1.7 / 0.117 | 235 / 95,020 | 37.3 |
| 6v6 | 60.68 | 22,938 | 4.1 / 4.9 / 14.4 | 1,097 | 2.0 / 0.247 | 276 / 93,290 | 35.1 |

The first round ended 1.96 to 100. The second was still running at cutoff. Neither sample exceeded 16.67 ms. Preparation took 553 and 643 ms respectively. The higher 5v5 CPU and P95 values than the previous run warrant repeated tests with the same recorded fight and controlled background load. These callback intervals exclude startup and monitor presentation. GPU queries cover only the instrumented passes. Network, low-end hardware and native frame budgets remain open.

## Preview 6 measurement

At 63506ac, 5v5 headless Chrome with ANGLE D3D11 on RTX 4090 recorded 28,419 callbacks over 50.58 s after warmup. Competitive at 1280 × 720 had 3.10 ms P95, 3.58 ms P99 and 14.9 ms maximum. Median render CPU time was 1.2 ms and the median GPU query was 0.120 ms. Peak calls, submitted triangles and JS heap were 206, 113,820 and 50.4 MB. There were 82 intervals over 4.167 ms. Preparation took 1,069.5 ms. Background activity was uncontrolled. The 6v6 test was stopped after a desktop cursor confinement report. Its data is excluded. High and Epic now use 1920 × 1080 and 2560 × 1440 respectively and have no frame pacing result here.

## Native Windows internal review, December 16 UTC

UE 5.9.0 Win64 Development with the Basalt review pack rendered offscreen on the RTX 4090. The 1280 × 720 screenshot pass used a 45 FPS cap. The 320-frame video used fixed 30 Hz simulation timing. Both exited cleanly. Neither is a performance test.

Two uncapped D3D11 runs requested 1920 × 1080 and recorded 9,000 frames each. Excluding 500 warmup frames, P95 frame times were 4.986 and 4.970 ms. Frame times exceeded 4.167 ms in 2,842 and 2,809 intervals and exceeded 6.944 ms in two and three intervals. No measured interval exceeded 16.667 ms. Both processes returned 777003 after the CSV finalized. A third run using a timed shutdown instead of immediate profiler exit returned the same code. Treat those samples as diagnostic only. The UE 5.9 source labels this exit code CrashReporterCrashed. It does not identify the original fault. No public or human acceptance decision depends on these samples.

Two timed controls with the CSV profiler off exited cleanly after 10 and 40 seconds. A 2,400-frame sample returned 777003 with threaded CSV processing. A run of the same length exited successfully with -csvNoProcessingThread. The harness now uses this flag. This isolates a way to avoid the failure during profiling. It does not establish the engine fault's root cause.

The next 9,000-frame capture exited successfully. Across 8,500 measured frames and 30.79 seconds, frame time median, P95, P99 and maximum were 3.625, 4.824, 5.329 and 7.196 ms. The 60, 144 and 240 Hz frame budgets were exceeded 0, 1 and 2,135 times. P95 game thread, render thread and GPU times were 2.329, 4.782 and 4.827 ms respectively. Peak draw calls were 359, peak RHI primitives drawn were 994,639 and peak physical memory was 593.9 MB. RHI primitives include multiple passes. This stationary spawn camera observes bots from one angle. The capture excludes display presentation, human camera motion, internet transport, other hardware and simultaneous audio.

An additional run at shadow and post-process quality 2 with screen-space reflections off measured 4.918 ms P95 with 2,293 frames over 4.167 ms. The engine appended counters partway through capture, so the analyzer was changed to validate the final header and require each measured counter on every retained row. These settings showed no improvement in this sample and were left out of the default game.

## Native Windows build 15, December 16 UTC

The verified build at 8576630 used the two-sided team materials and wider opening lanes. The offscreen spawn profile on the RTX 4090 used the same D3D11 settings and 9,000-frame capture. After 500 warmup frames, 8,500 frame intervals covered 30.912 seconds. Median, P95, P99 and maximum frame times were 3.672, 4.784, 5.228 and 6.583 ms. The 60 and 144 Hz budgets had zero misses. The 240 Hz budget had 2,101 misses. P95 game thread, render thread and GPU times were 2.300, 4.724 and 4.745 ms. Peak GPU time reached 7.488 ms. Peak physical memory was 593.65 MB and peak draw count was 356. This is one stationary camera on one high-end machine. The sample cannot isolate the cost of the cloak because placement and visibility also changed.

The separate silent side-by-side entry clip compares builds 12 and 15 at half speed, showing frames 45 through 149 of the same fixed 30 FPS forward movement command. The player receives less damage in the new example and passes through the fight. This observation does not establish balance or prove bots always maintain spacing. The other side at 45 FPS still shows a close arm crossing the reticle. The HUD now keeps health bars away from the score and displays the regroup time on a dark panel.

### Native audio review build 16

The extracted Win64 package matched all 44 staged files. ZIP SHA-256 58e44d554e00f65cbbe6cf14a1c73329dbdbdbce98c4f925a10b24bb3215d523. The offline opening fight produced 320 images and 512,000 stereo sample frames. The local game queued 10 footsteps, 11 sweeps, five confirmed hits, five damage cues, one Veil and one Rally. The other nine actors queued 54 steps, 53 sweeps, nine Veils and two Rallies before voice limiting. This sequence did not exercise the remaining cues. The C++ signal tests rendered all twelve patches.

The raw mix measured 0.2474 peak, 0.0295 RMS and 0.00976 RMS channel difference. The encoded clip reported 10.666016 s of H.264 video and 10.666 s of stereo AAC at 48 kHz. FFmpeg reported a true peak of -11.9 dBFS. The capture demonstrates the game event path and the offline generator. It excludes Windows playback, physical output latency and subjective listening.

The same extraction passed a separate 30.81 s loopback test with sound and graphics disabled. The capped listen host averaged 63.998 Hz and its longest tick was 16.26 ms. The client capped at 144 FPS reported 95.0 ms median ping, 64.04 moving notifications per second and a 20.93 ms P99 gap. The largest position correction measured 5.28 cm. This run cannot establish the cost of mixing while playing online.

### Build 21 connected client

The private Windows development ZIP has SHA-256 7adacba07e5ab4da352956c4bed7fa861749cba221c47ad21529f1a0762f4fa2. All 44 staged files matched the fresh extraction. The uncapped RTX 4090 test used D3D11 at 1920×1080 offscreen with VSync and audio disabled. One client observed the match from Moon spawn with F6 timing visible. A null RHI listen host on the same workstation ran at an explicit 64 FPS cap. Both players stayed at spawn while eight bots fought. Each direction requested 40 ms of delay.

| Metric | Median | P95 | P99 | Maximum |
|---|---:|---:|---:|---:|
| Frame interval, ms | 2.83 | 4.44 | 5.01 | 6.49 |
| Game thread, ms | 1.69 | 2.29 | 2.52 | 3.13 |
| Render thread, ms | 2.80 | 4.40 | 4.96 | 6.45 |
| GPU, ms | 2.90 | 4.34 | 5.04 | 7.60 |
| Draw calls | 290 | 317 | 319 | 324 |
| Primitives | 766,055 | 853,453 | 853,657 | 917,541 |

After 500 warmup frames, 8,500 samples covered 25.547 seconds. Zero frame intervals exceeded the 60 or 144 FPS budgets. 767 exceeded the 240 FPS budget. Peak physical use was 580.03 MB and the local GPU memory counter reported 561.93 MB. The authority recorded 1,673 intervals in 26.14 seconds at 63.999 Hz with a 16.16 ms maximum. The test excludes real presentation, headset output, physical controls and internet routing.

The separate timing panel inspection showed 45 FPS offline at a 45 FPS cap. The connected client saved 91 images at 720p. A frame near the end showed 10 FPS and 293 ms ping while the host reported 64 Hz. Saving each frame interferes with client timing. Do not use that capture as a performance run.

## Short slowdowns during 5v5

The packaged load report includes slowestWindow under serverPacing and the rendered client's clientFrames. At 64 Hz, the server measurement times every consecutive set of 16 intervals. At 144 FPS, the client measurement uses 36. The interval count is one quarter of the configured rate rounded to the nearest integer. The duration can exceed 250 ms. Each record includes the start relative to that process's first sample and the effective rate across the slowest set. The existing P99 and single hitch checks still apply.

Replaying the saved build 33 traces shows why this matters. The 128 Hz fast replication test with combined moves took up to 250.96 ms for 32 server intervals (127.51 Hz) while 36 client intervals took up to 387.72 ms (92.85 FPS). These worst windows occurred at different times. With fixed delay at 64 Hz the first run's slowest 36 client intervals took 336.55 ms and the repeat took 253.96 ms. Frame presentation and physical input latency remain unmeasured.

## Rolling server tick checks

Native/court_load.py now records serverPacing.rolling60. For each tick with at least 60 later intervals, it times the next 60 intervals and counts those taking over one second. The windows overlap, so one hitch can affect many measurements. slowestHz uses the longest duration, and startSec is relative to the first timestamp. This is an additional diagnostic alongside the existing average, 99th percentile, hitch count and shorter slowestWindow. A passing average alone cannot establish consistent delivery to each observer.

Each client's view.minimumGivenPrevious estimates how much visible camera translation remains unavoidable with the previous frame held fixed. Subtract the previous camera offset from the movement replay correction, take the vector length and subtract the available 12 cm of translation, bounded below at zero. As in the eye trace, exclude discontinuities over 40 cm and nonconsecutive frames. This isolates a single frame and does not predict what a different correction history would produce. High values suggest investigating why prediction diverged before it reached the camera.
