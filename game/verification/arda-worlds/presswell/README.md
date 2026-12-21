# Presswell · Ink Junction

In the last print run the crew hid their colours in plain sight. Find the press van and look below the cab on either side. The mint leaf, red eye and gold sun are in the same order as the tins on the hand press. The gold print on the hanging proof sits over a red diamond. The AI tried to erase the sun. Which ink brings it back?

[Compare 284 pairs](index.html) · [Replay the ink taps](ink/taps.html) · [Inspect the jar](jar/README.md) · [Test results](checks/README.md) · [Next investigation](coats/README.md)

## Starting elsewhere

Install Git, Python 3.10+ and the .NET 10 SDK. Follow [START-HERE](../../../../context/START-HERE.md) for a fresh clone or update. In the checkout root run the first command, then the second in another terminal.

```powershell
python tools/run_local.py --port 5081
python -B game/qa/presswell_smoke.py --url http://127.0.0.1:5081
```

The check uses the standard library. Omit `--url` to check the checkout alone. Run it at the Presswell revision, since later changes to the atlas or game will change its hashes. Open [index.html](index.html) from the local clone for the slider. It also works offline. Choose **Դիմացից** or **Հետևից** for both sides of the van. **Հպումը** switches to the two compact layouts. **Ուղին** follows the press from the ink choice through the printed sheet.

## Play

- [Ink Junction](http://127.0.0.1:5081/?world=melbourne) — **Explore Ink Junction → Find the bird → South face → Left sheet → See mark → Three → On air → Hand press**. The [second entrance](story/README.md) takes **North face → Right sheet**. Try red, retry, select gold and pull the handle. Save the print and return. The machine, solution, walk and camera are unchanged.
- [Dyer’s Cut](http://127.0.0.1:5081/?world=marrakesh) — **Find the forgery → Hidden jars → Dyed screens → Water census → Census lens → Notched**. Switch from 2× to 1×. On a 320 × 568 touch screen the feather now fits with ten pixels below the tip. For the old crop at 1120 × 790 use 2× or expand.
- Background and steps start silent. The game honours saved choices. Browser tests used isolated profiles and touch emulation. A physical phone still needs a pass.

## Changes and limits

The [two faces](fit.json) put the new 39-face ink cases at least 16.3 mm from the wheel arch. The travel direction of the van stays fixed. The case order reads left to right on each side. Only one mesh changed, from 630 to 782 faces. The [224 scene pairs](views/comparison.json) include standing, crouched, ordinary and zoomed views in four renderer sizes. 152 pairs changed. The relay, tower, barricade and type views match exactly. The ink cases sit below the standing 2× crop in two close views. Crouch to see them.

The [atlas](atlas.json) retains 143 of 144 images. Only **Last edition** changed. The [raw comparison](plates.json) found 9,776 pixels before lossy encoding. The image is also available [in the game files](../../../work/full-game/PrismYard.Server/wwwroot/assets/sector-atlas/18-crew-now.webp).

The [ink check](ink/README.md) covers 96 red selections per build across two entrances, four screen sizes, two zooms, ordinary and expanded views and three horizontal offsets. Red improved from 72 to 96 successes. All 64 outside selections and 32 handle pulls worked. At 568 × 320 the 1× spacing increased from 13.624 to 44.059 CSS pixels and the former 144 px panel scroll is gone. Some scenery extends past the visible frame. At 320 × 568 the postcard now saves a 334 × 205 canvas instead of 288 × 197. The [offline replay](ink/taps.html) shows the 48 south-side inputs per build. Its ring marks each recorded tap on the actual screenshot.

The [jar comparison](jar/tour.json) covers 56 poses. Six ordinary portrait views gained height. At 320 × 568 all 98 measured carving references now fit, up from 85. The 1× keyboard view at 1120 × 790 still clips 13 references. Changing that frame without losing the wider street is a separate task.

## Performance

[Paired timings](timing.json) for the wheel and both sides of the van. Each row uses 864 game frames per build in 144 blocks. Values are finish times in milliseconds. The final column pairs blocks before calculating the median difference.

| Mode | Giltbarb median / p95 | Presswell median / p95 | Paired change |
| --- | ---: | ---: | ---: |
| WebGL 800 × 450 | 3.70 / 5.40 | 3.80 / 5.60 | +0.05 |
| WebGL 360 × 204 | 1.70 / 2.40 | 1.70 / 2.40 | 0.00 |
| Canvas 640 × 360 | 26.10 / 29.20 | 26.20 / 29.10 | +0.10 |

These are local browser measurements. Canvas remains the slowest path. [Raw timing blocks](timing.json.gz) and [combat and visibility checks](checks/README.md) include the underlying samples or instructions to reproduce them. Independent room clocks gave different device user counts. All 64 matched schedules agreed. All actor silhouettes matched, with three blended edge samples documented.

## Release evidence

The [release](release.json) uses four changed production files. Only the van artwork enters the Ink Junction revision. A [clean build](portable.json) checked 1,319 inputs and 1,237 packaged assets. The preview and both local player ports matched on 1,145 HTTP assets per port, all 24 worlds and the server assembly. [Story](live.json), [press](ink/live.json) and [jar](jar/live.json) checks then replayed on each player port. Only port 5081 is required for a fresh checkout. Keep credentials, databases and local scratch outside Git.

For the deeper checks use Python with Pillow and Playwright, Chrome and Node 22+. Run from the checkout root.

```powershell
node game/qa/presswell_fit.mjs
python -B game/qa/presswell_views.py verify
python -B game/qa/presswell_cost.py verify
python -B game/qa/presswell_ink.py verify
python -B game/qa/presswell_story.py verify
python -B game/qa/presswell_jar.py verify
python -B game/qa/presswell_coats.py verify
python -B game/qa/presswell_taps.py
python -B game/qa/presswell_viewer.py
```
