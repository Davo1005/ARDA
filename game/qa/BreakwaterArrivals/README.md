# Breakwater first sight and deck arrivals

From the ARDA root, run with Python 3.10+ and .NET 10. Each command loads the server DLL and world assets from the specified publication.

```sh
python game/qa/BreakwaterArrivals/run.py before .local-check/watermark-player .local-check/watchglass-native Watermark
python game/qa/BreakwaterArrivals/run.py after .local-check/watchglass-player .local-check/watchglass-native Watchglass
```

## Reading the evidence

- `*-breakwater-contact.json` records C2/A3 and C3/A2 on both mark assignments at every tick from 0 through 60. Each direction fires one accepted, centre-aimed slot-19 shot in a fresh duel, an occupied room and each of 14 rooms omitting one parked player. Health and armor changes identify the recipient. The active racers are standing Fitter players. Their walking yaw and the firing yaw are recorded separately.
- Use `occupiedMovers` to replace the two active entries in `rosterAtSpawn` and reconstruct all 16 occupied-room poses before the shots. `omittedSeats` is keyed by the removed player. An intercepted hit includes that bystander’s actual room pose. Each case names its `openingScreen`. Signed `clearanceM` is positive when the ray clears that side of the solid. The two held controls keep one racer at spawn.
- `*-breakwater-tracks.json.gz` contains 32 grounded walks with positions, yaw, steering requests and surface at 60 Hz. Decode rows using the `fields` array. Each route ends at first entry onto the flat deck and is checked against an independent native position replay.
- `*-breakwater-openings.json` records 128 seat/mark pairings. Directional sight intervals are inclusive and extend through the later first deck entry. The original timing matrix must match Watermark’s exposed-approaches archive.
- `*-breakwater-returns.json` checks four full team/stance circuits, both deck bypasses, the tug, locker and machine stops, the signed Quay walk in both directions, the gangway, shed and both 21-leg patrols. The trips and patrols must match Fenders.
- `*-breakwater.json` summarizes arrival timing, winners, signed sight clearances, actual victims and physical returns. `comparison.json` records both release identities and verifies equality of native coordinates, inputs, timing, sight windows, roster trials, signed visits and patrol turns. Shot samples measure available firing lines at the observed poses.


## Sounding cabinet and interception check

Run from the ARDA root. Each command builds against that publication's server DLL. The second command compares every recorded room result and geometry measurement to the first.

```sh
python game/qa/BreakwaterArrivals/run.py before .local-check/handline-player .local-check/sounding-native Handline
python game/qa/BreakwaterArrivals/run.py after .local-check/sounding-player .local-check/sounding-native Sounding
```

For both C2/A3 mark assignments, the fixture replays the same movement into independent 16-player rooms. It fires one additional slot-19 shot per tick at parked C1's centre from A3, for 122 additional accepted shots. The original room and its fourteen omission controls still target the moving opponent. Append `--seal-existing` to verify previously captured native output.

- `*-breakwater-interception.json` contains the actual direct-to-C1 recipients, direct torso and pulse traces, cabinet impacts and native collision-disk intersections when each racer aims at the other.
- `*-breakwater-cabinet.json` combines the two assays by mark and tick. Under `recipients`, `toC2` means A3 aimed at C2 and `toA3` means C2 aimed at A3. Positive west clearance measures the distance along X outside the cabinet at the limiting Z face. The report also records the perpendicular corner distance and where each ray first reaches C1's collision disk. The angular aperture measures how much of that disk's horizontal angle is clear of the cabinet at torso height. Rendered body and colour coverage require separate measurements.
- Tick 5 is a positive control for off-centre interception. The C2-centred shot reaches C1 and the C1-centred shot strikes the cabinet. Ticks 30–32 reverse these outcomes. Removing C1 changes the recipient only on open A3-to-C2 shots. In the reverse direction the same C1 is a teammate.
