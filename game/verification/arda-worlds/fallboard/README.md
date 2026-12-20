# Fallboard · the last turn at Frostwheel

[Open the Armenian comparison](index.html) · [Before and after](views/README.md) · [Full traces](traces/comparison.json) · [All visits](sweep/README.md) · [Gameplay checks](checks/README.md) · [Cerulean Lift lamp](lamp/README.md)

On the 100/63 clock at phase 5, Amber 2 now arrives at Cyan spawn in **10,877 ms**, 105 ms sooner than in Windlass. In the viewer, start at step 153. The new runner is facing the last street while the old one is still heading along the ledge. Step 158 shows the resulting separation. Drag the slider back to 147 for the first difference in direction. The two diagrams share a scale at each step. The photographs stay at the selected frame.

## Why five milliseconds were left

This clock repeats 43, 2, 63, 3, 71, 36, 100 and 5 ms. The table uses the beginning of the first update that targets each new leg and the end of the update that records arrival. Positions in the viewer are sampled at the end of the selected update.

| Server | Ledge entry | Last leg begins | Last leg duration | Arrival | Gap at decision |
|---|---:|---:|---:|---:|---:|
| [Typebar](../typebar/README.md) | 3,876 ms | 6,245 ms | 4,732 ms | 10,977 ms | 68.79 mm |
| [Windlass](../windlass/README.md) | 3,661 ms | 6,319 ms | 4,663 ms | 10,982 ms | 9.20 mm |
| Fallboard | 3,661 ms | 6,180 ms | 4,697 ms | 10,877 ms | 37.25 mm |

Windlass recognised the entrance between samples, 215 ms earlier than Typebar. That left A2 about 229 mm off the centre line. Waiting until it was level with the turn cost enough to begin the final leg 74 ms behind Typebar. A2 recovered 69 ms on that leg. At the end of update 269, Typebar was inside the 75 mm circle and Windlass was still 278 mm away. Windlass entered during the next 100 ms update and recorded arrival one 5 ms update later.

[BotRoute.cs](../../../work/full-game/PrismYard.Server/BotRoute.cs) now checks whether slowing normally would bring the bot within 37.5 mm of the turn along the direction of travel. This applies only on the open side of a marked ledge when the lateral offset exceeds 150 mm and the approach is walkable. After update 146, A2 has 557.80 mm left and a projected stop at 570.84 mm. The 13.04 mm difference permits the diagonal approach. The 137 route points, movement rates and arrival circle stay the same. The earlier turn saves 139 ms, with 34 ms spent back on the final leg.

## What changed in play

- In 25,344 paired visits, 718 improved and 24,626 tied. Of the ties, 158 took a different line. All 12,672 Cyan 2 visits and both 94/60 and 99/54 controls matched throughout. Across the 2,992 historic visits there are now 744 gains and 2,248 ties against Typebar.
- All 4,736 standard and 8,640 single interval tests finished without contact or delay. The local 60 Hz steering benchmark rose from 80.718 to 82.004 µs per visit. This measures the bot steering calculations on one machine.
- Both teams kept their starts, cover, visibility and paths on [24 unchanged maps](atlas.json). All 2,368 fixed routes stayed clear. The 384 pursuits retained six contacts. The separate [Spindle Quay tests](../windlass/sweep/README.md) retained their 20 existing contacts in 8,640 single changes. Background and footstep audio start off and remember independent preferences.
- [The keyboard and touch walks](live.json) covered Market aisle, Workshop lane, Repair stand and Delivery yard, including resume and replay. [Both player ports](release.json) matched 1,145 served files each. A [clean local launch](portable.json) used 1,319 tracked files and empty local storage.
- [Cerulean Lift](lamp/README.md) retains its 8 mm lamp strip. Across 216 timed comparisons, omitting it was faster in 106, slower in 106 and tied in four. Every viewing direction reversed the sign of its measured difference when the load order changed. All 61 narrow views per renderer and 82 crossing checks matched.

## Starting elsewhere

Use Python 3.10+ and the .NET 10 SDK at the root of this checkout.

```powershell
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/fallboard-repeat
python -B game/qa/fallboard_smoke.py --build .local-check/fallboard-repeat
python -B game/qa/fallboard_trace.py verify
python -B game/qa/fallboard_sweep.py verify
```

The [smoke check](../../../qa/fallboard_smoke.py) also works offline without flags. A new build should reproduce every A2 and C2 frame on all three clocks. Add `--url http://127.0.0.1:5081` to check live map data. The map revisions alone cannot identify a change to bot steering. The [viewer](index.html) works locally without a server. The [viewer test](../../../qa/fallboard_viewer.py) uses Playwright and Chrome to exercise 16 photo pairs and 182 steps at three screen widths.

For fresh [trace captures](../../../qa/fallboard_trace.py), use the `early`, `before` and `after` actions with separate Typebar (`904be935`), Windlass (`9e899997`) and Fallboard Release folders. Keep one scratch directory for all three. The `seal` action replaces the evidence and requires the original assembly identities.

## Next comparison

At [Spindle Quay](../windlass/sweep/README.md), inspect the 20 remaining wall 40 contacts near the workshop staircase. Start with the 16 ms replacement at step 199 and the 70 ms replacement at step 209. Preserve the 20,839 ms reference finish and keep the 25,600 eastern visits clear.
