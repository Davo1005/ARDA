# Imprint paired regression

[Measurements](regression.json) compare Clasp with Imprint on ports 5081 and 7002. The tests loaded each build's server assembly for native checks. The renderer, map manifest, layout and 144 atlas image hashes matched. Ink Junction was the only sector with a new revision.

## Shared movement

* Both teams kept eight starts on all 24 maps. The 150 cover positions, both ramp approaches and ground bypasses passed. The navigation suite found alternate lanes and reachable cover in every world, forced a stalled route to replan, and checked 96 deck rays and 22 cover and shot controls.
* All 2,368 visits finished. Target, tick, plan count and final offset matched the baseline for every visit. All 3,072 races preserved approach times, contacts and results across both assignments. The report records per-map summaries and hashes of the seat matrices.
* Each build ran 31 live rooms across five modes, including the 16-player Rosevault room and three objective duels. Every bot moved more than a metre, the zone tests saw occupied zones, relay tests saw carriers and all three objective duels scored. Device use and score vary with live room decisions.
* Four additional 90-second rooms per map and build exercised Coalclay and Ink Junction. Every room recorded bot-to-bot hits. There were 9 then 11 such hits on Coalclay and 50 then 43 on Ink Junction. Live scores vary with the bots’ choices.
* Coalclay retained 59,987 position samples, 512 route and sight choices, 32 approaches, ten steering tests and 12 production trips. The existing scripted control needed one replan on both builds, and a 6 mm test offset cleared it on both. The separate ping test checks recovery at the van.

## Book walk corner

On the previous release the original keyboard driver stopped outside the kitchen on the way to Tram Lane Book Exchange. After resuming at the workroom it can turn south just before clearing the end rail. We reproduced this on both builds with the released camera in [a fixed-step test](../../../../qa/imprint_checks_turn.mjs).

In [melbourne-book-walk.js](../../../../work/full-game/PrismYard.Server/wwwroot/melbourne-book-walk.js) the second waypoint of the second stop is x −13.55, z 20.2. The guide advances within 0.55 m. The east side of rail 36, `binder-deck-end`, lies at x −14.44. The 0.45 m player clearance puts the limit at x −13.99. The camera at x −14.045 stopped at z 18.95.

At each of 30 and 60 Hz, 10 of 55 starting positions at 1 cm intervals jammed, from x −14.09 through −14.00. Finishing the eastward step before turning allowed all 55 to pass. A simulated 15 cm eastward offset for the waypoint, x −13.40 with the same clue, also cleared all 55 in the shifted range. This is a proposed adjustment and the original waypoint ships in Imprint.

The [browser test](../../../../qa/imprint_checks_walk.py) used the existing driver and added a side step when the clue said to turn early. All three stops, resume, replay and reload passed with keyboard and touch emulation. The saved results include the resulting feet positions.

## Ink Junction and visibility

Both editions kept 17,468 signed Ink Junction positions through the first and second deck arrivals. The two patrols finished all 20 legs with no contacts or replans. The four team and stance return trips covered both deck sides and the ground bypass.

Across 128 mark assignments the opening windows matched. Cyan 5 and Amber 7 fired in both directions through tick 60. In the duel and again with 14 other seats occupied, 236 of 244 shots hit the intended target and eight missed. The 115,976 stationary shots per build produced identical results. Each uniform model test recorded 1,032 intended hits and no interceptions. The Amber 6 to Cyan 6 mixed-model controls and isolated duel stayed blocked.

Each map retained its 92,160 movement and sight samples. Coalclay had 4,012 open lines and Ink Junction 17,768. At 360 × 204 with smoothing enabled, the 25 occupied Ink Junction aim controls retained visible pixels at all three detail levels. Coalclay kept all 720 gate masks.

The 24 worlds preserved 144 station views and 720 actor masks. WebGL and Canvas each matched 48 colour frames against the same renderer. The environment controls compared 480 static frames and 139,152 floor readings.

## Guided walks and audio

The 22 walks retained 76 stops and 9,002 sampled camera frames. The 286 directed paths kept 196,788 matching frames. All 24 stories restored the original camera. On air and Delivery lane passed the scenic, direct outpost and tour exits on keyboard and emulated touch. Background audio and footsteps began muted. The tests checked saved settings, independent steps, turning sound off, hiding the page and returning to the waiting room. Phone tests used Chrome emulation.

## Reproduce

Serve the Clasp and Imprint packages locally on separate ports with isolated storage. Use the .NET 10 SDK, PowerShell, Node, Chrome and Python with Playwright, Pillow and NumPy. Run [the suite](../../../../qa/imprint_checks.ps1) from the repository root.

```powershell
./game/qa/imprint_checks.ps1 -Before .local-check/clasp-release -After .local-check/imprint-press -Old http://127.0.0.1:5081 -New http://127.0.0.1:7002
```

With both packages and the resulting scratch files, the [validator](../../../../qa/imprint_checks.py) can repeat the comparisons offline.

```powershell
$w = '.local-check/imprint-checks'
python -B -X utf8 game/qa/imprint_checks.py $w .local-check/clasp-release .local-check/imprint-press "$w/verified"
```
