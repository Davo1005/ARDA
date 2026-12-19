# Kilnthread · Coalclay

Open the [comparison album](index.html) or the [route replay](step.html) from a local checkout. Both read the adjacent evidence files offline. The first twelve pairs show six Coalclay views at two zoom levels. The remaining 24 show the crossing approaches in each world with the corresponding opening times.

## Follow the potters

At **Mended jar**, the potters have joined the tail of a painted hoopoe with three copper staples. A gold repair cuts through the wing. At **Power diversion**, fragments of the same design sit in the machine jaws as a reel pulls the copper off the clay. Compare the [van](kilnthread-jars-2.png) and the [reel](kilnthread-display-2.png). Use **Drying yard** and **Cold kilns** for the other side of each stop. The artwork fits inside the existing props. Only the Coalclay map revision changed.

## Why the first arrivals differ

The [128 paired openings](index.html#27) still give Amber 78 first entries, Cyan 49 and one tie. Both marks and all eight seats per team are included. These are unopposed walking times. They cannot predict which team wins a fight.

The time difference below compares the average of the eighth and ninth arrivals per team, ranked by time to reach the flat deck. The same four walks supply both rows of the breakdown.

| Segment | Cyan 8B and 2B | Amber 2A and 8B | Cyan minus Amber |
|---|---:|---:|---:|
| Start to west ramp | 12.692 s | 11.692 s | +1.000 s |
| Climb | 0.750 s | 1.050 s | −0.300 s |
| Total | 13.442 s | 12.742 s | +0.700 s |

For these walks Cyan travels 4.682 m farther on average. The straight lines from spawn to deck entry account for 3.878 m and additional travel accounts for 0.805 m, rounded separately. At 6 m/s the extra distance costs 0.780 s. Differences in speed requests and turning give back 0.019 s and 0.061 s respectively. [All 32 walks](after-arrivals.json) used one plan each and entered by the west ramp. Replaying the same inputs on flat ground without obstacles gave identical horizontal positions. Test the east ramp with explicit waypoints before considering any layout change.

## Checks against Signalcord

- [Native comparison](comparison.json) matched all 25,213 position samples and 94 historical bend samples. The [return check](coalclay-return.json) covers 16 starts, four edge visits, four workshop returns and both 30-leg patrols. [Room observations](coalclay-rooms.json) include bot hits and device use.
- [Moving cover](coalclay-motion.json) matched silhouettes across 4,464 comparisons on 48 walks. Each display had 549 fully screened views out of 1,488. There were 114 changes to colour samples. In [two 360 px smoothed views](contrast.json) one faint edge pixel per view went from one unit of contrast to zero. Restoring the previous bank restored the contrast. No whole target disappeared. [Static views](kilnthread.json) kept all 72 body masks across the three quality settings. The [sight check](sight.json) found zero changes in 92,160 samples.
- [All 24 maps](crossings.json) retained [286 walks and 196,788 frames](paths.json). Across overlapping suites, 3,456 opening comparisons cover 3,072 distinct starts. All 72 detours returned at both [320 px](tour-320.json) and [1120 px](tour-1120.json). [Sound](audio.json) starts with background and footsteps silent and preserves the player's choices.
- [Fixed views](views.json) rose from 303 to 307 draws and from 1,049,964 to 1,064,748 submitted vertices. The [first timing run](inspection-times.json) recorded 4.4 ms median and 8.4 ms p95 for each build. The [repeat](inspection-quiet.json) measured 6.00 → 6.15 ms median and 8.8 → 9.1 ms p95. Each run used 288 frames per build in desktop Chrome at 800 × 450 High, including readback. The [draw batching check](performance.json) compares modes within Kilnthread. Small screens were emulated. Physical handset performance is still open.

[Reproduction steps](../../../../context/TECHNICAL.md#kilnthread-checks) · [Previous release](../signalcord/README.md)
