# Roundtrip • two players, two modes

Two independent Chrome profiles played Switchyard through the normal 1v1 controls on isolated Windows servers. Playwright supplied keyboard and lobby actions. An observer compared both WebSocket feeds without editing messages or advancing game time. The players sidestepped through the center gap, scored and respawned under the real game rules. These are local browser measurements. They do not cover public latency, real mail or persistent accounts on another machine.

| Measured at both clients | Trigger | Roundtrip R2 |
| --- | --- | --- |
| Casual timeout, Cyan / Amber | 90,021 / 90,015 ms | 90,044 / 90,039 ms |
| Score at timeout | 1–0 | 1–0 |
| End action | Next round | Play again |
| Gun Game progress | Countdown | Your stage · 1/3 → 2/3 → 3/3 |
| Winning snapshot to new match snapshot, Cyan / Amber | 28 / 17 ms | 19 / 16 ms |
| Primary ready in first replay snapshot | No | Yes |

## What changed for players

- In Casual, Cyan fired three hits, reloaded, then held crouch and Space through the 90-second deadline. Amber had spent one sidearm round. Both clients focused the replay button. Releasing Space left the result intact. Roundtrip named the finished match, announced the 1–0 score and replaced the firing instructions with the replay action.
- Enter started a new match. The score, results, active beacons, hits, stance, health, armor and magazines reset. Both players received slot 19 with 12 loaded and 24 spare. A fresh Space press consumed one round. Session XP and the shot counter carried across this replay.
- Both profiles left for Gun Game. Pressing **2** and **K** sent no equipment change on Roundtrip. The weapon menu stayed hidden, the manual explained the untimed mode and only the scoring player advanced. Cyan took the three stages with slots 19, 18 and 33 while Amber stayed at 1/3.
- Cyan held Space on the deciding 3–0 hit and pressed Enter on the newly focused replay button. Trigger inherited the last weapon's cooldown. Roundtrip immediately equipped a ready primary. Holding Space past restart sent no extra shots. A new press after release fired once.
- The pass returned 25 XP per player after Casual, 25 again after replay and entering Gun Game, then 50 after the second completed match. A separate R2 run returned from Gun Game to Casual, switched Amber to slot 18 and verified both 25 XP balances after page reload. Temporary profiles and databases were discarded.

## Evidence and replay

`report.json` contains timings and SHA-256 digests. `records.json.gz` contains the normalized phase changes, controls and 17 paired checkpoints per build plus the separate return check. The 12 matching image pairs show six full 1280 × 800 browser views and six crops without room codes. Full views use fictional demo codes on disposable servers.

From the repository root, run offline verification with standard Python 3.10 or later.

```powershell
python -I -B game/qa/roundtrip_series.py verify
```

To repeat, provide local Windows game packages built from the corresponding revisions, Playwright for Python and Chrome. Each command launches its own ephemeral loopback server and creates two independent local test profiles. The first two runs each take about two minutes. Use a quiet machine for the immediate replay test. These commands keep fresh evidence under `.local-check`.

```powershell
python -B game/qa/roundtrip_series.py before .local-check/trigger-r1
python -B game/qa/roundtrip_series.py after .local-check/roundtrip-r2
python -B game/qa/roundtrip_series.py reverse .local-check/roundtrip-r2
python -I -B game/qa/roundtrip_series.py pack --archive .local-check/roundtrip-series/replay
```
