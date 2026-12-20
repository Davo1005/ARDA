# Salt Archive, braking at the deck

A2 enters mark A on tick 239 while C5 runs to B. Releasing the key on the next simulation step carries A2 another 30 cm. The last moving sample is 245 and the first stationary one is 246. Skipping the move step instead holds A2 in place. That difference lets C5 and A2 reach each other **one tick earlier under braking**, about 16.7 ms at 60 Hz.

| A2 after entry | Previous clearance | Reopening tick | Clearance on reopening | A2 reaches C7 in the late window |
| --- | ---: | ---: | ---: | --- |
| Continue to mark | −27.5621 mm | 268 | +18.6080 mm | None |
| Release movement | −43.0032 mm | 313 | +22.7505 mm | 311–312 |
| Freeze at entry | −25.7036 mm | 314 | +40.7622 mm | 310–313 |

Clearance is the signed horizontal distance east of shelf 18 at its south face. Reopening refers to the late exchange from tick 262 onward. There is also contact near spawn.

## Why the farther player takes the hit

At braking tick 312 A2 aims at C5 from the raised deck. The game checks each candidate at the same horizontal bearing and computes a slope to that candidate’s torso. The shelf is 1.85 m high. The line to C5 enters it at 1.653 m. The line to C7 passes above the shelf, from 1.948 to 1.943 m. C7 is **farther away** at 25.33 m along the aim direction, compared with 16.09 m for C5. Removing C7 leaves no recipient. One tick later both qualify and C5 takes priority. From tick 315, removing C5 in the braking and frozen controls gives the shot to C6.

[Room replay](reopening.json) repeats the 236 Wellmark snapshots. Each tests both firing directions with just the two rivals and again with the full roster. All 944 commands were accepted. At 15 snapshots the occupied room and duel differed. [Exclusions](exclusions.json) adds 204 independent A2 shots at ticks 304–320, four rooms per policy and tick. These keep everyone, remove C5, remove C7, or remove both. The original aim and all other positions stay fixed. The receipt retains projected distances for C5, C6 and C7 and the ordered eligible set from all eight opponents.

[Poses](poses.json.gz) contains 321 pre-fire frames per policy and all 16 seats. C5 and A2 use native route commands. The remaining players stand at spawn. Everyone uses Fitter with the default rifle. `players` preserves movement yaw and `aim` supplies the independent shot bearings in radians. A frozen pose has no movement command. Unmeasured frames have null shot fields. These receipts measure native movement and damage. Screen visibility and interpolation are separate browser tests.

## Reproduce

Run from the repository root with Python and the .NET 10 SDK. The first two commands build independent checks against each publication. The last two compare the results and verify the compact records against [Wellmark](../../wellmark/native/after-reopening.json). Run only the final command to verify the archived records.

```powershell
python -B game/qa/drawell_rooms.py before .local-check/frond-brass .local-check/drawell-rooms
python -B game/qa/drawell_rooms.py after .local-check/drawell-well .local-check/drawell-rooms
python -B game/qa/drawell_rooms.py seal .local-check/drawell-rooms .local-check/drawell-rooms/report
python -B game/qa/drawell_rooms.py verify game/verification/arda-worlds/drawell/rooms
```
