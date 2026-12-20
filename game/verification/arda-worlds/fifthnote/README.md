# Fifthnote · the musicians’ route through Resonance

[Open Հինգերորդ նոտան](index.html) from a local checkout. Use the slider to compare old and new, or choose Առաջ and Հիմա. The six stops support standing, crouching, 1×, 2× and both WebGL and Canvas. The gallery works offline.

From **Explore world → Rehearsal walk**, finish at the music stand. Turn left and face the side gate. A musician adds a fifth beat to the relay's four equal bars. Follow the golden arrow to the right and look for the instrument sign. The maker’s new pickup, radio and chalk drawing show how the players send their tune. Take the second door and turn left at the sailboat. The four-string sign on the way back marks the workshop.

| View | Before | After |
| --- | --- | --- |
| Music stand | [Score](views/before/webgl/score.webp) | [Score](views/after/webgl/score.webp) |
| Side gate | [Wall](views/before/webgl/gate.webp) | [Musician](views/after/webgl/gate.webp) |
| Workshop | [Tools](views/before/webgl/bench.webp) | [Coil and radio](views/after/webgl/bench.webp) |
| Second exit | [Street](views/before/webgl/exit.webp) | [Sailboat](views/after/webgl/exit.webp) |
| Return | [Door](views/before/webgl/return.webp) | [Instrument](views/after/webgl/return.webp) |

Only the art in this sector changed. The release retains its original map key and the three existing guided stops. It adds no new audio or gameplay event.

## Checks

- [Route tests](routes/README.md) cover the original 20.82 m passage and the extended 33.98 m return through the west gate. Both teams walked in both directions, standing and crouched. The 16 bot starts reached all 736 assigned goals without contacts or replanning. The original 104 circuits were unchanged.
- [Paired photos](views/comparison.json) include 32 camera settings per renderer, 128 lossless WebPs. All eight original WebGL images reproduce the [survey](../ferrule/resonance/README.md) before the change. The score is unchanged. The close-up masks for the three braces, four strings and try square are identical. The top of some signs extends outside the crouched 2× view. Use 1× for the whole panel.
- [Old geometry](views/comparison.json) has the same triangle stream with the three new decorative meshes excluded. The new art adds 608 faces, or 2,149 triangles. All three current [atlas](atlas.json) photographs match their prior bytes.
- [Game checks](checks/README.md) cover the complete 24-world roster, both teams, sight, damage, bot routes, tours, muted defaults and independent audio settings. [Local play](live.json) verified the guide with keyboard and emulated touch on the two [published ports](release.json), including resume and restart. No physical handset was tested.

## The two benches

At a standing torso height of 1.21 m, a horizontal pulse from the rehearsal side hits block 69 at a reported height of 0.84 m. The [server](../../../work/full-game/PrismYard.Server/Worlds/PulseTrace.cs) limits contact height to the top of a legacy block. From the opposite side the maker's bench is first. These results match the previous build.

An opaque wall separates the rehearsal room and the workshop. We compared each occupied frame to its empty counterpart from [the rehearsal room](bench/after/webgl-rehearsal-cyan-high-across.webp) and [the workshop](bench/after/webgl-maker-cyan-high-across.webp). For each build all 16 cross-wall frames were pixel-identical to the empty scene. All 16 [same-room controls](bench/occlusion.json) showed the rival. These cases cover both teams, two stances and two rendering paths. The check addresses occlusion at these endpoints. It makes no claim about damage elsewhere. We left cover, shots and movement unchanged.

## Frame cost

The timing test alternates builds over four cameras and three quality levels, standing at 1× and crouched at 2×. Each build renders 1,152 measured 800 × 450 frames per run. Times in milliseconds include a GPU readback. They describe local Chrome performance.

| Run | Median before → after | p95 before → after | Median paired block difference |
| --- | --- | --- | --- |
| [Overlapping other checks](timing.json) | 6.0 → 6.2 | 11.2 → 11.7 | +0.35 |
| [Isolated repeat](quiet.json) | 7.6 → 8.1 | 13.1 → 12.9 | +0.15 |

The largest increase in both runs was at the side gate. In the repeat the median for that camera went from 6.4 to 7.6 ms. Check how much of the cost comes from overlapping paint layers before changing the artist's shapes.

[Glaze Circuit survey](glaze/README.md) records the next environment as it appeared in this build.

## Reproduce

Use the [Rimshift publication](https://github.com/Davo1005/ARDA/commit/0ed6fe018ace1252219e0ee781d069c825b9d5f6) on 7072 and this publication on 7082. The commands assume the repository root, Python, Pillow, Playwright and Chrome. The first two work from the archive alone. Run the timing check while the machine is otherwise quiet.

```sh
python -B game/qa/fifthnote_viewer.py
python -B game/qa/fifthnote_routes.py verify game/verification/arda-worlds/fifthnote/routes
python -B game/qa/fifthnote_views.py http://127.0.0.1:7072 http://127.0.0.1:7082 .local-check/replay/views
python -B game/qa/fifthnote_bench.py http://127.0.0.1:7072 http://127.0.0.1:7082 .local-check/replay/bench
python -B game/qa/fifthnote_cost.py http://127.0.0.1:7072 http://127.0.0.1:7082 .local-check/replay/timing.json
python -B game/qa/refresh_sector_atlas.py http://127.0.0.1:7082 game/verification/arda-worlds/ferrule/atlas.json .local-check/replay/atlas rio-de-janeiro
```
