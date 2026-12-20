# Cerulean Lift · private enamel band comparison

**Keep the current lamp in Gillmark.** For the next art trial, use a single tie between the two south uprights. In the lamp frame, add `box(frame,blue,x,1.979,z-.21,.408,.008,.006)` immediately before returning the frame. This adds six faces and twelve triangles to the 544-triangle frame. The lower edge of the glass and the brass stair marker stay readable. The three variants in this experiment were tested by overriding a JavaScript import in a private browser context. The served game was unchanged.

[Current northbound view](webgl-northbound-current.webp) · [South tie](webgl-northbound-south.webp) · [Canvas control](canvas-northbound-current.webp) · [Canvas trial](canvas-northbound-south.webp) · [Night signal](webgl-signal-south.webp) · [Numbers](comparison.json)

## Aiming uphill

At ticks 30, 31 and 33, the line from moving C8 to A6 passes through a gap in the lamp, but the game blocks the shot. All three variations put a visible surface on all three lines under both assignments. The tie marks the obstruction but leaves most of the opening clear. A player can still see a rival through the lamp without being able to hit them.

| Private variant | Centre at X 6.55, Y / Z in m | New contacts | Remaining openings | Parked A3 at tick 28, Canvas |
|---|---|---:|---:|---:|
| Fanlight control | — | 0 | 1,338 | 43 px |
| South | 1.979 / −20.31 | 8 | 1,330 | 43 px |
| North | 2.006 / −19.89 | 6 | 1,332 | 40 px |
| Staggered pair | both levels | 8 | 1,330 | 40 px |

Each bar is 408 × 8 × 6 mm. The extra pair of south contacts is C7/A8 at tick 124, only 0.11 mm below the top on entry. The north bar adds no further coverage to the south result and costs three A3 pixels in Canvas. Neither bar crossed an open line. Each end overlaps its supporting upright by 1 mm. No change to wall or shot behaviour is proposed.

* Replay of [Wickglass native tracks](../../wickglass/native/) covers 118,043 finite segments from 128 assignments to the slower arrival, holding the faster arrival at its endpoint. The 2,376 lamp crossings match the [Fanlight entries](../../fanlight/routes/after-lines.json.gz) to within one micrometre. None is among the 94,668 clear lines. Both boxes lie wholly within the existing lamp volume, so all other segments also miss the ties. Slab intervals are exact for these axis-aligned solid boxes.
* A separate replay projects each room shot to the actual recipient’s cylinder entry using its own height and the original yaw. All 3,344 intended and 112 intercepted shots miss both bands. Another 4,352 shots have no recipient. In the full room A3 intercepts the C8 shot at 28 and 36–38. Without A3 those shots go to A6. Neither roster gives a recipient on 29–35.
* Per renderer setting, 120 existing [Fanlight](../../fanlight/edges/) views are joined by 12 controls with the moving rival at 20 Hz, looking both ways from 29 through 34. The south tie preserves the occupied A3 geometry mask at 28 in WebGL (15 pixels at 360×204, 46 with smoothing, 69 at 800×450) and Canvas (43 at 640×360). No focused view loses all previously visible body or RGB support. The smoothed A3 colour difference sum shifts slightly from 659 to 661 with the same 43 affected pixels. For the blocked C8/A6 duel at 30, 31 and 33 the tie leaves 54, 54 and 46 WebGL pixels at 800×450 with less alpha coverage. Canvas coverage falls from 37, 30 and 22 to 35, 27 and 19 pixels. Pixel counts alone cannot establish player recognition.
* The wider 11,178 WebGL measurements reproduce the archived control masks. The south trial changes 410 masks. Of those, 84 lose some pixels. All 5,259 visible samples survive. Among the 2,154 recipient-aligned samples, 24 reverse views remain hidden by A3 in both versions. The largest proportional reduction on a confirmed hit is 23 to 22 pixels at A3 aiming at C8 on tick 36 at 360×204 without smoothing. The brake and aid chest controls remain exact. The focused and wider sets overlap.
* The northbound change stays within 118 × 4 pixels in WebGL and 118 × 5 in Canvas at 960×540. The ornamental fan and the mid-ignition and settled night signal match pixel for pixel in both renderers.

## Northbound cost

Two fresh Chrome runs alternated the loaded page and the leading draw. Each paired six-frame block used the same northbound camera at 800×450, with 1× and 2× views across all three quality tiers. A synchronous WebGL readback measures completion. Median completion over 432 frames per variant was 13.80 ms for the current frame and 13.15 ms with the tie. The 95th percentile rose from 28.1 to 28.4 ms. The tie was faster in 40 of 72 blocks. The median paired change was −0.275 ms, with the two loading orders at −1.075 and −0.125 ms. The result is too variable to claim a speed improvement or a consistent regression. Repeat on the integrated build before deciding.

## Repeat

From the repository root, serve Skythread on 5081. Use Python, Pillow, Playwright and Chrome. The publication data and archived native tracks must be present. Each command accepts `--url` to use an equivalent local build. Run the timing step with other browser work stopped.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$probe = 'game/qa/gillmark_lamp.py'
foreach ($job in 'geometry','focus','current','south','photos','cost','summary') {
    python -B $probe $job
    if ($LASTEXITCODE -ne 0) { throw $job }
}
```

The compressed files contain JSON. `crossings` stores assignment, tick, newly marked flag and contact coordinates. `focus` contains the four-way replay. `broad-current` and `broad-south` store changes from the archived Fanlight masks. `views` records the camera poses and raw RGB digests. `times` retains each six-frame block.
