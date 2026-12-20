# Punchmark · The last transfer

[Compare 80 pairs and inspect the bot’s first move](index.html) · [Play locally](http://127.0.0.1:5081/?world=melbourne) · [Continue on another computer](../../../../context/START-HERE.md)

[![Ink Junction’s courier ticket on the copper plate](views/after/west-step-s-1x.webp)](views/before/west-step-s-1x.webp)

## Read the punched wing

Choose **Skip trailer → Explore world → Book walk**. Visit the bookbinder, turn at the white feather and follow the track to the green tram. Look east from the last stop. The courier’s sunbird crosses the relay’s cancellation stripes. Find the four punched holes in the wing. Three stations beneath it connect a book and a tram.

For a complete view, take a step back at 1×. At the stop, standing at 2× shows the bird’s head and crouching shows the perforated stub. The [panel study](views/README.md) covers both faces and the surrounding street. Each design sits within the previous copper envelope.

Open [index.html](index.html) locally. **Համադրել** displays a split comparison. Drag the seam or use the arrow keys. The first eight angles support the **Canvas** switch. **Կքանիստ** changes stance. The chart compares three measured departures in Coalclay. The [gallery checks](viewer.json) exercised all 160 ticket and street photographs at desktop and narrow touch widths.

## How the pavement changed

[White](paint/after/white.webp) and [gold](paint/after/gold.webp) still identify the two turns. The original layers wrote depth over the pavement, cutting into some shoes. The renderer now orders the ink once at scene load. The 84 ground faces test against the opaque world and draw their colours without writing depth. The WebGL pass restores depth writes before equipment and actors. The software renderer keeps the stone’s depth when filling and caching the paint.

- [200 matched camera positions](paint/sweep.json) cover two directions, two postures and both zoom levels. The camera advances 10 cm per sample. The sweep compares each render to the same view with only ground paint removed. The strong colour area stayed between 98.4% and 103.1% of the previous version. The 200 individual draw comparisons and 102 repeated and cached views per build matched the corresponding lower-half images. The test isolates geometry from rain and overlays. It checks for disappearing patches and unstable stills at these poses.
- [All 621 altered WebGL masks](checks/README.md) returned to their original pre-paint values across 3,576 controls. Canvas restored the 2,209 lost actor samples. All 672 tram controls matched. Both teams retained access, cover, 2,368 bot visits, 3,072 opening races and 22 walks. Fresh background and footstep settings remained silent and saved choices survived.
- [Book walk](book.json) retained the previous 4,125 fixed-step trials. Players on both local ports completed the route, resumed it and restarted it. The [tour comparison](story.json) retained 66 poster and 136 press visits using Imprint as the historical reference. [Both local sessions](live.json) saved an exact Sunbird print.

## Coalclay

The [three measured starts](routes/README.md) each used 840 bytes for planning and zero additional bytes in the first steering call. Previously the combined cost ranged from 2,600 to 6,120 bytes. This is a per-operation allocation on the measured thread. Wall and floor queries preserve the existing ordered data. [Boundary probes](routes/comparison.json) match on every map. The room tests retain the corrected route around the van.

## Frame time

[WebGL timings](cost.json) include a synchronous readback at 800 × 450. Six cameras alternate releases in matched blocks of six frames. The sample combines standing 1× and crouched 2× views, with 576 frames per detail setting per release.

| Detail | Median before → after, ms | P95 before → after, ms | Median paired block difference, ms |
| --- | ---: | ---: | ---: |
| High | 6.5 → 6.3 | 9.0 → 9.3 | −0.10 |
| Balanced | 6.4 → 6.7 | 9.1 → 9.3 | +0.25 |
| Low | 4.8 → 4.8 | 7.2 → 7.1 | 0.00 |
| Combined | 5.9 → 5.9 | 8.7 → 9.0 | +0.05 |

The combined median was unchanged. The slower tail increased by 0.3 ms. Physical phone performance remains untested. The [shared renderer files](release.json) changed all 24 revision IDs. The 72 current [atlas](atlas.json) files matched byte for byte. Ink Junction is the only sector with new artwork in this release.

## Next visit · Frostwheel

The [four-stop walk](workshop/walks.json) passed in Chrome on keyboard and emulated touch. The bicycle reads clearly from the [entry](workshop/entry.webp) and [rear](workshop/rear.webp), but the [repair stop](workshop/turn.webp) faces the front wheel almost head-on. A wall illustration could show the medic’s spoke repair without moving the stand. Preserve the [tool bench](workshop/bench.webp) and improve the view into the [delivery yard](workshop/exit.webp). The [five cameras](workshop/workshop.json) are references for that future work.

[Reproduction steps](../../../../context/TECHNICAL.md#punchmark-checks) · [Queue](../../../../tasks/engineering/city-exploration.md#next-in-line)
