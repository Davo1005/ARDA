# Rosevault opening, movement and cover

The Raincurl and Amberfold publications use the same cover and routes. The only changes in the Rosevault map are 36 mm east for Amber 3 and 38 mm east for Amber 7. Both remain at their original Z and yaw. The old standing locations remain clear.

## Occupied room and moving teammate

A fresh native room fires once per fixture at each of 31 ticks. Cyan 1 steps left or right while Cyan 5 aims at Amber 7. Standing and crouched poses of the shooter and aim target vary independently. The 16-player room previously registered 248 hits on standing Amber 3. Holding Cyan 1 still and removing Cyan 1 each yielded another 248. Removing Amber 3 and leaving just the duel yielded none. Among 160 static controls, eight hit Amber 3 and twelve offset shots hit Cyan 1. **All 1,400 pulses were accepted in each build. The new build registered zero hits in this fixture.** This is a subset of possible aims and does not establish immunity after movement.

The older Lastpost moving frames match Raincurl. Amberfold uses the same 60 Hz movement, 20 Hz observations and published RivalMotion for ideal, two-tick late and omitted Cyan 1 updates. The physical and displayed Cyan 1 traces match. The occupied step is fired once per tick and stance. The delivery variants only change presentation.

[Before](before.webp) and [after](after.webp) show the rightward step from Cyan 5, both standing, ideal update, tick 12. The images use the natural 800 × 450 view. Pixel counts come directly from the renderer before WebP encoding. The Lastpost probe compares body alpha under scene depth and the natural colour difference when suppressing only Amber 3's body. Each viewport and build has 744 timestamped cases with 432 distinct render inputs.

| WebGL surface | Visible cases, both builds | Hidden cases, both builds | Tick 12 colour pixels in the example |
|---|---:|---:|---:|
| 800 × 450, smoothing off | 478 | 266 | 46 → 32 |
| 360 × 204, smoothing on | 478 | 266 | 26 → 19 |

All visible and hidden classifications match at each recorded tick. The visible area falls, including a compact sample with just one colour pixel. The counts cannot establish how easily a person recognises the target. No occupied centre shot now hits Amber 3, even when visible. The measurements cover deterministic local WebGL playback, without network jitter.

## Grounded cover and timing tradeoff

The [Bobbin clearance proof](../../bobbin/after-grounded-shielding.json) still applies to Raincurl. From Cyan 1 to the first Amber 3 body contact the whole original centre line lies inside the protected 450 mm half-width of the exchange walk. Its last point has 13.507 mm of lateral margin. The rear portion from Cyan 5 also crosses protected start clearances and its recorded deck track. A grounded obstacle intercepting both rays would necessarily intrude on protected movement. The server's physical cover has no suspended underside. Using a walk surface to evade lateral player clearance would leave a body overlap.

A private native trial extended the west side of the existing 1.85 m panel, keeping its east edge fixed. Up to 2 mm retains the walk but leaves all eight stance shots. A 25 or 30 mm extension stops only Cyan 5 and closes the walk. A 31 mm extension stops both shooters but prevents occupancy at the exchange centre. None of these trials changed a publication.

With unchanged cover, moving Amber 7 east by 36 mm leaves a 0.154 mm intersection at the far corner for Cyan 1. The selected 38 mm gives 1.841 mm. The extra margin costs one more simulation tick. Both marks gave the same entry ticks. A private scan tested 461 offset combinations for each seat and both marks on the original mesh. It varied east by 0–54 mm in 1 mm steps, with Z from −145 to +145 mm in 5 mm steps at seven east offsets. No tested Z adjustment improved on Z zero. The scan measures independent timings. Occupied-room safety requires separate checks.

| East offset in mm, A3 / A7 | A3 entry tick | A7 entry tick |
|---|---:|---:|
| 0 / 0 | 409 | 428 |
| 30 / 36 | 411 | 430 |
| 36 / 36 | 411 | 430 |
| **36 / 38** | **411** | **431** |
| 40 / 40 | 412 | 431 |

All 12,354 previous XZ samples passed the candidate occupancy check, including both earlier starts. The native deck racer reached both marks from all 16 seats. Twenty-eight tracks match exactly. The four changed tracks end within 1.1 × 10⁻¹⁴ m of the earlier positions. The two extra ticks for A3 and three for A7 correspond to 33.3 and 50 ms. At equal ticks a runner can trail by 217 or 325 mm. Each sampled position is within 36 or 38 mm of a sample on the other build's corresponding route when comparing in both directions without a time constraint.

The four team and stance circuits, eight signed station traversals, scenic views, first contacts, direct seat protections and both 53-turn patrols match Raincurl. The older Bobbin patrol timings already differed from Raincurl. All 416 door crossings have unchanged entry and opposite positions. The four A3/A7 stance circuits have changed cumulative tick counts. The maximum recorded return error for both doors and the 96 shelter trips remains 2 mm.

## Reproduction

From the project root use .NET 10, Node with Map.groupBy support, Python with Playwright and Chrome. Supply both published folders and matching local URLs. Use a new scratch folder. The first command compiles the existing fixtures against each publication's server, checks [approaches.json](approaches.json) and saves full native data outside the publications. The second replays those frames and writes fresh images and [visibility measurements](visibility.json) to scratch. Pixel totals can vary across renderers.

```powershell
python -B game/qa/amberfold_opening.py .local-check/raincurl-live .local-check/amberfold-live .local-check/opening-repeat
python -B game/qa/amberfold_opening_view.py .local-check/opening-repeat http://127.0.0.1:5081 http://127.0.0.1:7294
```
