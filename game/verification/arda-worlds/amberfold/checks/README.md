# Amberfold regression

Raincurl and Amberfold ran as separate .NET 10 publications. Rosevault alone changed revision. [Recorded results](regression.json) use one-based seat labels. The only authored map edits moved A3 and A7 east by 36 and 38 mm respectively.

## Shots and visibility

The [occupied-room fixture](../../../../qa/claywing_checks.cs) fires 109 angles with three character models and four stance pairs. A dot means a miss, an asterisk the intended target and a number the actual intervening enemy seat.

| Probe | Raincurl | Amberfold |
| --- | ---: | ---: |
| Damaging spawn shots out of 167,424 | 4,044 | 2,652 |
| Damaging centre shots out of 1,536 at spawn | 24 | 0 |
| Local centre hits out of 2,784 | 1,872 | 1,872 |
| Occupied misses in 488 moving shots | 4 | 22 |

At spawn all 1,392 changed outcomes became misses. No damage transferred to a different seat there. After movement, C1 and C5 aiming at A7 can still hit A3 from ticks 1 and 2 respectively. A7 first lands a return shot on tick 4. The only lost silhouettes among the 6,144 WebGL and software checks occurred looking back from A7 at ticks 0 and 1. Neither shot hit then.

Across 303,456 **local** shots, 60 changed from hitting A7 to hitting the intended A1. C1 stood at (−2, 12) with A1 at (−2, 17). The affected offsets were +70, +80, +90 and +100 mm on the chord sweep and +108 mm on the lateral sweep. With the other 14 players present, adding A1 changed at least 2,749 WebGL pixels and 2,650 software pixels in each of those 60 views at 480 × 270. At the near platform corner, 12 more shots that previously reached A7 now miss. No previously missing local shot hit anyone.

## Approaches and pursuit

The 128 paired deck races stayed 64–64, with median first entry at 5.783 seconds. Median first contact moved from 1.992 to 2.025 seconds. On each of five fixed routes A3 took two extra ticks and A7 three. The four team and stance circuits and 106 patrol turns matched. All 416 door and 96 shelter returns finished within 2 mm of the assigned start.

| Pursuer | First sight in ticks | Arrival in ticks |
| --- | ---: | ---: |
| C3 | 330 → 145 | 541 → 508 |
| C7 | 358 → 171 | 697 → 603 |
| A3 | 202 → 203 | 689 → 674 |
| A7 | 226 → 228 | 815 → 858 |

Over 2,211,840 directional samples, 224 became blocked and 144 opened. All changes involved A3 or A7. The fixed-start sight checker rejects any changed trajectory. We compared the two native traces directly, allowing movement differences only for the two edited seats. The city balance tool requires identical base maps, so each publication used its own map for the base-to-sector test. Both spawn sight matrices remained zero.

## Release controls

All 24 worlds passed access checks for 384 starts, 150 cover positions, 96 deck rays, 2,368 fixed visits without wall contact and 384 successful pursuits with six existing wall contacts. All three bots used devices in each of four 90-second Rosevault rooms per build. These elapsed-time matches vary between runs. No human win-rate claims follow from the bot tests.

Only the 132-face sorter mesh changed. The 480 static views, 139,152 floor checks and 48 lighting headings passed. We replayed 22 walks and 286 directed paths. On keyboard and emulated touch, Station walk, Radio link and Sorter pause passed resume or return checks. Both optional sound layers began silent. Saved settings, isolated steps, standing turns, mute and tab hiding passed.

## Repeat

Serve the two publications separately. From the repository root with Python 3.11+, Playwright, Pillow, Chrome, Node 22+ and .NET 10, run the [comparison](../../../../qa/amberfold_checks.py) using their actual addresses.

```powershell
python -B game/qa/amberfold_checks.py .local-check/raincurl-live .local-check/amberfold-live .local-check/amberfold-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7294
```

The suites can also run in sequence with `--suite native`, `--suite browser`, then `--suite verify`. The report goes to `verified/regression.json` under scratch.
