# Leafpress · Rosevault and Salt Archive

[Turn at the station clock](index.html) · [Play Rosevault](http://127.0.0.1:5081/?world=yerevan) · [Play Salt Archive](http://127.0.0.1:5081/?world=salt-archive)

[![Station platform and clock, looking toward the dispatch boxes](turn/after/00.webp)](index.html)

At the station a clock still watches over the platform. Turn past the carriage and follow the street to the clockmaker and the potters' gate. The mountains continue behind the rooftops. The [interactive turn](index.html) has 24 directions at one fixed spot. Switch between releases or pick a workshop view. The pictures are deliberately the same. The work here concerns the cost of drawing them.

[![Pottery gate and hills](views/after/webgl/entry.webp)](index.html)

## Rosevault · tracing the long pause

The [first investigation](../nightferry/frame.json) found long waits while reading one pixel, even in copies of the same game. Repeating the 3× shot around the pottery shelf reproduced the slowdown. Disabling only the panorama in a scratch page removed it. The old drawing code sampled a canvas holding the joined mountains every eight screen pixels. If the destination moved to software, a single frame could require many transfers from that source.

The station now takes one snapshot of the completed ring at load time. At 1,911 × 724 the temporary RGBA buffer is about 5.28 MiB. The renderer keeps the original projection, horizon, 12% blend and wrap. Missing bitmap support, denied pixel access and a rejected bitmap request all retain the original canvas. An undecodable image still selects the mesh fallback. No global drawing mode, movement, scope, server, audio or damage rule changed.

### Playing and measuring

[Timed room replay](pace.json) uses the two releases and a second independent Nightferry process. Each server has its own temporary storage. Each edition supplies the same 36 native room fixtures after allowing for the version identifiers. Chrome runs one page at a time at 640 × 360 with 16 player states. Each view uses the game renderer and an animation callback, a small yaw sweep and a fixed shot age of 105 ms. The first order runs with normal motion. The return order uses reduced motion. The order and motion setting vary together, so this cannot identify a separate motion preference effect.

Ordinary callback intervals in milliseconds, with no synchronous reads. Each number is the median of paired 1× and 3× conditions over both orders, excluding the first callback per block. At the shelf these controls are misses before stress. The other two sites use hits. Compare releases within each column. A callback interval includes scheduling and display refresh.

| Release | Gate WebGL | Gate Canvas | Shelf WebGL | Shelf Canvas | Salt WebGL | Salt Canvas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nightferry | 17.70 | 87.10 | 17.60 | 89.20 | 17.75 | 41.15 |
| Identical copy | 17.95 | 83.60 | 17.70 | 81.75 | 17.80 | 71.80 |
| Leafpress | 17.80 | 60.10 | 17.80 | 70.60 | 17.60 | 65.90 |

The shelf stress test then submits 105 consecutive 3× WebGL draws, finishing and reading one pixel every time. The second table compares the intervals before the burst, synchronous draw durations during it, then animation intervals after it. Later blocks use hits. The final two columns distinguish callbacks without and with further reads. All figures are medians in milliseconds. The frequent-read flag is an experimental control on the destination canvas.

| Release | Before burst | Draws 81–100 | Draws 102–105 | After, no reads | After, reads |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nightferry | 24.15 | 6.55 | 746.45 | 810.90 | 985.90 |
| Identical copy | 25.90 | 9.25 | 981.80 | 1024.20 | 950.25 |
| Leafpress | 23.25 | 11.60 | 41.60 | 59.10 | 52.40 |
| Nightferry, frequent reads | 25.65 | 9.15 | 4.45 | 27.50 | 28.70 |
| Identical copy, frequent reads | 24.80 | 11.30 | 9.85 | 26.80 | 48.65 |
| Leafpress, frequent reads | 40.75 | 7.65 | 8.95 | 28.20 | 25.85 |

The high-cost case was reproducible in both orders. In the last four reads per order, the median across the eight samples went from 746.45 ms to 41.60 ms. The unchanged copy reached 981.80 ms. The first ordinary WebGL blocks at the same shelf measured 17.60 ms and 17.80 ms. The budget between ordinary callbacks barely changed. Under forced readback a residual pause remains. The middle part of the burst was also slower in this measurement. The frequent-read hint avoided the large tail in this browser but increased some fresh intervals, so it remains a test control.

The replay includes 2,304 animation callbacks and 1,260 consecutive draws. Each callback row holds render submission time, optional pixel read and the whole interval. Burst rows hold render time, time in the finish call, pixel read time and total. The raw logs include first draws. One Chrome installation and one Windows machine were available. These local timings do not establish player FPS on other devices.

### Image checks

* [The 24 camera directions](turn/ring.json) match byte for byte. [The route](views/comparison.json) adds 64 views each on WebGL and Canvas, including the workshop, both sides of the gate, heights, magnification, wrap and a full revolution. All 128 pairs match. The full static geometry and sunlight data agree.
* [Independent sky checks](turn/display.json) sample the seam at 320 × 568, 641 × 361 and 1440 × 810 with plain, 2× and 3× projection. One control reads a separate copy so that measuring does not change the display canvas. A second deliberately reads the display canvas itself on every draw. All 45 normal display samples agree exactly, as do the five additional room captures after 105 readbacks. Repeatedly reading the bare sky layer directly exposed small differences across much of the sky. Of 23,693,415 sampled pixels, 8,162,291 differed, including 1,134 with a channel change greater than 16 (peak 154). The largest differences cluster at strip boundaries and the lower edge. Check a second device and a forced software display before assuming equivalence on other browsers.
* The original canvas fallback matches all 45 stressed samples under each of the three failure conditions. The image source and projection are unchanged.

## Salt Archive · the pinned prints

The front of the sky now draws before the two larger sheets behind it. The depth test can discard hidden fragments. The prints keep all folded corners, pins, silhouettes, lights and the existing gap. [Tests and raw timings](edges/README.md) include an identical control, the rejected rim cuts and both orders. The 64 paired blocks gave a median change of −0.625 ms for the selected order. The effect was strongest at 2×. At 1× the change was within control variation. The two published builds agree on 122 photos, 32 real shot frames, 40 actor controls and the entire 512 × 512 shadow texture.

[![Paper boat and the archive keeper's lamp](../nightferry/views/after/webgl/harbour.webp)](edges/README.md)

This image is from Nightferry. [The paired hashes](edges/pictures.json) confirm the released drawing is the same.

## Playing both sides

* [Regression checks](checks/README.md) include active rooms on all 24 worlds, 384 starts, 150 cover locations, 2,368 visits, 384 pursuits, 3,072 opening races and 22 guided walks. All 11,404 actor masks match. Of 120 Rosevault angles, the same 96 show the target and 24 stay occluded. Neither team gains a new sightline. Background and footsteps still start muted. Saved independent audio settings survive reload.
* [Movement and bot trials](routes/README.md) retain 1,088 Rosevault orders, 120 poses and 720 shots. Salt retains 23,366 movement samples, 256 approach legs, 98 patrol legs and 4,216 shots. The alternative western entry at shelf 19 reached its goal, yet slowed 84 return schedules and added contacts in 56. The live controller is unchanged. Inspect lateral drift after the restored plan before revisiting that choice.
* [Release](release.json) changes only two world modules relative to [Nightferry](https://github.com/Davo1005/ARDA/commit/6b4f8b1cc7f8cb7f1269a80fbedf2ab785a6e64e). All [144 atlas photos](atlas.json) and their viewpoints remain the same. The atlas retains the original reference in `source` and `before`. Compare `after` with the previous release for this update. Both ports passed all 1,138 served files. [Keyboard and emulated touch](live.json) completed both walks and retained completion on reload.

## Reproduce

[Start on a different computer](../../../../context/START-HERE.md). A [clean checkout of the runtime](portable.json) on this Windows computer started from the Git index and matched 24 revisions and both changed files. A separate computer and a physical touch device have not been tested.

Use Python 3.11+, Playwright, Pillow, Chrome, Node and the .NET 10 SDK. Run from the repository root. Publish the earlier and current projects separately into the directories below. Substitute the corresponding running origins for BEFORE and AFTER. Write repeat evidence under a scratch directory, keeping the signed observations here.

```sh
python -B game/qa/leafpress_viewer.py
python -B game/qa/leafpress_routes.py verify game/verification/arda-worlds/leafpress/routes
python -B game/qa/leafpress_views.py BEFORE AFTER .local-check/replay/views
python -B game/qa/leafpress_ring.py BEFORE AFTER .local-check/replay/turn
python -B game/qa/leafpress_display.py BEFORE AFTER .local-check/replay/turn/display.json
python -B game/qa/leafpress_pace.py .local-check/nightferry-live .local-check/leafpress-live .local-check/replay/pace.json --prepare
python -B game/qa/leafpress_pace.py .local-check/nightferry-live .local-check/leafpress-live .local-check/replay/pace.json
```

The timing command starts private processes. Run it separately from the image and gameplay suites. See the linked route, shelf and gameplay notes for their exact inputs.
