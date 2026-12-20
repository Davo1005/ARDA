# Imprint · leaving the van corner

With the same team pings, C2 clears the Coalclay van in both directions. In the original westbound case its first crossing of X −24.70 moves from tick **354 to 328**, 1.30 seconds sooner at 20 Hz. The bot finishes the route at tick 330. All 11 previously clean ping cases retain identical motion logs.

## Cause and correction

The southern approach settles at X −19.99997, Z −20.83134. This is 31.34 mm from the navigation centreline, inside the 75 mm arrival radius. The wall expands to Z −20.80 for the player’s radius. When a teammate marked the other side, the controller treated the first cell as reached and aimed directly at the thirteenth. C2 touched the corner at tick 311. Its progress timer cleared the route at tick 331.

The correction checks the straight run from the bot’s feet when a fresh plan starts within the first cell’s arrival radius. If that sweep is blocked, the bot takes the first step. It aims 37.5 mm across the centreline only when both parts of that path pass the native sweep. Otherwise it aims at the ordinary first waypoint. The original grid, goals, movement, damage and timeout rules stay in place.

An early trial also checked every turn while bots were moving. That changed existing trips, including a 5v5 room away from the van. Limiting the check to starting anchors preserves the five ordinary room records and all clean offset trials. This test addresses departures. It makes no guarantee about other obstructions encountered during a trip.

## Real room controls

Each row below is a 2v2 Classic room with C1 issuing team pings and C2 following normal bot decisions. The test walks the host between markers with the test clock held. It advances the unmodified room in 50 ms steps. Each first ping repeats every three seconds. The cross-yard ping is at tick 300 and the return at tick 480.

| Changed crossing | Old contact ticks | Threshold before → after | Route complete before → after |
| --- | --- | --- | --- |
| South approach, going west | 311 | 354 → 328 | 355 → 330 |
| South approach, going east | 313, 346 | 384 → 328 | 386 → 330 |
| Near north approach, returning east | 493 | 537 → 508 | 539 → 509 |

The east threshold is X above −20.10. Completion uses the actual route cursor. Clasp recorded every fourth tick and first sampled the original west crossing at 356. This run records every tick from 299 through 400 and 479 through 555 inclusive. The same trajectory sampled every fourth tick still gives 356 before and 328 after.

The east and west marks are X −19.90 and −24.982. Both use Z −20.75, with a control row at −20.40. The direct case starts with the first mark. The other cases start at Z −22.40, −20.00 or −19.50. The near north marker is less than a metre from the following ping, so the existing controller can retain its earlier goal. The far north marker tests a full change of destination on the original row. All six trips on the control row are unchanged.

## Independent checks

* The 60 Hz rack circuit reaches all 42 goals without contact or retry. For both teams the two formerly delayed legs take 81 and 79 ticks, down from 166 and 158. Other leg durations and all 42 alternate-row records match.
* Twelve signed lateral offsets from 0.001 to 74 mm were tested in both directions, both teams, at 20 and 60 Hz with free and fixed facing. These 192 controlled departures use ordinary walking and a final collision-checked device adjustment for precision. The 96 clear cases match byte for byte. The other 96 lose all 132 wall contacts and 120 extra plans. Each reaches its goal on one plan.
* The 13,232 player ticks, door returns, 220 damage tests, 21,600 van segments and 936 gate tangents match the [Clasp evidence](../../clasp/routes/). The two server binaries differ. The map revision is unchanged.

## Cost

The local CPU check times planning and the first steering call together. Each figure is the median per plan across nine batches of 100 after two warm-up batches with tiered compilation disabled. The bot stays at its starting position. These measurements exclude rendering and subsequent ticks.

| Starting point | Clasp µs | Imprint µs | Extra allocated bytes per plan |
| --- | ---: | ---: | ---: |
| Outside arrival radius | 14.24 | 16.40 | 0 |
| Clear reused anchor | 15.46 | 31.29 | 3,360 |
| Obstructed reused anchor | 19.01 | 50.35 | 4,320 |

The extra sweeps cost time and allocations on reused anchors. This local test does not measure frame rate or establish a platform-wide performance bound.

## Repeat

Run from the repository root with Python 3, .NET 10 and Node. The last command verifies the saved comparison using the Clasp and Sunplume archives. The other commands regenerate it from the two publications.

```powershell
python -B game/qa/imprint_nav.py before .local-check/clasp-release .local-check/imprint-nav
python -B game/qa/imprint_nav.py after .local-check/imprint-press .local-check/imprint-nav
python -B game/qa/imprint_nav.py seal .local-check/imprint-nav .local-check/imprint-nav/report
python -B game/qa/imprint_nav.py verify game/verification/arda-worlds/imprint/routes
```

`before-departure.json.gz` and `after-departure.json.gz` hold the C2 tracks under `cases`. Case 1 is the original southern departure. Each log includes X, Z, the cell cursor, the current cell and the arrival flag. The offset controls are under `offsets`. The archive stores the changed room and goal records and reuses the unchanged historical inputs by digest.
