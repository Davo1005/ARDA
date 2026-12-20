# Tideguard · seeing the two ramp guards

Every tested open heading still shows the rival. Both doorways and the crossing inside the workshop preserve every tested player silhouette. The shields substantially reduce the amount of a rival visible through the rails that already stop shots.

## Two standing players

Each count is the number of target pixels before → after. The WebGL column has small-screen smoothing disabled. The first two pairs show the recorded direction from outside the ramp toward it and the reverse angle. At the window, the first observer is inside the loft.

| View | WebGL | Canvas | Paired WebGL frames |
|---|---:|---:|---|
| Quay 71 · toward ramp | 3,833 → 1,331 | 3,680 → 1,220 | [Before](before/360-off-quay-rail-0-SS.webp) · [After](after/360-off-quay-rail-0-SS.webp) |
| Quay 71 · outward | 3,257 → 606 | 3,134 → 571 | [Before](before/360-off-quay-rail-1-SS.webp) · [After](after/360-off-quay-rail-1-SS.webp) |
| Market 79 · toward ramp | 2,618 → 732 | 2,526 → 675 | [Before](before/360-off-market-rail-0-SS.webp) · [After](after/360-off-market-rail-0-SS.webp) |
| Market 79 · outward | 1,976 → 578 | 1,874 → 529 | [Before](before/360-off-market-rail-1-SS.webp) · [After](after/360-off-market-rail-1-SS.webp) |
| Lane 64 · toward street | 264 → 264 | 240 → 240 | [Before](before/360-off-lane-window-0-SS.webp) · [After](after/360-off-lane-window-0-SS.webp) |
| Lane 64 · toward loft | 305 → 0 | 262 → 0 | [Before](before/360-off-lane-window-1-SS.webp) · [After](after/360-off-lane-window-1-SS.webp) |

Three of the 48 blocked room shots now hide targets that were previously visible in every display mode. These are a standing observer looking outward from the quay at a crouching rival, and a standing observer looking into the loft from the lane at either stance. From the loft, the top of the head remains visible through the window. That view remains blocked for shots.

## Clear routes and limits

* All 24 accepted shots through the [quay entrance](after/360-off-quay-door-0-SS.webp), [market entrance](after/360-off-market-door-0-SS.webp) and [interior](after/360-off-inside-0-SS.webp) retain identical target masks in all three modes. All 368 moving ramp views also match per mode.
* Of the 88 additional open angles, 36 have smaller silhouettes per mode. The largest proportional reduction across open tests is from a standing observer at X −15.3, Z −8.9 looking at a crouching rival at X −13.2, Z −7.1. This is `north-11-1-SC`. WebGL shows 2,873 → 1,605 pixels, or 3,114 → 1,850 with smoothing. Canvas shows 2,777 → 1,551.
* Across the 1,360 static tests, newly hidden targets occur only on blocked lines. WebGL hides 248 formerly visible silhouettes with either smoothing setting. Canvas hides 249. The extra Canvas case is `north-34-0-CC` at the market rail.
* Two posts and their copper caps at the foot of the quay ramp were cut back to Z −24. The script checks all 16 moved corners and the original loft faces. Another eight rear corners differ by less than 0.0000000001 m in calculation and pack to identical float32 values. The shields add 566 triangles and the gauge adds 74. Stationary camera checks are separate from the more finely spaced collision tests in the [route report](../routes/README.md).

## Camera and measurement

[All readings](comparison.json) · [Signed room controls](../routes/) · [Shared geometry and poses](../../sailcloth/routes/rays.json.gz)

The 1,360 stationary directions cover the 72 room shots and 1,288 geometric probes. The 112 open lines consist of 24 accepted shots and 88 clear geometric controls. Both roles reverse for each of the four stance combinations. Each WebGL and Canvas frame is 360 × 204. The camera looks along the horizontal bearing from the shooter’s actual recorded position to the rival’s recorded position. Standing and crouched torso heights are 1.21 and 0.83 m above the floor. Eye height is 0.12 m higher. The displayed rival faces the observer using the Fitter model and slot 19. The photographs show the world and the rival without the observer's HUD or weapon.

A separate moving test approaches the loft on each slope. The runner crosses 4.4 m at 3 m/s with sampled gait. The 23 positions per climb use the game’s 20 Hz remote presentation and 60 Hz observer positions. Both observation directions and all four stance combinations give 368 views per mode. These are controlled actor views. The signed room shots use the stationary positions.

The WebGL count measures target coverage against the scene depth buffer, excluding boot shadows and including the held object. The Canvas count measures destination pixels with a nearer target sample. Smoothing can occupy extra edge pixels. Mask comparisons use the same mode and pose on each build. A visible silhouette alone does not imply that the room will accept a shot.

The four baseline standing window images come from the same Sailcloth revision. Their hashes and all 48 fixed controls are tied back to [the original comparison](../../sailcloth/sight/).

Each `shots` key in the comparison names the view, the observer (0 for C1, 1 for A1) and the stances of the observer and rival, respectively. S means standing and C means crouching. Each mode lists Sailcloth first and Tideguard second. `body` counts occupied pixels. `onBody` counts occupied pixels with a visible colour change. WebGL `unobstructed` counts the target inside this viewport with the scene depth cleared.

## Repeat

For the offline check, run `python -B game/qa/tideguard_sight.py verify` from the project root. It checks the paired mask counts and hashes, model inputs, route revisions, the 96 decoded lossless frames and the summary against the stored readings.

For a fresh capture, use Python with Pillow, Playwright and Chrome. Serve the named packages at the following addresses or supply equivalent URLs.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/tideguard_sight.py'
python -B $script before --url http://127.0.0.1:5081
python -B $script after --url http://127.0.0.1:7240
python -B $script compare
python -B $script verify
```
