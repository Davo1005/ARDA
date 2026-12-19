# Switchyard first hit

Run from the ARDA checkout with .NET 10, Python 3 and Node 22.13 or later. Each command runs the existing SwitchyardStep movement, pulse, patrol and return checks first. It then uses the same released DLL to replay 96 independent pulses in fresh, occupied 16-player rooms.

```powershell
python game/qa/SwitchyardFirstHit/run.py before .local-check/postbell-player .local-check/spindle-native Postbell
python game/qa/SwitchyardFirstHit/run.py after .local-check/spindle-player .local-check/spindle-native Signalcord
```

The portable `sealed/before-first-hit.json` and `sealed/after-first-hit.json` contain every contact. Join a row to the corresponding SwitchyardStep frame by shooter, posture, signed offset and tick. The positions use world metres. The first stance letter is the shooter, the second the intended target. C5 uses positive offsets and A5 negative offsets. The 360 mm control uses a cylinder chord; the 378/432 mm controls use their original target-plane angles.

The game's horizontal scoring disk has a radius of 0.45 m. The server computes its entry in XZ, then checks for cover along a line from the shooter's torso toward the target's torso. Each row records the hypothetical disk entry, actual first solid (if any) and damaged rival. The server supplies no anatomical top or bottom for this intersection. Use `shooterRenderEyeY` to project the result in the game's real first-person view. The actual model silhouette needs a separate renderer test.

`gallery` summarizes the near guard edge for each of the first four ticks. `apertures` reports the horizontal disk area beyond its grazing line and the clear and blocked chord samples from the production world trace. The 901 samples per pose cover integer millimetres from −449 to +449 and the two near-tangent endpoints ±449.99. The 96 fresh-room pulses corroborate the three historical offsets independently of those additional geometry traces.
