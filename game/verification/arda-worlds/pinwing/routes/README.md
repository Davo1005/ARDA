# Pinwing · Coil Market

## Live movement

Inkflight and Pinwing match after restoring the server and map stamps. Across the market, kitchen detour, print workshop and the additional doorway loop, each build completed 1,312 bot legs from all 16 seats. The 39,380 player updates include 1,790 sprint ticks. The published booth’s south pocket remains inaccessible to the planner, which stops about 2.15 m short on its separate proxy test.

The new loop follows the endpoints of all 38 original door shots. From the kitchen at (48.75, −5.05), turn through the opening at z=−3.66, step east to x=53.075 and head south to the lane target at z=−5.05. Continue to z=−11.36, pass the return shooter at x=48.75, then turn at x=44.71 and stop at z=−12.98. Reverse the same route.

| Native 60 Hz traversal per team | Out | Back | Least gap beyond player radius |
| --- | ---: | ---: | ---: |
| Walking | 618 | 618 | 199.75 mm |
| Crouched | 1,199 | 1,199 | 198.96 mm |
| Sprinting | 427 | 468 | 37.29 mm |

At the four signed positions, the server accepts the 450 mm player radius. The remaining floor-space margins are 990 and 435 mm along the kitchen sightline, then 641 and 200 mm for the return sightline. All 16 central torso probes hit intervening cover. The 256 doorway bot legs completed with one plan each and no wall contact.

## Shoulder clearance

The client test reads the published renderer in memory and uses its actual torso joint and 100 distinct mantle vertices. It replays slot 19 for all three models and both teams, in both directions. At 60 Hz the native root uses actual distance to estimate gait with a 2.4 m stride and a 6 m/s full-stride speed. The second pass feeds every third native frame to the client’s 20 Hz rival interpolator. Both sample the same render clock. These are deterministic poses, with separate wall and radius checks. The test covers server block dimensions, leaving artwork beyond those dimensions and player-to-player contacts outside its scope.

Each row covers 54,348 poses. The wall calculation separates the mantle’s transformed bounding box from each nearby solid. Any overlap triggers clipping of every added triangle against the box. A negative enclosing-circle gap alone does not establish wall penetration.

| Reaction | Maximum horizontal radius | Minimum box gap | Poses touching a wall |
| --- | ---: | ---: | ---: |
| Ordinary movement | 445.39 mm | 56.94 mm | 0 |
| Actual peak applied at every pose | 488.47 mm | 18.54 mm | 0 |
| Artificial strength 1 | 511.82 mm | −1.05 mm | 18 |

Both published reaction sources peak at 0.57923033 after 85.014 ms in their 240 ms envelope. The real peak extends the visual tip beyond the target radius but stays clear of the tested walls. The artificial value exceeds that maximum. It clips #101 in 12 native and 6 displayed sprint poses. This stress result cannot occur at that strength in ordinary play. The test samples the neutral and peak values separately and makes no claim about every intermediate animation.

## Opening depth

**Keep the published geometry.** At fixed 349 mm east of #108 and 25 mm west of #111, even filling both side faces leaves C8 exposed. At 400 ms C8 has reached z=−22.275 and made one wall contact. A1 still has 10 sampled headings and A8 has 12. Their rays miss the west extent by up to 87.23 and 87.80 mm. In reverse, C8 has zero successful headings to either seat across all 13 times. Changing depth within these two faces cannot intercept a line that already clears the full extent.

The 35 layouts include the original, previous two- and six-end controls, full-depth versions, and individual sweeps at the south, middle and north of each face. Depths include 10, 100, 250, 500, one millimetre short of full, and full (650 or 750 mm). The two former 100 mm placements supply their matching sweep points. The tests use in-memory copies only.

Each layout repeats 48 complete 60 Hz paths, including positions, heading, steering, arrival and both marks. All 1,680 matched the original. For each of the ten historical directions and two C8 reversals the room checks 109 static angles across four stance combinations and three models, then independent occupied-room pulses at 50 ms intervals through 600 ms. The two-end full depth matches the old 100 mm placement exactly on sampled recipients. It retains 1,746 of 13,080 historical stationary hits, 93 of 120 advancing hits and all four return hits. Two returns require a forced respawn because the opening shot was blocked. The reverse probes are additional controls. See `layouts.json` for the 400 ms margins, and `depth.json.gz` for masks, selected headings and all path comparisons.

Follow up by measuring when C8 first sees each rival during a lateral step from the stop. A wider cap already changed nine paths in [Inkflight](../../inkflight/routes/README.md). Avoid changing the shared collision or shot radius.

## Reproduce

From the repository root, use the .NET 10 SDK, Python 3 and Node 24, with both original publications available locally. The offline verifier only needs Python and the repository’s prior ledgers. Checks reuse the Goldfold, Gatefoil and Inkflight archives for the shared walks and 764 room checks.

```powershell
$check = 'game/qa/pinwing_routes.py'
$work = '.local-check/pinwing-nav'
$prior = '.local-check/inkflight-live'
$next = '.local-check/pinwing-live'
python -B $check before $prior
python -B $check sprint $prior before
python -B $check depth $prior before
python -B $check after $next
python -B $check sprint $next after
python -B $check depth $next after
node game/qa/pinwing_routes.mjs "$next/wwwroot" "$work/after" "$work/shoulder.json"
python -B $check seal "$work/reproduced"
python -B $check verify game/verification/arda-worlds/pinwing/routes
```
