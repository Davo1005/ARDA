# Crestmail · Field radio at Listening Dish

The radio patch preserves all 192 hits, 240 stops and 6,656 rival masks. The room still blocks 54 shots whose centre lines pass through gaps in the visible case. Those gaps already exist in Stitchrail. [Recorded comparison](comparison.json)

## Occupied fire

C1 and A2 walk from spawn to opposite sides of block 3 while the other 14 players remain in their seats. Each pair of positions produces eight shots, alternating the shooter with all combinations of standing and crouching. We compare bot sight, torso reach, pulse distance, actual recipient and the first triangle hit in the dressed scene.

Six aim points cross the patch, borders, straps and dial. All 48 shots stop at the original box. Two standing shots through x 7.40637 m at y 1.21 m first meet the navy backing (`apNight`) 3.25 mm closer to the shooter. Every other first material and distance stays the same. The case bounds remain unchanged.

For each of four edges we also test 4, 10, 40, 80, 180 and 300 mm inside and outside the box. Both endpoints use a 2 mm walking tolerance. The closest line is 2.307 mm from an edge. Every successful shot clears the rendered case.

### Remaining gaps

Of the 240 shots the server stops, 186 intersect visible material. These 54 edge shots miss every triangle between the shooter and the front of the intended target. Counts include both directions.

| Edge | Stops without a visible barrier | Nominal distance inside cover |
| --- | ---: | --- |
| South (−Z) | 18 | 4 and 10 mm for all stances, 40 mm for both standing |
| North (+Z) | 18 | 4 and 10 mm for all stances, 40 mm for both standing |
| West (−X) | 6 | 4 mm for matching stances, 10 mm for both standing |
| East (+X) | 12 | 4 mm for matching stances, 10, 40, 80 and 180 mm for both standing |

These lines show a rival in every rendering pass. A useful next test would close the recesses on the broad faces and check all 192 hits again. The deepest discrepancy occurs along the east edge at standing torso height.

## Routes and visibility

All 16 seats independently approach, circle and return to the case. Their 48 navigation legs and 10,902 ticks match, with zero contacts. The eight close walks cover both teams, stances and faces. All 628 steps preserve server sight and a clear torso segment in the artwork. The minimum clearance beyond the player radius is 18.76 mm.

The [Parallax arrival suite](../../../../qa/ParallaxArrivals/run.py) repeats 32 tracks and 21,687 positions, 128 assignments, 128 door returns, four trips and 31 patrol legs per team. The [Sunletter controls](../../sunletter/after-parallax.json) still yield first sight on ticks 592 and 594 for the two moving C7/A4 assignments and 597 when A4 holds position.

At 25 stations per walk we render the rival at the current position and at the interpolated 20 Hz position. The 400 moving views and 432 shots each run with and without the held item. WebGL uses 800 × 450 and 360 × 204, with an additional smoothed 360 × 204 pass. Canvas uses 640 × 360. Chrome runs on a desktop in all four modes.

WebGL hashes covered pixels and alpha. Canvas hashes pixels where the target adds depth. A separate measure counts pixels within the mask where the actor changes the displayed colour. All 1,536 open projections show the rival, with at least 830 contrasting pixels. The 3,200 walk projections also keep the rival visible. The patch hides the rival in all 64 direct projections on both builds. Across the full sample, 696 readings differ only in colour. In 151 of them the contrasting area changes by −7 to +11 pixels, including four changes of one pixel on open shots.

## Reproduce

From the repository root with Python, Pillow and Playwright, run the offline verifier without a browser or server.

```
python -B game/qa/crestmail_routes.py verify
```

For a fresh recording use .NET 10, Node and Chrome. Serve the matching publications separately.

```
python -B game/qa/crestmail_routes.py before --publication .local-check/stitchrail-live --url http://127.0.0.1:5081
python -B game/qa/crestmail_routes.py after --publication .local-check/crestmail-live --url http://127.0.0.1:7266
python -B game/qa/crestmail_routes.py compare
```

The [driver](../../../../qa/crestmail_routes.py) adapts the [Airwave room](../../../../qa/airwave_routes.cs) and [triangle test](../../../../qa/airwave_routes.mjs) under scratch storage. The archive stores the unchanged room trace once, both geometry readings, both route summaries and the changed rows of each mask pass. The verifier restores each complete run, checks the digests and recomputes the comparison. In `coverage`, `case` and `gap` partition `blocked`. The eight `patch` shots are a subset of `case`.
