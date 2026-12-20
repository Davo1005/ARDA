# Keelson · Spindle Quay rail 40

In Fallboard, C5 touches the post at the base of the ramp on two different clocks. In Keelson the cyan visitor clears it both times. The server records the contacts at steps 210 and 215. The photographs show those moments from opposite sides of the ramp.

[Viewer](../index.html) · [Measurements](comparison.json) · [Frame data](frames.js)

| Clock | Fallboard trace | Keelson trace | Repeating schedule and one replacement |
|---|---|---|---|
| 100 | [Before](../traces/before-100.json.gz) | [After](../traces/after-100.json.gz) | 3, 100, 36, 100, 5, 43, 2, 56 ms. Step 199 takes 16 ms. |
| 99 | [Before](../traces/before-99.json.gz) | [After](../traces/after-99.json.gz) | 36, 100, 5, 43, 2, 56, 3, 99 ms. Step 207 takes 70 ms. |

## What the observer sees

Crouching Amber observer A1 watches from the ramp side on clock 100 and from the market on clock 99. Each pair fixes the camera, bearing, elapsed movement time and renderer. The step count starts at zero and the time includes the completed step. Read each pair from Fallboard to Keelson. The pixel counts link to lossless 640 × 360 arena frames.

The clearance column uses the horizontal distance from the player centre to the collision rectangle of block 40 expanded by 450 mm on each side. A contact can register while the visible boots still have space beside the post. The photos show the movement and the server traces identify the contact.

| Clock | Step | Time | Clearance in mm | WebGL target pixels | Canvas target pixels |
|---|---|---:|---:|---|---|
| 100 | 208 | 8,933 ms | 145.062 → 145.074 | [11,589](before/webgl-1.webp) → [11,588](after/webgl-1.webp) | [11,339](before/canvas-1.webp) → [11,340](after/canvas-1.webp) |
| 100 | 209 | 9,033 ms | 9.750 → 42.736 | [12,103](before/webgl-2.webp) → [12,369](after/webgl-2.webp) | [11,843](before/canvas-2.webp) → [12,128](after/canvas-2.webp) |
| 100 | 210 | 9,069 ms | 0.000 → 54.459 | [12,155](before/webgl-3.webp) → [12,635](after/webgl-3.webp) | [11,887](before/canvas-3.webp) → [12,340](after/canvas-3.webp) |
| 100 | 211 | 9,169 ms | 165.223 → 244.928 | [13,666](before/webgl-4.webp) → [14,374](after/webgl-4.webp) | [13,339](before/canvas-4.webp) → [14,043](after/canvas-4.webp) |
| 99 | 214 | 9,160 ms | 133.482 → 133.482 | [11,990](before/webgl-5.webp) → [11,990](after/webgl-5.webp) | [11,724](before/canvas-5.webp) → [11,723](after/canvas-5.webp) |
| 99 | 215 | 9,259 ms | 0.000 → 18.609 | [11,284](before/webgl-6.webp) → [11,408](after/webgl-6.webp) | [11,073](before/canvas-6.webp) → [11,183](after/canvas-6.webp) |
| 99 | 216 | 9,295 ms | 25.576 → 18.123 | [9,939](before/webgl-7.webp) → [10,075](after/webgl-7.webp) | [9,718](before/canvas-7.webp) → [9,907](after/canvas-7.webp) |
| 99 | 217 | 9,395 ms | 242.940 → 228.376 | [10,225](before/webgl-8.webp) → [10,376](after/webgl-8.webp) | [10,005](before/canvas-8.webp) → [10,142](after/canvas-8.webp) |

## Closest recorded approach

Keelson comes closest one step before the former contact on clock 100 and one step after it on clock 99. A clear turn saves 345 ms on clock 100. Both runs finish at the same time on clock 99. The final column counts RGB changes in the matched frames at the original contact time. The arrival times refer to the end of the whole run.

| Clock | Closest step in Keelson | Minimum | Arrival | Changed pixels WebGL / Canvas |
|---|---|---|---|---|
| 100 | 209 | 42.736 mm | 21,144 → 20,799 ms | 6,511 / 5,090 |
| 99 | 216 | 18.123 mm | 21,096 → 21,096 ms | 6,311 / 4,608 |

The replay uses C5's recorded feet, stance, bearing and movement flags, the Fitter model and equipment slot 19. The game samples each movement for limb animation. A1 is a camera in the replay of a single visitor. Observer hands and HUD are omitted. All 16 backgrounds match when C5 is removed.

WebGL counts target pixels surviving the scene depth test, excluding boot shadows. Canvas counts pixels where the target is closer than the empty scene. Both include equipment. `onBody` counts pixels in the mask whose RGB values also change. Frame data includes `contacts` for the running total and `contact` for a new contact on the photographed step. The photos show no diagnostic overlays.

## Fixed visibility

The [Windlass control set](../../windlass/views/README.md) covers 12 standing positions at eight headings in WebGL and Canvas. All 192 paired views match with and without rain. Ten lines of sight in both directions use all four observer and rival stance combinations. The two builds match on all 160 actor masks. Each renderer shows a rival in 68 of 80 cases. Wall 6 blocks eight. Cover 84 blocks another four with a crouching observer. These measurements describe visibility only.

| Scene | WebGL | Canvas |
|---|---|---|
| Both crouching near rail 40 | [Bars](controls/webgl-left-inside-c1-CC.webp) | [Bars](controls/canvas-left-inside-c1-CC.webp) |
| Standing opposite cover 84 | [Visible](controls/webgl-west-east-c1-SS.webp) | [Visible](controls/canvas-west-east-c1-SS.webp) |
| Crouching opposite cover 84 | [Hidden](controls/webgl-west-east-c1-CS.webp) | [Hidden](controls/canvas-west-east-c1-CS.webp) |
| Looking back from the bridge | [Ramp](controls/webgl-bridge.webp) | [Ramp](controls/canvas-bridge.webp) |

Matching controls share one lossless photo. The underlying readings for each build are stored separately.

| Build | Stationary views and masks | Rival examples | C5 replay |
|---|---|---|---|
| Fallboard | [Sectors](before/sectors.json.gz) | [Cover](before/sight.json.gz) | [Samples](before/photographs.json.gz) |
| Keelson | [Sectors](after/sectors.json.gz) | [Cover](after/sight.json.gz) | [Samples](after/photographs.json.gz) |

## Reproduce

Use Python, Pillow, Playwright and Chrome from the repository root. Serve Fallboard on port 5081 and Keelson on 7244 or specify `--url`. Set the script path and use the last command alone for offline checks of the four archived runs, photos, visibility data and viewer records.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/keelson_views.py'
python -B $script before
python -B $script after
python -B $script compare
python -B $script verify
```
