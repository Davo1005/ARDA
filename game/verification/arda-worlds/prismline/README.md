# Prismline · Between the screens

[Compare the two eyes and all 24 crossings](index.html) offline. The initial view shows C6 aiming across Opal Viaduct at tick 389. Use the three ticks, swap eyes, switch equipment, and step through full, 4× and 12× views. The last zoom compares the previous WebGL image with the current Canvas image. All normal pairs show the same renderer before and after. The mask depicts the central crop. The counters include the full frame.

## The opening

At row 180.5 the [two screens](native/prismline-navigation.json) leave a gap from x 319.5243 to 320.2669. The old centre rays at 319.5 and 320.5 hit metal. Canvas now checks two more horizontal rays in each pixel around the reticle. Each has its own depth buffer entry. At tick 389 the left, centre and right rays have 14, 0 and 10 actor samples respectively from C6. We leave the geometry and targeting rules intact.

| Tick | Server shot | C6 Canvas before → after | C6 WebGL | A7 Canvas before → after | A7 WebGL |
|---|---|---:|---:|---:|---:|
| 388 | Screen 26 | 15 → 34 | 34 | 28 → 29 | 27 |
| 389 | Clear | 0 → 24 | 31 | 31 → 42 | 47 |
| 390 | Screen 30 | 0 → 0 | 0 | 30 → 45 | 45 |

The table counts pixels affected by the rival at 640 × 360. A limb can be visible while a torso shot is blocked. [The 24 restored pixels](art/gpu-ab-c6a7-c6-aim-389.jpg) all overlap the WebGL reference. Four change by at least 32 levels in one channel. At 360 × 204 the C6 opening gains six pixels. The other recovered sightline, [A6 facing C3 at 235](art/crop-canvas-ab-c3a6-a6-aim-235-held.jpg), goes from zero to 34 at 640. Both assignments share these poses.

## Evidence

- [9,224 paired observations](motion/prismline-sight.json) include the equipped and unequipped views, small screens and 5,904 earlier controls. At 640, all 160 clear edge views show a rival, up from 156. No previously visible rival disappears. The older clear subset matches WebGL on visibility in 3,696 cases, including 258 with no visible signal in either renderer. [Complete observations](motion/prismline-samples.json.gz) record the per-frame comparisons.
- [Independent geometry checks](native/prismline-navigation.json) agree with the software actor mask on 5,724,000 depth entries across both builds. The 828 original shot results and 1,196 corner probes match. At Opal, 92,160 moving sight checks recorded no change to exposure. Both teams keep 45 patrol legs. Four 90-second candidate rooms saw 68 bot impacts.
- [72 paired views per renderer](art/prismline.json) cover 48 crossing directions and 24 close views. No WebGL pixel changed. No Canvas pixel changed outside the central 90 × 90 area. On the 48 crossings the [rival masks](art/support.json.gz) gained 805 pixels and lost none. We count colour before JPEG compression, including equipment and shadows.
- [Navigation](nav.json), [cover](retained/cover.json), [286 directed walks](paths.json) and 3,456 opening races across ten suites preserved the routes. [22 guided walks](walks.json) retained 76 stops and 9,002 camera frames. All 24 story departures restored their views on [desktop](tour-1120.json) and [narrow screens](tour-320.json). [Audio tests](audio.json) confirm silent background and footsteps on first run, saved preferences and waiting-room silence.

## Frame cost

[Eight poses](canvas.json) were rendered in alternating build order after warm-up. Moving frames cycle through all eight poses. Parked frames draw C6 at 389 with the static scene cached. Each measure is synchronous browser render time in milliseconds. The eight-round run and the [four-round repeat](repeat.json) ran without other ARDA suites. Desktop load varied even between these runs. The [concurrent run](canvas-busy.json) overlapped other checks. These desktop Chrome tests exclude display presentation.

| Run | Size | Camera | Frames per build | Median before | Median after | p95 before | p95 after |
|---|---|---|---:|---:|---:|---:|---:|
| Isolated | 640 × 360 | moving | 192 | 68.35 | 73.00 | 107.20 | 126.10 |
| Isolated | 640 × 360 | parked | 192 | 4.35 | 2.50 | 8.40 | 9.00 |
| Isolated | 360 × 204 | moving | 192 | 41.40 | 35.85 | 68.80 | 70.80 |
| Isolated | 360 × 204 | parked | 192 | 4.30 | 5.35 | 7.50 | 8.10 |
| Repeat | 640 × 360 | moving | 96 | 73.15 | 81.00 | 107.50 | 130.50 |
| Repeat | 640 × 360 | parked | 96 | 5.75 | 2.35 | 9.80 | 9.70 |
| Repeat | 360 × 204 | moving | 96 | 42.45 | 51.55 | 70.20 | 75.70 |
| Repeat | 360 × 204 | parked | 96 | 4.90 | 2.45 | 7.30 | 7.10 |
| Concurrent | 640 × 360 | moving | 96 | 25.65 | 28.70 | 28.80 | 32.20 |
| Concurrent | 640 × 360 | parked | 96 | 2.50 | 2.60 | 3.30 | 3.30 |
| Concurrent | 360 × 204 | moving | 96 | 14.60 | 16.50 | 18.70 | 19.60 |
| Concurrent | 360 × 204 | parked | 96 | 2.00 | 2.00 | 2.70 | 2.60 |

[High WebGL replay](art-replay.json) gave 1.36 → 1.40 ms at p95 on paired timestamps. Actor IDs, masks and static alpha matched. The [batching check](performance.json) also exercised Balanced and Low. Device performance can vary.

## Remaining work

Optimise the moving Canvas view while retaining the central and peripheral checks. One blocked C4/A4 view at tick 342 still shows one WebGL-only pixel. Ten earlier blocked cases also differ in visibility. The existing 135 shot stops indicated by light alone remain unchanged. A physical handset and recognition by a human player are untested.

[Reproduction steps](../../../../context/TECHNICAL.md#prismline-checks) compare Rivetline at `5b0a55d5` and Prismline. Eleven map revision strings change because their manifests include the shared renderer. The other thirteen retain archived renderer hashes. Use the served renderer digest to distinguish the builds.
