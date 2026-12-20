# Foilmark · The missing record

[Open the Armenian comparison](index.html) · [Play Salt Archive](http://127.0.0.1:5081/?world=salt-archive) · [Release manifest](release.json)

[![A folded survey stamped with a crystal and interrupted by a scanner beam](views/webgl-after-front.webp)](index.html)

The scanner erased the well from the register. The porters kept a paper copy. At the end of cabinet 19, look for a broken red scan across a crystal and six punches. Matching tags on the corners let players recognise the record from either side. Select **Explore world → Register walk** and look to the left at **Missing record**. To inspect it up close, walk around the near end of the drawers.

The [comparison](views/README.md) offers seven eye positions, three drawing sizes and a version with the tags removed. Drag the divider, use its arrow keys or select the before and after buttons. In the third tab, move A2’s start by one millisecond to inspect a private movement experiment. The [offline checks](viewer.json) cover widths of 320, 390, 760 and 1280 pixels.

## What shipped

- [The fitting](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/salt-archive/brinefold.js) replaces three surfaces on a single post. The new ink sits 1–5 mm behind the original edges. The end clips, drawers, weapons, navigation and collision boxes stay in place.
- The shared [assembly call](../../../work/full-game/PrismYard.Server/wwwroot/assets/frontline-art.js) changes all 24 revision hashes. Only Salt Archive looks different. The other 23 assembled scenes agree across 785 meshes, 648,024 source faces, 937 placements and all finishes. Among the 144 [atlas photographs](atlas.json), only the current *Missing record* changed. The paired [raw captures](plates.json) differ by 1,101 pixels there. The previously saved WebP differed slightly from the newly photographed baseline, with one pixel changing by more than 16 levels. The comparison uses two fresh captures.
- [Both teams](checks/README.md) reach all nine covers, both ramps, the bypass and all three rooms. The 24-world checks included 2,368 fixed visits, 384 pursuits, 3,072 opening races and 2,211,840 moving sight checks. All 22 walks passed. Ambience and footsteps start silent and retain independent choices. The [live runs](live.json) finished all five stops on keyboard and emulated touch, resumed, reloaded and replayed.
- [At the cabinet](routes/README.md), 144 shots reached the intended opponent and the cabinet stopped 152. All 2,352 paired target masks matched. Amber 1 still touches the cabinet in the existing shelf route. The [Spindle Quay replay](controls.json) verifies both publications against their own revisions and the same eleven historical turns. The older Fairlead command with `--build` expects its original revision. Use [foilmark_controls.py](../../../qa/foilmark_controls.py) for this pair.

## Local rendering

[Timing summary](timing.json) · [Recorded blocks](timing.json.gz)

| Surface | Median finish before → after | 95th percentile before → after | Paired median change | Unchanged copy |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 2.3 → 2.4 ms | 4.6 → 4.6 ms | +0.05 ms | +0.05 ms |
| WebGL 360 × 204 | 1.4 → 1.4 ms | 4.8 → 5.0 ms | 0.00 ms | 0.00 ms |
| Canvas 640 × 360 | 12.4 → 12.5 ms | 20.5 → 20.7 ms | −0.05 ms | −0.05 ms |

Each page draws 864 measured frames per surface. Three views, two detail levels and two zooms run in all six page orders and both launch orders. Finish time includes a synchronous pixel read. The paired medians matched the unchanged control. These desktop results do not establish physical handset performance.

## Investigations

- [Close passes](salt/README.md) include 725 controls and 1,005 fine departures per order. Looking ahead 100 ms avoids seven longer encounters in the controls. In 166 fine cases per order the bots still pass closer together. The player keeps its current movement.
- [Two fresh rooms](emitter/README.md) traced eight between-frame equipment builds to the shot effect. Compilation accounted for 11.6 ms of the 15.3 ms total. Three transitions showed the changed player's body and equipment. Check later slots and real devices separately.
- [Parallax](parallax/README.md) lost most of the trail at 2×. A [browser-only study](mirror/README.md) opens the steel beneath the insert and repeats the trail above three equal mirrors. The released Parallax scene stays unchanged.

## Starting elsewhere

Use the [checkout instructions](../../../../context/START-HERE.md) with Git, Python 3 and the .NET 10 SDK. Start the player in one terminal and run the next command in another. The smoke check only uses the Python standard library. Omit the URL for a file-only check.

```powershell
python tools/run_local.py --port 5081
python -B game/qa/foilmark_smoke.py --url http://127.0.0.1:5081
```

The [clean startup](portable.json) used 1,319 files from Git’s index. Both player ports served matching bytes for 1,145 assets. For the deeper archived checks use Python 3.10+, Pillow, Playwright and Chrome. Native captures require the .NET 10 SDK. Use separate publications of [Latchmark](../latchmark/README.md) and Foilmark to capture fresh pairs. Use private data directories and separate ports.

```powershell
python -B game/qa/foilmark_views.py verify
python -B game/qa/foilmark_cost.py verify
python -B game/qa/foilmark_routes.py verify
python -B game/qa/foilmark_salt.py verify
python -B game/qa/foilmark_emitter.py verify
python -B game/qa/foilmark_viewer.py
```
