# Coalclay deck arrivals

Run from the ARDA root with Python 3.10+ and the .NET 10 SDK. Each command compiles against the named publication's server assembly, verifies the loaded DLL, runs fresh native walks and writes the results to the same output directory.

```sh
python game/qa/CoalclayArrivals/run.py before .local-check/spindle-player .local-check/kilnthread-native Signalcord
python game/qa/CoalclayArrivals/run.py after .local-check/kilnthread-player .local-check/kilnthread-native Kilnthread
```

The `sealed` directory contains the release comparison, two timing summaries, two physical-return receipts, and two gzipped UTF-8 chart files. The summaries reference each compressed file by name and SHA-256. The comparison requires the same per-tick movement, inputs, physical returns and time attribution between publications. Each run independently checks the Signalcord 128-race matrix, the Rail bend archive, and the Thaw physical-return archive.

## Reading a walk

Each chart has 32 `paths` named by team initial, one-based seat and destination mark, such as `c8-B`. Decode each `samples` array with the top-level `fields` column list. Tick zero is the spawn. Every later row is the end of a 1/60 s native motion step. Coordinates are metres. `speedMps` is the measured horizontal displacement times 60. `targetX`, `targetZ`, and `targetDistanceM` refer to the waypoint selected before moving. `surface` is the supporting surface at the end of the tick. Entry occurs when the player first stands on the flat deck at deck height.

The display phase gives each tick one label. A zero request or wall contact takes precedence, followed by a heading change of at least 15°, a submaximal input request, acceleration and full-speed movement. Ramps have a separate surface field so slowing on an incline can be distinguished from slowing caused by it.

## Time budget

All controls use the publication's own `Player.Move`. Four extra players receive either the original input tape or a controlled variation. In order, the comparison uses full input in a straight line on level ground, the actual input magnitude in a straight line, the actual input and heading on level ground, and the same inputs on the original terrain with solid blockers removed. The recorded race supplies the final step on the full map. All controls start from rest.

For each native tick, use horizontal step length divided by the release's walking speed (6 m/s) as distance time. The adjacent controls' differences, in order, identify time from starting acceleration, input magnitude, heading and inertia, terrain, and direct collision. The six times sum to 1/60 s before rounding. Individual differences can be negative during deceleration. Fixing the input tape tests whether a surface or collision directly affected motion. The world's layout still determines the navigation plan.

Team medians average the eighth and ninth **arrival times** from that team's sixteen walks. The distance budget and other components are averaged over those same two walks. Independently ranking path lengths gives a different pair. The straight spawn-to-entry chord is a geometric lower bound and does not establish a navigable shortcut.
