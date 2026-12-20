# Cerulean Lift · the blue tie in the published frames

The 408 × 8 × 6 mm enamel tie crosses the south side of the existing open lamp. Both ends overlap the uprights by 1 mm. The client received six extra faces (twelve triangles) without any change in the outer bounds. Both packages reproduced their [Gillmark reference](../../gillmark/lamp/) for all 11,178 WebGL masks and 528 focused readings per build, including the colour measurements. The browser loaded the production scene directly for these checks.

## Reading the uphill comparison

[Gillmark](before/uphill.png) · [Bluewire](after/uphill.png) · [Measured offsets and clearances](comparison.json)

From left to right, the four columns show C8 aiming at A6 at ticks 28, 30, 31 and 33 (60 ticks per second). At 28, parked A3 receives the shot in the occupied room. The last three columns isolate moving A6 in a duel with the 20 Hz remote presentation. All three shots stop at the lamp. The target remains visible through gaps in the frame.

The top row is the rendered scene. The lower row shows the same target’s depth-tested coverage with boot shadows suppressed. Brighter pixels mean greater coverage. Each panel is 48 × 48 pixels cropped from 800 × 450 and enlarged 5× without interpolation. The two builds use identical crop origins. Coordinates start at the upper left.

| Tick | Native torso offset X, Y (px) | Target pixels before → after | Sum of 8-bit alpha before → after |
|---|---|---|---|
| 28, A3 | +4.28, −35.57 | 69 → 69 | 11,040 → 11,040 |
| 30, A6 | 0, −35.05 | 54 → 54 | 8,999 → 8,808 |
| 31, A6 | 0, −35.12 | 54 → 54 | 9,375 → 8,931 |
| 33, A6 | 0, −35.27 | 46 → 46 | 6,828 → 6,510 |

Offsets are from full-frame centre (400, 225), positive right and down. The standing eye is at 1.33 m, above the room’s 1.21 m shot origin. At 28 the aim line meets the south face plane 161.58 mm west of the tie. At 30, 31 and 33 the 8 mm face projects to about 0.38 px vertically at 562.5 px focal length. Its contribution is measurable at subpixel scale. These measurements cannot establish how easily players recognize it.

## Margins

| Trace, both assignments | Entry X inset (mm) | Entry Y inset (mm) | Travel inside (mm) | Exit |
|---|---:|---:|---:|---|
| C8/A6 30 | 4.1592 | 1.2699 | 6.1154 | north |
| C8/A6 31 | 86.9348 | 2.6680 | 6.1139 | north |
| C8/A6 33 | 155.7031 | 2.5204 | 6.1108 | north |
| C7/A8 124 | 5.8148 | 0.1073 | 1.4891 | top |

The verifier measured all 2,376 known lamp crossings against the six planes read from the published mesh. Insets are distances to the nearer edge along each axis on entry. Repeating with float32 vertex coordinates and the original double-precision tracks leaves the same twenty contacts, eight newly marked. The C7/A8 entry is just 0.10733 mm below the top (0.10735 mm after packing). Keep this as a sensitivity check for future placement changes.

## Controls

* Of 5,259 visible WebGL samples, 410 masks changed and 84 lost some pixels. No visible sample disappeared. The occupied tick 28 A3 mask retained 15 pixels at 360 × 204, 46 with smoothing, 69 at 800 × 450 and 43 in the Canvas raster. Focus controls overlap the broad samples.
* The 960 × 540 fan, half-lit and fully lit night signal stayed identical in both renderers. The northbound view changed only inside the small area already measured in Gillmark. All 16 full-frame hashes reproduce that trial. The atlas thumbnail is outside this renderer test.
* Per-build compressed JSON contains frame vertices, original scene geometry digests, changed masks relative to Fanlight and the focused readings. The verifier reconstructs the complete mask set from [Wickglass](../../wickglass/motion/) plus [Fanlight](../../fanlight/edges/) and checks the whole-set digest.

## Repeat

Serve Gillmark on 5081 and Bluewire on 7220 or supply equivalent addresses with `--url`. From the checkout, use Python with Pillow, Playwright and Chrome.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/bluewire_lamp.py'
python -B $script before
python -B $script after
python -B $script seal
```

The [private north study](trial/README.md) is a separate experiment and has no effect on these captures.
