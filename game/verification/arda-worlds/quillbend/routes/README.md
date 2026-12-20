# Quillbend · the Book walk turn

After leaving the workroom, follow the eastward arrow until it points south. The second via point toward Tram Lane Book Exchange moved 15 cm east to X −13.40, Z 20.20. The next point stays at X −13.55, Z 14.85. A byte comparison of the two published walk modules found just that one change. The three destinations, labels, saved checkpoint and restart rules remain the same.

The guide advances within 55 cm of the point. Previously it could turn at X −14.10. Rail 36 ends at X −14.44, which puts a player with a 45 cm radius at the limit at X −13.99. The new earliest possible cue at X −13.95 leaves **4 cm of clearance**.

## Turn checks

The fixed-step test runs the published guide and camera. It supplies fields for the guide’s display and loads the workroom checkpoint. Each test starts after the first kitchen waypoint. It follows the rounded arrow with the same key thresholds as the browser driver, updating each simulation tick. Reaching the next via within three seconds counts as a pass.

| Start series | 30 Hz blocked | 60 Hz blocked |
| --- | ---: | ---: |
| Imprint, X −14.09 through −13.55 | 10 of 55 | 10 of 55 |
| Quillbend, same positions | 0 of 55 | 0 of 55 |
| Quillbend, X −13.94 through −13.40 | 0 of 55 | 0 of 55 |

Of the ten old failures at each rate, four reached the north rail at Z 19.01 and six stopped against the end rail at Z 18.95. At the same starting X −14.045, the new arrow keeps the visitor moving east for one more tick. The turn begins at X −13.845 at 30 Hz and X −13.945 at 60 Hz. The next via is reached on ticks 26 and 51 respectively. See the [earlier](before-turn.json) and [new](after-turn.json) camera tracks under `samples`. The heading is the relative arrow in degrees and yaw is the absolute camera heading in radians.

The larger sweep varies the 55 original positions across five entry depths from −40 to +40 cm, three speeds and 24, 30, 60, 90 and 120 Hz. It includes the two original fixed-step controls. Of 4,125 trials per build, Imprint stopped 134 times walking, 132 running and 148 crouching. Quillbend cleared all 4,125. The [original](before-pace.json) and [current](after-pace.json) rows retain the blocked starting coordinates.

## Real-time controls

The unmodified browser driver completed all three stops on **both** releases in these real-time runs. The original problem depends on where a frame lands. The fixed starts reproduce it reliably. The driver hid and reopened the walk, resumed at the first stop, reloaded the completed walk and restarted. No additional step was supplied. Touch used Chrome emulation at 320 × 568. See the [browser results](browser.json), [keyboard before](before-keyboard.png), [keyboard after](after-keyboard.png), [touch before](before-touch.png) and [touch after](after-touch.png).

The arena responses matched on blocks, walk surfaces, room locations and boundaries. In [the new mesh](paint.json), all 84 pavement faces lie below floor level. All 72 fascia faces are at least 2.521 m high. No part can intersect a ground-level torso line between the six supported standing and crouching heights. This bound does not cover shots from a raised deck.

## Repeat

Use Node, Python 3.10 or newer, Playwright and Chrome. The first server should serve Imprint and the second should serve Quillbend. The baseline runner invokes the original driver separately for each control type so an early wall stop can be recorded. The release uses the original CLI directly.

```powershell
$w = '.local-check/quillbend-nav'
$old = 'http://127.0.0.1:5081'
$new = 'http://127.0.0.1:7012'
node game/qa/quillbend_nav.mjs .local-check/imprint-press/wwwroot "$w/before" before
node game/qa/quillbend_nav.mjs .local-check/quillbend-rail/wwwroot "$w/after" after
python -B -X utf8 game/qa/quillbend_nav.py $old "$w/before"
python -B -X utf8 game/qa/station_walk_check.py $new --world melbourne --channel chrome --evidence "$w/after/direct"
python -B game/qa/quillbend_nav_verify.py $w "$w/report" $old $new
python -B game/qa/quillbend_nav_verify.py game/verification/arda-worlds/quillbend/routes
```

The final command checks the retained results offline.

## Separate follow-up · Coalclay marked plans

The [allocation probe](allocations.json) uses the Imprint server only. It repeats the three departure positions from [the prior room measurements](../../imprint/routes/). For each operation it warms up 20 times, then measures 100 repetitions with `GC.GetAllocatedBytesForCurrentThread`. Setup is outside the measured section. The bot stays still between plan and steering calls.

| Bytes per operation | Plan | First steering call | Following steering call | Combined first cost |
| --- | ---: | ---: | ---: | ---: |
| Outside the arrival radius | 2,600 | 0 | 0 | 2,600 |
| Clear reused anchor | 2,120 | 3,360 | 0 | 5,480 |
| Blocked reused anchor | 1,800 | 4,320 | 0 | 6,120 |

The clear sweep takes 21 samples. The blocked route takes five samples before the obstruction, two to the corrected point and twenty on the exit. Each sample here accounts for 160 bytes. A ground-height lookup, two wall sweeps and two surface sweeps each allocate 32 bytes. Traversing the same two read-only collections alone allocated 64 bytes with `foreach` and zero with indexed traversal. Both sums agreed.

The next test should try indexed iteration in those three queries while preserving all existing collision operations and ordering. Measure again against the full arrival, cover and ping controls. These results establish a possible optimization. They do not demonstrate reduced game cost.

Use the .NET 10 SDK from a separate PowerShell session to reproduce the Imprint probe.

```powershell
$w = '.local-check/quillbend-nav'
$game = (Resolve-Path '.local-check/imprint-press').Path
$env:DOTNET_TieredCompilation = '0'
dotnet build game/qa/quillbend_nav_cost.csproj -c Release --artifacts-path "$w/bench/obj" -o "$w/bench/bin" "-p:GameDir=$game"
dotnet "$w/bench/bin/BotNavigationChecks.dll" $game "$w/allocations.json"
```
