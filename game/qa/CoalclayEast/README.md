# Coalclay east-ramp replay

Run from ARDA with Python 3.10+ and the .NET 10 SDK. Each invocation loads the named publication’s own server DLL and geometry.

```sh
python game/qa/CoalclayEast/run.py before .local-check/kilnthread-player .local-check/eastwind-native Kilnthread
python game/qa/CoalclayEast/run.py after .local-check/eastwind-player .local-check/eastwind-native Eastwind
```

## Walks and planner

Each of the 16 standing starts walks to both signed marks twice. The automatic run follows the released planner. For the guided run, the QA search excludes edges entering the flat deck from the west, retains the original edge weights, and hands the resulting cell sequence to the released steering controller. Both use native grounded movement at 60 Hz. The unconstrained QA search must exactly reproduce the native cell sequence. Comparing west-only and east-only minimum scores tests how much each entrance costs. Equal-score controls try all 24 neighbour expansion orders without changing weights. Direction IDs 0 through 3 mean +x, +z, −x and −z.

The score is 10 per 0.4 m cardinal edge, plus 3 when entering a cell with fewer than four neighbours, and 26 for a narrow edge. There are no busy cells or avoided cells in this opening fixture. The score measures the navigation graph. The walk separately measures physical elapsed time, including braking near corners.

The ramp tick is the first grounded step on the incline. The deck tick is the first grounded step on the flat footprint. After following the route to its final grid cell the player approaches the exact mark within 2 mm. Guided walkers immediately reverse toward a foot target (22.8, −23), 0.3 m beyond the toe. The first flat-ground tick and the tick the player reaches that target are both recorded. Stage durations count intervals ending after the previous boundary through the named boundary. Distances are horizontal. A stopped tick covers less than 1 µm, a slow tick less than 2 cm, and a turn is a change of at least 15 degrees in requested heading after the spawn tick.

## Exposure

Each observer route is paired with all eight opposing seats walking automatically to the other mark. The opponent continues the original signed controller after entering the deck. The exposure window runs from tick zero through the observer’s own first deck entry. Both reciprocal torso sight and aimed pulse checks use the published server methods on grounded poses taken from actual walks. The record contains the earliest tick, exposure count and inclusive windows. A longer approach can accumulate more exposed ticks. These samples measure sight opportunities, without combat, reaction time or damage.

Automatic contacts must match the Kilnthread archive for every pairing and orientation. Automatic positions and surfaces through deck entry must match all 25,213 archived samples. The physical-return replay rechecks the 16 spawn positions, 32 team/stance seat visits, yard, workshop, doors and both 30-leg patrols.

## Reading the files

Each release produces four portable files in the output’s `sealed` directory.

- `*-east-tracks.json.gz` holds the gzip-compressed chart JSON. Each of the 64 paths has an ID (`c1-A`, for example), a mode (`auto` or `east`), event ticks and a row for every 1/60 s position. Map the sample arrays through the top-level `fields` list. Tick zero is the spawn. Subsequent rows record the end position of the interval, surface, phase, movement, turn and contact.
- `*-east.json` holds geometry, full timings by stage, planner scores, the 512 exposure records and the official opening race matrix.
- `*-east-summary.json` gives seat-by-seat paired changes, medians, chart and replay counts, regression fingerprints and physical checks. Subtracting population medians and taking the median of paired differences answer different questions. Both appear separately.
- `*-east-returns.json` contains the actual accessibility and patrol replays.

`comparison.json` records the full map and DLL identities and requires the two editions to have identical native paths, per-tick data, planner costs, exposure and physical checks.
