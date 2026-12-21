# Amberfold · The last train

In [Rosevault](http://127.0.0.1:5081/?world=yerevan), choose **Call train → Four → Four**. The porters’ flower is missing a petal. The loose piece in the sorting arm now catches the same orange light as the indicator. Try **Blue → Look** to return to the jaw and **Orange** to reach the punched ticket. The [offline Armenian album](index.html) includes a colour puzzle, 53 before-and-after pairs and a comparison of all 128 approach races.

| Camera | Raincurl | Amberfold |
| --- | --- | --- |
| Sorter, 1× | [Earlier](marks/before-320-webgl-1.webp) | [Now](marks/after-320-webgl-1.webp) |
| Sorter, 2× | [Earlier](marks/before-320-webgl-2.webp) | [Now](marks/after-320-webgl-2.webp) |
| Assembly arm | [Earlier](marks/before-atlas-0.webp) | [Now](marks/after-atlas-0.webp) |
| Occupied sightline | [Earlier](opening/before.webp) | [Now](opening/after.webp) |

The [close view](marks/README.md) shows 17 warm pixels instead of nine on the narrow default WebGL frame at 1×. The distant **Blue** hint is still small. **Look** restored the close view exactly on all eight returns. The [public journey](story/README.md) covered 208 paired stops, 40 photo pairs and 16 immediate postcards. Two [atlas plates](plates.json) changed. The other 142 files retained their original hashes.

## At the departure board

Amber 3 starts 36 mm farther east, Amber 7 starts 38 mm farther east. The [two seats](starts/README.md) now use the existing board as cover. At rest, the 456 centre hits recorded across 32,976 test shots disappeared. A second set of 167,424 starting shots had no newly damaging angle or transferred hit. **2,652 off-centre hits remain** in that sweep. A stationary test is only one part of the match.

The [moving tests](opening/README.md) retained the original approach space. A3 and A7 arrive 33 and 50 ms later. Each side still made 64 first entries. After movement, A3 remains vulnerable in two opening angles. In populated local rooms, 60 shots now reach their intended recipient and 12 now miss. In pursuit, two Cyan runners saw their targets about three seconds earlier. No player, weapon or bot logic changed. Consider these effects when reviewing the [timings and visibility](checks/README.md).

Across all 24 sectors, 2,368 fixed visits had no wall contact and all 384 pursuits finished with six existing contacts. The check covered 150 pieces of cover, 22 walks, 286 paths and 2,211,840 directional samples. The station, clockmaker and potters’ lane retained their routes. Background and footsteps are muted on a new profile. Saved choices remain independent.

## Local rendering

Each mode used 576 measured frames per build, with four warm-up frames per block, both zooms and alternating build order. The [timing driver](../../../qa/amberfold_timing.py) compared the jaw, retry and ticket. [Times](timing.json) below are milliseconds in Chrome. Submission measures the render call. Interval measures time until the next animation callback. These tests used a desktop browser with emulated touch. A physical phone and human match results remain untested.

| Drawing area | Submission median before → after | Submission p95 | Interval median | Interval p95 |
| --- | ---: | ---: | ---: | ---: |
| Smoothed WebGL 360 × 204 | 0.6 → 0.5 | 2.0 → 2.1 | 17.7 → 17.7 | 18.2 → 18.2 |
| WebGL 800 × 450 | 1.9 → 1.9 | 3.8 → 3.6 | 17.7 → 17.7 | 18.4 → 18.4 |
| Canvas 640 × 360 | 23.9 → 24.0 | 29.3 → 30.1 | 24.2 → 24.2 | 29.5 → 30.3 |

## Starting elsewhere

Follow [START-HERE](../../../../context/START-HERE.md) to check out main with Python 3.10+ and the .NET 10 SDK. Use the first two commands offline. Leave the third running and open another terminal for the last.

```powershell
python -I -B game/qa/amberfold_smoke.py
python -I -B game/qa/amberfold_starts.py
python tools/run_local.py --port 5081
python -I -B game/qa/amberfold_smoke.py --url http://127.0.0.1:5081
```

Only Rosevault changed revision in the [release](release.json). The [clean launch](portable.json) used 1,319 inputs from the Git index. Both local ports matched the preview across 1,237 packaged files and 1,145 individual HTTP checks. The [player replay](live.json) passed 104 stops after the switch. Port 7294 was temporary.

Install Chrome, Playwright and Pillow for the independent image checks. The next [journal study](jar/README.md) runs its experiments privately. The live build preserves the existing jar camera and journal.

```powershell
python -B game/qa/amberfold_story.py verify
python -B game/qa/amberfold_marks.py verify
python -B game/qa/amberfold_timing.py verify
python -B game/qa/amberfold_viewer.py
```
