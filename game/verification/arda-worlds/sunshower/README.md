# Sunshower · Rain Gardens

Open [Rain Gardens](http://127.0.0.1:5081/?world=rain-gardens) and choose **Skip trailer → Explore world → Divert rain → Cross → Right → Water → Pink**. After the gardeners restore the water, a butterfly settles by the five flowers. Tap three different flower heads or press their numbers, for example **3, 1, 5**. Follow the brass numbers to see which flowers have pollen. **Replay → Pink** resets the visits. **Tray → Lift cloth** is always available at this stop.

| Before | In flight | Three visits |
|---|---|---|
| ![The original nursery](story/webgl-1120-before.jpg) | ![A pair of blue wings above the rail](story/webgl-1120-flight.jpg) | ![Three numbered plates lit in gold](story/webgl-1120-complete.jpg) |

The [browser run](story/tour.json) checks the same camera on Scallop (`4ee6c2dd`) and Sunshower. See the [320 px comparison before](story/webgl-320-before.jpg) and [after](story/webgl-320-complete.jpg) or the [software renderer](story/canvas-320-complete.jpg). Checks include both zoom levels, keyboard and number pad, reduced motion, a drag back to the same point, duplicate and rapid selections, all 18 pump choices and return with the original camera. Touch used Chrome emulation. A physical phone remains untested.

## A7 looking toward C6

Open the [interactive album](art/index.html) from the local checkout. Choose **Both**, heading 101, and move from tick 10 through 15. Use the yellow highlight to locate very small exposed regions. The 1,472 crops show exact simulated positions. The [new measurements](motion/sunshower-sight.json) and [Scallop measurements](motion/before/sunshower-sight.json) have identical sample bytes. The album was captured on Scallop.

The [native sweep](native/summary.json) starts 55 cm to one side of the original line after acceleration. Each 60 Hz tick moves 5 cm. The shooter moves alone or both move at 3 m/s. Each model has four stance pairs and ten signed aim samples. Independent server attempts produced 1,976 hits from 3,680 moving probes and 736 from 4,360 static probes. The first hit in **all 80 both-moving tracks** was tick 11. Counts below show the first tick with a visible body pixel at exact positions. Each cell covers 40 tracks.

| Renderer | Wayfinder | Fitter |
|---|---|---|
| WebGL 800 | 40 at 11 | 20 at 12, 20 at 13 |
| WebGL 360 | 34 at 11, 6 at 12 | 19 at 12, 21 at 13 |
| Canvas 800 | 40 at 11 | 20 at 12, 20 at 13 |
| Canvas 360 | 31 at 11, 9 at 12 | 14 at 12, 26 at 13 |

At aim 101 the shot clears the corner by 17.45 mm at tick 11. Replaying remote movement at 20 Hz leaves C6 15 cm behind at this speed. The first presented body pixel lands on tick 12 or 13 for Wayfinder and 14 or 15 for Fitter. This is a display comparison with the same native shots. It excludes the shooter's foreground weapon. The body test excludes carried gear and shadows. Of [160 colour controls](art/sunshower.json), 11 showed only the shadow. A first pixel does not establish that a player can identify a rival.

Inspect the [original feed](native/before/poses.json.gz), [new feed](native/poses.json.gz), [sample pairs](motion/sunshower-samples.json.gz) and [pose generator](../../../qa/sunshower_route/poses.mjs). The wider [116,412-shot test per version](native/damage.json) found no new damaging combination. The [moving sight test](sight.json) retained 92,160 directional samples. [Tray circuits](native/trays.json), [returns](native/return.json), [four live bot rooms](native/rooms.json) and [tray views and masks](rack/rain.json) cover both approaches.

## Performance

The [same recording](rain-gardens.json.gz) has 15 bots and one human seat, 143 timestamps and 131 timed frames per run after warmup. All comparisons used high settings at 800 × 450. The first two rows show a scratch copy of Scallop without the copper connections versus intact Scallop, four runs each. Other browser work overlapped the first row. The second ran after that work finished. The third compares intact Scallop to Sunshower in three runs.

Pairs give the first and second builds' p95 in milliseconds. The last column uses the median change across matching timestamps after taking the median of repeats at each time. Pass timings come from a separate diagnostic replay.

| Recording | Whole frame | Static GPU | Actors CPU | Actors GPU | Effects GPU | Median change |
|---|---|---|---|---|---|---|
| [risers](risers.json) | 1.40 / 1.68 | 1.74 / 1.74 | 2.25 / 1.20 | 0.35 / 0.30 | 0.04 / 0.03 | 0.0 |
| [risers-isolated](risers-isolated.json) | 2.28 / 1.99 | 1.88 / 1.75 | 2.70 / 1.15 | 0.63 / 0.38 | 0.05 / 0.04 | 0.05 |
| [art-replay](art-replay.json) | 3.14 / 3.30 | 1.90 / 1.72 | 3.05 / 3.05 | 0.44 / 0.55 | 0.05 / 0.05 | 0.0 |

The release comparison held the median at 0.90 ms while p95 grew from 3.14 to 3.30 ms. The median change across matching timestamps was zero. The whole-frame p95 changed direction between the pipe trials. The isolated run's static draw count stayed at 10 at p95, with 58,527 versus 59,166 vertices. The repeated control cameras varied too. There is no consistent pipe penalty in these runs. Each comparison preserved the visible and hidden actor masks and every sampled world colour across 4.32 million pixels. [Raw timing pairs](timings) include the intervening control cameras. This match tape does not exercise the optional butterfly view.

## Release checks

Only Rain Gardens changed revision, from `5427eea8` to `9ccde088`. All 24 worlds retained [cover](retained/cover.json), [both teams' routes](routes.json), [2,368 bot visits](nav.json), [286 directed walks and 196,788 frames](paths.json), [journal returns](departures.json), [lighting](lighting.json) and [static views](static.json). Ten opening suites compare 3,456 races. [The audio check](audio.json) starts with ambience and footsteps off and exercises player preferences. The updated [atlas](atlas.json) retains all 144 photographs. See the [release hashes](release.json) and [reproduction commands](../../../../context/TECHNICAL.md#sunshower-checks).
