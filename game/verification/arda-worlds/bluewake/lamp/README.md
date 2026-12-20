# Bluewake · Cerulean Lift

The published 12 mm south tie retains visible moving targets on every nearby successful shot in the [room replay](../routes/). The smallest target on those shots still covers 65 pixels. All 46 newly marked lines also leave some of the rival visible. The lamp blocks the centre of each of these shots under the same rules in both releases.

[Comparison](comparison.json) · [Keelturn samples](before.json.gz) · [Bluewake samples](after.json.gz) · [Isolated gauges](trial/)

## Visible targets

The counts below compare the same camera, target pose, animation time and renderer before and after. Rows overlap. The rightmost column identifies the largest proportional drop on a single reading.

| Sample with equipment | Previously visible | Still visible | Smaller masks | Largest proportional loss in pixels |
|---|---:|---:|---:|---|
| 72 successful shots near the lamp | 576 | 576 | 96 | 180 → 174 |
| 46 newly marked lines | 736 | 736 | 324 | 207 → 193 |
| Other nearby blocked samples | 2,978 | 2,978 | 500 | 7 → 6 |
| Earlier north crossings | 1,312 | 1,312 | 200 | 79 → 73 |
| Focused A3 and A6 controls | 496 | 496 | 9 | 36 → 35 |
| Wider WebGL controls | 5,259 | 5,259 | 52 | 16 → 15 |

* The largest drop on a successful shot occurred in Canvas at tick 436, A8 looking toward C6 with client motion. Removing held props in a separate diagnostic pass leaves 175 → 169 pixels on that shot. All 576 successful and 736 newly marked readings retain visible bodies and a colour difference without equipment.
* The 207 → 193 reading is C6 looking toward A8 at tick 395, using the native position in Canvas. The 7 → 6 reading is the same pair at tick 431 using client motion on the smaller WebGL screen. Those shots are blocked. A visible fragment alone cannot establish that the room accepts a hit or that a player recognizes the figure.
* In the 11,178 wider WebGL readings, 254 mask hashes changed and 52 covered fewer pixels. Of 2,154 controls aligned with confirmed recipients, 26 covered fewer. A6 looking at C8 in the occupied room at tick 40 gives the 16 → 15 example. Brake and aid chest controls match exactly. The occupied A3 interception at tick 28 keeps the same mask and 69, 15, 46 and 43 pixels across the four settings.

## Gauges

All versions use the same 408 × 6 mm horizontal footprint centred at (6.55, −20.31) m and height 1.212 m. Each adds six enamel faces and retains the two earlier ties, other vertices and faces. The first three variants were browser-local overrides of Keelturn. The last is the served Bluewake mesh.

| Tie height | Newly marked lines | Smallest X or Y inset with float32 vertices | Smaller masks on 576 successful readings |
|---|---:|---:|---:|
| 5 mm | 44 | 0.5000 mm | 56 |
| 6 mm | 44 | 1.0000 mm | 56 |
| 10 mm | 46 | 0.0656 mm | 88 |
| 12 mm | 46 | 1.0657 mm | 96 |

All three pilots use the original 44 blocked positions and the same 72 successful shots for the actor comparison. Geometry counts also include the two C6/A8 lines at tick 395 gained at 10 and 12 mm. The final run measures both of those additional poses in both directions with and without props. Visibility of the enamel strip itself during movement is tested separately.

## Method and limits

The [supplement](../../northreed/routes/supplement.json.gz) has 262 assigned times, including 18 states giving the 72 hits across both directions and both rosters. At each tick both eyes aim from their recorded feet and stance along the native heading. The rival uses the game's 20 Hz movement presentation, then the same gait with the exact 60 Hz room position and yaw. The occupied test includes the other fourteen players at spawn. All 262 states are replayed as duels. Successful shots also use the occupied roster.

The four settings in order are WebGL 800 × 450, WebGL 360 × 204 without and with smoothing, then Canvas at 640 × 360 internally. The WebGL mask isolates target alpha against scene and peer depth with boot shadows suppressed. Canvas counts target changes in the depth buffer. The colour test checks whether drawing the target changes RGB on those pixels. No observer weapon or HUD is drawn. The separate body pass omits all handheld mesh additions in a browser copy and keeps the armed pose.

The archives use `open` for successful lines, `tie` for the original 44 and `near` for other neighbours. The report groups the two new C6/A8 tick 395 positions from `near` under `tie`. Wider samples are stored as differences from [Fanlight](../../fanlight/edges/) with complete mask digests. The offline check rebuilds both sets and matches the previous [Northreed](../../northreed/lamp/) readings.

## Repeat

From the project root, with Chrome, Playwright and Python installed, use Keelturn on port 5081 and Bluewake on 7240. Pass `--url` for another address. The final command can also run offline from the archived results.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/bluewake_lamp.py'
python -B $script pilot
python -B $script before --full
python -B $script after --full
python -B $script seal
```
