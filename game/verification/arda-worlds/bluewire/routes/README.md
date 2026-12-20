# Bluewire · Cerulean Lift

The south enamel tie puts a visible surface on eight previously empty shot lines. Both team assignments gained the same four contacts. The 44 cm collision square, damage and routes stayed fixed between Gillmark and the final Bluewire publication.

## Crossing the lamp

| Test | Gillmark | Bluewire |
| --- | ---: | ---: |
| Lines through lamp block 78 | 2,376 | 2,376 |
| Cross shaft or frame | 1,038 | 1,046 |
| Cross neither | 1,338 | 1,330 |
| Clear of the lamp, painted base and frame on server-clear lines | 94,668 | 94,668 |

The test casts the 118,043 finite torso segments in both directions. Each line counts once per tick and assignment in the table. The original 544 frame triangles and placement match. The twelve new triangles form a 408 × 8 × 6 mm bar centred at (6.55, 1.979, −20.31). Of 20 lines through the bar, 12 already touched the shaft or frame.

* **C8 and A6** now meet metal on every blocked tick from 29 through 35. The tie adds 30, 31 and 33. In the occupied room C8 aiming at A6 hits A3 instead on 28 and 36–38. Removing A3 restores the shot to A6. Both targets are in reach on 38 and 39. A6 passes A3 along the aim line between those ticks. A6 can hit C8 in reverse on 28 and 36–38.
* **C7 and A8** meet the south face at tick 124, only 0.1073 mm below the top edge. In reverse the line enters through the top. Both directions strike block 78 first on 124 and hit the opponent on 125.
* Gaps remain at 29 against moving A3 and 34 when aiming directly at stationary A3. Both are blocked. The finite-segment test characterizes surfaces. A player can still see part of a rival through an opening.

Of 7,808 original room pulses, 3,344 reached the intended player, 112 reached a bystander and 4,352 missed. None of the successful segments to the actual recipient crossed the lamp models. An additional 848 accepted pulses per build replay 212 movement samples with both shooters in duels and full rooms. These include repeated focus controls and the prospective northern cases below.

## Access

Both teams retained 27,519 recorded positions, 128 deck races with the original 63/65 split, 200 directed routes, 28 room visits, 24 sight checks, 16 ramp and level crossings and two 13-leg bot patrols. All 16 starts completed 11 guide states and the return in both stances. Eight delivery circuits covered 84 stops, both tram approaches and 16 stair traversals. They had no wall contacts or replans. Maximum return error was 1.96 mm rounded up.

## Isolated north study

[This separate calculation](isolated-north.json) tests a prospective 408 × 4 × 6 mm strip at (6.55, 1.21, −19.89). It is outside the published scene. On the same tracks it intersects 82 additional blocked lines, compared with 76 west, 46 south and 40 east. Heights between 1 and 16 mm at the sampled gauges gave the same 82 new contacts. All run level at 1.21 m and strike block 78 first from either direction. The strip sits inside the solid box and misses all 3,456 successful original pulses.

Per assignment, C6/A6 contributes ticks 407–427. C6/A8 contributes 398, 403, 405–415, 425–430 and 433. Both mark orders are counted. These repeated frames span 41 distinct poses. Check the affected views for readable colour and preserved silhouettes before considering another tie.

## Replay

Run at the repository root with Python, Node 22+ and .NET 10. The last command works offline using Python and the checked-in evidence.

```powershell
$q = 'game/qa/bluewire_routes.py'
python -B $q before .local-check/gillmark-key-live
python -B $q after .local-check/bluewire-lift-live
python -B $q seal .local-check/bluewire-nav/replay
python -B $q verify game/verification/arda-worlds/bluewire/routes
```

The native runners consume the actual published builds. [Comparison](comparison.json) stores their checksums. Verification reconstructs the seven original [Wickglass ledgers](../../wickglass/native/) using the recorded release, revision and server fields and checks the full-precision trajectory separately. Both packages reproduce the [Fanlight delivery](../../fanlight/routes/) and Gillmark reproduces its lamp lines. [Bluewire lines](lines.json.gz), [the two directed face checks](tie.json) and [the additional room samples](direct.json.gz) retain the measured details. The extra samples are stored once after verifying both builds against the same records.
