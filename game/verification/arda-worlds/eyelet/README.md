# Eyelet · Spindle Quay

[Compare the layers and 38 photographs](index.html) · [Enter the harbour](http://127.0.0.1:5081/?world=cape-town) · [Continue on another computer](../../../../context/START-HERE.md)

The scanner sees spare canvas. The crew follow the gold stitches to water. Start on the market ramp, look for the red eye, then follow the boat to the water drop. The [printable signs](../sailcloth/Spindle-Quay.svg) still have the same outlines and colours.

## The cut

Each sign used four complete octagons beneath its artwork. The nearest one hides most of the other three. The [market print builder](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/cape-town/repair-loft.js) replaces the centre of each hidden backing with an 834 × 630 mm opening. Four convex pieces meet edge to edge around the opening. The front sheet covers the cutout and the original emblem, waves, fasteners and connecting stitches stay in place.

| Layer across one sign | Original area in m² | Remaining area in m² | Separation from face |
|---|---:|---:|---:|
| Outer ink | 0.896858 | 0.371438 | 1.95 mm |
| Gold | 0.827998 | 0.302578 | 1.30 mm |
| Blue | 0.782844 | 0.257424 | 0.65 mm |

The [mesh check](layers.json) cancels internal edges, verifies convexity and compares every outer edge against Runout. The shortest distance from an opening corner to the bevel is 34.648 mm. A ray from the back layer toward the front must tilt at least 86.77° from the normal before it could reach a bevel within the 1.95 mm gap. This geometric bound concerns the parallel sheets. [In-game photographs](views/README.md) check rasterization separately.

The nine layers lose 4.72878 m² of overlapping face area, down 62.86%. This percentage describes the sum of face areas before perspective projection. The display mesh grows from 555 to 609 triangles. The number of pixels saved on screen depends on camera angle, distance and depth testing.

## Measured cost

On this machine, Chrome WebGL at 800 × 450 drew the boat in **4.5 ms median** versus 5.0 and 5.1 ms for two unchanged Runout copies. The 95th percentile was 6.3 ms against 6.9 and 7.1 ms. The candidate beat the mean of the controls in 84 of 96 matched blocks. The boat improved in both load orders, at both zooms and at all three detail settings.

Across the six equally weighted cameras the median moved from 4.6 to 4.5 ms. Other views varied. The market entrance showed no paired change against the control mean and the doorway took 0.038 ms more. The [full measurements](cost/README.md) cover frame completion in this browser. They do not establish an FPS gain on every device.

## Player checks

- All 14 reference cameras and five encounters match pixel for pixel in WebGL and Canvas. Each pair uses one lossless image with separate hashes for the two builds. The [viewer](index.html) draws each layer from captured vertices, using the material palette without scene lighting. Its album shows the actual rendered frames.
- The [visibility comparison](views/comparison.json) retained all 480 fixed actor masks, the lighting inputs and the other 32 meshes. The [game tests](checks/README.md) compare 736 moving poses and 17 ramp views at two zoom levels in three renderer settings, for 2,310 paired samples.
- All 24 sector layouts, 2,368 bot visits, 384 pursuits, 3,072 opening races and 2,211,840 sight decisions matched. All 160 loft visits were clear. Both teams retained the two approaches and all 224 return checks passed. All 22 walks and 98 saved states passed. New profiles start with ambience and footsteps off. Saved choices remain independent.
- [Local play](live.json) covered Market ramp, Stitched sail and Quay landing by keyboard and emulated touch. Reopening the journal, resuming, reloading and replaying succeeded. [Both ports](release.json) matched 1,145 served assets apiece. Only Spindle Quay changed revision. All three refreshed [atlas](atlas.json) photos matched their originals.

## Starting elsewhere

Use Python 3.10+ at the repository root to check the archive. With the .NET 10 SDK, [launch the game](../../../../context/START-HERE.md) in another window to check its served module as well. The [clean launch](portable.json) used 1,319 tracked files and a separate empty data directory.

```powershell
python -B game/qa/eyelet_layers.py
python -B game/qa/eyelet_smoke.py
python -B game/qa/eyelet_smoke.py --url http://127.0.0.1:5081
```

[Views](views/README.md), [timings](cost/README.md) and [gameplay](checks/README.md) include the commands for deeper verification. The baseline is Runout at `f3842c5b`. Open the saved HTML directly from disk to compare the five drawing stages. No player profile or running server is required to see the photos.

## Next route

The [C5 replay](approach.json) matches Tiller at every step. Against the [earlier route with two wall contacts](../tiller/traces/comparison.json), both plans agree and the first position difference is 0.380 mm at step 204. The current route selects target 76 near block 40 at 103 ms behind and reaches target selection 135 at 345 ms behind. At the start of the update selecting 152, the difference is 445 ms. The respective updates last 5 and 100 ms, so the difference at the end of those steps is 350 ms.

At the first sampled elevation above the 3.2 m floor, the difference is **481 ms**. Arrival at 21,184 ms is 540 ms later. These samples can fall at different distances from the start of the stairs. Compare the timing of matched crossings near block 40 in a private replay before adjusting steering. Reproduce with `python -B game/qa/eyelet_approach.py --build .local-check/eyelet-repeat` after a Release publish. Keep both wall passes clear and repeat the [25,600 arrival tests](../runout/checks/README.md) before accepting another steering change.
