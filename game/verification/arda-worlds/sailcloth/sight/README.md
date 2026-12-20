# Quay Sail Loft · entry and cover

Northreed and Sailcloth have identical rival masks in **2,208 moving views** and **48 fixed views**. All 31 pieces on the sail follow the original cloth. The clearest remaining problem is the existing rail at the foot of the quay ramp. The rival looks exposed across it while the room stops every tested shot.

## Standing approaches at 360 × 204

| View | WebGL | Canvas |
|---|---|---|
| Quay ramp, tick 80 | [Before](before/360-off-quay-t80.webp) · [After](after/360-off-quay-t80.webp) | [Before](before/canvas-quay-t80.webp) · [After](after/canvas-quay-t80.webp) |
| Inside, tick 220 | [Before](before/360-off-quay-t220.webp) · [After](after/360-off-quay-t220.webp) | [Before](before/canvas-quay-t220.webp) · [After](after/canvas-quay-t220.webp) |
| Market ramp, tick 90 | [Before](before/360-off-market-t90.webp) · [After](after/360-off-market-t90.webp) | [Before](before/canvas-market-t90.webp) · [After](after/canvas-market-t90.webp) |
| Turn toward the market print | [Before](before/360-off-market-centre-S.webp) · [After](after/360-off-market-centre-S.webp) | [Before](before/canvas-market-centre-S.webp) · [After](after/canvas-market-centre-S.webp) |
| Cutting bench | [Before](before/360-off-bench-S.webp) · [After](after/360-off-bench-S.webp) | [Before](before/canvas-bench-S.webp) · [After](after/canvas-bench-S.webp) |

Numbered walk frames use the recorded standing Cyan position and heading from [the room walk](../routes/local.json.gz) at 60 Hz. On the quay ramp the added detail changes 88 WebGL and 49 Canvas pixels at tick 80. By tick 220 the counts rise to 254 and 186. The market ramp faces the landing. The handrail points left to the print panels. At the bench the overhead patch is outside the standing view. Moving back to [X −17, Z −15.8](after/360-off-step-back-S.webp) brings both the sail and the arm into view.

The new mesh has 173 faces and 555 triangles. Mesh and instance digests for the original scene agree. For every embroidery face, all vertices project onto a single original patch triangle. Offsets toward the room along Z are 4.0 mm for the thread and 5.6 mm for the hems. No face crosses any of the 20 perimeter stitches in the XY projection. The nine cloth quads and stitches retain their original vertices and material IDs.

## What the players see

Four controlled traversals cover both climbs and two cross-room paths. Each samples 23 positions over 4.4 m in both directions of observation with standing and crouched variants for each player. Fitter actors use slot 19. The moving seat follows a 3 m/s test track at 60 Hz with native ramp heights. The remote presentation uses the game’s 20 Hz movement sampler. These controlled sight tests are separate from the signed room walk.

WebGL records depth-tested target alpha including held equipment and excluding boot shadows. Canvas records the screen positions where target depth wins. WebGL runs with smoothing off and on. Canvas uses its 360 × 204 raster. The smallest moving target occupies 576, 700 and 545 pixels respectively. The new backgrounds change the count of pixels with visible target colour in 67 smoothed views. Eight counts decrease, at most 1,856 → 1,854. Every moving target remains visible. Mask size alone cannot establish recognition.

## Follow-up · quay rail 71

[Looking in](after/360-off-quay-rail-0-SS.webp) · [Looking out](after/360-off-quay-rail-1-SS.webp) · [Lane window 64](after/360-off-lane-window-0-SS.webp) · [Room shots](../routes/rays.json.gz)

Near Z −23.40, the standing player at X −22.20 sees 3,833 WebGL target pixels across the rail. The reverse view from X −19.00 shows 3,257. Canvas shows 3,680 and 3,134. All eight directions and stance combinations show the opponent in each renderer. The room rejects all eight centred shots at rail 71. Compare the lane window, where only three of eight views show any target and the room also blocks all eight. These results predate Sailcloth. Test a guard treatment that makes the blocked rail more obvious on both sides, keeping the route, collision and existing shots intact.

## Repeat

[Measurements](comparison.json) include the image deltas, stitch depths, direct recipients and controls. A strong pixel changes by more than 16 levels in at least one colour channel. Lossless frames are 1× world views without HUD or the observer’s held device. The stationary controls place two facing actors at the signed starts. In the fixed keys, 0 and 1 select the observer, followed by observer and rival stance (S standing, C crouched). The approach and start extracts are checked against the route archive.

Run from the project root with Python, Pillow, Playwright and Chrome. Use the Northreed and Sailcloth packages at the indicated addresses or pass equivalent URLs.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/sailcloth_sight.py'
python -B $script before --url http://127.0.0.1:5081
python -B $script after --url http://127.0.0.1:7240
python -B $script compare
python -B $script verify
```

Use `verify` alone to recheck the archived geometry, route samples, masks and selected photographs. `compare` requires the two fresh captures to rebuild deltas for all frames, including those retained as hashes only.
