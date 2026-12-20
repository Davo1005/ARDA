# Spindle Quay · The 97 ms approach

[Results](comparison.json) · [95 and 96 ms original visits](before-extra.json.gz) · [Changed visits](changes.json.gz) · [Replay driver](../../../../qa/fairlead_sweep.py)

Fairlead clears **856 wall contacts** on the approach to the eastern loft. The 97 ms schedule accounts for 520. Extending the test to 95 and 96 ms revealed another 336 on Undertow. Fairlead eliminates all of them without a change to the arrival clocks or cell plans. These are targeted visits by a single bot on a quiet map.

## Where the wall contacts occur

Cyan 5 heads to the eastern sailmaker’s loft on a repeating 3, *n*, 36, 100, 5, 43, 2, 56 ms schedule. The driver replaces one interval at *reference − phase*. Step numbers start at zero. Each case runs both facing the direction of travel and with fixed aim.

Each pair of second intervals has 25,600 visits, covering eight references, every replacement from 1 to 100 ms, eight starting phases and both headings. The references are 198, 199, 200, 201, 207, 208, 209 and 210. The driver checks that each replacement is reached and reconstructs elapsed time for every visit. The 256 original-duration checks in each grid must match the corresponding repeating clock.

Below are all combinations that touch wall 40 on Undertow. Each affected visit has one contact. The last column includes both headings.

| Second interval | Reference | Replacement in ms | Phases | Visits |
|---:|---:|---|---|---:|
| 95 | 198 | 57–64 or 100 | 2, 3 | 36 |
| 95 | 200 | 56–67 | 2, 3 | 48 |
| 95 | 201 | 11–16 | 4, 5 | 24 |
| 96 | 198 | 28–45 or 60–69 | 2, 3 | 112 |
| 96 | 199 | 82–100 | 2, 3 | 76 |
| 96 | 200 | 61–70 | 2, 3 | 40 |
| 97 | 198 | 38–63 | 2, 3 | 104 |
| 97 | 199 | 94–100 | 2, 3 | 28 |
| 97 | 200 | 43–65 | 2, 3 | 92 |
| 97 | 207 | 94–100 | 4–7 | 56 |
| 97 | 208 | 43–65 | 4–7 | 184 |
| 97 | 210 | 94–100 | 4–7 | 56 |

On Undertow all 520 events on the 97 ms clock occur during a 100 ms update while targeting navigation cell 75. At 95 and 96 ms, 272 contacts occur during that long update and another 64 during the following 5 ms update toward cell 76. In all 856 cases the Z movement stops on the expanded wall face at 3.64995 m. The verifier checks the start and end of each recorded movement against the wall bounds and 450 mm player radius.

## Both builds and previously clear visits

| Second interval | Visits | Undertow contacts | Fairlead contacts | Only contacts changed | Only final distance changed |
|---|---:|---:|---:|---:|---:|
| 95 ms | 12,800 | 108 | 0 | 108 | 0 |
| 96 ms | 12,800 | 228 | 0 | 228 | 224 |
| 97 ms | 12,800 | 520 | 0 | 520 | 0 |
| 98 ms | 12,800 | 0 | 0 | 0 | 0 |
| 99 ms | 12,800 | 0 | 0 | 0 | 0 |
| 100 ms | 12,800 | 0 | 0 | 0 | 0 |

Among 76,800 single-change visits, 75,720 result records agree in full. For the 224 differences on previously clear visits, the final distance to the room centre changes by at most 2.7 × 10⁻¹⁵ m. All recorded plans, arrival steps and elapsed times match. These are route results. The intervening movement changes at the corner.

The separate 25,600 repeating clocks sample every integer second interval from 1 to 100 ms, every seat on both teams and both headings at eight starting phases. All results match. The original 2,048 visits across both lofts match, as do all 3,456 [historical variations](../../breakwater/traces/before-stress.json.gz) and the eastern loft’s 20,554 [60 Hz samples](../../keelturn/traces/after.json.gz).

The [Windlass probes](../../windlass/sweep/README.md) retain all 8,640 records, including the 52 arrival times that [Undertow](../../undertow/quay/README.md) restored against Eyelet. The remaining 72 visits still finish one cycle later than Eyelet. The probes overlap the 99/100 grid in 1,920 cases. These controls and the unchanged intervals repeat visits, so the suite totals overlap.

## Repeat

Use Python 3.10 or newer to restore and verify the archived tables offline from the repository root.

```text
python -B -X utf8 game/qa/fairlead_sweep.py verify
```

The fresh Undertow run reproduces all seven recorded publication hashes in [the earlier archive](../../undertow/quay/release.json). The verifier reconstructs those controls from earlier records and adds the complete 95/96 measurements. It applies the changed Fairlead rows, then recomputes the report and both sets of hashes.

A new recording needs the .NET 10 SDK and separate Release publications with their web assets. The final command verifies a copy in the scratch folder.

```text
python -B -X utf8 game/qa/fairlead_sweep.py before .local-check/undertow-live
python -B -X utf8 game/qa/fairlead_sweep.py baseline
python -B -X utf8 game/qa/fairlead_sweep.py after .local-check/fairlead-live
python -B -X utf8 game/qa/fairlead_sweep.py compare
python -B -X utf8 game/qa/fairlead_sweep.py seal .local-check/fairlead-sweep/replay
```
