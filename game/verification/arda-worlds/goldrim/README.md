# Goldrim · Dyer’s Cut

[Open the Armenian comparison gallery](index.html) from a local copy. Its three tabs contain 36 pairs of screens and postcards. Select **Համեմատել** to see the split, drag the line or use the arrow keys. **Մինչև** and **Հետո** show the full pictures. All 72 files load offline at 320, 390, 760 and 1280 pixels.

| [Amberfold](compact/before-568-0-all.jpg) | [Goldrim](compact/after-568-0-all.jpg) |
| --- | --- |
| ![The journal pushes the carving off the screen](compact/before-568-0-all.jpg) | ![Journal on the left and the jars on the right](compact/after-568-0-all.jpg) |

## Starting elsewhere

From a fresh checkout with the .NET 10 SDK and Python 3.10 or later, run the first two commands from the project root. Run the last command in another terminal while the game is open.

```powershell
python -I -B game/qa/goldrim_smoke.py
python tools/run_local.py --port 5081
python -I -B game/qa/goldrim_smoke.py --url http://127.0.0.1:5081
```

Open [Dyer’s Cut](http://127.0.0.1:5081/?world=marrakesh) and follow **Find the forgery → Hidden jars → Dyed screens → Water census → Census lens**. Choose **Notched**, or take **Smooth → See original**. Open **Field journal**, switch from 2× to 1× and look at the tip of the feather on the left jar. Try **Walks**, rotate to landscape, save a postcard and return. The canvas and journal share the screen. Moving or turning releases the small camera adjustment.

We launched [1,319 staged inputs](portable.json) with separate local data. Both [player ports](release.json) served the same 1,145 checked assets, 24 map revisions and 1,237 packaged web files as the preview. The game change is confined to the exploration camera and its stylesheet. The [108 post-install views](live.json) restored both cameras, saved six downloads and recorded no browser errors. A fresh checkout starts with its own data. It does not include local accounts.

## Evidence

- [Carving and camera](story/README.md) covers both answers, 146 regular comparisons, a separate 84-view rotation sweep, the expanded frame, movement, returns and PNG downloads. At 1× the eye lowers by up to 55 mm at the marked stop only. All 14 portrait crops cleared.
- [Compact layout](compact/README.md) adds 72 comparisons, with and without simulated screen cutouts. The split changes both 1× and 2× framing on short touch landscapes. The zoom factor, camera position in the world and saved pose stay intact.
- [Game checks](checks/README.md) cover both teams, combat, bots, cover, all walks, audio and rendering. The [three signed views](plates.json) still match the [atlas](atlas.json). All 24 revisions are unchanged. The six existing pursuit contacts across 384 runs remain.
- [Rosevault](rose/README.md) isolates the first two interceptions. A7's first steps expose A3. Three experiments failed route, timing or damage criteria. The released starts and board remain unchanged.
- The tests used Chrome touch emulation. A physical device still needs testing. The [remaining layout issues](story/README.md#landscape-and-expansion) include scrolling below the 470 px layout, the 38 px expanded postcard control and a portrait filter that may need internal scrolling after preview.

## Drawing times

The final thumbnail and width adjustment only changes journal layout. We retained the earlier measurements of the identical renderer. The [paired timing run](timing.json) alternated build order and zoom at the carving, during a turn and after a step. It held output size constant to isolate drawing cost. Each cell reports median / 95th percentile milliseconds from 24 blocks of 24 samples per build. The first four frames of each block are excluded.

| View | Render before | Render after | Frame interval before | Frame interval after |
| --- | ---: | ---: | ---: | ---: |
| 360 × 204 WebGL | 0.2 / 0.6 | 0.2 / 0.6 | 17.7 / 18.2 | 17.7 / 18.3 |
| 800 × 450 WebGL | 0.4 / 0.7 | 0.3 / 0.7 | 17.8 / 18.3 | 17.7 / 18.3 |
| 640 × 360 Canvas | 6.3 / 11.6 | 6.5 / 11.5 | 17.6 / 18.2 | 17.7 / 18.2 |

Render measures time through draw submission. It excludes GPU completion, journal layout and cold entry. The block median difference for Canvas was +0.05 ms. Frame intervals stayed within 0.1 ms at the median. These local observations do not predict phone frame rates.

For full replay use Chrome, Python Playwright and the [game check dependencies](checks/README.md#repeat). After installation, use separate addresses for the two builds when recapturing. Both player ports now serve Goldrim.

```powershell
python -B game/qa/goldrim_story.py verify
python -B game/qa/goldrim_compact.py verify
python -B game/qa/goldrim_timing.py verify
python -B game/qa/goldrim_viewer.py
```
