# Undertow · A1 beside shelf 19

**Both runs are private experiments.** At 60 Hz, A1 touches the shelf again at step 114 with the held order and adjacent return cell. The second trial uses a 100 ms forecast at step 103 and releases movement input for that update. A1 avoids the second contact and finishes 21 steps earlier. Both runs retain the first contact at step 47.

[Photos and measurements](comparison.json) · [Viewer data](frames.js) · [Held order](../routes/before.json.gz) · [Brake trial](../routes/after.json.gz)

## Two clocks, one camera

A1 faces east. At 1,300 ms the destination changes to spawn for 50 ms, then returns to the shelf order. The table shows the distance between the two A1 positions. Pixel counts link to the 640 × 360 frames, held order first. The elapsed time includes the completed step.

| Hz | Step | Time in ms | Separation in mm | WebGL target pixels | Canvas target pixels |
|---:|---:|---:|---:|---|---|
| 60 | 103 | 1,716.667 | 4.203 | [11,817](before/webgl-60-103.webp) → [11,834](after/webgl-60-103.webp) | [11,559](before/canvas-60-103.webp) → [11,543](after/canvas-60-103.webp) |
| 60 | 108 | 1,800.000 | 45.952 | [10,875](before/webgl-60-108.webp) → [10,802](after/webgl-60-108.webp) | [10,598](before/canvas-60-108.webp) → [10,536](after/canvas-60-108.webp) |
| 60 | 114 | 1,900.000 | 96.627 | [11,979](before/webgl-60-114.webp) → [12,083](after/webgl-60-114.webp) | [11,652](before/canvas-60-114.webp) → [11,818](after/canvas-60-114.webp) |
| 60 | 120 | 2,000.000 | 682.852 | [10,849](before/webgl-60-120.webp) → [10,895](after/webgl-60-120.webp) | [10,606](before/canvas-60-120.webp) → [10,591](after/canvas-60-120.webp) |
| 20 | 34 | 1,700.000 | 0.000 | [13,782 both](before/webgl-20-34.webp) | [13,403 both](before/canvas-20-34.webp) |
| 20 | 36 | 1,800.000 | 0.000 | [14,563 both](before/webgl-20-36.webp) | [14,174 both](before/canvas-20-36.webp) |
| 20 | 38 | 1,900.000 | 0.000 | [12,752 both](before/webgl-20-38.webp) | [12,409 both](before/canvas-20-38.webp) |
| 20 | 40 | 2,000.000 | 0.000 | [11,811 both](before/webgl-20-40.webp) | [11,508 both](before/canvas-20-40.webp) |

At 20 Hz the forecast leaves the input intact. Both traces retain the contact at step 16 and finish at step 141. Identical photographs share one file.

The Glasswing renderer replays both recordings from a crouching Cyan observer at X 20.90, Z 7.96. The baseline positions match [Leafpress](../../leafpress/routes/anchor.json.gz) on both clocks. The game uses A1's recorded position and bearing, the Fitter model and equipment slot 19. The movement flag follows displacement. Limb animation begins at the start of each continuous recording window. Observer hands and HUD are omitted.

All 16 empty backgrounds match. WebGL counts target pixels after depth testing, excluding boot shadows. Canvas counts pixels closer than the empty scene. Both include equipment. [Capture records](photographs.json.gz) preserve poses, bounds, mask counts and hashes.

## Repeat

Run from the project root with Python, Playwright, Pillow and Chrome. To recapture, serve Glasswing on port 5081 or pass `--url`. The second command checks the archived traces, images and viewer data offline.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
python -B game/qa/undertow_views.py capture
python -B game/qa/undertow_views.py verify
```
