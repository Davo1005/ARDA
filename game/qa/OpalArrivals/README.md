# Opal Viaduct first sight and arrivals

Run from the ARDA root with Python 3.10+ and .NET 10. Each command loads the DLL and assets from its specified publication. The second compares all results with the first.

```sh
python game/qa/OpalArrivals/run.py before .local-check/fourfold2-player .local-check/splice-native Fourfold
python game/qa/OpalArrivals/run.py after .local-check/splice-player .local-check/splice-native Splice
```

## Evidence under `sealed/`

- `*-opal-tracks.json.gz` has 32 standing walks at 60 Hz through first grounded entry onto the flat deck. Decode each row with the top-level `fields` array. Tick zero is spawn. Each later row gives position, yaw, waypoint, inputs and time contributions. An independent signed walker must reproduce every coordinate.
- `*-opal-openings.json` records 128 opposing seat/mark assignments. Directional sight intervals include both endpoint ticks. The earlier entrant keeps moving until the second reaches the flat deck. Results must match Fourfold’s dispatch race matrix.
- `*-opal-contact.json` contains 61 frames on each mark assignment for C8/A1. Each frame replays actual grounded movement in a duel, a full occupied game room and 14 otherwise full rooms that each omit one parked player. Actual armor and health changes establish the recipient in each direction. Every frame is a fresh firing opportunity with the slot-19 weapon. `omittedSeats` identifies each removal. `occupiedMovers` replaces the two moving entries in `rosterAtSpawn` to reconstruct all 16 actual room poses before either shooting yaw is applied. `cyan` and `amber` contain the independent standing race poses. The aim yaw and movement yaw are recorded separately.
- The focus frames also include single-mover controls, native cylinder and solid intersections and each direction’s first blocking face. The southern cabinet’s signed clearance is the minimum ray X across its two Z faces minus its east edge. The summary reports the second cabinet’s west-edge clearance as well. Positive numbers mean the ray clears that edge.
- `*-opal-returns.json` independently checks the signed bridge passage in both directions, both ground lanes, cabinet and van approaches, both sides’ standing and crouched doorway visits, the Footpath chart and Stranded car views and both bot patrols. The physical sections must match the Winch archive.
- `*-opal.json` summarizes the walks, split, mark reversals, focused shots and physical checks. `comparison.json` records the two map and server identities and verifies exact equality of native motion, inputs, times, directional windows, actual recipients, signed visits and patrol turns. These records measure simulated movement and immediate firing opportunities. The contact fixture uses standing players with the Fitter model.
