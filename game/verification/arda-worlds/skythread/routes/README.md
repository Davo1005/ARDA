# Skythread · routes and cover

## Rosevault on the two published servers

The baseline is Reedtip. The final replay uses Skythread on port 7201, including the narrow-screen sky correction. The first Skythread build is excluded. [Comparison](comparison.json) records the binary and world revisions, ledger hashes and paired checks. Matching station, cabinet and clockwork tapes are verified against Claywing, Nutfall and Pinion after restoring the build identifiers.

Both teams completed the 114.62 m walk via the clockmaker to Potters’ Lane, including the 30.90 m jar loop through both gates, and the reverse. The 28,995 standing and crouched steps preserved all 84 inspection visits. The narrowest gap was 25 mm beside the cabinet, 573.51 mm inside the loop. Sixteen bot seats made 800 one-plan arrivals without a wall contact. All 56 open and 56 covered lines, 41,760 gate samples, and 92 deliberate shoulder and jar approaches matched.

The painted cabinet turn retained 444.87 mm clearance across 2,524 player steps and 128 more bot legs. At 30 and 60 Hz the offset sweep retained 7,448 passes and eight stops just beyond the edge. The earlier clockwork trial also matched all 58 goals, 80 doorway controls and 171 bird poses.

## Coil Market · isolated return test

[Compare the two gate turns offline](return.html). These photographs use the Reedtip build at 5081. The trial changes a module only inside the test process. **Skythread leaves Coil Market untouched.**

All 30 successful shots flagged in Reedtip cross the timber on the south post of the fish gate. Faces 301 and 302 of `tokyo-umbrella-yard` extend to x 45.3585. Wall 99 begins at x 45.3600. Aiming across that extra 1.5 mm crosses 0.018–1.653 mm of wood, 447–553 mm ahead of the target cylinder. All 30 native shots damage C1. In 15 matched stances the level camera also points at the posed rival. In the other 15 the shot slopes to the rival’s torso while the level camera passes above or below. The original post intercepts both lines at all 30 headings.

**Recommendation for a separate visual change.** In `assets/worlds/tokyo/umbrella-yard.js`, function `yardGate`, line 36, retain both uprights, both caps, the stone feet and the full opening. Trim the outer face of the south timber at the fish gate only. The negative direction reverses the local depth axis. This keeps the inner face at x 45.5415 and puts the outer face exactly on the wall. The narrowest tested clear heading has 0.097 mm to spare.

```js
const inset = sign < 0 && direction < 0 ? .0015 : 0;
part("kasaTimber", u, 1.36, -inset / 2, .082, 2.72, .183 - inset);
```

| Real room classification | Original | Isolated trim |
|---|---:|---:|
| Damage, clear of earlier opaque triangles | 11,534 | 11,564 |
| Damage through an earlier opaque triangle | 30 | 0 |
| Cover stopped the shot and opaque art marks the stop | 78,320 | 78,320 |
| Tangent aim outside the cylinder | 804 | 804 |

The room sampled 109 headings at each of 832 states. Each 60 Hz sequence reverses direction after 16 ticks. All 89,884 available entries now use server-reported rays. They include 532 more tangents than the reconstructed Reedtip trace. Only the 30 intended outcomes change **visually**. The 546 open controls, kitchen shoulder, 72 counter probes and 310 mm counter recess hold. In `depth.json.gz` and `fit.json.gz`, `chart` uses `+` and `X` for clear and visually obstructed damage, `#` and `-` for marked and unmarked stops, and `?` where the cylinder was missed. `rows` includes actual poses, headings, adjacent steps, adjacent angle indices and centre controls. Depth uses horizontal travel in metres. Static intersection also records true 3D distance.

The 480 × 270 active-camera checks cover 218 equipped poses and 836 body-only poses in both WebGL and Canvas. All 656 original body masks matched their archived hashes per renderer. All 430 accepted views stayed visible in each renderer, including the kitchen glimpses. The trial increased coverage in 32 accepted WebGL views and 50 accepted Canvas views. No pose lost area or changed between hidden and visible. The 30 exact overlap masks were identical at this resolution. This is a small alignment issue. Physical phone perception remains untested.

## Repeat

From the repository root use the project .NET SDK, Node with module hooks, Python with Playwright and Pillow, and Chrome. Only the visual trial requires a running build, with Reedtip served at the address shown. Use separate publication folders. The original archive remains intact when replaying these steps.

```powershell
$script = "game/qa/skythread_routes.py"
$old = ".local-check/reedtip-brass-live"
python -B $script before $old
python -B $script after .local-check/skythread-sky-live
python -B $script coil $old before
python -B $script inspect http://127.0.0.1:5081 before
python -B $script inspect http://127.0.0.1:5081 before body
python -B $script inspect http://127.0.0.1:5081 before photos
python -B $script seal .local-check/skythread-nav/replay
```

For offline verification of the recorded comparison, use `python -B game/qa/skythread_routes.py verify game/verification/arda-worlds/skythread/routes`. No server or browser is needed for verification.
