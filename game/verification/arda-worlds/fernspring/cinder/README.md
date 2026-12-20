# Cinder Library · The standing silhouette

**A7’s shot reaches the outer part of C5’s hit cylinder at tick 11. Neither camera sees a body pixel.** This test uses C5’s current position and gait at aim 14, the zero-lag diagnostic from [Moonwake](../../moonwake/cinder/README.md). C5 stands throughout. A7 stands or crouches. The game still displays the usual three-step delay.

The shot passes 323.99 mm from C5’s centre, 126.01 mm inside the 450 mm radius. In plan view the cylinder extends 171.48 mm past the line from A7 to shelf 19’s corner. The table projects each ray onto the shelf’s front plane at Z = −18.625 m. Positive distances clear X = 2.1 m. The cylinder row uses the outer tangent. The clothing rows use the outermost transformed vertices of Wayfinder’s walking pose.

| Projected clearance in mm | Tick 11 | Tick 12 |
| --- | ---: | ---: |
| C5 centre | −310.71 | −249.27 |
| Cylinder | +192.76 | +254.66 |
| Shot | +51.00 | +112.78 |
| Torso coat | −86.17 | −24.52 |
| Left upper sleeve | −3.28 | +58.44 |
| Mantle hem | +17.38 | +79.16 |
| Held item | +169.15 | +230.90 |

The steel upright sits 20.625 mm behind the nominal corner. On tick 11 the sleeve and mantle can extend just 0.062 and 0.171 output pixels past that upright. This geometric bound alone cannot establish visibility. With smoothing off / on, both body masks measured 0 / 0 pixels. Only the held item registered, at 1 / 4 pixels for standing A7 and 0 / 4 for crouching A7. On tick 12 both views gained 3 / 12 body pixels.

![C5 at ticks 11 and 12, with shelf 19 present and omitted, for both eye heights and smoothing settings](cinder.png)

Each pair shows the equipped view and its depth-tested mask at 5× nearest-neighbour enlargement. Mint counts pixels where the body alone registers. Gold counts additional pixels seen only with the held item. Body RGB counts visible colour changes without that item. Removing just the shelf instance in the browser recovers 12 / 41 body colour pixels for standing A7 and 14 / 40 for crouching A7 on tick 11. Restoring it reproduced all eight original readings.

## Reproduce

With Fernspring running, use Chrome, Playwright and Pillow 10.1+ from the repository root.

```powershell
python -B game/qa/fernspring_standing.py http://127.0.0.1:6898 .local-check/fernspring-standing/replay
```

The [probe](../../../../qa/fernspring_standing.py) checks the [pinned 368-shot feed](../../bookcloth/cinder/native/after-cinder-readability-summary.json) and all eight corresponding Moonwake rows. The [measurements](standing.json) cover Chrome WebGL High at 360 × 204 with 14 other peers. Counts describe these samples only. No room rules or timing changed.
