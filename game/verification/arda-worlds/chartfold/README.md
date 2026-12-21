# Chartfold · Returning from the sector atlas

Start with the [offline Armenian gallery](index.html). The first two tabs keep the same sector selected. Compare the clue above the picture on return, then open the postcard tab to see the journal on arrival. The third tab follows the winch, press, garden and platform and shows the journal after rotation. All 61 pairs were checked offline in Chrome at four widths from 320 to 1280 pixels.

## Starting elsewhere

Clone `main` or update a clean checkout with `git pull --ff-only origin main`. From the repository root, use Python 3.10+ and the .NET 10 SDK. The [handoff](../../../../context/START-HERE.md) covers the first launch.

```powershell
python -I -B game/qa/chartfold_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal, run the same test against the game.

```powershell
python -I -B game/qa/chartfold_smoke.py --url http://127.0.0.1:5081
```

The offline check verifies the saved evidence and source hashes. The URL option checks health, all map revisions and the three changed web files. Rerunning the browser tests requires the tools in the individual reports. Their example addresses describe two separately served packages during comparison. The old server is no longer on port 5081. The [previous revision](https://github.com/Davo1005/ARDA/commit/e2fc257febe9329e62951d05b0bf8c53ac623c0a) is Moorleaf.

Open [Breakwater](http://127.0.0.1:5081/?world=harbor). Choose **Explore world → Follow the sand → Save postcard**. In **Field journal → Postcards**, pin the picture. Open **Sector atlas**, choose Switchyard and visit the view. Reopen Postcards and check the hourglass, preview and confirmation. Return to Breakwater using the back button. The hourglass instruction, Transfer hose and Signal tug should appear together. Try again after dismissing the instruction. It should stay closed.

This restores the last cross-sector atlas trip in the active visit. A changed map revision restarts at the entrance. Refreshing the page ends the trip. Pinned pictures, accounts and audio preferences stay in their original browser or local data store.

## What was checked

- [Journal](pin/README.md) covers 336 front visits across 14 sizes, 64 more views with long names or other viewpoints, and 336 closed journals. The saved picture, pin and confirmation stayed inside the journal in 400 out of 400 checks. All 72 preview exports matched their original PNGs.
- [Story returns](clue/README.md) show all 48 first-stop round trips with the original clue and choices. Tests include moving landings, partial locks and a lifted cloth. The matching platform sign is found by name, coordinates and angle when reopening a sector rebuilds the objects.
- [Release checks](checks/README.md) include both teams, sight, cover, 2,368 bot journeys, 22 walks, audio settings, delayed responses, a simulated 503 and a changed revision. The timing ranges overlap. These are Chrome touch simulations and desktop keyboard checks.
- [Map revisions](release.json) and [atlas photographs](atlas.json) remain unchanged. The [three Breakwater comparisons](plates.json) had zero differing pixels. No level geometry, route, match rules or sound defaults changed.
- [Clean checkout](portable.json) used 1,321 tracked inputs. Both local ports served the same 1,147 checked assets. [Water tug](installed.json) and the [19-visit story replays](live.json) passed on each port. The gallery and reports contain test profiles only.

## Next crossing

The [crossing survey](crossing/survey.json) measures the second front-line stop in the installed game, outside atlas arrival. At 1120 × 790, the movement hint was below the visible panel on all 24 crossings. At 320 × 568, 22 pictures were less than 120 px tall. No button centre was missed at either size. Compare [touch](crossing/touch.jpg) and [keyboard](crossing/keys.jpg) in Breakwater. Repeat with `python -B game/qa/chartfold_crossings.py --url http://127.0.0.1:5081` using Playwright and Chrome. The default output stays under `.local-check`.
