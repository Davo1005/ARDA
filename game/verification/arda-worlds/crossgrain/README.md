# Crossgrain · Holding the sightline

[Explore the measurements and photos](index.html) without a server. Swap ends on the two Opal sightlines or any of the 24 crossings. Each of the 52 pairs shows Prismline on the left and Crossgrain on the right.

## What changed

The Canvas renderer now reuses the camera triangle for static geometry and a double-precision projection buffer for every face. Near-plane clipping still occurs before projection. A larger face expands the buffer. The renderer then reads only the corners of the current face. The [small regression test](../../../qa/prismline_coverage.mjs) draws a clipped triangle on either side of a twenty-corner face and compares the complete colour and depth results. It also checks wall order, transparency, resizing and cache reuse.

The aiming area still covers 90 × 90 pixels at 640 × 360 and 51 × 51 at 360 × 204. All three rays test their own depths. The [original two openings](../prismline/index.html) still show 24 and 34 rival pixels from C6 at tick 389 and A6 at tick 235. The neighbouring torso shots at ticks 388 and 390 still hit cover.

## Time per frame

At 640 × 360, moving frames took 39% less time at the median in the first run and 30% less in the repeat. Both 360 × 204 runs also improved while moving. Parked results were mixed. In the small reverse-order case the median rose from 2.55 to 2.90 ms. The 640 × 360 moving p95 still exceeded 95 ms in both rounds. These measurements vary with desktop load.

The [first run](canvas.json) started with Prismline. The [repeat](reverse.json) started with Crossgrain. Both ran separately after the other ARDA tests, alternating order for eight rounds of 24 frames per build per condition. These are synchronous call times in milliseconds in desktop Chrome, excluding display presentation. Moving cycles through eight archived views. Parked holds the same camera at tick 389 and reuses the static drawing. Each cell summarises 192 timed frames.

| First | Raster | Camera | Median old | Median new | p95 old | p95 new |
|---|---|---|---:|---:|---:|---:|
| Old | 640 × 360 | moving | 72.25 | 44.40 | 116.50 | 97.30 |
| Old | 640 × 360 | parked | 5.20 | 4.75 | 9.10 | 7.40 |
| Old | 360 × 204 | moving | 28.85 | 18.45 | 66.60 | 53.80 |
| Old | 360 × 204 | parked | 1.50 | 1.30 | 2.00 | 2.00 |
| New | 640 × 360 | moving | 58.05 | 40.60 | 116.50 | 96.00 |
| New | 640 × 360 | parked | 4.70 | 1.75 | 9.60 | 6.90 |
| New | 360 × 204 | moving | 49.40 | 20.75 | 76.30 | 51.90 |
| New | 360 × 204 | parked | 2.55 | 2.90 | 6.90 | 5.80 |

The [instrumented profile](crossgrain-profile.json) measures each stage separately. Projection, shading and extra depth are estimates from differences between runs that stop at successive stages. Blending uses a direct clock. Small differences are sensitive to timer precision and desktop load. Use the complete-frame timings above to compare builds.

| Raster | Stage | Old ms | New ms |
|---|---|---:|---:|
| 640 × 360 | Project faces | 4.1310 | 0.9690 |
| 640 × 360 | Surface shading | 7.5940 | 7.2250 |
| 640 × 360 | Additional depth samples | 1.4060 | 1.1190 |
| 640 × 360 | Blend samples | 0.1188 | 0.1031 |
| 360 × 204 | Project faces | 4.5500 | 1.0500 |
| 360 × 204 | Surface shading | 2.4500 | 2.6620 |
| 360 × 204 | Additional depth samples | 0.7370 | 0.6000 |
| 360 × 204 | Blend samples | 0.0375 | 0.0531 |

At 640 the eight moving frames pass 191,258 static polygons through projection. The new loops avoid evaluating over 1.6 million short-lived array expressions across those eight frames. This counts operations in source code. Actual heap use depends on the browser.

## What stayed the same

- [1,648 paired cameras](motion/crossgrain-sight.json) matched the screen and four software buffers. The 5,904 earlier actor tests matched their archived masks, giving 7,552 comparisons altogether. [Per-frame evidence](motion/crossgrain-planes.json.gz) includes the two extra sample planes. The [independent ray test](native/after-depth.json) recorded zero mask discrepancies across 2,959,200 sample positions in each build.
- [Photographic controls](art/crossgrain.json) match the raw colours of 288 occupied and empty views and all 35,510,400 Canvas depth entries. The additional WebGL check uses a single-sample depth texture replay. Native four-sample depth is unavailable for direct readback. [High](art-replay.json) and [multiple detail settings](performance.json) retained actor masks, IDs and static alpha.
- [Both teams](nav.json) kept their routes, [cover](retained/cover.json) and [286 directed walks](paths.json) with 196,788 matching movement frames. The ten opening suites repeated 3,456 races. [Opal shots](native/checks.json) matched all 828 guide shots and 1,196 corner probes against the [previous signed results](../prismline/native/prismline-navigation.json). [92,160 sight tests](native/sight.json) recorded no change to exposure or positions. The [four bot rooms](native/rooms.json) recorded 69 bot-on-bot hits.
- [24 stories](departures.json) restored the original view. The [22 guided walks](walks.json) kept their 76 stops. [Background and footsteps](audio.json) start silent. Separate settings still persist.

[Reproduction steps](../../../../context/TECHNICAL.md#crossgrain-checks) compare against Prismline at `7baf421d`. Eleven map revision strings change with the shared renderer. All 24 layouts match. Narrow viewports were simulated on desktop. Physical phone speed is untested. The [remaining blocked-view differences](../prismline/motion/prismline-sight.json) still need separate attribution.
