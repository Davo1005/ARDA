# Wickflash · A hit behind cover

The shooter receives the same four central marks on all 28 confirmed hits. On all 12 misses the central cue is absent. Both builds produced identical pairs of public player snapshots for each shot, including the recipient, endpoint and magazine state. The only normalization replaces room IDs for players with seat aliases.

The [main receipt](receipt.json) covers 72 pairs. The [moving C2 receipt](crossing/receipt.json) adds eight. Every case uses a fresh 16-seat room, then replays its last two states in the published renderer. The two engines are WebGL and Canvas. Captures are lossless 640 × 360 WebPs, 105 ms after confirmation.

| Comparison | Larkstamp | Wickflash |
| --- | ---: | ---: |
| Unscoped hit, 28 views | 118 | 312 |
| Scoped hit, 28 views | 0 | 311–312 |
| Miss, 24 views | 0 | 0 |

Each cell counts visible RGB pixels attributable to the **central cue**. The first-person M4A4 uses 1×. The AWP uses the actual 3× scope. In the old build the cue was drawn with the held device, which the scope hides. The new cue is drawn after either view. An isolated transparent draw of the production cue gives the same 328 nonzero-alpha pixels and identical RGBA hash on every hit. It leaves both central axes clear. A nearly matching background can swallow a pixel during compositing.

All 24 miss pairs match exactly. All 56 hit pairs differ only within the same 34 × 34 square at (303, 163). At 1× the change covers 324 pixels because it also removes the old mark. The eight world-space impact quads alone contribute zero visible pixels on these hits and 257–13,511 pixels on these misses. The beam remains present. These measurements apply to this instant and these camera positions only.

## Reading the photographs

Open `photos/before/` and `photos/after/` at matching filenames. Coordinates are top-left pixel x, y, width and height. `hudPixels` and `ringPixels` compare identical redraws omitting just the corresponding element. `delta` compares the two original full frames. Each original was saved before either omission.

- **Salt** uses [Threadwell](../../threadwell/edges/README.md) A2 aiming at C5. The miss is tick 11. C2 takes the hit behind shelf 20 at tick 12. C5 takes it at tick 15. In the walking set C5 has its observed gait. The idle control freezes that gait at the same positions. C2 remains parked in this set.
- **North and Shelf** use the two [Larkstamp](../../larkstamp/edges/README.md) corners. The observer is A1 at North and C1 at Shelf. The tick 0 centre shot misses and the offset shot hits. The later control labelled `open` is an offset shot at tick 5, while the centre is still blocked. The walking and idle tests share a starting pose and separate as the rival moves.
- **Crossing** starts at the Salt tick 12 arrangement. C2 walks 150 mm east or west in six native 60 Hz steps. C5 retains its gait. A2 still hits C2 in both directions with both weapons. The [extra snapshots](crossing/snapshots.json.gz) include C2’s path.

The [main snapshots](snapshots.json.gz) and extra snapshots preserve one verified copy of each pair. Gait uses the game’s 20 Hz movement observer. Positions are frozen at the sampled shot while visual feedback advances. These are controlled replays without transport delay or audio playback. The audio sink records the same existing events on both builds. The real beam, world impact and HUD draw together in the original frames.

## Reproduce

From the repository root with .NET 10, Python, Pillow, Playwright and Google Chrome, run against the published builds. Keep the existing local server URLs or substitute their equivalents. Output defaults to `.local-check/wickflash-edges/verified`.

```
python -B game/qa/wickflash_edges.py before .local-check/larkstamp-live http://127.0.0.1:5081
python -B game/qa/wickflash_edges.py after .local-check/wickflash-live http://127.0.0.1:7197
python -B game/qa/wickflash_edges.py seal
```
