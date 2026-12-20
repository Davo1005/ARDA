# Nightferry · Shelf 20

## Isolated trial

The [cost report](isolated.json) uses Wickflash in separate browser pages. Each page keeps the same steel post, handle, bevel and dark enamel backing. **End** draws only the keeper illustration. **Lights** draws only the two side panels. **Six** reduces the 28-vertex sun to 20 vertices, the 12-vertex eye to eight and the small octagons to hexagons. **Noop** runs the browser interception without changing the file. The additional **rotate** picture trial retains the large disks and rotates hexagons on studs up to 12 mm radius by 15°.

The two camera positions follow [Threadwell](../../threadwell/timing.json). For each position the 800 × 450 high-detail timing uses a standing 1× view and a crouched 2× view with a small yaw movement. Each pass rotates five variants over ten blocks, reversing the order halfway. A second pass reverses page creation. Each variant sees the same 80 six-frame blocks. The [samples](samples.json.gz) record submission, synchronous finish with readback and idle intervals in milliseconds. Negative paired differences favour the variant over full. These are local measurements with a short sample and no guaranteed speedup on other hardware.

| Wickflash rendering | Shelf triangles | Median pair difference | Faster blocks out of 80 | Frame p95 |
| --- | ---: | ---: | ---: | ---: |
| Full | 2,005 | — | — | 8.9 ms |
| Noop | 2,005 | 0 ms | 39 | 9.0 ms |
| End | 1,743 | +0.050 ms | 37 | 8.9 ms |
| Lights | 1,834 | −0.275 ms | 54 | 8.6 ms |
| Six | 1,917 | −0.050 ms | 41 | 8.9 ms |

Keep the full keeper and lanterns. Removing the keeper has the largest effect at the magnified bend (−1.025 ms), but also removes the route illustration and changes the baked shadow. The cheaper disks preserve the shadow and save 88 triangles. They finish sooner in 41 of 80 blocks, with no p95 improvement.

In the [full keeper view](variants/full/east-near.webp), the [hexagon version](variants/six/east-near.webp) changes 634 pixels, including 56 in the hand rectangle and 103–106 per knot. The [small-stud alternative](variants/rotate/east-near.webp) saves 52 triangles and changes 96 pixels. It leaves the hand rectangle and the [eye close-up](variants/rotate/east-close.webp) unchanged within the measured feature boxes. These projected areas can include surrounding paint. The smaller trial was reviewed visually only.

## Player checks

The two publications agree on all 32 live 640 × 360 shots and all 40 actor measurements. WebGL and Canvas retain the local hit marker and the world impact coverage. The revised daylight bake changes the [fine height byte in 12 of 262,144 texels](sunlight.json), within two adjacent rows. Its projection and light vector stay fixed. No actor coverage, limb contribution or boot shadow changes at these poses.

The [bend before](lantern/before/bend.webp) and [bend after](lantern/after/bend.webp) show the new print beside the lamp. This view changes 6,540 pixels at 1× and 13,944 at 2×. Both magnifications match exactly for the east, south and north lamp views.

The [match receipt](matches.json) replays the [Wickflash shots](../../wickflash/edges/README.md) on Salt Archive at 1× and 3× using both renderers. The native rooms include all 16 seats. A2 aims at C5 for ticks 11, 12 and 15. C2 also walks east and west across the tick 12 line in separate controls. All snapshots and recipients are compared before the image checks. For the moving controls an extra replay measures C2 and C5 separately. Body and equipped screen coverage use the WebGL alpha or software depth test. RGB comparisons omit the arms including the hands, torso, equipment and boot shadow one at a time. The shadow digest measures the complete 512 × 512 packed sunlight texture.

## Reproduce

From the repository root with .NET 10, Python, Playwright, Google Chrome and Pillow, run the timing first with the machine idle. The destination can be replaced by an empty scratch folder.

```
python -B game/qa/nightferry_edges_cost.py http://127.0.0.1:5081 game/verification/arda-worlds/nightferry/edges
python -B game/qa/nightferry_edges.py before game/verification/arda-worlds/nightferry/edges .local-check/wickflash-live http://127.0.0.1:5081
python -B game/qa/nightferry_edges.py after game/verification/arda-worlds/nightferry/edges .local-check/nightferry-live http://127.0.0.1:7198
python -B game/qa/nightferry_edges.py seal game/verification/arda-worlds/nightferry/edges
python -B game/qa/nightferry_edges_shadow.py http://127.0.0.1:5081 http://127.0.0.1:7198 game/verification/arda-worlds/nightferry/edges
```
