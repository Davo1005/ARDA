# Echofoil · Sky patrols and returning choices

[Open the Armenian field guide](index.html) in a full checkout. Each tile selects a sector. The sky tab gives the route in the game’s own button labels. Drag the divider to compare the old and new sky at the same camera. The story tab follows any of 528 paths to a fifth panel. The last tab shows 27 real touch-screen pairs, including four Cloudbell outcomes. The gallery works offline. Its Play link opens the local game.

## Starting elsewhere

Install Git, Python 3.10+ and the .NET 10 SDK. Linux also needs the system SQLite 3 library. [Clone or update the project](../../../../context/START-HERE.md), then run these commands at the repository root. Run the last command from a second terminal while the game is open.

~~~powershell
python -I -B game/qa/echofoil_smoke.py
python tools/run_local.py --port 5081
python -I -B game/qa/echofoil_smoke.py --url http://127.0.0.1:5081
~~~

The first command checks the release, recorded results, guide and atlas without a browser. The last also verifies the health endpoint, revisions for all sectors and six served source files. We tested startup from [1,323 files exported from the Git index](portable.json) with an empty data directory. Game accounts, personal postcards, preferences, databases and scheduled work stay on their original machine. Both ambient sound and footsteps start off. All four saved combinations were exercised.

## One aircraft per sector

Choose **Explore world → Visit front line** in [Rosevault](http://127.0.0.1:5081/?world=yerevan). Look for the hooked recovery craft above the assembly arm. In [Rain Gardens](http://127.0.0.1:5081/?world=rain-gardens) continue to **Visit crossing** to see the Orchard eye. In [Tideglass Works](http://127.0.0.1:5081/?world=tideglass-works) take the third stop for the gate lifter.

[Each silhouette and payload](../../../work/full-game/PrismYard.Server/wwwroot/assets/survey-craft.js) has a fixed bearing, elevation and span. The sky pass paints them before the world. Buildings can hide them. They have no damage, movement, audio or collision. The shared version manifest tracks this art, so all 24 visual revisions changed. Reload clients after updating. The [atlas](atlas.json) retains all 72 camera positions and all 72 historical photos. Of the 72 current plates, 22 changed. To compare this specific update use [the recorded stops](sky/sightings.json) from Turnleaf and Echofoil.

The two renderers agreed on all stop positions. At 960 × 540 the changed pixels at those stops were confined to the upper 125 rows before compression. The first Canvas capture in Rime Ferry showed a much wider difference. We discarded that run. The paired run waited for the original image callbacks and used the same software 2D canvas setting for both tabs. We did not isolate which of those changes explained that first discrepancy.

## What the mark means

Try **Pump air → Bleed → Bleed** in [Cloudbell Conservatory](http://127.0.0.1:5081/?world=cloudbell-conservatory). The gold tick shows a choice made at this exact step within the last six entries. Its description includes the previous number and destination. Pumping at a different pressure stays unmarked. The [story check](story/README.md) covers the labels, camera return, log, new panels and retries. On the narrowest screens nine wrapped labels touched the original tick. The corner tick now clears their ink by at least 4.47 pixels at 480 × 320. Chrome emulated touch input.

## Tests and replay

- [Launch and route checks](checks/README.md) cover both teams, 384 starts, 150 cover positions, 2,368 fixed bot visits, 384 pursuits, 22 guided walks, lighting and player visibility. Six existing pursuit contacts were unchanged. The final native front-line, place and residential checks produced 25, 224 and 13 pass records.
- [Rendering checks](render/README.md) explain the 641 versus 657 draw counts and the hidden lobby preview. In the controlled Glaze Circuit Canvas sample, median activation to the callback after drawing fell from 389 to 220 ms. The first preview on return cost about 181 ms. Ordinary repeat visits rose from 82 to 94 ms. These local observations exclude monitor latency.
- [Release hashes](release.json) bind the server and six web sources to the captured results. [Four pressure cases](installed.json) ran on both player ports after the upgrade. The offline guide passed at 320, 390, 760 and 1280 CSS pixels.

For the stored checks use Python with Playwright and Pillow, Chrome, and Node 22+.

~~~powershell
node game/qa/echofoil_recent.mjs
python -B game/qa/echofoil_story_check.py verify
python -B game/qa/echofoil_draw_rose.py verify
python -B game/qa/echofoil_draw_glaze.py verify
python -B game/qa/echofoil_draw_lobby.py
python -B game/qa/echofoil_viewer.py
~~~

For a **new paired recording**, run Turnleaf from commit `b92f578` in a separate checkout on 5081 and this release on 7333. Those are recording addresses. Both installed player ports now serve Echofoil. Give each publication a separate data directory. The sky driver writes its comparison into scratch.

~~~powershell
python -B game/qa/echofoil_sky.py http://127.0.0.1:5081 http://127.0.0.1:7333 .local-check/sky-replay
~~~

The story and rendering notes also reference a test build called R2 on 7332. To reproduce that intermediate build, use a disposable copy of Echofoil and remove just the narrow media rule immediately following the “Two-line touch labels” comment in `wwwroot/yard.css`, including that comment. Republish that copy separately. Of 3,116 published files only the stylesheet, its two compressed variants and the static endpoint manifest differed. All JavaScript and the server binaries matched.

## Next checks

See [Next in line](../../../../tasks/engineering/city-exploration.md#next-in-line). Check the [rail bridge in Coil Market](sky/23-after.webp) at short aspect ratios, then profile the first lobby frame after leaving Glaze Circuit. For longer stories, concentrate on six-entry expiry and the 28 immediate repeats.
