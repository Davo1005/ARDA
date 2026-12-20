# Runout · Frostwheel

[Watch the paired frames](index.html) · [Open Frostwheel locally](http://127.0.0.1:5081/?world=montreal) · [Resume on another computer](../../../../context/START-HERE.md)

At the end of the run toward Cyan spawn, Amber 2 crossed the entire arrival circle in a single long update and doubled back. Releasing movement input earlier cuts the 94/60 run from **11,244 to 10,993 ms**. The previous [Typebar reference](../tiller/return/comparison.json) took 11,199 ms.

## What changed

[BotRoute](../../../work/full-game/PrismYard.Server/BotRoute.cs) uses the existing release deceleration from [MovementPhysics](../../../work/full-game/PrismYard.Server/Worlds/MovementPhysics.cs). The bot must be on the ground, heading toward the last cell and within 150 mm along the approach. Normal slowing must carry it past the far edge. Only if the projected stopping point using both velocity components is inside 75 mm and the segment is walkable does the bot release input. Arrival still requires a sampled position inside the original circle. The map, player controls, physics constants and intermediate turns are unchanged.

| Step | Tiller | Runout |
|---|---|---|
| 277 | 130.84 mm short at 4.464 m/s | Same |
| 278 | 121.97 mm short | Releases input, 122.03 mm short |
| 279 | 88.26 mm beyond | Inside at 30.60 mm |
| 280 | Sliding past the goal | Arrival recorded at 10,993 ms |
| 281 | 198.81 mm beyond | Stationary, 35.21 mm from centre |
| 285 | Back inside at 38.16 mm | Same stationary position |
| 286 | Arrival recorded at 11,244 ms | Recording already ended |

[Native traces](traces/comparison.json) use the sequence 3, 71, 36, 94, 5, 43, 2, 60 ms. Positions in the table are measured after movement. Arrival is decided from the previous position, and the timer includes the update that registers it. Runout keeps simulating through step 285 for the two photo strips. These additional frames do not count toward travel time. The guide camera faces the runner from a fixed Cyan viewpoint. In the [offline viewer](index.html) the lower line separates the return leg. The horizontal axis measures displacement along the approach. Read the distance below each plot for the actual gap.

## Results

- [Two-team timing](sweep/README.md) covers 25,344 interval visits. 440 finished earlier, 24,904 tied and none finished later than Tiller. All 12,672 Cyan visits and all 32 cases on the 99/54 clock matched. Among 4,736 standard visits, 20 were faster. The sets overlap. All plans and the 75 mm test held. One prior Typebar delay remains at 100/63, phase 5, with 10,982 ms against 10,977 ms.
- [Performance](sweep/comparison.json) measures steering alone. At 60 Hz CPU time per visit rose from 82.106 to 83.689 µs. The largest increase was 2.494 µs for Cyan 2 at 99/54. No managed allocation was recorded during steering.
- [Paired photos](views/README.md) cover steps 278–285 in WebGL and Canvas. All 240 fixed views and 224 visibility comparisons matched. The [viewer test](viewer.json) loaded every pair, checked the moving diagrams and operated the controls at three window sizes.
- [Game checks](checks/README.md) retained 384 starts, 150 cover samples, 2,368 visits, 384 pursuits, 3,072 opening races and 2,211,840 sight decisions across 24 sectors. The same six pursuit contacts remain. Eastern loft arrivals improved in 688 of 25,600 trials. Ink Junction improved in 16 of 1,184 trials. Fresh profiles start with ambience and footsteps off. Both preferences survive independently.
- [Both local ports](release.json) matched all 24 [map revisions](atlas.json), 1,237 packaged web files and 1,145 HTTP assets each. [Keyboard and emulated touch](live.json) completed, resumed and replayed all four stops. [A clean source launch](portable.json) used 1,319 files. Neither local accounts nor databases are needed for these checks.

## Starting elsewhere

From a fresh checkout at this revision, use Python 3.10+ and the .NET 10 SDK. Run these commands at the repository root.

```powershell
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/runout-repeat
python -B game/qa/runout_smoke.py --build .local-check/runout-repeat
python -B game/qa/runout_trace.py verify
python -B game/qa/runout_sweep.py verify
```

The [smoke test](../../../qa/runout_smoke.py) works offline with no flags. With a build it replays A2 and C2 on both clocks and compares every frame. With `--url http://127.0.0.1:5081` it also checks the running sector list. On 94/60 expect 10,993 and 13,711 ms. On 99/54 expect 11,169 and 13,673 ms.

For historical comparison, publish Tiller at `b62c395f` separately. Run [runout_trace.py](../../../qa/runout_trace.py) with `before` and that publication, then `after` and the Runout publication. Use `--scratch` to direct both captures to the same folder. The `seal` action writes new archives and requires the recorded baseline. The linked reports describe browser and performance reproduction. Open the local HTML directly to see the saved photos without installing browser tools.

## Next comparison

[Spindle Quay](../sailcloth/README.md) recorded a +1.05 ms shift facing the boat. Compare the current sign, an unchanged repeat and a border with an open centre in both load orders. Check the sail outlines, waves, twilight colours and actor visibility at all 14 cameras in both renderers before deciding whether to ship a geometry change.
