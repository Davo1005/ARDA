# Rain Gardens, both sides of the corner

The first damage opportunity depends on who fires. In a paired pass, A7's shot at heading 101 reaches C6 on tick 11. With the same feet on the ground and the local roles swapped, C6 first reaches A7 on tick 19. Mirroring C6's aim to the other side of the target moves that first hit to tick 13.

| Shooter and aim | Forward hit ticks | Return hit ticks | Forward gap before and at opening |
| --- | --- | --- | --- |
| A7 to C6, 101 | 11–22 | 0–11 | −41.54 to +17.45 mm |
| C6 to A7, 101 | 19–22 | 0–3 | −41.57 to +17.41 mm |
| C6 to A7, mirrored | 13–22 | 0–9 | −12.39 to +47.51 mm |
| A7 to C6, mirrored | 21–22 | 0–1 | −12.43 to +47.47 mm |

These inclusive intervals describe independent accepted shots with both players stepping together. When only C6 moved, heading 101 never opened toward A7 during the test. With the two players moving in opposite directions, the forward A7 shot at heading 101 started open and closed after tick 12. The [full table](comparison.json) records all three movement patterns. Both models and all four stance pairs agreed on the damage windows. The browser captures test when each player can see the other separately.

## What moved

Both players start on their assigned team. The signed direction is fixed to the ground across the A7-to-C6 sight line. A device move places each walking player 70 cm from spawn. Six simulated ticks bring the player to 3 m/s using half forward-and-strafe input while standing and full input while crouched. At 60 Hz the measured ticks 0–22 cover −55 to +55 cm in 5 cm steps. The return uses reversed inputs and a fresh acceleration. Tick 11 puts both players at their original positions.

Heading 101 places the target centre 40 cm off the horizontal aim line. The mirror reverses the offset. Each shooter aims from their own position, so the two lines need not coincide. Positive gap means that the pulse clears the north edge at the west face of cover 17. The game also tests the full finite path to the hit cylinder. The damage record comes from actual health or armour loss in a 16-player room. A fresh room for each tick isolates movement from the two accepted shots. These probes do not represent automatic fire.

## Data and replay

[Native frames](native.json.gz) include all 16 spawn poses for each model, six acceleration ticks and 23 scored positions per track. [Renderer inputs](poses.json.gz) combine the local camera, 15 peers and a separate interpolated target. The exact target retains the same sampled gait as the delayed one. The published animation receives positions at 20 Hz, so the moving target trails by 15 cm from tick 3. The sign follows the target's direction. No body or colour visibility is inferred from that delay.

The two publications matched across all [Sunshower](../../sunshower/native/summary.json) controls and the new trajectories. Per build, the original 4,360 static and 3,680 moving probes yielded 736 and 1,976 hits. The additional 4,416 probes yielded 1,072 hits. The totals include repeated headings for comparison. The archive stores one compressed copy of the matching pose data and the original hashes for both publications.

With Python, Node and .NET 10, run the following commands from the repository root. Use the last command alone to verify the archived results.

```powershell
python -B game/qa/underleaf_rooms.py before .local-check/drawell-well .local-check/underleaf-rooms
python -B game/qa/underleaf_rooms.py after .local-check/underleaf-bed .local-check/underleaf-rooms
python -B game/qa/underleaf_rooms.py seal .local-check/underleaf-rooms .local-check/underleaf-rooms/report
python -B game/qa/underleaf_rooms.py verify game/verification/arda-worlds/underleaf/rooms
```
