# Threadwell · Salt Archive

## What takes the shot

In the occupied room A2 aims at C5 and hits C2 first on ticks 12, 13 and 14. C2's centre is about 276, 335 and 398 mm to the side of that line. The 450 mm target still overlaps it. On tick 15 the offset reaches 466 mm and C5 takes the shot. Removing C2 gives all five hits from ticks 12–16 to C5. C5 also hits A2 on those five ticks.

Direct centre aim from A2 to C2 stops at shelf 19 through tick 13, then at shelf 20. From C2 to A2 the centre line hits shelf 20 throughout ticks 10–16. A hidden centre and a hit on the side of the target can coexist. These measurements establish server damage. Body, equipment and shadow visibility require separate images.

[Damage rows](impact.json.gz) cover the four directions at 60 Hz, Fitter, Wayfinder and Signal, and every combination of standing and crouching for A2, C2 and C5, in that order. The room replays the walk to each tick, validates all 16 positions and headings against the [shared poses](poses.json.gz) and sets stance at fixed feet before firing. No crouched approach is assumed. Each build accepted 672 full-room shots, 672 duels and 336 repeats without C2. The 72 interceptions and all other results matched across builds, including the geometric predictions at each target's entry distance.

## What shipped

[Comparison](comparison.json) pairs Springseal and Threadwell. The 23,366 recorded approach samples, 128 assignments, both 49-leg bot patrols, 32 door returns and four stance and team circuits match. The six [single-tick openings](single.json) remain at 18, 34 and 40 in both mark orders. Reopening stays at 268 moving, 313 braking and 314 parked. The previous 944 shots, 204 roster controls and 1,388 additional shots also match. All 256 [shelf orders](shelf.json), 80 player legs and 48 edge probes retain their outcomes.

## A1 turn experiment

The prescribed order to the north face starts at (18, 5). A1 crosses the planned grid line at Z 4.8 between ticks 15 and 16. Momentum continues to carry the runner south as it turns east. Tick 47 reaches X 21.175 at Z 4.787801, 12.20 mm short of clearing shelf 19 with the player's radius included. A1 replans at tick 121 and arrives at tick 606 on both published builds.

The [steering trial](steering.json.gz) runs a second copy of the route controller in a private test assembly. The broad trial checks whether the remaining diagonal from the current feet clips the path. If a clear two-part route exists, the controller aims 40 cm ahead and 37.5 mm across the grid line. The narrower trial checks only after lateral drift changes sign on the same run, for up to six updates per crossing.

| Policy | First arrival | Contacts | Plans | Extra sweep calls | Adjusted ticks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Released | 606 | 1 | 257 | 0 | 0 |
| Broad trial | 510 | 0 | 256 | 20,746 | 10 |
| Narrow trial | 510 | 0 | 256 | 1,392 | 4 |

The last four columns count all 256 shelf legs. Sweep counts estimate work. We did not time the controller. Both trials first change A1 at tick 17 and save 1.60 seconds. Samples across the expanded shelf width clear the north boundary by at least 5.21 mm. The broad version also shifts the final return position by 6.5 mm. The narrow version restores that endpoint. No other seat's trace changes. In the narrow trial, hashes of the Salt Archive paths, openings, moving and held ledgers, and return patrols match the Springseal baseline in [controls](controls.json).

## 24-world trial

Each experiment used the Springseal publication. The private replay compiles copies of the Wheeltrack visit and Rimshift pursuit checks and the OpeningRaces sector loop against the same player, navigation mesh and collision rules. Visits and pursuits include hashes of every movement step. The 3,072 races compare first contact, both deck arrival ticks and both wall counts. Each of the 24 worlds runs once for each policy at 60 Hz. [Global records](global.json.gz) keep baseline rows and changed rows by zero-based offset. [Global results](global.json) summarize the narrow pilot. [Tangent tests](tangent.json) use the same baseline.

The narrow trial preserves all race results. It costs Frostwheel Amber 2–3 ticks on 17 visits. One loses a wall contact. Three pursuits change, with no failed arrival. Opal C7 takes 137 more ticks and acquires sight 187 ticks later. Opal A2 saves 86 ticks and one contact. Switchyard A6 ends 0.00074 mm farther away.

The boundary trial requires two further sweeps. The grid line must be clear and a parallel line just 0.1 mm towards the slipping side must fail. This restores the original 2,368 visits but leaves the three pursuit changes. A final trial also skips corrections after a new order replaces an existing destination. That restores all 384 pursuit trace hashes, all visits and every race result. Both extra variants retain the exact narrow shelf trajectories, both patrols and all Salt Archive ledgers. Each makes 1,400 extra sweep calls and four corrections on the shelf exercise.

**Keep the change experimental.** The controller knows a destination changed only after the next plan. Test changing targets during the first plan, occupied and avoided cells, repeated changes of direction, frame-rate sensitivity at 20 and 60 Hz, and CPU cost in real rooms before considering a production fix. The replay verifies recorded scenarios. It cannot guarantee identical behavior in every future encounter.

## Reproduction

Use Python 3.10+ and .NET 10 from the repository root with the Threadwell source and matching published folders. The first command accepts an optional third argument with an existing Springseal work directory. This run reused its original after ledgers, verified the baseline binary and replayed the new damage controls. The scratch steering controller never loads into the live game.

```sh
python -B game/qa/threadwell_routes.py before .local-check/springseal-live
python -B game/qa/threadwell_routes.py after .local-check/threadwell-live
python -B game/qa/threadwell_routes.py pilot .local-check/springseal-live
python -B game/qa/threadwell_routes.py global .local-check/springseal-live
python -B game/qa/threadwell_routes.py boundary .local-check/springseal-live
python -B game/qa/threadwell_routes.py settled .local-check/springseal-live
python -B game/qa/threadwell_routes.py seal .local-check/threadwell-nav/proof
python -B game/qa/threadwell_routes.py global-seal .local-check/threadwell-nav/proof
python -B game/qa/threadwell_routes.py tangent-seal .local-check/threadwell-nav/proof
python -B game/qa/threadwell_routes.py verify .local-check/threadwell-nav/proof
```

The checked-in evidence verifies offline with Python alone.

```sh
python -B game/qa/threadwell_routes.py verify game/verification/arda-worlds/threadwell/routes
```
