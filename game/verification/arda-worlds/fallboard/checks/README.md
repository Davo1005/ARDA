# Fallboard · gameplay checks

The [paired results](regression.json) compare the published [Windlass server](../../windlass/checks/README.md) with Fallboard. The separate [Frostwheel timing study](../traces/comparison.json) covers Amber 2’s approach to the ledge. These checks cover ordinary play at Frostwheel, the earlier fix at Spindle Quay and gameplay across all 24 worlds.

## Frostwheel

All 112 fixed visits and 16 pursuits matched at 60 Hz with no wall contact. First entries stayed at 62 for Cyan and 66 for Amber. The moving targets followed the same paths. Of 92,160 sight decisions, the same 7,300 were clear.

Standing and crouching circuits from both teams covered 112 player routes, 20 room entries, 16 deck crossings and eight sight lines. Both patrols completed all 11 legs. The street and workshop tests reproduced 12,212 frames across 24 journeys.

The keyboard and touch guides reached Market aisle, Workshop lane, Repair stand and Delivery yard. Resume, return from the journal, reload and restart passed. Find the medics retained both clue orders, retries and manual zoom.

## Spindle Quay

Both servers replayed the [Windlass clocks](../../windlass/sweep/README.md). After checking both assembly hashes and the map revision, the driver substituted the Windlass assembly hash for the comparison. Each complete set of observations matched the archive, including plans, contact times and final distances.

| Test | Matching records | Wall contacts per build |
|---|---:|---:|
| Eastern loft with the second update lasting 1–100 ms | 25,600 | 0 |
| Cyan 5 with a single update replaced near the turn | 8,640 | 20 |
| Uneven steps at both lofts | 2,048 | 0 |
| Further variations near the ledge | 3,456 | 0 |

All visits finished. The same 20 Cyan 5 probes touched a wall on both builds. All 16 regular 60 Hz traces also matched. All seats reached both lofts at 20, 30, 40, 50 and 60 Hz in 160 fixed visits. Both teams used both workshop ramps and all 224 door returns ended within 2 mm of spawn.

None of the 669,696 [shots at stationary starts](../../../../qa/starboard_checks.cs) dealt damage on either build. The test sampled 128 directions, four stance combinations and 109 aim points in uniform, mixed and isolated rooms. Bystanders stood at their original seats. The harbour walk, three stories, two postcard views and their return paths passed with keyboard and touch.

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

Run the [driver](../../../../qa/fallboard_checks.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded Windlass publication, the candidate and a fresh directory. The driver uses ports 7280–7283 and separate local databases.

```powershell
python -B game/qa/fallboard_checks.py .local-check/windlass-live .local-check/fallboard-live .local-check/fallboard-repeat
```

For separate passes run `--stage before` and then `--stage after`. Finish each stage’s `native` suite before `local` and `market` when collecting suites separately. Use `--suite verify` after collecting both sets. It writes `verified/regression.json` in the scratch directory. Exact comparisons need the original Windlass assembly and the recorded browser.
