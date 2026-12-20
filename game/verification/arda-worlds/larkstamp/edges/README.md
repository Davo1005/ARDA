# Larkstamp · Stepping around the pottery gates

At the north gate an offset shot can reach a rival **three movement ticks before the first visible torso**. The player radius extends past the stonework while the posed body is still behind it. The painted edge gives the player a landmark to approach. Both the stonework and the 450 mm radius remain fixed.

## Two movement tests

- **Idle target** replays the [Gatefoil observer path](../../gatefoil/edges/README.md). The observer steps right from rest and the Wayfinder rival remains in place.
- **Walking target** repeats the same observer movement and lets the rival step left from its own point of view. Both move toward the opening. Each pair starts in a new 16-seat room. The server moves both players at 60 Hz, then fires at the centre and at the original signed offset, 440 mm for North and 400 mm for Shelf. The two shots have identical positions.

North looks from A1 toward C1 around #72. Shelf looks from C1 toward A1 around #70. All offset shots connect at ticks 0–6 in both tests and all four stance combinations. The centre clears North at tick 6 for the moving pair and tick 7 with a stationary target. Shelf stays blocked through tick 6 for both tests. With a stationary target the Shelf centre clears at tick 10 standing and 11 crouched.

## First visible tick

Standing observer and target, 640 × 360. Values separated by a slash are WebGL / Canvas. A dash means no visible contribution through tick 6.

| Corner and rival | Torso | Arm | Held gear | Foot shadow | Contrast |
| --- | ---: | ---: | ---: | ---: | ---: |
| North idle | 3 | 4 | 6 | 4 | 4 |
| North walking | 3 | 3 | 5 | 3 | 3 |
| Shelf idle | 3 | 4 / 5 | — | 4 | 5 / 4 |
| Shelf walking | 2 | 3 | 6 | 3 | 3 |

A crouched idle rival shows a body pixel at Shelf tick 2 for either observer stance. At North the first body pixel stays at 3. The real walking test advances both positions while using the 20 Hz movement observer for gait. Gait starts at tick 4, so the initial gain comes from displacement. To test gait independently, the standing observer also sees the fixed target at four imposed stride phases, a quarter turn apart. At phase π/2 a standing Shelf torso first contributes at tick 1 in WebGL and tick 2 on Canvas. One pixel alone does not demonstrate player recognition.

## Release comparison

All 32 photo pairs show a background change. The 120 fixed and 56 paired movement records agree exactly. Across 448 paired renders, body and equipped pixel counts, bounds and first visible ticks all agree. The paint changes the background used for colour comparisons. In 15 WebGL and 10 Canvas views, a shadow, torso or contrast count changes by one pixel. No first contrast tick changes.

## Evidence

[Receipt](receipt.json) records paired lossless images and first observations. [Compressed traces](traces.json.gz) hold the native room ledger and all 224 visual samples per renderer and build. Keys are corner, stance (observer then target), tick and rival motion. Photo field `victim` is the offset recipient. `duel` aliases `centreVictim` in the same room. Image bounds use top-left x, y, width and height in pixels.

The unmodified first-person renderer shows the observer’s weapon and the single rival under test. Additional omission passes measure RGB differences from removing the torso, arms and hands, held gear or boot shadows separately. Counts can overlap. Body and equipped coverage use isolated WebGL alpha or Canvas depth. Contrast requires 32 body pixels with a channel difference of at least 32 against the empty view, including one solid 2 × 2 group.

## Reproduce

Run from the repository root with the two local publications available, Python Playwright, Google Chrome, Pillow and the .NET 10 SDK. Results default to `.local-check/larkstamp-edges/verified`.

```
python -B game/qa/larkstamp_edges.py before .local-check/threadwell-live http://127.0.0.1:5081
python -B game/qa/larkstamp_edges.py after .local-check/larkstamp-live http://127.0.0.1:7196
python -B game/qa/larkstamp_edges.py seal
```
