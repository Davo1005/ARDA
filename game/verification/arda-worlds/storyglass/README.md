# Storyglass · 24 places, 35 stories

[Open the Armenian album](index.html) directly from the checkout. Start at Opal Viaduct and choose **Map** or **Gate**. Compare each clue with its earlier layout. Switch to the journal for the 24 paired views, or to the two entrances to follow each walk from the first turn to the street. The album works offline. Its counter tracks choices seen on the current page.

## Starting elsewhere

Install Git, Python 3.10 or newer and the .NET 10 SDK. On Linux install the system SQLite 3 library as well. Follow the [checkout instructions](../../../../context/START-HERE.md). From the ARDA root run the first two commands. Use another terminal for the last command.

~~~powershell
python -I -B game/qa/storyglass_smoke.py
python tools/run_local.py --port 5081
python -I -B game/qa/storyglass_smoke.py --url http://127.0.0.1:5081
~~~

The first check uses the Python standard library. It checks files and archived results for this release. The optional HTTP check compares the running game's health, 24 map revisions and three changed assets. Use the [browser and server tests](checks/README.md) for a fresh playthrough. The [startup test](portable.json) used 1,321 files from the Git index and an empty data folder. Accounts, settings, postcards, local build folders and schedules stay on their original machine.

## What to try

1. Open [Opal Viaduct](http://127.0.0.1:5081/?world=opal-viaduct) and choose **Explore world**, then **Find the kite**. At 568 × 320, the story, answers and movement controls fit beside the view. With the journal closed, 93 of 101 photographed panels used to overflow. All 101 now fit. The [story report](story/README.md) separates the first two stops, alternate outcomes, both zoom levels and 198 returns to the saved entrance.
2. Open the journal and rotate the display. [Touch checks](touch/README.md) cover 70 panels at both zoom levels across ten size and inset combinations. Passing cases rose from 300 to 1,400. All 36 pinned views fit and 12 saved cards downloaded again with identical bytes. These runs used Chrome emulation. They leave physical cutouts and mobile browser bars to check on hardware.
3. At [Salt Archive](http://127.0.0.1:5081/?world=salt-archive) or [Reedline Conservatory](http://127.0.0.1:5081/?world=reedline-conservatory), walk straight ahead. The new [headings](doors/doors.json) point through the door from the same two indoor positions. Walk, sprint and crouch clear the wall. [Replaying the original paths](routes.json) kept 112,957 samples across 72 walks, three speeds and two renderers. The [source paths](../gatefold/paths/routes.json) stay available for comparison.

## Keyboard restarts

In [Cinder Library](http://127.0.0.1:5081/?world=cinder-library) choose **Fold moth**, press F, Z twice and Escape. Pick a numbered answer, return to the entrance and repeat. In R2 the third Escape [returned to the lobby](checks/escape/before.jpg). Chrome delivered a dialog cancellation that could no longer be prevented. R3 handles Escape on the active view before the browser closes the dialog. It [keeps the clue open](checks/escape/after.jpg). Another Escape can still leave Explore. Nested dialogs, text inputs and selects keep their own key handling.

[Before](checks/escape/before.json) and [after](checks/escape/after.json) cover four stories on Canvas and WebGL. All eight runs now finish six answers each with the same camera, focus, choices and clue after restoring the view. The [test](../../../qa/storyglass_escape.py) also checks a held key, the journal, the walking guide and the final exit. To repeat on a running game with Chrome and Python Playwright, use `python -B game/qa/storyglass_escape.py --url http://127.0.0.1:5081`. The optional `--old` comparison expects a browser that reproduces the original failure.

## Release coverage

The [closed-journal album](story/manifest.json) uses R1 with 42 states rechecked after R2 corrected two open-journal layouts. [Open-journal photos](touch/manifest.json) use R2. R3 changed only Escape handling in the client and its compressed copies. All three builds use the same server binary. [Play checks](checks/README.md) cover both teams, cover positions, bots, sight lines, bridges, sound preferences and simulation timing. The 24 map revisions and all 144 atlas images stayed fixed.

We checked 1,147 served assets on each local port. [Opal Viaduct](installed.json) kept all six choices on desktop and touch. [Breakwater](live.json) kept 19 visits per port, including five timers and seven steps. Its portrait scene grew from about 143 to 208 CSS pixels in height. The desktop height stayed the same.

## Next check

The 66 first answers offer another 124 choices. At 568 × 320, WebGL and Canvas returned [identical results](checks/depth.json) for all 124 with the journal closed and the default lens. Every view kept its camera centre, controls and hint visible. The third screens offer another 256 actions. Some revisit an earlier scene. [Replay the next decisions](../../../qa/storyglass_depth.py) with `--mode webgl` and `--mode canvas`. Start with the three pressure settings in Cloudbell Conservatory. Keep the journal open while rotating, then verify the return to the original camera and check the final clue at both zoom levels.
