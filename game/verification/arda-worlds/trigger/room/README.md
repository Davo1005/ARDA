# Trigger • two-player firing and reloads

Each run started two fresh Chrome profiles in a private Coil Market 1v1. Both received every accepted shot in order and agreed at every checkpoint. The direct runs covered 34 checkpoints each and the delayed runs covered 18 each. The two JPEG pairs show the shooter's 1120 × 750 HUD after releasing Space in the direct runs.

| Build | Shooter inbound delay | Slot 19 shots / hold | Slot 18 shots / hold | Accepted shots in whole test |
| --- | --- | --- | --- | --- |
| Stride | 0 ms | 1 / 824 ms | 1 / 1051 ms | 4 |
| Trigger | 0 ms | 4 / 813 ms | 1 / 1045 ms | 8 |
| Stride | 100 ms | 1 / 820 ms | 1 / 1052 ms | 4 |
| Trigger | 100 ms | 3 / 813 ms | 1 / 1052 ms | 7 |

Trigger's primary had a 220 ms minimum interval. Send gaps measured 235, 247 and 266 ms locally, then 344 and 336 ms with delayed feedback. The delay queues each incoming WebSocket message for the shooter only. Median observed delay was 107 ms in both delayed runs. Timers and rendering add variation. This measures sensitivity to inbound feedback, with no outgoing delay, dropped packets or simulated round trip. Every shot missed, so damage and hit detection fall outside this check.

## Other observations

- Releasing Space, switching to slot 18 with **2** while holding Space, blurring the canvas during fire and resuming each left the outgoing shot count unchanged during the stop checks.
- **R** followed by **K** interrupted the sidearm reload. Returning with **2** preserved 9/10 and 20 reserve. A full reload yielded 10/10 and 19 reserve. Returning to the primary preserved its own count and reload spent only its missing rounds.
- The direct runs also selected slots 20–34 in the public rack. Trigger reported the expected capacity, double-capacity reserve, reload duration, cadence, automatic flag and matching HUD for all 17 profiles. Only slots 18 and 19 were fired. Both clients saw steady, braced, moving, sprinting and airborne accuracy on slot 19.

## Replay

Run from the repository root. Offline verification uses only Python's standard library. It recomputes both clients' normalized transitions, shot receipts and checkpoint results from `rounds.json.gz`, then checks the report and SHA-256 photo digests.

```powershell
python -I -B game/qa/trigger_room.py verify
```

Fresh captures require Playwright and Chrome. Use disposable loopback builds with isolated identity, social and economy data and loopback mail. Each run creates two temporary test accounts. Replace the ports as needed. The following keeps new evidence under `.local-check`.

```powershell
foreach ($delay in 0, 100) {
    python -B game/qa/trigger_room.py before http://127.0.0.1:7351 --delay $delay
    python -B game/qa/trigger_room.py after http://127.0.0.1:7352 --delay $delay
}
python -I -B game/qa/trigger_room.py pack --archive .local-check/trigger-room/replay
```
