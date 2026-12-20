# Northreed · Cerulean Lift

Both teams can still use the same routes, the game still blocks the same shots, and the lower north tie now crosses 82 more of those blocked lines. The published mesh adds twelve triangles. Its 408 × 8 × 6 mm span sits at (6.55, 1.21, −19.89), inside lamp block 78.

## Crossing the lamp

| Per 128 deck assignments | Bluewire | 4 mm trial | 8 mm final |
| --- | ---: | ---: | ---: |
| Server-clear lines touching lamp models | 0 of 94,668 | 0 | 0 |
| Lines through the collision box | 2,376 | 2,376 | 2,376 |
| Cross the shaft or frame | 1,046 | 1,128 | 1,128 |
| Cross neither | 1,330 | 1,248 | 1,248 |

Each of 118,043 torso segments was checked in both directions and counted once. Of the 166 that intersect the new tie, 84 already crossed other lamp surfaces. For each mark assignment, C6/A6 adds ticks 407–427 and C6/A8 adds 398, 403, 405–415, 425–430 and 433. All 82 have block 78 as the first obstacle for both shooters, with no damage in full rooms or duels.

The 4 mm trial and the final 8 mm build give the same contact set, including all eight prior south additions. [Precision records](precision.json.gz) store both directions for each tie contact. Vertex packing uses Float32 and preserves native endpoints. Margin means distance to the nearest edge on the entry face, ignoring the face plane itself. For the 82 new contacts the final minimum is 4 mm in both directions, or 3.999987 mm with packed vertices. The pilot gave 2 mm and 2.000012 mm respectively. The sensitive south crossing C7/A8 on 124 still has 0.10735 mm packed clearance from cyan and 1.45524 mm in reverse. The shot opens on 125. See [the pilot](trial-four.json.gz) for the 4 mm build.

## Room and travel controls

The 7,808 original pulses per build yielded 3,344 intended hits, 112 interceptions and 4,352 misses. All successful shots cleared the models up to the actual recipient's cylinder. For C8 aiming at moving A6, A3 intercepts at 28 and 36–38. Omitting A3 restores A6. At 39 A6 overtakes the parked player along the aim line. Both ties leave these results intact. The [additional 848 pulses](../../bluewire/routes/direct.json.gz) retain 80 intended hits, eight interceptions and 760 misses.

The 27,519 signed positions retain the 63/65 deck split, 200 routes, 28 room visits, 16 crossings, 24 sight checks and two 13-leg patrols. Both teams in both stances retained the 352 guide steps, 32 returns, eight delivery circuits and 16 stair runs. Neither tram approach needed a replan or hit a wall. Maximum delivery return error remains under 2 mm.

## Separate study for a lower south connection

[The isolated search](isolated-south.json) tests a possible future connection between the two south uprights. No proposed slab was added to the game. Among level straps sampled at 1 mm intervals, the strongest cluster is near y 1.212 m. The span uses x 6.346–6.754 and z −20.313 to −20.307.

A 4 mm strip at that height grazes 36 level lines. Float32 rounding lifts the bottom above those lines and leaves only eight of the predicted 44. A 5 mm strip retains all 44 with a packed minimum edge margin of 0.50004 mm. A 6 mm strip raises it to 1.00001 mm. Compare those two in moving views before deciding whether to add more metal.

[The supplemental room test](supplement.json.gz) covers 262 approach samples on the final build. All 44 first strike block 78 in both directions. The 1,048 shots include 72 intended hits and no interception. The prospective 6 mm slab misses those hits and the successful controls above. These tests measure line intersections and room damage. Player recognition and phone visibility require a separate rendering check.

## Repeat

From the repository root, use Python, Node 22 or newer and .NET 10. Supply the separate publications on disk. The last command runs offline without the publications.

```powershell
$q = 'game/qa/northreed_routes.py'
python -B $q before .local-check/bluewire-lift-live
python -B $q after .local-check/northreed-pre
python -B $q survey .local-check/northreed-pre
python -B $q keep .local-check/northreed-routes
python -B $q after .local-check/northreed-eight
python -B $q survey .local-check/northreed-eight
python -B $q seal .local-check/northreed-routes/replay
python -B $q verify game/verification/arda-worlds/northreed/routes
```

[Comparison](comparison.json) includes exact publication and input hashes. The verifier reconstructs unchanged [Wickglass tracks](../../wickglass/native/), [Fanlight delivery](../../fanlight/routes/) and [Bluewire room controls](../../bluewire/routes/) using publication identifiers. [Final lines](lines.json.gz) contain the new contact records. Every publication used its own server and delivered geometry.
