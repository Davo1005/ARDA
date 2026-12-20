# Wickflash · the shot at the shelf

Open [the Armenian comparison](index.html) locally. At Salt Archive select the hit, 3× and the moving players. Shift the nearer player 15 cm east or west. Switch to the miss and compare it with both Rosevault corners. Each photo shows the game 105 ms after its accepted shot. The lower strip enlarges the centre of each original frame. Separate controls show the mark at four points in its lifetime.

## What changed

The previous hit mark belonged to the held weapon. The scope hid that layer. At these three corners the impact ring was also occluded. A single local confirmation now draws above either sight. Four stationary, dark-edged strokes keep the aiming dot and both axes clear. They remain bright through 115 ms and disappear at 175 ms. They reveal no target identity, bearing or range. The game uses the existing accepted shot and sound events. A hit at an exposed part of the target radius can still occur before the character is visible.

[The release](release.json) follows [Larkstamp](https://github.com/Davo1005/ARDA/commit/bab920483fc14c6d68f782cc4cbf1d8a5f988862). Four browser scripts changed. The server uses the historical renderer digest in 13 archived map identities, including Salt Archive. The other 11 revisions changed with arena.js. All 24 arena payloads match outside the revision field. [Atlas](atlas.json) retains all 144 images and viewpoints.

## Tests

- [80 before and after pairs](edges/README.md) cover the 1× M4A4 and 3× AWP on WebGL and Canvas. The 24 miss pairs are identical. In the other 56 only a 34 × 34 area changed. All 28 native hits have the same transparent marker. The 12 misses have none.
- [State checks](signal/signal.json) cover 34 conditions, including repeats, respawns, changing the weapon, a remote shot and the end of a round. The same replay produced 36 matching audio calls and 59 matching world trace samples. [Local 8 vs 8 rooms](rooms.json) received 32 fresh firearm receipts. Four hit events lit the marker and 28 misses did not. Match results vary.
- [Native replays](routes/README.md) kept all recipients, magazine state and damage results across 2,400 shots. Of the misses, 494 retained older impact history. The separate steering trials stay isolated. Late reversals caused 336 slower arrivals in 640 cases with the held-order trial.
- [Global tests](checks/README.md) compare 24 worlds, 22 walks, 98 checkpoints, 384 starts, 150 covers, 2,368 bot visits, 384 pursuits and 3,072 opening races. Background sound and steps remain muted by default. Saved settings persist.
- [Clean launch](portable.json) used only the 1,311 tracked runtime files and disposable data on this Windows PC. [Player checks](live.json) covered keyboard and emulated touch on both walks, including resume and replay. Physical mobile hardware remains untested.

## Rendering cost

[Full room timing](timing.json) compares repeated 640 × 360 frames at 105 ms, with both publication orders. Each view includes the world, 16 players, the active weapon or scope, and a synchronized pixel read. We stopped a slow simultaneous two-page run and used one page at a time. The table gives milliseconds per draw.

| Path | Draws per build | Median before → after | P95 before → after |
| --- | ---: | ---: | ---: |
| WebGL | 96 | 6.35 → 9.15 | 15.2 → 16.8 |
| Canvas | 48 | 22.00 → 32.25 | 66.5 → 69.0 |

The full-frame comparison was slower, including the unchanged misses. [Isolated painting](paint.json) in the same software canvas measured 11.33 µs for the original unscoped strokes and 17.33 µs for the new strokes, using 30 batches of 300 calls. The prior scoped view had no marker. That difference alone does not explain the full-frame gap. Repeat with two identical builds and a longer warm-up before attributing the difference to a particular change.

## Run again

Use the .NET 10 SDK, Node, Chrome, Python 3.11+, Playwright, Pillow and NumPy. Serve both publications separately with loopback mail and isolated test storage. Run the [edge commands](edges/README.md) first to generate native cases for the timing replay. The viewer and route verifier read committed files offline. See the [global report](checks/README.md) for the larger suite.

```powershell
$before = 'http://127.0.0.1:7101'
$after = 'http://127.0.0.1:7197'
$out = '.local-check/wickflash-review'
python -B game/qa/wickflash_signal.py $before $after "$out/signal"
python -B game/qa/wickflash_cost.py $before $after "$out/timing.json"
python -B game/qa/wickflash_paint.py .local-check/larkstamp-live .local-check/wickflash-live "$out/paint.json"
python -B game/qa/wickflash_live.py .local-check/wickflash-live "$out/rooms.json"
python -B game/qa/wickflash_viewer.py --screens "$out/gallery"
python -B game/qa/wickflash_routes.py verify game/verification/arda-worlds/wickflash/routes
```
