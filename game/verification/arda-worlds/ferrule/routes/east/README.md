# East deck · moving away from a ledge

**Only the scratch assembly changes steering.** Spokeguard and Ferrule had identical measured departures. The prior [fixed parallel target](../../../spokeguard/east/README.md) recovered both failed plans but still counted 362 contacts. Every such start had a positive lateral impulse. The [new experiment](results.json) eliminated those contacts, at a substantial local cost.

| First plan, travel-facing | Reached | Contacts |
| --- | ---: | ---: |
| Live, either publication | 1,786 / 1,788 | 658 |
| Previous isolated target | 1,788 / 1,788 | 362 |
| Re-evaluate from current feet | 1,788 / 1,788 | 0 |

There are 149 starting offsets at 1 mm intervals, three 5 ms impulses, two axes and two rates. One axis transposes the entire deck and obstacle set. Each comparison repeats with travel-facing, a fixed diagonal, a rearward heading and a continuously swinging heading. The 7,152 paired plans kept the exact cell sequences. At each heading 890 arrivals were earlier, 896 unchanged and two missed first plans were recovered. A cleared first plan ends the test before a normal retry. An unsuccessful first attempt does not imply permanent obstruction.

## Why the previous target clipped

A positive impulse leaves 0.15 m/s of outward motion. The bot keeps drifting while it accelerates down the lane. At +74 mm its transverse offset reached 89.38 mm. A fixed target at its original offset now asks the bot to steer back toward the ledge. The native movement sweep clamps this inward component and registers a touch. A diagonal route probe at up to 23 cm spacing can also skip over a ledge end that is still beside the current feet.

The trial in [ferrule_nav.py](../../../../../qa/ferrule_nav.py) retests the short transverse step from the current feet on the first combined run. While that step is blocked, it aims parallel to the lane only if the parallel segment, correction at the far end and following turn are clear. The real cell still controls cursor advancement. The trial never increases the 75 mm arrival radius. It turned at tick 24 and arrived at 29 at 20 Hz. At 60 Hz it turned at 78 and arrived at 95. All sampled feet stayed grounded and legal at up to 6 m/s. The [live](original-facing.json.gz) and [experimental](experimental-facing.json.gz) records include full trajectories for the +74 mm outward starts with travel-facing.

The [16 team starts](live-seats.json.gz) reached the east stop before the measured departure. Fifteen touched the wall during the exit. [The isolated exits](experimental-seats.json.gz) all finished with no contact, 11 or 13 ticks earlier for those 15, at the same tick for the last seat. The separate approach to the stop still counted 15 contacts in both assemblies. All eleven prior Coalclay ledgers, including the blocked diagonal, 192 offsets and fourteen paired ping commands, matched after substituting the release identifiers.

## Cost and recommendation

[Raw batches](controls.json) record elapsed Stopwatch ticks, sample counts and timer frequency. Four fresh processes ran in live, trial, trial, live order with tiering disabled. Each made four warm-up passes then eleven measured passes through all 16 seats. Timers surround Steer only. Results are median batch nanoseconds per call, including timer overhead. These local samples are descriptive.

| Leg | Live runs | Trial runs |
| --- | ---: | ---: |
| Approach | 102, 104 | 141, 113 |
| Exit beside the deck | 122, 110 | 2,679, 2,198 |
| Open aisle outward | 102, 102 | 125, 113 |
| Open aisle back | 111, 103 | 130, 114 |

Repeated sweeps on the deck cost about 20 times as much per call. The two open aisle routes provide ordinary controls. They did not reproduce the long initial merge beside the deck. Try reusing a proven parallel segment only while the same plan and cursor advance monotonically inside it, the transverse coordinate and floor are unchanged, and the far turn is still valid. Retest transverse clearance at the actual feet. Invalidate on lateral drift, push, replan, floor change, overshoot or a different turn. Once free of the ledge, check the diagonal again before recentering. Keep the existing fallback if the parallel exit is unsafe. Test slower movement, a second obstacle beyond the ledge, knockback and all-world timings before considering a gameplay change.

## Reproduce

At the Ferrule revision, use a fresh scratch folder and the original published packages from the repository root. The trial builder copies server sources under `.local-check/ferrule-nav/src`, applies one BotRoute experiment to that copy and pairs it with Spokeguard's assets. Both axes reuse [the previous fixture](../../../../../qa/spokeguard_axis.cs). The separate [timer](../../../../../qa/ferrule_nav.cs) uses real team starts. Archive checks use the existing Spokeguard and Imprint evidence.

```powershell
$w = '.local-check/ferrule-nav'
$live = '.local-check/ferrule-rack'
$old = '.local-check/spokeguard-tools'
python -B game/qa/ferrule_nav.py build $old
python -B game/qa/ferrule_nav.py original $old
python -B game/qa/ferrule_nav.py live $live
python -B game/qa/ferrule_nav.py experimental "$w/variant"
python -B game/qa/imprint_nav.py after "$w/variant" "$w/coal"
python -B game/qa/ferrule_nav_results.py bench $live
python -B game/qa/ferrule_nav_results.py seal "$w/east"
python -B game/qa/ferrule_nav_results.py verify game/verification/arda-worlds/ferrule/routes/east
```
