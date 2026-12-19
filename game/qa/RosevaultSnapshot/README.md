# Rosevault complete-room snapshot check

Run these commands from the ARDA checkout with .NET 10, Python 3 and Node 22.13 or later.

```powershell
python game/qa/RosevaultSnapshot/run.py before .local-check/hemside-player .local-check/postbell-native Hemside
python game/qa/RosevaultSnapshot/run.py after .local-check/postbell-player .local-check/postbell-native Postbell
```

The runner first replays RosevaultDelivery's original C1 sidestep, isolated delivery controls, 32 deck tracks, station visits and bot patrols. It then joins 16 original seats in a released GameRoom. C5 holds its signed aim at A7. C1 follows its original left/right input. C3 moves forward with −0.4 strafe along its original heading, with twelve preparation ticks before tick zero. A separate room repeats each pre-shot pose and fires an accepted pulse. The room stopwatch stays stopped while Player.Move consumes explicit 1/60 s steps. The first stance letter is C5's and the second is A7's. A3 stays standing.

At each captured tick the continuous room emits a full state through C5's actual outbox. For each display policy the published RemotePlayers receives every third state on a controlled arrival clock. A selected whole packet arrives two ticks late or goes missing. The next scheduled packet arrives on time. Original seat names replace session-generated IDs in the output after sampling. The held-C1, absent-C1, absent-A3 and duel pulse controls use separate rooms. Each native pulse underlies all five display comparisons.

The portable `sealed/` directory contains the before/after receipts and gzip frame files. Read a bundle with `json.load(gzip.open(path, "rt"))`. Select a row by `side`, `posture` and `tick`. Use `camera` and `timeMs` for the first-person view, and exclude C5 from the remote roster. Sampled actor arrays retain the original seat identifiers.

| Delivery policy | Actor array |
| --- | --- |
| Ideal | `renderActors` |
| Only C1 two ticks late | `isolatedDelayedActors` |
| Only C1 omitted once | `isolatedOmittedActors` |
| Whole room two ticks late | `delayedActors` |
| Whole room omitted once | `omittedActors` |

`schedule` records the last packet's original capture tick, actual observe-call arrival tick and both timestamps in milliseconds. The first displayed tick is 4,500 ms. Pre-roll snapshots start at 4,300 ms so C3 is already moving when the experiment begins. Source ticks 9, 6 and 3 match the standing, crouched-left and crouched-right historical controls. This fixture measures deterministic local delivery and interpolation. Rendered first colour and continuous visibility require the separate pixel check.
