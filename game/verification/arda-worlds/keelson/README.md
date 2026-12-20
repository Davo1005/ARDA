# Keelson · the rail below the sailmaker’s loft

[Armenian viewer](index.html) · [Before and after](views/README.md) · [C5 traces](traces/comparison.json) · [Timing study](sweep/README.md) · [24-world checks](checks/README.md)

Cyan 5 clears the post at the foot of the Spindle Quay ramp. The old 8,640 tests contained 20 contacts with wall 40. The new run has zero. In the viewer compare step 210 from the ramp and step 215 from the market. Scrub one step either side to find the narrowest recorded gaps. Distances are from the bot’s centre to the edge of the blocked area, which includes 450 mm for the player. The character’s shoes can appear clear when the server registers contact.

## What the bot sees

The route makes a one-cell offset between two parallel stretches. At the inside corner, a check based solely on stopping distance missed the part of a long update spent walking at the requested pace. In the first case, the bot changed direction before its old momentum died away. In the second, the bot hit the post during the approach.

[BotRoute.cs](../../../work/full-game/PrismYard.Server/BotRoute.cs) now uses the same approach estimate at these offsets and at tight stair turns. For a runner approaching the corner within 150 mm, with enough momentum to overshoot it, check how far the runner could move at the requested pace over 100 ms, plus the excess travel while slowing and 3 mm clearance. If the inside edge is blocked, request a quarter of the approaching pace. The existing stop and drift checks still apply.

| Clock and change | First decision | Stopping distance | Room along the rail approach | Approach estimate | Old contact | New minimum at update ends |
|---|---:|---:|---:|---:|---:|---:|
| 100 ms, phase 0, step 199 set to 16 ms | 208 | 87.95 mm | 107.58 mm | 125.53 mm | 210 | 42.74 mm at 209 |
| 99 ms, phase 2, step 207 set to 70 ms | 214 | 119.02 mm | 141.36 mm | 145.35 mm | 215 | 18.12 mm at 216 |

The first visit took 20,799 ms, down from 21,144 ms. The second stayed at 21,096 ms. In both cases C5 kept the 163-cell route. The original 20,839 ms run matches [Windlass](../windlass/README.md) at every update. All three visits keep at least 5 mm of sampled clearance from walls 20 and 22 beside the stairs.

## Other cases

- The 25,600 repeating clocks remained identical. Of 8,640 single changes, 40 improved and 8,600 tied. All 124 visits that had lost a cycle against Eyelet still have that delay. No further visits slowed.
- Varying one step through every duration from 1 to 100 ms at eight positions found 244 contacts on Fallboard. Keelson cleared all 244. Of 25,600 visits, 444 arrived earlier and 25,156 tied. This set includes 1,920 of the previous probes. Do not add the two counts.
- On this machine, steering time per visit on the two cases changed from 120.978 to 112.959 µs and from 111.785 to 114.188 µs respectively. No managed allocations occurred during steering. These figures measure CPU work separately from simulated travel time.
- All 2,368 fixed visits stayed clear. All 384 pursuits completed with six existing contacts. Both teams retained their routes, cover and visibility. All 38,720 [Frostwheel](../fallboard/README.md) records matched. Ambience and footsteps start silent and keep separate saved preferences.
- [Both local ports](release.json) matched all [24 sector revisions](atlas.json) and 1,145 served files apiece. The [keyboard and touch walks](live.json) reached Market ramp, Stitched sail and Quay landing and passed resume, reload and replay. A [clean launch](portable.json) used 1,319 tracked files and fresh local data.

## Starting elsewhere

Use Python 3.10+ and the .NET 10 SDK at the root of a checkout of this revision.

```powershell
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/keelson-repeat
python -B game/qa/keelson_smoke.py --build .local-check/keelson-repeat
python -B game/qa/keelson_trace.py verify
python -B game/qa/keelson_sweep.py verify
```

The [smoke check](../../../qa/keelson_smoke.py) works offline without arguments. With a publication it compares all three C5 runs frame by frame. Add `--url http://127.0.0.1:5081` to check the live maps. Revisions alone cannot distinguish the two steering algorithms. Open the [viewer](index.html) locally without a server. Its [browser test](../../../qa/keelson_viewer.py) needs Playwright and Chrome.

To collect a fresh pair, run [keelson_trace.py](../../../qa/keelson_trace.py) with `before` and a Fallboard (`c6b65bac`) publication folder, then `after` and this publication. The two captures share the same `--scratch` directory. The `seal` action replaces the comparison and viewer data.

## Cerulean Lift · choosing the next view

The south-to-north crossing is the most frequent remaining gap. A second case near the south upright is useful for checking whether a new marker would conceal the small figure. At C7/A2 step 126, [Filigree](../filigree/routes/README.md) already marks the line with face 298 and the reverse ray meets block 91 first. At step 130 the line misses the frame, and both directions meet the lamp first. Keep 126 as the marked control. Compare 130 with moving targets from both sides and review the south-to-north run at C6/A1 steps 329–349 before choosing any art.

| Pane from Cyan to Amber | Lamp first from both sides | Lamp first from Cyan, block 91 from Amber | Total |
|---|---:|---:|---:|
| South to north | 460 | 42 | 502 |
| West to north | 362 | 16 | 378 |
| South to east | 272 | 6 | 278 |
| All | 1,094 | 64 | 1,158 |

The [replay](glass.json) uses the [Wickglass movement samples](../wickglass/native/after-cerulean-tracks.json.gz) and the [Filigree intersections](../filigree/routes/lines.json.gz). The [native visitor](../../../qa/keelson_glass.cs) queried the published server’s centre ray from both ends of all 2,376 archived lamp segments. The 246 overlapping [room samples](../filigree/routes/post.json.gz) agree on first block in both directions. These are archived positions, including both mark assignments. The moving-image and damage tests for a new design are still ahead. No art or collision changed.

Run `python -B game/qa/keelson_glass.py` for the offline counts. To replay the native rays, add `--build .local-check/keelson-repeat` after the Release publish above.
