# Runout · gameplay checks

The [paired report](regression.json) compares [Tiller](../../tiller/checks/README.md) with Runout. The [Frostwheel timing study](../sweep/README.md) follows Amber 2 under uneven step times. This suite also tests the last approach to the eastern loft at Spindle Quay and the deck at Ink Junction.

## Arrival times outside Frostwheel

| Route | Visits | Earlier | Same time | Later |
|---|---:|---:|---:|---:|
| [Spindle Quay eastern loft](../../tiller/traces/clocks.json) | 25,600 | 688 | 24,912 | 0 |
| [Ink Junction deck](../../typebar/traces/README.md) | 1,184 | 16 | 1,168 | 0 |
| Ink Junction starting offsets | 444 | 0 | 444 | 0 |

The eastern loft replay varied the second interval from 1 to 100 ms for 16 seats, eight starting phases and two headings. **688 arrivals were 192–290 ms earlier.** Another 368 records changed only in the final distance to the destination. The other 24,544 records matched in every field. Cyan seats 1, 3, 5, 6 and 7 accounted for all changes. Plans, longest pauses, footing and wall contacts stayed unchanged. Cyan 5 still arrived at 21,184 ms with the second interval at 100 ms, phase zero and a travelling heading.

At Ink Junction, only Cyan 6 changed. All eight phases and both headings on the fourth clock reached the deck four updates earlier, saving 212 ms. The first travelling run finished in 11,695 ms, down from 11,907 ms. The route plan held and the final distance fell from about 58 to 48 mm. All 444 offset tests matched. The 74 tangent approaches still cleared the wall by at least 6.76 mm.

The original Typebar checker expects identical arrival times. This driver reuses its game visitor and checks the sixteen Cyan 6 records separately. It pins the full output digest and requires the original plans, contacts and footing. The time and final distance columns reflect the native simulation.

## Frostwheel

All 112 fixed visits and 16 pursuits matched at 60 Hz without a wall contact. First entries in the 128 races stayed at 62 for Cyan and 66 for Amber. All 92,160 directional sight decisions matched, including 7,300 clear samples.

The standing and crouching circuits from both teams covered 112 player routes, 20 rooms, 16 platform crossings and eight sight checks. Two patrols completed 22 legs. The street and workshop trials reproduced 12,212 frames across 24 trips in both directions.

The keyboard and touch guide reached Market aisle, Workshop lane, Repair stand and Delivery yard. Resume, journal return, reload and restart passed. Both screen sizes reproduced the 60 visits in Find the medics, including the clue orders, retries and zoom.

## Spindle Quay

All 16 seats reached both lofts at 20, 30, 40, 50 and 60 Hz, completing 160 visits without contact. Both teams used both workshop ramps. All 224 door returns ended within 2 mm of spawn. The Harbour walk, three guided stories, two postcard views and their return paths passed on keyboard and touch.

None of the 669,696 [shots at stationary starts](../../../../qa/starboard_checks.cs) dealt damage on either build. The test covers 128 directed pairs, four stance combinations and 109 sampled angles across uniform, mixed and isolated rooms.

At both Frostwheel and Spindle Quay, Classic and Gun Game each ran twice per build for 90 seconds per room. Every room recorded bots using devices and hitting one another. Counts vary with scheduling.

## All 24 worlds

| Scope | Result per build |
|---|---|
| Access | 384 starting seats, 150 cover positions, 96 deck rays and 31 live rooms |
| Fixed bot movement | 2,368 arrivals over 1,963,292 updates without wall contact |
| Pursuits | All 384 arrived with the same six existing contacts |
| First encounters | 3,072 matching race outcomes |
| Moving sight | 276,480 positions and 2,211,840 decisions, 596,852 clear |
| Guides | 22 walks, 76 stops, 9,002 camera frames and 98 saved states |
| Other routes | 286 paths, 196,788 matching frames and 24 story returns |
| Stations | 720 actor masks, 720 depth controls, 144 background frames and 48 colour frames per renderer |
| Rendering | 480 static views, 139,152 floor samples and 48 lighting headings |

Chrome started with ambience and footsteps off and restored saved preferences. Footsteps alone, turning in place, mute, hiding the tab and closing the waiting-room preview passed.

Both servers returned identical layouts and map revisions. All 3,097 web files matched. The report records both binary hashes under `assemblies`.

## Repeat

From the repository root run the [driver](../../../../qa/runout_checks.py) with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded Tiller publication, the candidate and a fresh directory. The tests use ports 7256 through 7259, separate databases and local mail.

```powershell
python -B game/qa/runout_checks.py .local-check/tiller-live .local-check/runout-live .local-check/runout-repeat
```

The report goes to `verified/regression.json` in the scratch folder. For separate runs use `--stage before`, then `--stage after`. The `native` suite builds the visitor for `local` and `market`. The `browser`, `shots` and `intervals` suites run independently. Use `--suite verify` after collecting both sets of results. Historical comparisons require the recorded Tiller build and browser.
