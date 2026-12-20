# Shutterfin · comparison with Brassline

The [paired report](regression.json) records the released 310 mm opening at the east end of the new shutter. Across the sampled positions **no previously visible opponent disappeared from a view with a damaging shot**. The two games awarded damage to the same recipients in all 460,416 distinct stationary shot tests per build. Only two market modules and their compressed copies changed among client files.

## What the counter hides

At x 48.75 between z −5.05 and −8.09, the old standing view showed 4,862 equipped rival pixels in WebGL and 5,720 in reverse. Both now show zero, as does software. Across all nine original counter pairs, the number of views showing any rival fell from 59 to 5 out of 72 on each renderer. None of the 23,544 shots in these fixtures reached an opponent. The five remaining views show 31–91 WebGL pixels. They are `counter/5/amber/SS`, `counter/5/amber/CS` and `counter/6` through `counter/8` toward Amber with both players standing.

| Additional position pairs | Shots per build | Hits | Result |
| --- | ---: | ---: | --- |
| 14 east approaches | 36,624 | 0 | Blocked across the counter |
| 8 west approaches | 20,928 | 0 | Blocked past the bench |
| 5 along the counter | 13,080 | 12,960 | All 120 centre shots hit |
| 17 from the east door and back | 44,472 | 1,704 | All hits at offset headings from the door |

From (52, −3.66) facing (51.55, −8.09), the centre misses but 30 of 109 headings hit. None hit in reverse. Ten of the 17 doorway positions give at least one hit in each stance combination. The test re-aimed along the first, middle and last successful indices, removing duplicates. **All 108 sampled views still showed an opponent** at all three WebGL settings and in software.

The narrowest example was `gap/13/amber/CC/44`. From (52.095, −3.66) only heading 44 hit. The crouched view at that angle fell from 151 to 14 WebGL pixels and from 247 to 18 software depth samples. Moving the shooter another 5 mm east caused all 109 headings to miss. The report records counts in `coil.retargeted.samples`, positions in `coil.sideShots.pairs`, and shot sequences in `coil.sideShots.wayfinder`. The target team comes before the stance pair. The observer stance is first. Index 8 aims at the centre. The angles have unequal spacing, so fractions here are test results rather than hit probabilities.

## Coverage and limits

The occupied room places C1 and A1 at each pair and keeps the remaining 14 seats. Both directions, four stance pairings, three uniform models and 109 headings cover the 68 [original pairs](../../goldfold/checks/README.md) and 44 additional pairs. The 177,888 original shots, 115,104 added shots and 167,424 spawn shots count each fixture once. The renderer tests isolate an equipped rival at 480 × 270. Software counts include extra centre samples. A visible sample may belong to held equipment.

Of 3,888 WebGL masks and 1,296 software masks on the original and added lines and courier views, 738 and 244 respectively changed. Complete losses affected 333 WebGL masks and 112 software masks, all on lines with no accepted shot. The three WebGL settings count separately. All 400 Wayfinder centre hits retained visible opponents on both renderers. The 74 original and 49 additional floor readings matched.

Six older centred views still show no rival despite some successful offset shots. In both games `wayfinder/lane/0/a/SC` and `CC` hit at index 107. In `wayfinder/return/0/c`, all four stances hit at indices 16, 100–106 and 108. See the generated `before-damage.json` and `after-damage.json` under `local`. Only the new eastern gap was visually retested at the accepted offsets.

## Play and navigation

All 16 market couriers completed their round trips. The C2/A2 moving and waiting masks matched, including ticks 36–37 and both edges of post 109. The 92,160 moving sight checks agreed. Both builds passed the 31 ordinary room samples and four extra 90-second market matches. Activity totals vary with scheduling.

Across 24 worlds, both teams passed 384 starts, 150 cover objects, 2,368 bot visits, 384 pursuits and 3,072 opening races. All 286 paths retained 196,788 frames. All 22 walks retained 76 stops and 9,002 frames. The 24 story returns, 144 atlas photographs, 144 station frames and 720 station actor comparisons agreed. Background audio and footsteps start silent. Stored choices, mute, isolated steps, page changes and the waiting room passed.

## Repeat

Use PowerShell at the repository root with .NET 10, Node, Python 3.11+, Pillow, Playwright and Chrome. Serve Brassline and Shutterfin separately and substitute the publication paths and addresses.

```powershell
./game/qa/shutterfin_checks.ps1 -Before .local-check/brassline-live -Old http://127.0.0.1:7101 -After .local-check/shutterfin-release -New http://127.0.0.1:7165
```

This writes `.local-check/shutterfin-checks/verified/regression.json`. The archived run executed independent checks concurrently. The command runs them sequentially.
