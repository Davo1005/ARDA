# Rime Ferry · Reading the frame seals

The earlier signs sat on the green panels. Both trays hid the corresponding mark when lifted. The [guide](../../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/stockholm/catkin.js) now carries a steel bracket and a brass plate 0.95 m outboard of the frame centre. A dark face carries one or two white bars. The [tray](../../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/stockholm/nursery-load.js) has an enamel strip between its bronze straps. Its original lift, damped swing, retries and timing are unchanged.

[Try the loading order](../index.html) · [Original study](../../seedrise/ferry/README.md) · [Public controls](../story/README.md)

| 288 × 141 WebGL | Earlier | Now | Frame marks left / right | Lifted tray |
| --- | --- | --- | --- | --- |
| Sunflowers 1× | [Before](before-320-webgl-sunPick-1.webp) | [After](after-320-webgl-sunPick-1.webp) | 0 / 2 → 7 / 11 | 0 → 4 |
| Spruces 1× | [Before](before-320-webgl-firPick-1.webp) | [After](after-320-webgl-firPick-1.webp) | 1 / 0 → 7 / 11 | 2 → 8 |
| Spruces 2× | [Before](before-320-webgl-firPick-2.webp) | [After](after-320-webgl-firPick-2.webp) | 5 / 0 → 21 / 43 | 8 → 26 |

The [132 paired observations](report.json) include 24 steady views, followed by 108 motion probes at the smaller size. For each renderer and zoom, these cover both tray orders, wrong and occupied frames, six instants during each descent, and five instants around the reply at 0, 229, 230, 459 and 460 ms. The poses and loads come from the original public route. The public test separately measures real frame timing.

Each value counts pixels changing by at least 32 grayscale levels when the white marks are omitted from an isolated render. The [masks](masks.json.gz) retain all nonzero differences. Repeated intact frames matched. Before this release, 16 of 16 steady loaded views lost the relevant frame mark. Now both frame counts and occupied columns match the corresponding empty view in every sample. The double mark retains a gap of at least one full column. A low pixel count still warrants a physical-device check.

The [driver](../../../../qa/quaymark_marks.py) records 36 paired pictures. For a fresh comparison with [both builds](../README.md#reproduction), use `python -B game/qa/quaymark_marks.py capture --folder .local-check/quaymark-repeat-marks`. To regenerate the separate ten exercise frames with the current game on 5081 use `python -B game/qa/quaymark_viewer.py --render-url http://127.0.0.1:5081 --save`.
