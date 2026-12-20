# Typebar · a clear line beside the press

[Open the Armenian viewer](index.html) · [Before and after](views/README.md) · [Movement and CPU](traces/README.md) · [24-world checks](checks/README.md)

The Amber runner in seat five heads straight south from (6, 22) towards the raised deck. At step 65 the old route touched the press at its eastern limit. Both coordinates of the requested 100 mm stride were accepted. The runner stayed exactly on the contact boundary through step 85. The fix moves the aiming point **10 mm** to the clear side at the end of that straight run. The runner now has **6.82 mm** of clearance on step 65 and reaches the deck on the same step as before.

[BotRoute](../../../work/full-game/PrismYard.Server/BotRoute.cs) checks a straight start on the grid when the plan continues beyond the first run. [The mesh](../../../work/full-game/PrismYard.Server/BotNavigationMesh.cs) checks that the line touches the expanded wall exactly and extends past both ends. If the displaced route, return to centre or continuation is blocked, the old target stays in place. No player controls, wall geometry, contact rules or pathfinding costs changed.

## Choosing a margin

A [local calibration](steering-trials.json) used a private copy of the steering code on Drydock. The 151 settings ranged from 0 to 37.5 mm in 0.25 mm steps. Each used the 74 A5 clock and heading combinations. Every other setting also replayed the Cyan pursuit at 60 Hz. The prototype checked the approach and continuation. The shipping version validates the short return to the original cell as well. The 0 and 10 mm records agree with the two published builds for arrival times, cells and 60 Hz runner positions.

| Aim offset | Contacts in 74 runs | Changed arrival steps | C5 first sees A5 | Pursuit ends |
|---|---:|---:|---:|---:|
| 0 mm | 74 | 0 | 215 | 623 |
| 10 mm | 0 | 0 | 215 | 623 |
| 11.25 mm | 0 | 2 | Unmeasured | Unmeasured |
| 37.5 mm | 0 | 22 | 304 | 658 |

The 10 mm setting keeps a small reserve below the first observed timing change. These bounds describe this approach and the tested clocks. They are not a universal clearance guarantee.

## Release checks

* [1,184 deck visits and 444 offset controls](traces/comparison.json) kept every planned cell and arrival tick. The 74 contacts disappeared. The minimum clearance along a straight segment between samples was 6.761 mm. At 60 Hz the steering cost rose roughly 2.8 microseconds per complete visit. The tests measured no steering allocations.
* [All 2,368 fixed visits](checks/regression.json) now finish without a wall contact. The other 2,367 trajectories matched. All 384 pursuits completed, with six existing pursuit contacts retained. Only the pursuit involving this runner changed. Its chaser kept all 13 plans, 624 positions and sight decisions. The two A5 opening approaches lengthened by about 7.84 mm. All 3,072 race results and 2,211,840 moving visibility decisions matched.
* The [comparison](views/viewer.json) passed at 1200 × 900 and 320 × 568 in an offline browser. The [installed game](live.json) completed the Book walk using keyboard and touch, including resume, restart and reload. Background audio and footsteps stayed off by default and saved settings persisted.
* [Clean launch](portable.json) used 1,319 tracked inputs. The [release record](release.json) compares Drydock `8e211587829f` to the installed game on both ports. The same 1,237 uncompressed web files, [atlas](atlas.json) and all 24 map revisions were retained. The checks matched 1,145 served assets on each port.

## Repeat from a new checkout

With .NET 10 SDK and Python 3, run the following from the repository root. The [one-build test](../../../qa/typebar_smoke.py) also checks [reflected fixtures](../../../qa/typebar_geometry.cs) along both axes, including a narrow channel with no room to step aside.

```powershell
python -B game/qa/typebar_smoke.py
python -B game/qa/typebar_trace.py verify
python tools/run_local.py --port 5081
```

To use an existing publication, supply its directory as an argument to the first command. Open [Ink Junction](http://127.0.0.1:5081/?world=melbourne) for the game. The viewer works directly from disk.

The next issue is the [Frostwheel C2 return](../icebound/traces/README.md#c2-follow-up). The Typebar binary reproduced the archived trajectory exactly, including the two missed turns on the burst schedule. This remains separate from the six chase contacts.
