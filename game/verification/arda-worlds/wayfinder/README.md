# Wayfinder · Three stops in each of the 24 sectors

[Open the Armenian field guide](index.html) from the checkout. Start at Breakwater and look for the hourglass. Pick a shelter answer, follow the route to the next sector, or switch to the opposite outpost. The comparison button opens the old and new phone screens for the current stop. The tally lasts for this page visit.

The 72 scene views use the game's 960 × 540 cameras. The first stop in each sector reuses the [atlas](../../../work/full-game/PrismYard.Server/wwwroot/assets/sector-atlas). The other 48 are [new renders](spots/spots.json). Keep the directory tree intact for offline use. The 72 pairs at 568 × 320 show the actual controls before and after the change. A postcard still saves just the camera image.

## Starting elsewhere

Use Git, the .NET 10 SDK and Python 3.10 or newer. Start with the [handoff](../../../../context/START-HERE.md). In a clean checkout, run these from the repository root.

~~~powershell
python -I -B game/qa/wayfinder_smoke.py
python tools/run_local.py --port 5081
~~~

In a second terminal run `python -I -B game/qa/wayfinder_smoke.py --url http://127.0.0.1:5081`. The first test checks the recorded release against the files on disk. Adding the URL also checks health, 24 revisions and the two served client files. This small test uses the standard library and cannot identify the running server binary. The local package directory, player data and browser preferences stay on the original machine.

Open [Breakwater](http://127.0.0.1:5081/?world=harbor). Select **Explore world → Visit front line → Visit crossing → Cover view**. In landscape, check the life ring, the compass, the movement hint and the five controls. Try **Water run**, save a postcard, open **Field journal**, rotate, and use **Back to route**. Check the opposite side as well. Close the journal for a taller picture. At 320 × 568 with the journal open it can be as short as 62 px.

## What changed

- Short touch screens now put the tour controls beside the view. The 568 × 320 camera went from 502 × 62 below the toolbar to 303 × 243 next to it. Changing the frame changes the crop. The position, heading and zoom are preserved. Larger portrait targets also make the journal easier to open.
- Changing filters scrolls the journal to the top. After removing a pinned photo, All places used to inherit 53 px of scroll. Reopening the same unpinned list kept the deliberate 47 px scroll in 12 trials. Opening with a latest postcard still reveals that card.
- Only `yard.css` and `field-journal.js` changed in the game. All 24 map revisions and 144 atlas plates stayed the same. Restart the server and refresh existing tabs to get both files.

| Evidence | Result |
| --- | --- |
| [Near and far posts](posts/README.md) | 1,920 WebGL views, 400 Canvas views and 435 return checks passed. All 90 direct taps worked without scrolling. |
| [Shelters](cover/README.md) | 1,920 rotation states passed. All 196 exported pictures per build matched their own source frames. |
| [Object visibility, gameplay and timing](checks/README.md) | At 1× the target showed in 3 of 72 views before and 72 after. The hint went from 0 to 72. Both teams, bots, cover, sight lines, crossing floors and saved sound options passed. |
| [Local release](release.json) | 1,239 packaged assets and 1,147 served checks per port. [Breakwater](live.json) ran on keyboard and touch. [Water run](installed.json) saved a 303 × 243 exact frame on both ports. |
| [Guide](viewer.json) | Local Chrome opened 216 images and checked 24 answers at each of 1280, 760, 390 and 320 px. |

The phone checks emulate touch in Chrome. Device cutouts, browser bars and font scaling can affect the available space. At 512 × 320 the [Frostwheel confirmation](posts/examples/pinned-frostwheel-far-512.jpg) extended 1 px beyond the journal's text boundary in two extra probes. Its letters remained readable and controls stayed reachable. At the [far end of Opal Viaduct](posts/far/after-opal-viaduct.jpg) the target mask contributed only 376 visible pixels. The mask measures the selected scene object. It cannot tell whether a player reads a particular detail.

## Entrance follow-up

The [entrance survey](entrance/survey.json) is separate from the three route stops. At 568 × 320, the initial screen and the return home hid the movement hint in all 24 sectors. Fifteen lost control centres with 96 px overflow, and nine overflowed by 46 px. We tested an entrance layout by injecting a rule in a separate browser page. All 24 trials showed the movement hint with no missed controls. The local game still uses the original entrance. The trial needs rotation, story, journal, safe area and saved postcard tests before release.

| Sector | Live entrance | CSS trial |
| --- | --- | --- |
| Breakwater | [Toolbar above](entrance/breakwater-live.jpg) | [Toolbar beside the view](entrance/breakwater-trial.jpg) |
| Frostwheel | [Buttons below the screen](entrance/frostwheel-live.jpg) | [Check the obstructed camera](entrance/frostwheel-trial.jpg) |
| Opal Viaduct | [Three story actions](entrance/opal-viaduct-live.jpg) | [Dedicated story row](entrance/opal-viaduct-trial.jpg) |

Use Chrome, Python, Playwright and Pillow for the detailed checks. The subreports above give the capture and replay commands for the two releases. Their example ports were temporary. Serve the previous commit and the current one separately for comparisons. The following commands verify both saved reports, repeat the entrance experiment in scratch space and rebuild the offline guide report.

~~~powershell
python -B game/qa/wayfinder_cover_check.py verify
python -B game/qa/wayfinder_posts_report.py verify
python -B game/qa/wayfinder_entrance.py --url http://127.0.0.1:5081
python -B game/qa/wayfinder_viewer.py
~~~
