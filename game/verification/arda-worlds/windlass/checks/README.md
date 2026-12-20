# Windlass · gameplay checks

The [report](regression.json) compares the [Eyelet release](../../eyelet/checks/README.md) with Windlass. The [eastern loft timing study](../traces/comparison.json) covers variable steps near Cyan 5’s approach. The tests below check the other maps, fixed approaches and player controls.

## Earlier steering improvements

Both publications reproduced the [Runout results](../../runout/checks/README.md). The checks compare the complete trial records, including plans, trajectory hashes, wall counters, arrival times and final positions. The 32 Frostwheel runs with the 100/56 clock occur in both Frostwheel sets.

| Route | Recorded visits | Movement updates |
|---|---:|---:|
| Ink Junction deck | 1,184 | 454,910 |
| Ink Junction offset starts | 444 | 107,322 |
| Frostwheel standard approaches | 4,736 | 2,696,752 |
| Frostwheel extended intervals | 25,344 | 8,014,902 |

On the fourth Ink Junction clock, Cyan 6 kept the 212 ms saving on all eight phases and both headings. On Frostwheel, Amber 2 with a heading that follows travel reached the opposite start in 10,993 ms at 94/60 and 11,169 ms at 99/54 from phase zero. Every Frostwheel arrival stayed inside the 75 mm final waypoint radius. The archive stores the maximum distance for each set.

## Spindle Quay

All 16 seats reached the eastern and western lofts on the first plan at 20, 30, 40, 50 and 60 Hz. None of the 160 visits touched a wall. The standard 60 Hz checks reproduced 128 visits and 16 pursuits without contact. Cyan and Amber each reached the deck first in 64 of the 128 races.

Both teams used the ramps and ground bypass. The standing and crouched circuits covered 136 routes, 24 room entries and 360 height samples. All 224 door returns finished within 2 mm of spawn. Two patrols completed 70 legs. Server visibility matched on 92,160 moving samples, including 15,936 clear lines.

All 2,310 [Eyelet mask checks](../../eyelet/checks/README.md) matched. The workshop passages used 736 poses per renderer setting. The climb added 17 views at normal zoom and 17 at 2×. The tests used WebGL with smoothing off and on, plus Canvas.

The Harbour walk reached Market ramp, Stitched sail and Quay landing by keyboard and touch. The journal returned the player to the same loft position after visiting Coil Market. Both layouts passed resume, reload, restart and the three guided stories. The postcard panels restored their saved views.

No damage was recorded for the 669,696 [shots at stationary starts](../../../../qa/starboard_checks.cs). This check covers four stance combinations, 128 directed pairs and 109 sampled angles across uniform, mixed and isolated rooms. In live play, both 90-second Classic samples and both Gun Game samples recorded bots using devices and hitting one another on each build. Counts vary with scheduling.

## All 24 worlds

| Check | Result per publication |
|---|---|
| Access | 384 starting seats, 150 cover positions, 96 deck rays and 31 live rooms |
| Fixed bot movement | 2,368 arrivals over 1,963,292 updates with no wall contacts |
| Pursuits | All 384 arrived with the same six existing contacts |
| First encounters | 3,072 matching races across both teams |
| Moving sight | 276,480 positions, 2,211,840 decisions and 596,852 clear lines |
| Guides | 22 walks, 76 stops, 9,002 camera frames and 98 saved states |
| Other routes | 286 paths, 196,788 matching frames and 24 story returns |
| Stations | 720 actor masks, 720 depth controls, 144 background frames and 48 colour frames per renderer |
| Rendering | 480 static views, 139,152 floor samples and 48 lighting headings |

Chrome started with ambience and footsteps off and restored saved preferences. Footsteps alone, turning in place, mute, hiding the tab and closing the waiting-room preview passed.

All 3,097 web files, 24 served layouts and map revisions matched. The report records both server hashes under `assemblies`.

## Repeat

Run the [driver](../../../../qa/windlass_checks.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded Eyelet build, candidate and a fresh scratch directory. The QA servers use ports 7270 through 7273, separate databases and local mail.

```powershell
python -B game/qa/windlass_checks.py .local-check/eyelet-live .local-check/windlass-live .local-check/windlass-repeat
```

The driver writes `verified/regression.json` under the scratch directory. For split runs use `--stage before` then `--stage after`. The `native` suite builds the runner used by `local`. Run `shots`, `intervals`, `browser` and `silhouettes` separately. Use `--suite verify` after collecting both sets of results. Historical comparisons require the recorded Eyelet build and browser.
