# Tiller · gameplay checks

The [comparison](regression.json) covers the [Starboard](../../starboard/checks/README.md) and Tiller publications. The [exit timing study](../sweep/README.md) follows steering around the eastern loft. The checks here cover both teams and other routes that could respond to the same change.

## Timing controls

Each row matched the archived plans, trajectories, contacts and arrival times in both builds. The extended Frostwheel set includes the original 2,992 clock variations. They count once.

| Map and test | Visits | Movement updates |
|---|---:|---:|
| [Ink Junction](../../typebar/traces/README.md) at fixed and varying rates | 1,184 | 454,974 |
| Ink Junction with starting offsets | 444 | 107,322 |
| [Frostwheel](../../spoke/traces/README.md) standard routes | 4,736 | 2,696,848 |
| Frostwheel opposite starts, two headings and eight phases | 25,344 | 8,016,936 |
| Total | 31,708 | 11,276,080 |

On Spindle Quay the 16 seats reached both the market workshop and the eastern loft at 20, 30, 40, 50 and 60 Hz. All 160 fixed-rate visits arrived on one plan without wall contact. The 32 visits at 60 Hz matched their full route traces.

## Spindle Quay

Both teams used both ramps. The standing and crouching circuits covered 136 routes, 24 room entries and 360 height samples. All 224 door returns ended within 2 mm of spawn. Two patrols completed 70 legs. The normal 60 Hz checks reproduced 128 visits and 16 pursuits without contact. Each team reached the deck first in 64 of the 128 races.

All 256 direct spawn checks still blocked sight and fire. None of the 669,696 [shots at stationary starts](../../../../qa/starboard_checks.cs) dealt damage in either build. That result covers 128 directed pairs, four stance combinations and 109 sampled angles across the uniform, mixed and isolated rooms. In live play, both 90-second Classic samples and both Gun Game samples recorded bots using devices and hitting opponents. Their counts vary with scheduling.

Keyboard and touch reached Market ramp, Stitched sail and Quay landing. Returning from Coil Market restored the exact position on the loft. The guide resumed from the journal and survived hiding, reopening, reload and restart. Each screen size reproduced 61 visits in Pass the scan, 42 in Guide tug and 34 in Gull Hall. Sail patches and Crane sling restored their saved camera positions.

## All 24 worlds

| Scope | Result per publication |
|---|---|
| Access | 384 starting seats, 150 cover positions, 96 deck rays and 31 live rooms |
| Fixed bot movement | 2,368 arrivals over 1,963,292 updates with no wall contacts |
| Pursuits | All 384 arrived with the same six existing contacts |
| First encounters | 3,072 matching races across both teams |
| Moving sight | 276,480 positions, 2,211,840 decisions and 596,852 clear lines |
| Guides | 22 walks, 76 stops, 9,002 camera frames and 98 saved states |
| Other routes | 286 paths, 196,788 matching frames and 24 returns to the original view |
| Stations | 720 actor masks, 720 depth controls, 144 background frames and 48 colour frames per renderer |
| Rendering | 480 static views, 139,152 floor samples and 48 lighting headings |

Chrome started with footsteps and ambience off. Saved choices persisted. Footsteps alone, turning in place, mute, hiding the page and closing the waiting-room preview all passed.

Both servers returned identical layouts and map revisions. All 3,097 web files matched. Both binary hashes are recorded under `assemblies`.

## Repeat

From the repository root, run the [driver](../../../../qa/tiller_checks.py) with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded Starboard publication, the candidate and a fresh directory. The QA servers use ports 7256 and 7259 with separate databases and local mail.

```powershell
python -B game/qa/tiller_checks.py .local-check/starboard-live .local-check/tiller-live .local-check/tiller-repeat
```

The driver writes `verified/regression.json` under the scratch directory. For separate runs use `--stage before` then `--stage after`. The `native` suite builds the runner used by `local`. The `browser`, `shots` and `intervals` suites run independently. Use `--suite verify` after collecting both sets of results. Historical binary and pixel comparisons require the recorded Starboard build and browser.
