# Clasp gameplay regression

[Paired checks](regression.json) compare Sunplume with Clasp. Only Coalclay changed revision. We tested the game on port 6993 and the updated atlas on 6994. The release package replaces two photographs, 15-crew-now and 15-front-now. The validator checks the map revision, layouts, renderer and server binary.

## Van at the bend

The van points toward decreasing Z. Its nose meets the south edge of block 47 at z −24.75. We reused the [Rekindle route samples](../../rekindle/inputs/after-cover.json.gz) for 16 east and west approaches including both directions and all standing and crouching combinations. The 60 Hz movement test takes a frame at the start and every 20 cm thereafter. The rival stands or crouches facing the lane and each return swaps the teams. We repeated the 448 frames in Chrome with WebGL at 360 pixels with smoothing off and on, and at 800 pixels with smoothing off.

* Each pass changed 55 actor masks. Of these, 18 were views in which the pulse reached the target. All 164 hits kept visible body pixels. One crouched target retained the same pixel count at 800 pixels despite a changed mask. In 17 already blocked views the van now hides the last visible part of an actor. The report lists the route, tick, pulse result and before and after counts for each difference.
* For finer tests we used the [132 edge placements](../routes/van.json.gz) and the [eight approach probes](../routes/probes.json.gz) at indices 0–3 and 20–23, facing the players toward each other with slot 19. Both 360-pixel runs retained all 40 reachable targets, with a minimum of 872 body pixels without smoothing and 1,104 with it. The eight approach controls stayed partly visible. Of 140 masks, 110 changed and 18 previously visible actors disappeared at blocked probes. Seeing part of an actor does not guarantee a shot to the centre.
* The 720 gate sign masks matched. Of 92,160 moving sight tests, 4,012 stayed clear. The 32 automatic approaches, 10 steering tests, 512 first-sight races and 59,987 recorded positions matched. A known scripted waypoint still causes one replan. A 6 mm shift removed it on both builds and all 12 production trips passed.
* Four live 90-second rooms per build registered bot-to-bot hits across both game modes. Scores and hit counts vary. At 320 and 1120 pixels the original kiln kept 27 checks each. WebGL and Canvas produced the same 16 cold and lit images at two zoom levels.

## Shared checks

All 384 team starts, 150 cover positions, ramp and ground access, 2,368 visits and 3,072 opening races passed across 24 worlds. The 22 guided walks kept 76 stops and 9,002 frames. The 286 directed routes retained 196,788 frames. All 24 exits restored the original camera. Atlas controls opened all 72 stations at both widths.

Only the two Mended jar views changed among 144 station frames. The 720 actor masks matched. Each renderer retained its 48 colour frames. The Rosevault lane retained 360 masks and six bird runs completed with six postcards. We also checked 480 static frames, 139,152 floor samples and 48 lighting headings.

Background sound and footsteps were muted at startup. Saved choices, independent steps, mute, hidden-page cutoff and waiting-room silence after Explore passed.

## Desktop performance

The [six-camera inspection](inspection.json) alternated builds at 1× and 2×. Across 288 samples per build, the median changed from 4.50 to 4.45 ms and the 95th percentile from 8.1 to 8.2 ms.

The [replay](replay.json) used the [143-frame tape](../../sunplume/checks/gyumri.json.gz) from [Rekindle](../../rekindle/performance.json) with one host and 15 bots. Chrome rendered at 800 × 450 on High. Each of three rounds alternated build order in blocks of 12. Across the 131 timestamps after warm-up, median time stayed at 1.0 ms and p95 changed from 1.85 to 2.05 ms. The median paired change was zero. Individual round p95 ranged from 2.05 to 3.0 ms before and 2.05 to 3.6 ms after. A separate instrumented pass gave static GPU medians of 1.57 and 1.65 ms.

All 143 frames admitted the same actor IDs. At 12 sampled times the 4,320,000 pixels agreed exactly, with matching actor masks both with and without depth. These sampled times did not expose the changed van views. The dedicated corner tests above did.

These are desktop CPU wall times through WebGL completion. The inspection also reads one pixel. Scheduling noise affects small differences. The narrow views use browser emulation. Physical handset latency and display scanout remain unmeasured.

## Reproduce

Run separate local servers for both published builds. Use PowerShell, the .NET 10 SDK, Node, Python with Playwright, Pillow and NumPy, and Chrome. From the repository root, first produce the native van placements, then run [the paired checks](../../../../qa/clasp_checks.ps1) with the GPU idle for the final timings.

```powershell
$before = '.local-check/sunplume-kiln'
$after = '.local-check/clasp-release'
$nav = '.local-check/clasp-nav'
python -B game/qa/clasp_nav.py before $before $nav
python -B game/qa/clasp_nav.py after $after $nav
./game/qa/clasp_checks.ps1 -Before $before -After $after -Native $nav -Old http://127.0.0.1:5081 -New http://127.0.0.1:6994
```

With both packages present, the [validator](../../../../qa/clasp_checks.py) can recheck saved results offline.

```powershell
$work = '.local-check/clasp-checks'
python -B -X utf8 game/qa/clasp_checks.py verify $work $before $after "$work/verified"
```
