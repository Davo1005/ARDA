# Starboard · Spindle Quay gameplay

The [report](regression.json) compares [Filigree](../../filigree/checks/README.md) with the new market panel. It tests whether the workshop is still accessible and whether players can see or damage each other from the same positions. The [workshop test](../routes/README.md) follows the panel’s edge. The [camera test](../sight/comparison.json) measures how much of each player is visible there.

## Workshop routes

Both teams used both ramps to reach the 1.6 m floor. The four standing and crouched circuits covered 136 routes, 24 room entries and 360 height samples. Each of 16 starts and two stances passed through seven doors and returned, for 224 returns within 2 mm of spawn. Across the 40 short sight checks, 16 lines through openings stayed clear and 24 through cover stayed blocked. Two patrols completed all 70 bot legs.

Every starting seat reached both the western workshop and the eastern loft at 20, 30, 40, 50 and 60 Hz. All 160 visits used one plan and ended without wall contacts. The largest miss was 0.220 m. The 32 traces at 60 Hz matched the standard movement suite. The full Quay set had 128 visits and 16 pursuits without contact.

## Openings and encounters

Cyan and Amber each reached the deck first in 64 of 128 races. The moving sight test reproduced 15,936 clear directions out of 92,160. All 256 direct spawn checks blocked both sight and fire.

For each of 128 directed pairs the [shot check](../../../../qa/starboard_checks.cs) fired at 109 angles across four standing and crouching combinations. The room kept the actors at their starting positions. The mixed tests left the other 14 players standing, while the isolated test removed them before firing.

| Test | Shots per build | Damaging shots |
|---|---:|---:|
| All Wayfinders | 55,808 | 0 |
| All Fitters | 55,808 | 0 |
| Nine ordered model pairs | 502,272 | 0 |
| Isolated Wayfinder pairs | 55,808 | 0 |
| Total | 669,696 | 0 |

These counts apply to the sampled angles at spawn. In separate live play, Classic and Gun Game each ran twice per build for 90 seconds per room. Every room recorded bots using devices and hitting opponents. Counts vary with scheduling.

## Exploring the quay

Keyboard and touch reached Market ramp, Stitched sail and Quay landing. A journal detour to Coil Market restored the exact loft position. The guide resumed from its first stop and survived closing, reopening, reload and restart.

At 320 and 1120 pixels, each layout covered 61 visits in Pass the scan, 42 in Guide tug and 34 in Gull Hall. Sail patches and Crane sling returned to the saved camera after the postcard and route checks. The three story transcripts matched the [Tideguard record](../../tideguard/checks/README.md).

## All 24 worlds

| Check | Result per build |
|---|---|
| Access | 384 starts, 150 cover positions, 96 deck rays and 31 live rooms |
| Movement | 2,368 fixed visits over 1,963,292 updates without wall contact |
| Pursuits | All 384 arrived with the same six existing contacts |
| Openings | 3,072 matching race outcomes |
| Moving sight | 276,480 positions and 2,211,840 decisions, 596,852 clear |
| Guides | 22 walks, 76 stops, 9,002 camera frames and 98 saved states |
| Other routes | 286 paths, 196,788 matching frames and 24 story returns |
| Stations | 720 actor masks, 720 depth controls, 144 background frames and 48 colour frames per renderer |
| Scene checks | 480 static views, 139,152 floor samples and 48 lighting headings |

Chrome started with ambience and footsteps off. Saved settings persisted. Footsteps alone, turning in place, mute, hiding the tab and closing the waiting-room preview all passed.

## Publications

Only the Spindle Quay revision changed, from `8cc41466af44` to `11178f71309a`. Both servers returned identical layouts after excluding revision labels. Of the 3,097 client files, only `repair-loft.js` and its Brotli and gzip variants changed. All 144 [atlas images](../atlas.json) matched. The verifier also checked the served workshop script and the three current Quay photos against the two publications. The report stores both server hashes under `assemblies`.

## Repeat

Run the [driver](../../../../qa/starboard_checks.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the Filigree and Starboard publications and a fresh scratch directory. The verifier uses ports 7256 and 7259 with separate databases and local mail.

```powershell
python -B game/qa/starboard_checks.py .local-check/filigree-sealed .local-check/starboard-live .local-check/starboard-repeat
```

The report is written under `verified/regression.json` in the scratch folder. For split runs use `--stage before`, then `--stage after`. The `native` suite builds the runner for `local`. The `shots` and `browser` suites work independently. Use `--suite verify` to check completed captures and served responses. Historical comparisons require the recorded Filigree build and browser.
