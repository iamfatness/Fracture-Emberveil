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
