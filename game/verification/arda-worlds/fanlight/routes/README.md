# Fanlight · Cerulean Lift

## The iron frame

Across 128 deck assignments, the two publications reproduced the [Wickglass trajectories](../../wickglass/native/). We followed both moving torsos until the slower arrival. All 94,668 server-clear lines remained clear of the lamp, painted base and frame. The 118,043 total segments include lines stopped by other obstacles.

| Of the 2,376 segments through the solid lamp box | Quillfire | Fanlight |
| --- | ---: | ---: |
| Cross the original shaft | 577 | 577 |
| Cross an added iron member and miss the shaft | 0 | 461 |
| Cross either visible model | 577 | 1,038 |
| Pass through gaps in the models | 1,799 | 1,338 |

The frame intersects 502 segments, including 41 that already intersected the shaft. The 44 cm collision footprint was unchanged. The frame remains open. For example, the uphill line from C8 to moving A6 now touches iron on ticks 29, 34 and 35. It still passes through holes on 30, 31 and 33. **Those shots remain blocked by the server.**

The finite ray test transforms both sides of every triangle in the three relevant models. It covers all 544 triangles of the new decoration. `contacts78` in each compressed lines file stores assignment, tick, box entry and exit, then the first shaft and frame hits as face index and world coordinates. A missing contact is null. The separate `focusHits` array covers 244 moving lines and 122 direct lines to stationary A3. Geometry alone cannot establish what a player sees through the openings.

We also reconstructed each successful pulse to the selected cylinder entry using the actual aim and that recipient’s vertical slope. All 3,344 intended hits and 112 interceptions cleared these meshes. A further 4,352 shots missed. In the full room, A3 received the C8 shot aimed at A6 on ticks 28 and 36–38 in both assignments. Direct aim at A3 follows a different path.

## Travel and delivery

Both builds retained the 63/65 deck split, 27,519 route samples, 200 directed routes, 28 room visits, 16 ramp and level crossings and two 13-leg bot patrols. All 16 starts completed the eleven lamp states standing and low, including a 20 cm step at each stop and a return home.

Eight additional circuits took both teams and stances from the aid chest to the clinic pulleys and tram. Four checked the brake and drum first and approached the lamp from the east before turning south. Four took the direct route to the south face. Each walked up the 3.6 m stair and back down its centre. Across 84 stops, neither build registered a wall contact or replan. The maximum return error was 1.96 mm rounded up. This scripted walker settles at each cell. The camera’s raised parcel close-up uses the ground station beneath it.

## Coil Market · isolated interception

These private rooms used the [Quillfire step](../../quillfire/routes/) and unchanged cover. C8 met the wall at 400 ms and stepped left or right. A8 released forward input or kept advancing. A1 stayed still, walked back, stepped aside or was removed immediately before target selection. The last condition isolates occupancy without causing a live room reset. Both spawn bank assignments reproduced the same results after exchanging team labels.

Each cell below counts sampled headings that let C8 hit A8 while moving left, with A8 braking. We fired one centre pulse and a separate first selectable pulse per case, using the centre when no heading selected A8. The 256 actual pulses per build cover both banks, both step directions and both A8 inputs.

| Time | A1 still | A1 walking back | A1 stepping aside | A1 absent |
| --- | ---: | ---: | ---: | ---: |
| 550 ms | 0 | 0 | 43 | 72 |
| 600 ms | 2 | 1 | 73 | 102 |
| 750 ms | 0 | 0 | 65 | 65 |
| 900 ms | 0 | 0 | 0 | 0 |

At 550 ms, 43 headings open as A1 steps aside, though a centre shot still hits A1. At 750 ms, continuing to advance A8 past a retreating A1 restores 71 of 71 headings. At 900 ms left, the path is closed even without A1. The right-hand control restores all 68 headings when A1 leaves. Keep the existing geometry and selection rules. A useful next check is the precise tick when moving A8 becomes the nearest recipient.

## Replay

The offline verifier checks the supplied files and reconstructs seven original ledgers from Wickglass using only release, server and revision fields. It checks the full-precision trajectory digest separately.

```powershell
python -B game/qa/fanlight_routes.py verify game/verification/arda-worlds/fanlight/routes
```

From the repository root with Python, .NET 10 and Node 22 or newer, replay the published builds or substitute their paths. This uses the installed packages locally without starting a server.

```powershell
$runner = 'game/qa/fanlight_routes.py'
python -B $runner before .local-check/quillfire-live
python -B $runner after .local-check/fanlight-live
python -B $runner seal .local-check/fanlight-nav/report
python -B $runner verify .local-check/fanlight-nav/report
```
