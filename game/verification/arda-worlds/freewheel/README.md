# Freewheel · the turn beside the stairs

[Հայերեն դիտիչ](index.html) · [Photographs](views/README.md) · [Trajectories and CPU](traces/README.md) · [24-world checks](checks/README.md)

At Frostwheel’s repair stairs a long simulation step could carry a bot across its turning point. Both the start and the end of the step fell outside the 75 mm arrival disk. The bot doubled back to touch a point it had already crossed. This was easiest to see at the next two turns, but the first useful correction came at the entrance to the ledge.

| Route to the opposing spawn | Typebar | Freewheel | Time saved |
|---|---:|---:|---:|
| Cyan 2 | 14,435 ms | 13,803 ms | 632 ms |
| Amber 2 | 11,275 ms | 11,004 ms | 271 ms |

These are simulation times on the [fourth irregular schedule](traces/README.md), starting at phase zero. The ordinary 60 Hz paths are unchanged. In the viewer, compare C2 at steps 151 and 152, then advance to 215. Use the route overlay to distinguish a crossing from a near miss.

## What changed

[BotRoute](../../../work/full-game/PrismYard.Server/BotRoute.cs) remembers the previous position and resets it on each new plan. For a grounded bot approaching or leaving a ledge, it checks whether a forward stride crossed the corner within the arrival radius. The [navigation mesh](../../../work/full-game/PrismYard.Server/BotNavigationMesh.cs) checks the actual X then Z movement, the corner and the next cell for clearance and matching floor height. A turn can consume only one such crossing per update. The final goal still requires an ordinary arrival.

When the incoming step points towards the rise, the bot aims a short distance ahead to realign before reaching the narrow side. Approaching from the open side, the bot carries its offset along the lip. Applying the same correction in both directions caused floor collisions in trial runs. No map coordinates, player physics, weapon settings, sight rules or audio defaults changed.

## Results and limits

* Both teams completed all 4,736 main visits on the original plans. There were 34 earlier arrivals and no later arrivals. Another 2,992 trials varied two intervals to probe the limits. The 19 floor clips and 23 losses of footing disappeared. Of the additional trials, 32 finished up to 102 ms later. [Steering measurements](traces/README.md#cpu-cost) show an extra 2.25 µs per visit at 60 Hz on the test machine.
* Across all 24 worlds, 2,368 fixed visits, 384 pursuits, 3,072 opening races and 2,211,840 moving visibility decisions matched Typebar. Six existing pursuit contacts remain. The [comparison](checks/regression.json) includes both teams, cover, the 22 guided walks, 24 story exits and saved sound preferences.
* The [clean launch](portable.json) used 1,319 tracked inputs. The [installed release](release.json) matched 1,237 packaged web files and 1,145 served assets per port. All 24 layout revisions and [atlas poses](atlas.json) remain unchanged. Both [live walks](live.json) covered the market, workshop, repair stand and delivery yard with checkpoint resume, reload and replay.

## Repeat from another computer

From the repository root with .NET 10 SDK and Python 3.10+, run the following. The first command publishes a temporary server and replays all 7,728 trials. To check an existing publication, append its directory to that command. The second command checks the archived evidence offline.

```powershell
python -B game/qa/freewheel_smoke.py
python -B game/qa/freewheel_trace.py verify
python tools/run_local.py --port 5081
```

Open [Frostwheel](http://127.0.0.1:5081/?world=montreal) to play. The [comparison viewer](index.html) can also be opened directly from disk. The next investigation is [Canvas frame timing at Spindle Quay](../drydock/README.md#frame-timing).
