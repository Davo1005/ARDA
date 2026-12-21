# Turnleaf · The crews keep a record

[Open the Armenian guide](index.html) from the checkout. Pick a print to read the local crew’s message. Choose a story, then follow the three button labels from the game. The guide shows the recorded fourth panel's clue and whether the path has returned to an earlier choice. Select any past answer to try another route. The caption under the photograph identifies the example shown. The journal and screen tabs show before and after pairs.

## Starting elsewhere

Install Git, Python 3.10 or newer and the .NET 10 SDK. Linux also needs the system SQLite 3 library. Follow [the checkout instructions](../../../../context/START-HERE.md). Run the first two commands at the repository root. Run the last one in another terminal.

~~~powershell
python -I -B game/qa/turnleaf_smoke.py
python tools/run_local.py --port 5081
python -I -B game/qa/turnleaf_smoke.py --url http://127.0.0.1:5081
~~~

The offline script checks source files, images, stored results and the existing Storyglass atlas. The HTTP check also compares health, map revisions and the three game assets. To replay the tests see the sections below. The [startup check](portable.json) built and opened the game from 1,322 files in the Git index with an empty data folder. Git carries the project files and these instructions. Accounts, postcards, local preferences and scheduled work stay on the original machine.

## Following the story

Open [Cloudbell Conservatory](http://127.0.0.1:5081/?world=cloudbell-conservatory), then **Explore world → Pump air → Pump → Pump → Pump**. Choose **Field journal → All places**. The [growers’ entry](log/cloudbell-conservatory.jpg) records the increase from zero to three. In [Salt Archive](log/salt-archive.jpg), a failed search and a successful retry remain visible together.

Each of the 24 sectors has its own print and message. The newest six actions in the current story are listed first, with their original numbers and the destination each action reached. A new visit starts fresh. Returning from the atlas restores the history with the matching map revision. No log is written to an account or to browser storage. The log stays outside the scene and saved photographs.

- [Journal records](log/entries.json) cover all 35 branches and the five alternate filters. [Six longer routes](story/recent.json) test the six-entry limit, including a 19-step run.
- [Fourth decisions](story/README.md) document every one of the 256 paths in WebGL and Canvas. There were 155 new views within their routes and 101 returns to a matching clue and set of choices. Eight paths reached scenes offering both Replay and Again. The route checks include 60 exact postcard exports.
- [Touch checks](touch/README.md) cover 124 third panels. All 2,480 open-journal combinations passed. At 480 and 511 pixels wide, the count of passing closed views rose from 374 to 496 out of 496. Some compact pictures lose up to 13 px of height when a control wraps. The controls stay at least 44 CSS pixels wide and tall. Tests used Chrome emulation. Physical phones and native browser bars remain untested.

## Narrow controls

At 320 px high, [Water tug](dock/harbor/after.jpg) and [Clinic dock](dock/saffron-tideworks/after.jpg) used to cut off the bottom edges of the last row from 512 through 534 px wide. Compare the [original tug](dock/harbor/before.jpg) and [original skiff](dock/saffron-tideworks/before.jpg). We checked every width from 511 through 560 in WebGL and Canvas. All 200 final screens kept the original camera, frame size, clue and lens. The 291 px skiff canvas deliberately extends beyond its frame on the narrowest layouts. All 36 direct taps on the displayed scene reached their intended targets. The [inset check](touch/examples/r3-stress.jpg) also kept the atlas and walking controls separate with 386 usable pixels.

The story and journal galleries use R1. R2 changed only closed skiff row spacing. R3 also adjusted the tug toolbar and the narrow inset journal. [Package verification](checks/README.md) records the stylesheet digests, unchanged server bytes across the three candidates, player and bot paths, cover, visibility and timings. The final release served 1,148 checked assets on each local port. Both [Home port exports](installed.json) were compared to their live frames. [Keyboard replays](installed/escape.json) restored the expanded view 48 times.

Fresh browser tests require Chrome, Playwright and Pillow. Use a separate checkout for recapturing evidence. The first two commands accept a running final server. The last two compare R1 and the final package.

~~~powershell
python -B game/qa/turnleaf_log.py --url http://127.0.0.1:5081
python -B game/qa/turnleaf_viewer.py
python -B game/qa/turnleaf_dock.py --old http://127.0.0.1:7321 --new http://127.0.0.1:7323 --world harbor --folder .local-check/turnleaf-dock/harbor
python -B game/qa/turnleaf_dock.py --old http://127.0.0.1:7321 --new http://127.0.0.1:7323 --world saffron-tideworks --folder .local-check/turnleaf-dock/saffron-tideworks
~~~

## Next checks

The [fourth panels](story/outcomes.json) expose 528 next actions. The 155 panels first seen on their own routes account for 312 of those. Start with the pressure controls and the zero-pressure retries at Cloudbell. Verify real progress, camera returns and log numbering separately from the text of a repeated clue. Compare touch and keyboard play. Also investigate the paired Rosevault submission counts in the [rendering report](checks/README.md).
