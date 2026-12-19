# Seedwake · Rime Ferry

The AI has locked the canal. A greenhouse crew has a ferry, a bow crane and two trays of seedlings. The sunflowers fit the frame with a single notch. The spruces need two. [Try the crane and compare the photographs](index.html) or [inspect the canal approaches](ramps.html). Both pages open locally after checkout.

In [Rime Ferry](http://127.0.0.1:5081/?world=stockholm), choose **Skip trailer → Explore world → Load ferry**. Trace the amber bars past the sluice and hand release. At the crane, try either tray first. If a frame is occupied or the notches differ, the sling holds the load and the first tray stays safe. **Unload** empties the frames. **Signal crew** turns the three lamps green. **See nursery** returns to the greenhouse. The crane and reply run only in Explore. Visit without an account, with sound off and without joining a match.

## The nursery and the player

The [new fittings](art/seedwake.json) keep the 1,811 existing faces of the three inspected models and add 295 faces with 752 triangles. Two early plant arrangements crossed moving silhouettes. The final samples sit under the buckle. The [28 pairs](index.html#art) use seven poses, two zooms and both WebGL and Canvas. All 84 feature checks and 72 still player masks passed. The [tray seals](fixtures/catkin.json) and [hand release](lever/rime.json) remain readable.

[Two visits](story/seedwake.json) cover 21 distinct steps each on a 1120 px keyboard viewport and at 320 px with emulated touch. They include both loading orders, both retry paths, replay, reduced motion, manual zoom and return. [Four render checks](trays/trays.json) cover lifting, settling, rejected loads and the three lamps. The [original station walk](walk/walk.json) and the two ferry panels still work.

[23,904 moving comparisons](motion/seedwake-sight.json) include 48 native walks. Of these comparisons, 1,554 were outside the frame, 9,089 covered, 7,438 clear and 5,823 partial. No body mask changed or actor disappeared. The scenery behind players changed colour contrast in 30 cases. One sample on the southern quay went from 3,941 to 3,940 distinguishable pixels with the same outline. [View the runners](index.html#sight).

## Why the water stops a shot

The original channel is 9 m wide and 25.1 m long. Its visible surface rises 0.10 m. The server treats its footprint as solid for centre sight and pulses. In [Cyan 7 against Amber 8](ramps.html#78), the first runner arrives at tick 187. At tick 320 the opposing bodies are mostly visible on both screens, yet a centre pulse still stops. The line opens at 321 and the other runner arrives at 405. Holding Cyan at entry delays the opening until 322. All times use 60 ticks per second.

The [height experiment](ramps.html#channel) uses the surface height only for test rays. It keeps movement fixed. Of 40,372 paired ticks, the channel alone blocks 27,227 while both players move and 27,317 when the early runner waits. The experiment would expose 110 starting lines immediately and bring first contact forward by 83–322 ticks across all 128 assignments. The released game retains its original rules. Next test a visible AI boundary cue on both long banks and at the southern corners.

## Routes and cover

* [Bellcord and Seedwake](comparison.json) agree across 32 paths and 12,526 positions. Each team arrives first on 64 assignments. First sight falls after first entry in 26 cases. Stopping the earlier runner changes 22 sight times by one to three ticks.
* [Four hand releases and both 38-leg patrols](after-rime-returns.json) match the [previous routes](before-rime-returns.json). The [moving sight comparison](sight.json) preserved all 92,160 samples. In [four local rooms](rime-rooms.json), 12 bots each travelled at least 19.643 m and used a device. Across 748 snapshots the test observed ten hits between bots and 44 on the stationary host.
* Across [24 worlds](index.html#worlds), the suites repeat 3,456 races covering [3,072 distinct assignments](first-arrivals.json). All entries, contact times and routes agree with Bellcord. The [two crossing approaches](crossings.json) retain cover. The other 23 maps keep their original revisions.
* [286 camera paths](paths.json) retained 196,788 frames. A separate [walk comparison](walks.json) found 8,338 matching frames across 20 routes with 68 stops. Both [desktop](tour-1120.json) and [small viewport](tour-320.json) checks returned from 72 detours each. The ten earlier stories ran on the preceding candidate. Its uncompressed browser files match the final build byte for byte except the Rime Ferry scenery module. [Audio](audio.json) starts with ambience and steps off, restores saved choices and silences the waiting scene after Explore closes.

## Cost and limits

The [fixed camera totals](views.json) for Rime Ferry stayed at 534 draws. Submitted ranges rose from 957 to 958 and vertices from 1,260,663 to 1,285,815. The remaining 23 maps matched. The table shows median and 95th percentile milliseconds for 288 samples per build per run at 800 × 450 on High, including a WebGL finish and readback.

| Inspection order | Bellcord median | Bellcord p95 | Seedwake median | Seedwake p95 |
|---|---:|---:|---:|---:|
| [First](inspection-first.json) | 5.6 | 13.9 | 5.4 | 14.6 |
| [Repeat](inspection-quiet.json) | 5.9 | 8.4 | 5.9 | 8.4 |
| [Reverse](inspection-reverse.json) | 5.85 | 8.6 | 6.0 | 8.8 |

The [paired replay](performance.json) compares individual draw calls and multi-draw within Seedwake. The initial evenly spaced samples missed exposed actors. The [Boom recording](../boom/stockholm.json.gz) includes both screened and visible players at frames 93, 96 and 99. Those frames supplement the evenly spaced samples for each quality level. The fixed poses retain identical pixels, cameras and frustum candidate counts. Timings vary on a shared desktop. Physical phones and internet play remain untested.

[Reproduction commands](../../../../context/TECHNICAL.md#seedwake-checks) · [Project handoff](../../../../context/START-HERE.md) · [Next work](../../../../tasks/engineering/city-exploration.md#next-in-line)
