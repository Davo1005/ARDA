# Wheeltrack · first cyan runner at the east ramp

The first cyan runner leaves the same standing position beside the deck in both records. At 60 Hz the original route turns at tick 91 and arrives at 108. The new route turns at 78 and arrives at 95, 13 ticks or about 217 ms sooner. The original exit records one wall contact. The new exit records none. These counts start after the approach.

| Tick | Ferrule | Wheeltrack | What to look for |
|---:|---|---|---|
| 18 | [Before](before/18.webp) | [After](after/18.webp) | The runner is closer to the camera beside the ramp. |
| 48 | [Before](before/48.webp) | [After](after/48.webp) | Compare the runner’s position against the wheel painted on the wall. |
| 78 | [Before](before/78.webp) | [After](after/78.webp) | The new route turns toward the final cell while the original runner still faces along the lane. |
| 95 | [Before](before/95.webp) | [After](after/95.webp) | The new route has arrived. The original runner is still moving across the end of the ramp. |

## How the frames were made

Each pair uses a fixed crouched spectator on level ground, the same camera for both builds, and a single standing Fitter with the default slot 19. The [earlier](../routes/before-seats.json.gz) and [later](../routes/after-seats.json.gz) server records supply post-step coordinates and heading. Tick zero is the first 60 Hz movement step. Only the gait comes from the client’s `RivalMotion` tracker, fed the trace at 20 Hz. The replay begins at the exit and renders tick zero at 4,500 ms on both clocks. The first leg animation can differ from a connected player who observed the approach.

[Comparison data](comparison.json) use the same map revision and different server digests. Empty 640 × 360 WebGL frames match byte for byte within each pair. The WebPs preserve the engine’s RGB output losslessly. Per-image counts compare the occupied frame to its empty reference, including the weapon and shadow. The row’s difference compares the two occupied images. A strong pixel changes by at least 32 in any RGB channel. Bounds exclude their right and lower limits.

## Replay

With Ferrule running on 7052 and Wheeltrack on 7062, Chrome, Python, Playwright and Pillow installed, run from the repository root into a fresh directory.

```sh
python game/qa/wheeltrack_views.py http://127.0.0.1:7052 http://127.0.0.1:7062 game/verification/arda-worlds/wheeltrack/routes .local-check/wheeltrack-replay
```
