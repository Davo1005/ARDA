# Wayfinder · Cover views on a rotating screen

Open Breakwater, enter the front line, visit the crossing and choose Cover view. Turn the phone from 320 × 568 to 568 × 320. The [Bridgeview photograph](before-breakwater.jpg) shows the menu filling the phone. The movement buttons and the middle of the scene were below the fold. The [Wayfinder photograph](after-breakwater.jpg) shows the life ring, the lighthouse behind it, the route choices, touch controls and walking hint together.

## The 24 shelters

The photo pairs show the first 1× landscape frame at each shelter, before any attempt to export or scroll. All were recorded from the public route in WebGL. The test visits each shelter from both directions. It checks 1× and 2×, the field journal open to All places and closed, and five phone sizes in each renderer. WebGL runs with ordinary motion and the Canvas fallback with reduced motion. These are local Chrome sessions with emulated touch.

There are 384 observations at each size per build. Bridgeview lost the walking hint in every 568 × 320 and 640 × 360 case. In Wayfinder the image, hint and control centres fit without scrolling the outer panel. At 568 × 320, closing the journal leaves a narrower and taller image. The exported frame is 303 × 243 for the new life ring view. The old postcard was 502 × 62. The saved camera position, heading and zoom are unchanged.

| Window | Bridgeview cases with outer scroll | Wayfinder cases with outer scroll |
| --- | ---: | ---: |
| 320 × 568 | 8 | 0 |
| 568 × 320 | 384 | 0 |
| 640 × 360 | 384 | 0 |
| 844 × 390 | 0 | 0 |
| 900 × 420 | 0 | 0 |

The portrait change also restores the Atlas and filter targets at Rain Gardens and Opal Viaduct. Fourteen shelters previously had a filter shorter than 44 px. The field journal still scrolls independently. With the journal open at 320 × 568, the smallest picture is 62 px high. The phone test uses the default journal filter and excludes individual scrolling list entries. Other filters, display scaling and physical cutouts need separate coverage.

## Detours and postcards

- The driver saves four postcards at each of 24 shelters in each renderer, covering both directions and both zoom levels at 568 × 320. It checks the decoded PNG image against the captured canvas pixel for pixel and verifies its sector and stop captions.
- A second pass follows the entire platform loop at each of the ten sectors that offer one, starting from both directions. There are 132 panel advances with touch and another 132 with the desktop keyboard in WebGL, including wraps to the initial relay. The Breakwater loop also runs in Canvas. Back to route restores the original 2× crossing.
- At Water run, the driver saves an additional postcard at 2× in each combination of touch or keyboard and Canvas or WebGL. On touch it rotates to portrait with the journal open and then returns to landscape. It closes the journal, returns to the crossing and follows the same detour again. These four downloads bring the total to 196 checked PNGs per build.
- The verifier checks the old and new route order, poses, clues, platform labels, controls and journal state. For each new shelter view it checks the hint and clue lines, image bounds and centre hit, outer scroll, control sizes, clipping and centre hits. The final build adds a rectangle intersection check for controls outside the journal. This caught an overlap of 2.73 px between Zoom and Save postcard in an intermediate build. The 1120 × 790 keyboard loops also check the same canvas dimensions across builds.

## Remaining entrance issue

After the platform loops, the driver visits the far stop and returns to the ordinary entrance without rotating out of 568 × 320. All ten WebGL entrances tested have a hidden movement hint on both builds. At Cerulean Lift, Frostwheel and Rosevault the entrance also has 96 px of vertical overflow, leaving the pace selector and four direction buttons outside the visible panel. The other seven entrances have 46 px of overflow. The entrance camera returns correctly. These ten checks are recorded as entranceAfterExit, separately from the shelter observations.

## Evidence and replay

[report.json](report.json) gives the counts and the SHA-256 digests of [observations.json.gz](observations.json.gz) and the 24 photograph pairs. The compressed file contains both runs, including the capture dimensions, exported PNG digests and exact-frame checks. Individual PNGs stay in the scratch directory. The old and new JPEGs can show different rain and lighting instants.

Run these commands from the repository root with Chrome, Playwright and Pillow available. The example uses the original test ports. Substitute the current matching build addresses when replaying.

~~~powershell
python -B game/qa/wayfinder_cover.py before --url http://127.0.0.1:5081
python -B game/qa/wayfinder_cover.py before --mode canvas --url http://127.0.0.1:5081
python -B game/qa/wayfinder_cover_panels.py before --url http://127.0.0.1:5081
python -B game/qa/wayfinder_cover_panels.py before --keys --url http://127.0.0.1:5081
python -B game/qa/wayfinder_cover.py after --url http://127.0.0.1:7308
python -B game/qa/wayfinder_cover.py after --mode canvas --url http://127.0.0.1:7308
python -B game/qa/wayfinder_cover_panels.py after --url http://127.0.0.1:7308
python -B game/qa/wayfinder_cover_panels.py after --keys --url http://127.0.0.1:7308
python -B game/qa/wayfinder_cover_check.py archive --out .local-check/wayfinder-cover/replay
python -B game/qa/wayfinder_cover_check.py verify
~~~

The last command checks the committed records offline. With game/qa on the Python search path, wayfinder_cover_check.live(url, folder, mode='webgl', touch=True) runs the Water run loop and returns its postcard measurements. Use a different folder per replay.
