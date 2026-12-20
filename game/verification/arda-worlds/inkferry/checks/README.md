# Inkferry · match and route checks

[The paired receipt](regression.json) records Kilnmark and Inkferry. The game files that changed under wwwroot were the three Rime Ferry scene modules and their compressed copies, plus two atlas images. The other 142 images, 23 map files, shared layout and both renderers retained their hashes.

## Ticket office to bridge

The 53 position pairs cover the ticket window, waiting porch, chart table, quay, print room entrance, relief bench and bridge door. Native checks place the two rivals on walkable ground and keep the other 14 seats occupied. In both directions the checks use all four standing and crouching combinations, with 109 yaw offsets apiece. The 46,216 shots produced the same recipients in both builds. At the centre angle, 284 shots hit the named player, 20 struck another player and 120 missed. The separate 167,424 spawn shots caused no damage.

The renderer checks isolate one rival against world depth. All 284 intended centre hits had a visible rival on every tested backend and detail level. They measure the actor including held equipment. Across the local pairs and channel controls, 1,800 WebGL masks at three detail settings, their clear-depth references, 600 software depth masks and 74 floor probes matched. Canvas counts include extra focus samples, so they are not interchangeable with WebGL pixel counts.

## Why the channel still blocks a visible rival

At tick 320 with C7 heading to A and A8 to B, the standing C7 camera shows 1,378 covered WebGL pixels at full detail. The reverse camera shows 1,468. Yet the native shot and sight tests in both directions stop at channel block 19. Its 0.1 m body blocks by footprint here even with the tested line 1.5103 m high. The line passes 497.3968 mm inside its south-east corner. It clears by 29.6776 mm the next tick. Both mark assignments open at tick 321 while moving and 322 if C7 holds the first deck position. The discrepancy is present in both publications.

The receipt includes the moving and held margins under `ferry.windowEdges`, and standing counts in WebGL, Canvas order under `ferry.rigs.channelStanding`. Camera and opponent positions use the 60 Hz native trace. Rival animation uses 20 Hz snapshots. The crouched target substitutions test visual coverage only. The full arrival check retained 12,526 samples, 128 races and 38 patrol legs per team. All 92,160 directional movement probes matched.

## Common checks

The standard suite ran 31 active rooms and four additional 90-second rooms on Rime Ferry per build. Room activity varies with scheduling. Both teams retained access across all 24 worlds, 384 spawn seats, 150 cover positions, 2,368 fixed visits and 384 pursuits. All 3,072 opening races matched. The 22 walks retained 76 stops and 9,002 frames, and the 286 directed paths matched over 196,788 frames. Audio tests cover silent ambient and step defaults, saved choices, waiting-room mute and stopping sound on navigation.

All 720 station actor masks matched. Of 144 inspection frames, only the normal Sluice lock image changed. A separate cold-page check at 480 × 270 compared empty and occupied renders at the same machine position. It found 637 changed WebGL pixels and 564 changed Canvas pixels, all outside the rival contribution. The occupied-minus-empty sets retained all 11,861 WebGL and 11,658 Canvas pixels respectively. The receipt keeps these isolated hashes separately from those captured during the full tour.

## Repeat

Use the repository root with PowerShell, .NET 10, Node, Python 3.11+, Pillow and Playwright with Chrome. Serve the two isolated published games at the indicated addresses. Keep the generated scratch directory outside the published games.

```powershell
./game/qa/inkferry_checks.ps1 -Before .local-check/kilnmark-run -Old http://127.0.0.1:7101 -After .local-check/inkferry-live -New http://127.0.0.1:7122 -Scratch .local-check/inkferry-checks/final
```

The runner writes `verified/regression.json` inside the scratch directory. The paired release run reused the captured Kilnmark inputs and ran independent checks concurrently. The command above regenerates both sides sequentially.
