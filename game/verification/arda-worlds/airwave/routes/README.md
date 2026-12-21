# Airwave · The north drying rack

The [comparison](comparison.json) records Cinder Library on Nightpost and Airwave. It includes two separate measurements of each rival. The first checks where the model survives the scene's depth test. The second checks where removing the rival changes the displayed colour. A print edge can affect either measurement.

## Reaching and passing the rack

All eight Cyan and all eight Amber seats followed the server's navigation routes to the north side, around to the south and back to the north. The 48 legs took 21,145 steps at 60 Hz with no wall contacts. Every final position was within 146 mm of the requested point. The controls used one route at a time.

C1 and A2 then walked along both faces in opposite directions, standing and crouched. The observer on each side followed the rival with the camera. All 628 steps kept clear torso sight in both directions and the nearest 450 mm player radius cleared the rack by 18.74 mm. The visible rack fits the same 3.50 × 0.36 × 2.20 m cover volume, centred at x 4.1, z 26.6 m.

## Shots and cover gaps

The [room test](../../../../qa/airwave_routes.cs) walks the two players to their test positions from spawn. The other 14 seats remain occupied. Each player fires at the other in all four stance combinations. Three sets of shots test the centres of both sheets and the space between them. The other lines pass each of the four box edges at signed offsets of 4, 40 and 180 mm.

Both builds give 96 direct hits and 120 stops. The [triangle test](../../../../qa/airwave_routes.mjs) traces each shot to its entry into the target cylinder. All 96 successful lines clear the model. The two prints and posts intercept 48 of the blocked lines. The other **72 blocked shots** pass through a visible opening in the artwork on both builds. Eight cross the seam and 64 skim the edges. These gaps belong to the existing solid cover box. On three stopped centre lines from A2 the first visible material changes to ink or gold and the surface moves 2.39–3.36 mm closer. The server stops those shots at exactly the earlier distance.

## What stays visible

Each renderer repeats 216 aimed views, 208 passing views and 88 shelf controls with equipment, then with held items hidden. The passing views sample the 13 nearest simulation positions across the printed sheet on each of the eight traversals. Each position is rendered twice, once at the current feet with the displayed stride and once with the published 20 Hz interpolation.

WebGL records the pixel index and target alpha in its depth-tested mask. A change to alpha can change the mask hash without changing the covered area. Canvas records which pixels gain depth when the rival is present. Both count pixels within the mask where adding the rival changes RGB. WebGL also measures the size of those colour changes. The original and revised renderers use Chrome on a desktop. A physical phone remains untested.

All 424 local views retain visible rival pixels in every pass. Only 19 of the 216 rack poses change coverage in each pass, all along the north edge. Seven are open shots and twelve are blocked. Across the 4,096 pairs, 152 mask hashes change, including 114 changes in covered pixel count. Another 516 readings change only in colour. All 208 passing views retain matching coverage in every pass.

| Renderer | Changed coverage counts per 512 poses | Colour-only changes, equipped | Colour-only changes, item hidden |
| --- | ---: | ---: | ---: |
| WebGL 800 × 450 | 18 | 82 | 80 |
| WebGL 360 × 204 | 14 | 85 | 82 |
| WebGL 360 × 204 with smoothing | 7 | 95 | 92 |
| Canvas 640 × 360 | 18 | 0 | 0 |

The largest proportional loss in visible area on an open line was 0.372%. Standing C1 firing towards crouched A2, 40 mm outside the north edge, saw 1,339 target pixels in narrow WebGL, down from 1,344. On a blocked line, A2 standing across from crouched C1, 40 mm inside the same edge, lost 58 of 2,641 target pixels in Canvas (2.196%). During the walk the largest drop in contrasting pixels was 0.115%, with smoothing enabled and the held item hidden.

In the comparison, `changedFootprints` counts changes in the depth-tested mask. `changedPixelCounts` counts changes in its area. `colourOnly` counts changed readings with an unchanged mask. Each group gives the lowest retained coverage in `coverageWorst` and the lowest retained count of contrasting pixels in `worst`.

## Shelf 19 control

The [earlier A7 versus C5 investigation](../../moonwake/cinder/README.md) remains relevant. Both publications repeat 636 stationary trials with 540 hits and 368 moving trials with 36 hits. We check all 36 damaging poses and eight adjacent misses at both current and displayed positions. At aim 14, C5 takes damage on ticks 11 and 12 in every stance pairing. Tick 10 stops at shelf 19 and tick 13 at wall 4. At the time of each hit the displayed target trails by 150 mm.

| Aim 14, hits showing body colour out of eight | Current | Displayed |
| --- | --- | --- |
| WebGL 800 × 450 | 8 | 0 |
| WebGL 360 × 204 | 6 | 0 |
| WebGL 360 × 204 with smoothing | 6 | 0 |
| Canvas 640 × 360 | 8 | 0 |

All shelf readings match across builds. The independent opening sweep accepts 129,056 shots per build, with 760 intended hits and no interceptions.

## Reproduce

From the repository root, with Python, Playwright and Pillow installed, run the offline verifier.

```
python -B game/qa/airwave_routes.py verify
```

A fresh recording also needs the .NET 10 SDK, Node and Chrome. Serve the matching published builds, then run [the driver](../../../../qa/airwave_routes.py).

```
python -B game/qa/airwave_routes.py capture --before .local-check/nightpost-live --after .local-check/airwave-live --baseline-url http://127.0.0.1:5081 --candidate-url http://127.0.0.1:7262
```

The two native archives retain the rack endpoints and route hashes, all close steps, shot outcomes, triangle distances and shelf inputs. The before actor archives hold the full readings. The after files store changed rows and both complete digests. The verifier reconstructs every reading, checks the opening sweep, matches historical shelf controls and recomputes the summary.
