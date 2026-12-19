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
