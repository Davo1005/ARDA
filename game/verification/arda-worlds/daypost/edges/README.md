# Parallax · Private field case study

**Keep these seams in QA.** Four blue corner guards close all 54 sampled gaps, including the standing shot 180 mm inside the east edge. A finer survey still finds two openings at standing height. Daypost retains the original case.

[Results](comparison.json) · [Original room controls](../../crestmail/routes/README.md) · [Private geometry](../../../../qa/daypost_edges.js)

| Camera | Crestmail geometry | Private study |
| --- | --- | --- |
| South face | [Front](before-webgl-front.webp) | [Front](after-webgl-front.webp) |
| North face | [Rear](before-webgl-rear.webp) | [Rear](after-webgl-rear.webp) |
| East, 4 mm outside, standing | [Narrow](before-narrow-open.webp) · [Canvas](before-canvas-open.webp) | [Narrow](after-narrow-open.webp) · [Canvas](after-canvas-open.webp) |
| East, 80 mm inside, standing | [Narrow](before-narrow-closed.webp) · [Canvas](before-canvas-closed.webp) | [Narrow](after-narrow-closed.webp) · [Canvas](after-canvas-closed.webp) |
| North, 4 mm inside, crouched | [Narrow](before-narrow-edge.webp) · [Canvas](before-canvas-edge.webp) | [Narrow](after-narrow-edge.webp) · [Canvas](after-canvas-edge.webp) |
| North, 180 mm inside, standing | [Narrow](before-narrow-fragment.webp) · [Canvas](before-canvas-fragment.webp) | [Narrow](after-narrow-fragment.webp) · [Canvas](after-canvas-fragment.webp) |

## Fit and occupied play

The guards wrap both ends of the existing radio case with blue steel, a nickel cap and one or two brass slashes. The west guard is 107 mm wide. The east guard spans 214 mm beside the knobs. Each piece fits inside the original collision box. The trial adds 54 faces, 88 vertices and 108 triangles to the scene.

C1 and A2 walk from spawn to opposite positions in a 16-seat room. The test reverses shooter and recipient, combines all four standing and crouching pairs, and checks all four edges, straps, dial and badge. Both copies preserve **192 successful shots and 240 stops**. The new seams place visible material on 18 previously empty lines at each broad face, six at the west edge and 12 at the east edge. Sixty-six other blocked shots meet the case sooner. The original first contact on all eight badge shots is unchanged.

Both copies match on all 48 navigation legs and 10,902 bot ticks with zero contacts. Across eight close passes, 628 steps maintain sight in both directions with at least 18.75 mm of clearance. The 32 arrival paths, 21,687 positions, 128 opening races, four trips and 62 patrol legs match the archived Parallax controls.

## What the opponent can see

The 432 shots and 400 walking views run with and without equipment in four modes. These are WebGL 800 × 450, WebGL 360 × 204 with smoothing off and on, and Canvas 640 × 360. The walking views use both current and interpolated positions. We compare depth coverage separately from the pixels which change colour when the target appears.

* All 1,536 open projections show the target. The smallest contrasting area is 757 pixels. The largest proportional loss occurs 4 mm outside the east edge in Canvas. Its standing C1 view of A2 keeps 4,113 of 5,186 covered pixels, or 79.31%.
* All 432 projections over newly marked stops still show part of the rival. The torso line now meets material, while the head or limbs can remain exposed.
* Of 1,920 blocked projections, 1,196 show any of the rival, down from 1,256. The 60 lost fragments all belong to shots that already met material. All 3,200 walking silhouettes retain the exact same coverage.

## Further openings

A separate mesh survey samples 1 mm intervals at 0.83 and 1.21 m. It checks whether a segment crossing the server box intersects any triangle of the radio. These are geometric tests. Counts include positions that players might be unable to occupy.

| Through the box | Lines | Original gaps | Trial gaps |
| --- | ---: | ---: | ---: |
| Across the two principal axes | 6,100 | 475 | 90 |
| Every 10° between the axes | 63,624 | 6,182 | 1,112 |

The axis sweep still finds 19 mm between the parcel and receiver (x 7.877–7.896 m) and 63 mm between the receiver and the eastern guard (x 8.772–8.835 m). Eight 1 mm strips remain at outer limits. Standing rays account for 1,064 of the 1,112 oblique misses.

**Next trial.** Fit narrow return flanges behind those two slots and bring the outer folds flush. Check their effect on the two dials, the badge and the worst clear Canvas shot. Repeat the diagonal sweep and full occupied controls before considering a player change.

## Render cost

| Renderer | Median, baseline → trial | 95th percentile, baseline → trial | Paired change | Unchanged control change |
| --- | ---: | ---: | ---: | ---: |
| WebGL 360 × 204 | 1.60 → 1.60 ms | 2.0 → 2.0 ms | 0.000 ms | 0.000 ms |
| Canvas 640 × 360 | 12.55 → 12.50 ms | 17.0 → 18.1 ms | +0.050 ms | +0.025 ms |

Canvas shows a longer tail in this short test. The duplicate baseline also reached 18.4 ms at the 95th percentile, so the measurements cannot isolate that increase to the guards.

Each renderer samples two opposite cameras at 1× and 2× with full detail. The three pages rotate through all six orders. Each page contributes 24 six-frame blocks after warm-up. We report the median paired difference in block medians, including synchronous readback. A second unchanged page estimates variation. These are desktop measurements.

## Reproduce

From the repository root, Python with Pillow and Playwright can check the archive offline.

```
python -B game/qa/daypost_edges.py verify
```

For fresh measurements install Chrome, Node and .NET 10 and point the [driver](../../../../qa/daypost_edges.py) at a Daypost publish directory.

```
python -B game/qa/daypost_edges.py capture --publication .local-check/daypost-live
python -B game/qa/daypost_edges.py measure --publication .local-check/daypost-live
```

The driver writes a private copy under `.local-check/daypost-edges` and uses temporary loopback ports 7284 and 7285 with separate databases. Both rooms run again. The verifier reconstructs the unchanged routes and actor baseline from the [Crestmail archive](../../crestmail/routes/comparison.json), checks the candidate row changes against complete digests, recomputes timing summaries and verifies all 20 photos. In the JSON, `visits.unmarked` counts gaps among the 240 occupied stops. The denser surveys are in `profiles` and `oblique`.
