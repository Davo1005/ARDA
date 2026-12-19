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


## Four route combinations in Rekindle

```sh
python game/qa/CoalclayEast/run.py before .local-check/sounding-player .local-check/rekindle-native Sounding
python game/qa/CoalclayEast/run.py after .local-check/rekindle-player .local-check/rekindle-native Rekindle
```

Each edition’s `*-coalclay-choices.json` has 64 route clocks and 128 seat/mark pairings. Under `pairs[].choices`, the first entrance in a key belongs to Cyan and the second to Amber. `westWest`, `eastWest`, `westEast` and `eastEast` give 512 physical pairings. West uses the automatic planner. The winner is the first to reach the flat deck. Both participants are standing Fitter players.

- `firstMutualSightTick` is the first 60 Hz tick at which both centre-aimed torso and pulse probes are simultaneously clear. Each direction is also recorded separately. `firstMutualFeet` gives both competitors’ world coordinates in X, Y, Z order. This is a sight opportunity and does not simulate firing or the player’s decision to look.
- `throughTick`, `mutualTicks` and inclusive `mutualWindows` cover spawn through the **earlier** deck entry. If that interval ends without mutual sight, the search continues through the later deck entry for `firstMutualSightTick`. Eight west/east pairings first see one another after Cyan is already on the deck. In these cases the official automatic controller continues while Amber approaches from the east. Every pairing found mutual sight before an east walker had to leave its mark.
- `*-east-yaw.json.gz` supplies actual steering yaw in radians, indexed by absolute tick under `paths[].yaw` for each id and mode. For the automatic race beyond deck entry, use `automaticPostEntry[].samples[tick-startTick]` and the named fields X, Y, Z and yaw. This continues the official racer past first access. The separate walk-to-mark and east-return visit remains in the original track file.
- The checker verifies route clocks, first sight feet, both directional contacts, mutual windows, signed races, matched single-side probes, grounded motion and archived Eastwind path/return fingerprints. `comparison.json.pairedChoices` summarizes all four configurations. The release comparison includes hashes of all 512 paired results, yaw samples and automatic continuations.

For example, against Cyan 5 walking west to B, Amber 7 reaches A’s deck entrance at tick 930 via east and 973 via west. Mutual sight moves from 601 to 727. Cyan reaches the deck first at tick 657 on both trials. Against Cyan 1 walking west to B, Amber 4 reaches the deck 24 ticks earlier via east (763 vs 787), moving ahead of Cyan’s tick 785. In this pairing the east route brings mutual sight forward from 625 to 605.
