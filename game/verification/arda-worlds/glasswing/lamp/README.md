# Glasswing · Rivals through the clinic lamp

The 16 mm southern upright keeps every previously visible rival in these tests. At step 130 both C7 and A2 aim through the lamp. The target seen from C7 goes from 58 to 57 WebGL pixels and stays at 42 Canvas pixels. In the reverse direction the target stays at 88 WebGL and 53 Canvas pixels. Some targets cover just a few pixels. Visibility in this test does not establish recognition by a player on a phone.

[Viewer](../index.html) · [Comparison](comparison.json) · [Six variants](pilots.json) · [Current room tests](../routes/README.md)

## Photographs from both sides

The counts link to original, lossless game frames. Read each pair from Keelson to Glasswing. The observers stand at their recorded positions on assignment AB and aim at their rival's native position. WebGL images are 800 × 450. Canvas images are 640 × 360. The photographs omit the observer's hands and HUD. No diagnostic colours were applied.

| Observer → rival | Step | WebGL | Canvas |
|---|---:|---|---|
| C7 → A2 | 126 | [46](before/webgl-c7-a2-126.webp) → [46](after/webgl-c7-a2-126.webp) | [22](before/canvas-c7-a2-126.webp) → [22](after/canvas-c7-a2-126.webp) |
| A2 → C7 | 126 | [23](before/webgl-a2-c7-126.webp) → [23](after/webgl-a2-c7-126.webp) | [14](before/canvas-a2-c7-126.webp) → [14](before/canvas-a2-c7-126.webp) |
| C7 → A2 | 130 | [58](before/webgl-c7-a2-130.webp) → [57](after/webgl-c7-a2-130.webp) | [42](before/canvas-c7-a2-130.webp) → [42](after/canvas-c7-a2-130.webp) |
| A2 → C7 | 130 | [88](before/webgl-a2-c7-130.webp) → [88](after/webgl-a2-c7-130.webp) | [53](before/canvas-a2-c7-130.webp) → [53](before/canvas-a2-c7-130.webp) |
| C6 → A1 | 340 | [117](before/webgl-c6-a1-340.webp) → [117](after/webgl-c6-a1-340.webp) | [71](before/canvas-c6-a1-340.webp) → [71](after/canvas-c6-a1-340.webp) |
| A1 → C6 | 340 | [142](before/webgl-a1-c6-340.webp) → [142](after/webgl-a1-c6-340.webp) | [93](before/canvas-a1-c6-340.webp) → [93](after/canvas-a1-c6-340.webp) |

At step 126, the older upright already crosses the line. From A2 the game encounters block 91 first. At step 130 both casts reach block 78 first. The C6/A1 sequence includes the long passage across the southern and northern panes. A rival can be visible through the lamp even when it blocks a shot.

The [frame list](frames.js) includes steps 125, 126, 129 and 130 for C7/A2 and 329, 334, 338, 340 and 349 for C6/A1. Three of the 36 image pairs are identical and share a single file. The viewer box bounds the photographed colour difference from the empty scene. Its width and height are in pixels. The separate depth test measures the rival's silhouette.

## Motion and successful shots

The replay checks both AB and BA assignments, both directions, and every step from 123 to 132 for C7/A2 and 327 to 351 for C6/A1. The first motion pass uses the client sample from 20 Hz observations. The second retains the animation phase and uses the native position and facing at 60 Hz. This gives 280 views per setting. The successful shot controls separately repeat 152 directed shots from [Filigree](../../filigree/routes/post.json.gz) and 72 from [Northreed](../../northreed/routes/supplement.json.gz). With both motion passes this is 448 control views per setting. The sets overlap at C7/A2 steps 131 and 132.

WebGL counts nonzero target alpha after scene depth testing with boot shadows suppressed. Canvas counts pixels where target depth is nearer than the empty scene. The equipped pass includes the held item. A second pass hides the item and preserves the pose. `onBody` counts pixels in the depth mask whose visible colour changes. The counts below give the number of masks that shrink and the worst relative loss for successful controls.

| Renderer | Smaller focused masks, equipped / bare | Smaller success masks in each pass | Worst success change, equipped / bare |
|---|---|---:|---|
| WebGL 800 × 450 | 12 / 10 | 24 | 84 → 83 / 81 → 80 |
| WebGL 360 × 204 | 6 / 6 | 4 | 25 → 24 / 25 → 24 |
| WebGL 360 × 204 smoothed | 0 / 0 | 0 | Unchanged area |
| Canvas 640 × 360 | 4 / 4 | 12 | 49 → 48 / 43 → 42 |

All 3,584 readings on successful shots retain the recipient and an RGB change. Of these, 80 lose one pixel each. None loses more. On the focused runs the only zero masks are at step 123 in both releases. From A2 the 20 Hz C7 rival is already hidden in both assignments on every renderer. Without held equipment the reverse view at that step also has zero pixels in both motion passes on unsmoothed small WebGL.

## Six private trials

Each variant changes the lamp module in its own browser page. The table covers the two reduced tests with equipment. For each column pair the first count is unsmoothed 360 × 204 WebGL and the second is Canvas.

| Trial | South width | Additional north upright | Smaller focused masks | Smaller success masks |
|---|---|---|---:|---:|
| A | 14 mm | None | 6 / 4 | 4 / 8 |
| B | 14 mm | 14 × 580 mm | 106 / 132 | 16 / 8 |
| C | 14 mm | 8 × 300 mm | 52 / 60 | 4 / 8 |
| D | 14 mm | 10 × 580 mm | 88 / 106 | 8 / 8 |
| E | 16 mm | None | 6 / 4 | 4 / 12 |
| F | 18 mm | None | 8 / 6 | 4 / 12 |

The three northern additions reduced more rival masks. A had the fewest losses on successful shots, but its mark disappeared in a Canvas frame on the [moving approach](../motion/). E retained the mark and affected fewer focused poses than F. The published mesh and both reduced mask passes match E. All 43 other mesh hashes match Keelson. The 11 night signal frames on each renderer match byte for byte.

## Repeat

Use Python, Pillow, Playwright and Chrome from the project root. Serve Keelson on port 5081 and Glasswing on 7245 or supply `--url`. The last command rechecks the archive offline. It reconstructs each variant from [changed readings](pilot-changes.json.gz) and the baseline, verifies the full replay hashes and compares the photo positions and bearings to the [native room samples](../routes/glass.json.gz).

| Build | Actor masks | Photos and camera data | Signal |
|---|---|---|---|
| Keelson | [Before](before.json.gz) | [Before](before-photos.json.gz) | [Before](before-signal.json.gz) |
| Glasswing | [After](after.json.gz) | [After](after-photos.json.gz) | [After](after-signal.json.gz) |

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/glasswing_lamp.py'
python -B $script before
python -B $script pilots
python -B $script after
python -B $script compare
python -B $script verify
```
