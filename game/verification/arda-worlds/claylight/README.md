# Claylight · the growers’ bowl

[Open the comparison viewer in Armenian](index.html) from a local checkout. In **Ծիլեր**, choose **Ցանել** to see what grows in the repaired bowl. **Համեմատել** enables the movable divider. **Բացիկներ** compares the two releases of Glaze Circuit, and **Մատյան** shows Dyer’s Cut. Below the pictures, switch between first and repeat visits in WebGL and Canvas. The offline viewer uses 57 pairs of screenshots and postcards. It was checked at 320, 390, 760 and 1280 px.

## Starting elsewhere

Use Git, the .NET 10 SDK and Python 3.10 or newer. See [the project handoff](../../../../context/START-HERE.md) for a fresh clone. Run the offline check and local game from the repository root. Run the third command in a second terminal.

```powershell
python -I -B game/qa/claylight_smoke.py
python tools/run_local.py --port 5081
python -I -B game/qa/claylight_smoke.py --url http://127.0.0.1:5081
```

- [Glaze Circuit](http://127.0.0.1:5081/?world=seoul) has two ways to gather materials before **Check stamp → Fit leaves → Sow seeds**. The [story walkthrough](story/README.md) covers both and all 32 postcard pairs.
- [Dyer’s Cut](http://127.0.0.1:5081/?world=marrakesh) keeps the carving beside the journal down to 400 px in landscape. The [six filters and both answer routes](jar/README.md) passed 384 short-screen checks and 146 other comparisons. All 224 previously overflowing layouts fit. In the narrowest cutout case the picture is just 106 × 72, with an expanded view of 310 × 189. Physical phones and smaller widths remain untested.

## Glaze Circuit timing

The [timing log](timing.json) compares Goldrim and Claylight in separate Chrome pages with one foreground test at a time. The test alternated build order across 16 Canvas and eight WebGL pairs at 1120 × 790. Every page opened the tray twice. Each figure is the median interval from clicking the public control until a callback after the scene drew, in milliseconds. These are local browser observations. They include waiting for callbacks and exclude physical display latency.

| View | First opening | First repair | First sowing | Reopening | Repeat repair | Repeat sowing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Canvas · Goldrim | 236.90 | 54.50 | 72.55 | 89.15 | 22.80 | 57.35 |
| Canvas · Claylight | 209.15 | 51.85 | 55.45 | 94.35 | 23.35 | 53.70 |
| WebGL · Goldrim | 193.05 | 39.90 | 17.85 | 57.00 | 20.10 | 17.40 |
| WebGL · Claylight | 167.80 | 39.30 | 17.85 | 51.90 | 17.90 | 18.05 |

The first Canvas draw improved in all 16 pairs, from 197.9 to 169.55 ms at the median. The first click in the first Claylight pair took **708 ms**, including a 195.1 ms draw. We retained the outlier. Its remaining delay is unexplained. Fifteen of 16 first Canvas openings and all 16 first plantings completed sooner.

Canvas reopens were slower by 5.2 ms at the median in this run. A [second run](repeat.json) started with Goldrim and used four fresh pairs with four reopens each. Reopening medians were 81.35 and 79.65 ms, with eight faster reopens out of 16. The median paired difference was +0.95 ms. There is no consistent direction for reopens. Repeat sowing dropped from 57.3 to 52.4 ms, with 14 faster observations.

## What changed

[Lighting checks](glaze/README.md) show a drop from 97,980 to 65,066 static samples. Adjacent triangles within each Glaze tray face reuse two sunlight decisions while retaining the original shadow receivers and vertex order. The saved lighting mask shrank from 12,248 to 8,136 bytes. The Canvas renderer reuses the material and triangle preparation for each tray state during one visit. The previous view’s raster buffers can be released on each swap. Both preparations are released on exit. The image, context-loss and collection checks cover both rendering paths.

[Release checks](checks/README.md) cover both teams, 150 cover positions, 3,072 races, 384 pursuits, light, visibility and separate audio preferences. Two crouched routes at the studio corner still replan and recover. Shots by C1 aimed at A6 can still hit stationary A2 as the runners leave their starts. The [three atlas views](plates.json) are unchanged. Shared renderer edits refreshed all 24 [revision identifiers](atlas.json). Arena geometry and game rules match Goldrim.

[Additional deck occupancy](control/README.md) and [Breakwater angle checks](angles/README.md) are diagnostic. These independent scripted traces do not measure human match results. No starts or paths moved.

## Reproduction

The [clean build](portable.json) ran the launcher with separate data and 1,319 staged inputs. The [local release](release.json) and the comparison server matched across 1,237 packaged files and 1,145 checked HTTP assets. [Glaze](live.json) and [Dyer’s Cut](jar/live.json) were replayed on the installed ports, 5081 by emulated touch and 5080 by keyboard. Both player ports now serve Claylight.

To verify the archived browser evidence, install Python Playwright, Pillow and Chrome. Native checks and full capture instructions live in the linked reports. Use separate local servers for recapture. The timing drivers accept `capture --before <Goldrim URL> --after <Claylight URL>` and replace their own reports.

```powershell
python -B game/qa/claylight_glaze.py verify
python -B game/qa/claylight_story.py verify
python -B game/qa/claylight_jar.py verify
python -B game/qa/claylight_timing.py verify
python -B game/qa/claylight_repeat.py verify
python -B game/qa/claylight_viewer.py
```
