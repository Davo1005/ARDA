# Salt Archive first sight and deck arrivals

From the ARDA root, use Python 3.10+ and .NET 10. Each command builds against the supplied server DLL and loads that publication’s map and assets.

```sh
python game/qa/SaltArrivals/run.py before .local-check/splice-player .local-check/watermark-native Splice
python game/qa/SaltArrivals/run.py after .local-check/watermark-player .local-check/watermark-native Watermark
```

## Sealed outputs

- `*-salt-contact.json` records C4/A2 and C7/A2 on both mark assignments through tick 60. At each tick, both actors independently aim at the other’s centre. The roster tests use a duel, an occupied 16-player room, and 14 otherwise occupied rooms that omit one parked player each. Actual health and armor changes identify who received each accepted shot. These are independent firing opportunities for standing Fitter players. Walking yaw is recorded separately from aim yaw.
- For rendering, start with `rosterAtSpawn` and replace the two moving players with the current frame’s `occupiedMovers`. The frame includes both directional rays, the struck faces, intersected player cylinders and actual recipients. The `omittedSeats` map identifies each individual removal. The `cyanMovesAlone` and `amberMovesAlone` controls hold the other racer at spawn.
- `*-salt-tracks.json.gz` contains all 32 signed deck walks. Use the top-level `fields` list to decode each tick’s position, walking yaw, steering input, surface and apportioned time. Tick zero is spawn. Each subsequent row is the end of one 1/60 s movement step. An independent native walker must reproduce every coordinate.
- `*-salt-openings.json` includes the 128 paired races and inclusive sight windows through the later player’s first deck entry. Every first sight and arrival must match Splice’s archived matrix. `*-salt-returns.json` checks the signed route from Salt peaks through the drawer and receiver, both floor bypasses, the Paper drawer and Dish reader approaches, 32 team/seat/stance doorway routes and both native patrols. The physical results must match the Counterfoil archive.
- `*-salt.json` summarizes timings, mark reversals, actual recipients and their distance along the aim ray. The two cabinet-edge clearances are in millimetres, with a positive value putting the ray clear of the solid. `comparison.json` records publication identities and requires identical poses, route inputs, sight windows, room outcomes, physical visits and patrol turns across both builds.
