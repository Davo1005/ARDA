# Breakwater · turning out of a stop

The amber bot A1 faces across the net shed, then starts almost directly back the way it came. Watch the shoulders and feet in the two pictures taken one frame apart. The server sends −89.98° on the first step. Towline shows a 59.96° turn between these pictures. Moorleaf shows 40°. The feet keep the same pace and the body takes longer to catch up.

| Replay at 60 Hz | Towline | Moorleaf |
| --- | --- | --- |
| A1 at 15,266.67 ms | [4.76°](before-webgl-a1-early.webp) | [33.11°](after-webgl-a1-early.webp) |
| A1 at 15,283.33 ms | [−55.21°](before-webgl-a1-late.webp) | [−6.89°](after-webgl-a1-late.webp) |
| C2 at 11,866.67 ms | [165.67°](before-canvas-c2-early.webp) | [142.04°](after-canvas-c2-early.webp) |
| C2 at 11,883.33 ms | [−135.28°](before-canvas-c2-late.webp) | [−177.96°](after-canvas-c2-late.webp) |

Both running clients received identical player states. The [motion code](../../../../work/full-game/PrismYard.Server/wwwroot/rival-motion.js) requires two stationary observations of the same bot in the same life, with neither aiming nor walking. When the bot then takes a step with the Breakwater walking flag, a reversal over 120° gets up to 75 ms to turn at 2,400°/s. Tiny numerical changes under 0.0000000001 radians during that turn keep the same deadline. A new direction takes effect normally. Acquisition still applies the new aim immediately.

## Size of each turn

The [four room runs](../../../../qa/waypane_delivery.cs) cover Classic and Gun Game with either 50 ms ticks or a repeating 35, 50, 37, 52 ms schedule. We measured each packet arrival and ran separate display clocks. The seven starts included four large reversals by A1 and C2. A2's three shorter turns remained unchanged. The figures below are peak angular changes in one display frame during these reversals.

| Frame rate | Regular or fixed 70 ms delay | Queued updates | A1 pictured above, queued |
| --- | ---: | ---: | ---: |
| 30 Hz | 119.93° → 80° | 109.22° → 80° | 94.74° → 80° |
| 60 Hz | 59.96° → 40° | 59.96° → 40° | 59.96° → 40° |
| 120 Hz | 29.98° → 20° | 29.98° → 20° | 29.98° → 20° |

The queued replay used [Towline’s delivery clock](../../towline/burst/README.md) with a 172 ms gap and ordered catch-up. In the pictured case A1's first step at server time 15,223 ms arrived at 15,243 ms. The camera stands on a walkable surface in the net shed. Separate cameras cover C2 on the gangway and A2 on the quay. WebGL and Canvas agreed on the root transform for all 63 sampled instants per renderer in each build. A2's renders and the opening and final images for all three actors matched byte for byte. All eight photograph pairs share the same backgrounds.

## How far the feet move

The [driver](../../../../qa/moorleaf_departure.py) samples the displayed X and Z coordinates and yaw every millisecond for 200 ms. It sums the distance moved when the direction of travel differs from the body by over 90°. This measures the path of the avatar’s base. The test also checks stride, movement amount, pulse and served heading separately. Alignment means the first sample within 5° of the latest server heading. The three primary delivery schedules gave these worst cases across seven starts.

| Rate tested for the first turn | Travel while facing backwards | Time to align |
| --- | ---: | ---: |
| Towline | 19.5 mm | 84 ms |
| 1,080°/s | 99.5 mm | 162 ms |
| 1,800°/s | 48.4 mm | 98 ms |
| 2,160°/s | 36.1 mm | 81 ms |
| **2,400°/s in Moorleaf** | **29.9 mm** | **73 ms** |
| 2,700°/s | 26.0 mm | 65 ms |

The [comparison model](../../../../qa/moorleaf_departure_trial.py) reproduces both releases’ readings. The other rates are model trials. At 2,400°/s the 60 Hz step falls by about one third. The client gives A1 an extra 24 ms to align in the net shed, from 49 to 73 ms. Its visible pose still trails by 59.89° at 50 ms. C2 aligns faster because nearly identical updates no longer restart the turn.

**The timing of a queue matters.** A separate [client test](../../../../qa/moorleaf_departure_clocks.mjs) shifted the same delay sequence through all eight offsets for 56 cases, including the original seven. Travel while facing backwards increased at four offsets and decreased at four. The worst case across offsets fell from 293.6 to 144.7 mm. Two older cases never aligned in 200 ms. All new cases aligned within 108 ms. The remaining 145 mm in a tightly queued start is worth checking against recorded connection timings. These schedules simulate delivery in software.

## Checks and reproduction

All 32 uninterrupted approaches, the moving human and stationary controls, and the previous release’s boundary tests matched. Across 1,115 native playing states, all 50 acquisitions, 65 attack pulses and 11 fresh bot lives retained immediate heading. The nine clock combinations included 57,474 tracking samples. Twenty-two additional probes cover transitions including a repeated aim angle during a turn, a new round, expired lives, a moving peer, a short turn, ±180°, malformed flags and packets from legacy servers.

The [summary](departure.json) records both timing and camera measurements with digests for [Towline](before-departure.json.gz), [Moorleaf](after-departure.json.gz), [shifted queues](offsets.json.gz) and eight photograph pairs. From the repository root run `python -B game/qa/moorleaf_departure.py verify` with Python 3.10 or later. The offline check uses only the standard library.

To capture again, use .NET 10, Chrome, Playwright, Pillow and Node 22.12 or later. Serve Towline and Moorleaf separately. Seal replaces the evidence.

```powershell
python -B game/qa/moorleaf_departure.py before --server .local-check/towline-live --url http://127.0.0.1:5081
python -B game/qa/moorleaf_departure.py after --server .local-check/moorleaf-live --url http://127.0.0.1:7304
python -B game/qa/moorleaf_departure.py seal
```
