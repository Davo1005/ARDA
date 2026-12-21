# Brineglass · Water for Breakwater

The tug crew gets one hourglass of water between AI patrols. Look for two blue drops on the pump. One marks the hose fitting. The new one sits under a red hand on the pressure gauge. Blue enamel marks the usable arc on both faces. Across the pier, a hook and sideways sand give away the machine charger.

| [Daypost](../daypost/README.md) | Brineglass |
|---|---|
| ![The former pump panel](views/before-webgl-front-s-1.webp) | ![Water drop and blue scale on the working pump](views/after-webgl-front-s-1.webp) |
| ![Dial before](views/before-webgl-dial-s-1.webp) | ![Enamel dial close up](views/after-webgl-dial-s-1.webp) |

Open the [Armenian comparison viewer](index.html) from the checkout. Select **Պոմպը → Մոտիկից**, choose **Երկուսը** and drag the divider. **Նավամատույցը** shows the return approach and the two control views. **Դրոշը** follows the sand and the pilot signal. The [gallery check](viewer.json) opens 220 photo pairs at each of four widths.

## Starting elsewhere

Follow [the handoff](../../../../context/START-HERE.md). With Python 3.10+ and the .NET 10 SDK, use the repository root.

```text
python -B game/qa/brineglass_smoke.py
python tools/run_local.py --port 5081
```

Run `python -B game/qa/brineglass_smoke.py --url http://127.0.0.1:5081` in a second terminal. The first check reads the archived results and verifies local hashes with the Python standard library. The URL also checks the live catalog and three updated files. See [the clean startup](portable.json) and [local release](release.json).

1. In [Breakwater](http://127.0.0.1:5081/?world=harbor), select **Explore world → Follow the sand**. The [2× view](story/after-sand-1120-1.jpg) favours the two timers. Press the lit **2×** button once to see [the complete gauge at 1×](story/after-wide-1120-tug.jpg).
2. Use **Signal tug** here or after visiting the five timers. **Hook** leads to the charger. **Check locker** lets you try again. Choose **Fish → Tug glass**. Look for sand falling into the lower bulb.
3. Select **Raise flag → Lower flag**. Check the stowed pennant. **Replay** restarts the puzzle. **Return to start** restores your camera.

## Release checks

* [Geometry](fit.json) isolates 27 new faces on each dial. The enamel starts 1 mm above the cream face, reaches 3 mm and remains 2 mm behind the red hand. The blue arc ends 13 mm inside the original graduations. Removing the new faces and vertices recovers the original pump mesh exactly.
* [The atlas](plates.json) changes Water point by 241 pixels and Water tug by 1,457 before encoding. Tug reserve is identical. WebP compression can affect other pixels. The remaining 142 [photographs](atlas.json) retain their hashes.
* [The scene comparison](views/comparison.json) contains 12 positions, two stances, two zoom settings and four renderer settings. There are 148 changed pairs and 44 unchanged pairs. At 2× the normal Water tug camera can crop the new enamel. The [reverse approach](views/after-webgl-rear-s-1.webp) and [water point](views/after-webgl-point-s-1.webp) both show the second face.
* [The story](story/tour.json) includes 28 photo pairs, both entries into the signal puzzle, two incorrect choices, retries, reduced motion and exit. [The player ports](live.json) repeat five sand stops, 19 flag choices and two wide views per input, with the keyboard at 1120 × 790 and emulated touch at 320 × 568.
* [Route and sight checks](checks/README.md) retain all 120 Breakwater routes, 42 bot legs, 120,336 occupied shots, 128 opening races and 92,160 moving sight samples. Water point shows three altered WebGL pixels along the outside edge of an actor. The actor footprint and interior remain unchanged. Independent Gun Game hit totals moved from eight to nine. All 3,987 compiled server method bodies matched.
* Across all 24 worlds the checks include 384 starts, 150 cover positions, 22 walks, 98 saves and 2,368 fixed visits without wall contact. Six existing pursuit contacts remain. First launch keeps footsteps and ambience silent. Saved settings returned on reload. [The rail and loft controls](controls.json) also matched.

## Framing

[Eight browser sizes](framing/comparison.json) cover Follow the sand and the ready-to-raise signal. At [the shipped 2×](framing/close-390-start.jpg), both hourglasses and the fish fit in all 16 checks. The cream gauge face is cropped in all 16. [Manual 1×](framing/wide-390-start.jpg) brings every mark into view.

The [browser-only experiment](framing/trial-390-start.jpg) reuses the crew pose with a yaw of 0.026 radians and an eye height of 0.99 m. All five features fit at 2× in all 16 checks, including [the signal to raise the flag](framing/trial-1120-ready.jpg). The smallest margin was 2.18 CSS pixels. Bounds use the projected vertices of the cream dial, enamel, both timers and pennant, the canvas edges and the expand button. The dark outer bezel lies outside the measured face. Keep the experiment separate from the game until replay, manual zoom and both entry routes have been checked.

## Desktop drawing time

[Timing data](timing.json) covers the close dial, crew mark and reverse approach at two zooms and two detail settings. The benchmark rotates three pages through all six orders. Each page completes 864 draws in 144 blocks per mode. The table shows milliseconds including a readback. The last column is the median difference within matched blocks.

| Renderer | Old median / p95 | New median / p95 | Paired change |
|---|---:|---:|---:|
| WebGL 800 × 450 | 3.50 / 5.70 | 3.60 / 5.60 | 0.00 |
| WebGL 360 × 204 | 1.40 / 2.40 | 1.50 / 2.70 | +0.05 |
| Canvas 640 × 360 | 18.00 / 21.40 | 18.45 / 21.60 | +0.05 |

Both WebGL controls had zero median change. We repeated both Canvas passes after another test overlapped the end of the first run. The table and archive use the isolated repeat. Physical phone performance and readability remain open.

## Private experiments

* [Parallax case folds](edges/README.md) close every gap in 69,724 sampled sections. The guards hide the final visible part of 152 already blocked target projections. Four underside joints still overlap. Keep the original case in play.
* [Salt Archive](salt/README.md) clears the 1,170 ms departure by waiting for the leader to reach the arrival radius. A wider warning leaves four unhandled departures and adds ten replans. Player movement stays unchanged.

## Reproduce

The complete set uses Chrome, Playwright, Pillow, NumPy, Node 22+ and .NET 10. Use independent Daypost and Brineglass servers for `OLD_URL` and `NEW_URL`. Use a disposable checkout for captures because they write evidence.

```text
node game/qa/brineglass_fit.mjs .local-check/daypost-live .local-check/brineglass-live
python -B game/qa/brineglass_tour.py OLD_URL WORK/story-before
python -B game/qa/brineglass_tour.py NEW_URL WORK/story-after
python -B game/qa/brineglass_tour.py seal WORK
python -B game/qa/brineglass_views.py capture --before OLD_URL --after NEW_URL
python -B game/qa/brineglass_viewer.py
python -B game/qa/brineglass_frames.py --url NEW_URL
python -B game/qa/brineglass_cost.py capture --before OLD_URL --after NEW_URL
```

Use `verify` in place of the capture arguments on the tour, views, cost, edges and salt drivers to check existing records. Run the frame driver without a URL to check its archive.
