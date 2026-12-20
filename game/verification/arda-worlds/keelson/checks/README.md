# Keelson · gameplay checks

The [paired results](regression.json) compare [Fallboard](../../fallboard/checks/README.md) and Keelson across all 24 worlds. The [Spindle Quay timing test](../../../../qa/keelson_sweep.py) follows Cyan 5 through the eastern loft. Here we check ordinary play on both teams and repeat the earlier Frostwheel tests.

## Spindle Quay

From all 16 seats, bots reached both lofts at 20, 30, 40, 50 and 60 Hz. All 160 visits matched Fallboard. All 128 fixed routes and 16 pursuits also matched without wall contact. The teams retained 64 first entries apiece in the 128 opening races. The bot patrols completed 70 legs.

Standing and crouching players on both teams completed 136 routes and 24 room entries. Both workshop ramps remained accessible. All 224 door returns ended within 2 mm of spawn. The harbour walk, three stories, two postcard views and their return paths passed with keyboard and touch.

Of 92,160 moving sight decisions, the same 15,936 were clear. The [moving targets](../../eyelet/checks/README.md) matched in all 2,310 comparisons across two WebGL settings and the canvas renderer. Each mode includes 736 moving poses and 17 ramp views at normal and double zoom.

None of the 669,696 [shots at stationary starts](../../../../qa/starboard_checks.cs) dealt damage on either build. This test covers 128 directions, four stance combinations and 109 aim points in uniform, mixed and isolated rooms. Bystanders stood at their original seats.

## Frostwheel

Both servers replayed the [Fallboard clocks](../../fallboard/sweep/README.md). The driver checks each assembly and map revision separately, then compares every other field including the trajectory, turn and arrival records. The baseline also has to match the archived Fallboard digests.

| Test | Matching records | Updates per build | Wall contacts |
|---|---:|---:|---:|
| Five fixed rates and four irregular clocks | 4,736 | 2,696,728 | 0 |
| Repeating intervals for Cyan 2 and Amber 2 | 25,344 | 8,012,510 | 0 |
| Single update near the ledge exit or finish | 8,640 | 2,350,756 | 0 |

Amber 2 still enters the ledge at 3,661 ms, turns off at 6,180 ms and reaches Cyan spawn at **10,877 ms** on the 100/63 clock at phase five with the heading following movement.

All 112 fixed visits and 16 pursuits matched at 60 Hz with no wall contact. First entries stayed at 62 for Cyan and 66 for Amber. The moving targets followed the same paths. Of 92,160 sight decisions, the same 7,300 were clear.

Standing and crouching circuits from both teams covered 112 player routes, 20 room entries, 16 deck crossings and eight sight lines. Both patrols completed all 11 legs. The street and workshop tests reproduced 12,212 frames across 24 journeys.

The keyboard and touch guides reached Market aisle, Workshop lane, Repair stand and Delivery yard. Resume, return from the journal, reload and restart passed. Find the medics retained both clue orders, retries and manual zoom.

At both Frostwheel and Spindle Quay, Classic and Gun Game each ran twice per build for 90 seconds per room. Every room recorded bots using devices and hitting one another. Event counts vary with scheduling.

## All 24 worlds

| Scope | Result per build |
|---|---|
| Access | 384 starting seats, 150 cover positions, 96 deck rays and 31 active rooms |
| Fixed bot movement | 2,368 arrivals over 1,963,292 updates without wall contact |
| Pursuits | All 384 arrived with the same six existing contacts |
| Openings | 3,072 matching race outcomes |
| Moving sight | 276,480 positions and 2,211,840 decisions, 596,852 clear |
| Guides | 22 walks, 76 stops, 9,002 camera frames and 98 saved states |
| Other routes | 286 directed paths, 196,788 matching frames and 24 story returns |
| Stations | 720 actor masks, 720 depth controls, 144 background frames and 48 colour frames per renderer |
| Rendering | 480 static views, 139,152 floor samples and 48 lighting headings |

Chrome started with ambience and footsteps off. Saved settings survived a reload. Footsteps alone, turning in place, mute, hiding the tab and closing the waiting room preview all passed. Both servers returned identical map revisions and layouts. All 3,097 web files matched.

## Repeat

Run the [driver](../../../../qa/keelson_checks.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded Fallboard publication, the candidate and a fresh directory. The driver uses ports 7271–7272 and 7280–7283 and separate local databases.

```powershell
python -B game/qa/keelson_checks.py .local-check/fallboard-live .local-check/keelson-live .local-check/keelson-repeat
```

For separate passes run `--stage before` and then `--stage after`. Finish each stage’s `native` suite before `local` and `market` when collecting suites separately. Use `--suite verify` after collecting both sets. It writes `verified/regression.json` in the scratch directory. Exact comparisons need the original Fallboard assembly and the recorded browser.
