# Gatefold · Walking in from the 24 entrances

[Open the Armenian guide](index.html) in a browser. Pick a crew sign, choose one of three stops and move the slider to trace the walk. North is up. The gold arrow gives the bearing of the current leg, starting with the first turn you need to make. The diamond is your destination. The image shows the landmark at the end of the path.

Use the phone and computer tabs to compare the old and new entrances. The [Frostwheel photographs](touch/after-frostwheel.jpg) show the bicycle market and the medics’ markings. [Rime Ferry](story/after-rime-ferry.jpg) opens beside the canal. The guide reads the existing screenshot and atlas files from the checkout. You can turn off the network after cloning.

## Starting elsewhere

Install Git, Python 3.10 or newer, and the .NET 10 SDK. Linux also needs the system SQLite 3 library. Follow the [checkout instructions](../../../../context/START-HERE.md). From the ARDA root run the first two commands, then run the last one in another terminal.

~~~powershell
python -I -B game/qa/gatefold_smoke.py
python tools/run_local.py --port 5081
python -I -B game/qa/gatefold_smoke.py --url http://127.0.0.1:5081
~~~

The offline check compares archived measurements, photographs and source files. The URL adds a health check and compares all 24 map revisions and both changed web assets. It cannot identify the server executable. Restart the local server and refresh open tabs when updating a checkout. The map IDs and revisions have not changed.

Open [Frostwheel](http://127.0.0.1:5081/?world=montreal), [Rime Ferry](http://127.0.0.1:5081/?world=stockholm) or [Opal Viaduct](http://127.0.0.1:5081/?world=opal-viaduct). Choose **Explore world**. On a short landscape touch screen, look for the crew message beside the compass. Try walking, opening the journal and saving a postcard in expanded view. Turn the phone upright and check that the pin confirmation fits. In Opal Viaduct, take each story choice and return to the entrance.

## Two starting points

The camera was inside the aid station at [Frostwheel](story/before-frostwheel.jpg) and inside the water obstacle at [Rime Ferry](story/before-rime-ferry.jpg). Moving the first viewpoint to the clear side of the aid station and the second to the quay keeps the existing objects, collision rules, team positions, guided walks and lobby artwork. The other 22 entry poses match. Signed clearance includes the 0.45 m camera radius on each axis.

| Entrance | Before | After |
| --- | ---: | ---: |
| Frostwheel | −525 mm | +825 mm |
| Rime Ferry | −4,950 mm | +1,475 mm |

## What the tests cover

- [Touch screens](touch/README.md) passed 528 WebGL and 110 Canvas views, 145 follow-ups, 288 safe-area checks and 130 pinned-card checks. At 568 × 320 the image grew from 502 × 62 to 303 × 243 with the journal closed. Each sector displays its own existing crew emblem, fictional name and message. Opening the journal replaces the emblem. At 512 × 320 both Frostwheel outposts now fit the pin confirmation.
- [Story and keyboard](story/README.md) shows all 35 branches and both crossing directions in three layouts. All 249 returns restored the camera. The 112 rotation and safe-area samples and 16 expanded views passed. These are emulated Chrome screens. We have no results from physical phones.
- [Gameplay and timing](checks/README.md) covers both teams, lobby and exploration, cover, bot movement, lighting, sight, sound and local simulation cost. Ambience and footsteps are silent by default. The four saved combinations still work.
- The [installed package](release.json) served 1,147 checked files on each of 5080 and 5081. [Opal Viaduct](installed.json) completed three story choices and both tour returns on both ports. [Breakwater](live.json) completed 19 visits per port.

## How the walking guide works

[The route planner](../../../qa/gatefold_paths.mjs) finds a ground-level path from each entrance to the first stop, shelter and opposite stop. It routes around obstacle rectangles and avoids elevated walk surfaces. The drawing shows the nearby obstacle footprints. Each view scales to its own route. The planner tries wider clearances first and checks every segment using the game's SoloCamera. The arrow indicates travel direction along the route. The final view may require turning to face the object. These extra routes are for the offline guide and leave the 22 scripted walks unchanged.

[The saved runs](paths/routes.json) cover 72 paths in both directions, at walking, sprinting and crouching speed. All 432 replays reached the recorded coordinates in a total of 112,957 simulation steps. The [viewer test](viewer.json) decoded 168 pictures at four widths, checked the three distance controls and verified the marker's position along each path.

Use Node 22+ for path replay. The browser checks also need local Chrome, Python Playwright and Pillow. Run these commands from the repo root with the game running. The last one refreshes the guide report.

~~~powershell
node game/qa/gatefold_paths.mjs http://127.0.0.1:5081 .local-check/gatefold-repeat
python -B game/qa/gatefold_touch_report.py verify
python -B game/qa/gatefold_story_check.py verify
python -B game/qa/gatefold_viewer.py
~~~

## Next story stops

The entrance and the first story panel use different layouts. At 568 × 320, [65 of 70 story views](story/report.json) still lose the five movement controls below the panel. Expand is also out of reach without scrolling in 63 views. Both releases show this issue. For now, rotate to portrait to use the story controls. Start with the three Opal Viaduct choices. Keep the existing Water tug, Deliver case and Glaze Circuit layouts that already fit. Some older titles still use the original map labels outside the new crew header.

The [isolated trial](../../../qa/gatefold_opal.py) loads a CSS rule on the test page at 568 × 320. The [six measurements](opal/opal.json) cover both opening panels of each Opal Viaduct branch at 2×. The original pages overflowed by 144–156 px. In the trial all buttons and the movement hint fit without scrolling. Clues and camera poses matched, and all three returns restored the saved heading and zoom. The game on the player ports retains the original story layout. To repeat the experiment run `python -B game/qa/gatefold_opal.py`.

| Branch | Live | Trial |
| --- | --- | --- |
| Find the kite | [Live](opal/story-first-live.jpg) | [Trial](opal/story-first-trial.jpg) |
| Fly signal | [Live](opal/thread-first-live.jpg) | [Trial](opal/thread-first-trial.jpg) |
| Light span | [Live](opal/hall-first-live.jpg) | [Trial](opal/hall-first-trial.jpg) |
