# Filigree · Cerulean Lift sight lines

The new 14 mm blue enamel upright marks 44 previously clear portions of the glass where the room already blocked the shot. All 704 views on those lines retain a visible rival. Checked from both directions, all 224 successful shots in the two nearby replays still show the recipient in both motion modes and all four render settings.

[Comparison](comparison.json) · [Spoke](before.json.gz) · [Filigree](after.json.gz) · [Isolated widths](trial/) · [Room results](../routes/README.md)

## What changed

The counts cover repeated readings at the same camera, animation time and aim. The C5 and A8 row is a subset of the 44 marked lines. The largest loss compares relative area on a single visible target.

| Sample with equipment | Previously visible | Still visible | Smaller masks | Largest proportional loss in pixels |
|---|---:|---:|---:|---|
| 152 successful shots by the upright | 1,216 | 1,216 | 8 | 21 → 20 |
| 72 earlier successful shots | 576 | 576 | 0 | Unchanged |
| 44 marked lines | 704 | 704 | 166 | 10 → 7 |
| C5 and A8 on 34 of the marked lines | 544 | 544 | 138 | 15 → 11 |
| Four other blocked lines in the width trials | 64 | 64 | 14 | 15 → 11 |
| Remaining nearby blocked samples | 3,390 | 3,390 | 238 | 35 → 28 |
| Earlier south tie | 736 | 736 | 0 | Unchanged |
| Earlier north crossings | 1,312 | 1,312 | 0 | Unchanged |
| Earlier supplement neighbours | 2,978 | 2,978 | 0 | Unchanged |
| Focused A3 and A6 controls | 496 | 496 | 6 | 15 → 13 |
| Wider WebGL controls | 5,259 | 5,259 | 76 | 13 → 11 |

The largest drop on a successful shot is one pixel at A6 looking toward C5 at tick 186 with native positions on the small unsmoothed screen. In the separate body pass, four successful readings lose a pixel. The smallest mask on a successful shot is three pixels with equipment and two without. Both targets were already that small in Spoke. All 3,296 body-only readings retain a measurable silhouette and a colour change. The largest body-only loss is 16 → 11 pixels in Canvas at C7 looking toward A2 at tick 126.

The [new replay](../routes/post.json.gz) contains 302 separate poses. Of the 44 marked lines, 34 are C5 and A8 at tick 199 and every tick from 211 to 226 on paths AB and BA. The others cover C5/A6 at 194, C5/A7 at 236, C7/A2 at 126, C7/A5 at 123 and C8/A7 at 37. At C7/A2 and C8/A7 the Amber view encounters obstacle 91 before reaching lamp 78. The line still crosses the enamel when extended. The largest relative mask loss on the 44 occurs at C7 looking toward A2 at 126 on the small unsmoothed screen.

The wide pass checks 11,178 WebGL readings. Of these, 214 packed mask hashes change and 76 bodies cover fewer pixels. Four of 2,154 controls aligned with a confirmed recipient shrink, at most 52 → 51. The brake and aid chest controls remain unchanged. The occupied A3 interception at tick 28 keeps its original 69, 15, 46 and 43 pixels. All repeated Spoke controls reproduced [Bluewake](../../bluewake/lamp/), including the earlier crossings and the body-only replay.

## Width trials

Each pilot uses a browser-local replacement of the Spoke lamp asset. The centre is (6.387, 1.891, −20.31) m. Height stays 168 mm and depth 6 mm. The comparison includes 48 positions per width, also covering C7/A1 at 122 and C5/A8 at 210 on both paths. The first of these pairs crosses the 16 mm version and both cross the 20 mm version.

| Width | Newly marked lines | Smaller masks of 768 on the same 48 lines | Smaller masks of 544 on C5/A8 |
|---|---:|---:|---:|
| 8 mm | 44 | 96 | 72 |
| 12 mm | 44 | 170 | 134 |
| 14 mm | 44 | 180 | 138 |
| 16 mm | 46 | 200 | 154 |
| 20 mm | 48 | 228 | 174 |

Each width preserves mask area and hash on all 576 successful readings from the [earlier supplement](../../northreed/routes/supplement.json.gz). The published 14 mm mesh and pilot agree on all 1,344 shared readings. The separate [movement test](../motion/) checks whether players can see the upright itself as the camera moves.

## How to read the archives

The four settings are WebGL at 800 × 450, WebGL at 360 × 204 without and with smoothing, and Canvas at 640 × 360 internally. Both teams aim at the recorded rival with the camera at the observer's native position. The target first uses client motion from 20 Hz observations, then the same gait with 60 Hz native position and facing. The occupied replay adds the other fourteen players at spawn. Each blocked position in the two nearby replays runs as a duel. Successful shots also run in occupied rooms.

The WebGL test isolates target alpha against scene and player depth with boot shadows suppressed. Canvas measures target depth changes. Colour support counts pixels inside the mask where the actor changes RGB. Neither measurement establishes that someone can recognize a player from a few pixels. An independent pass removes held geometry and preserves the armed pose. The original actor animation and camera are used in both publications.

The report groups `post` by actual intersection into `marked` and `adjacent`. Together they form `pilotArea`. The `hit` group covers 38 successful positions in the new replay and `side` covers another 216 blocked positions. The earlier supplement uses `open`, `tie` and `near`. Both C6/A8 tick 395 assignments count under `tie`. The wider control records use [Fanlight](../../fanlight/edges/) as their shared base with complete set digests.

## Reproduce

From the project root use Python, Pillow, Playwright and Chrome. The capture commands require Spoke on port 5081 and Filigree on port 7240. Pass `--url` to override the address. The final command verifies the archived results offline.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/filigree_lamp.py'
python -B $script pilot
python -B $script before --full
python -B $script after --full
python -B $script seal
python -B $script verify
```
