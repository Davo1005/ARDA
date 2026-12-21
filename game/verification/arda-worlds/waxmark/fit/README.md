# Tideglass Works · desktop picture and keyboard hint

The public version now fits the two opening ferry clues, picture and keyboard hint together. On **Explore Tideglass Works → Send water → Find loop**, see the pale loop on the middle flask. At 1120 × 790, the bottom of the picture was 16.16 CSS pixels outside the window. It now sits 78.80 pixels above the bottom. The hint fits below it.

| [Waxmark art build](../README.md) | Released view |
|---|---|
| ![Clipped keyboard view](../layout/shipped-1120.jpg) | ![Picture and keyboard hint](live-1120.jpg) |
| [Portrait before](../layout/shipped-320.jpg) | [Portrait after](live-320.jpg) |

## Scope

[The stylesheet](../../../../work/full-game/PrismYard.Server/wwwroot/yard.css) allows the canvas to shrink inside the existing desktop panel only for the ferry’s seal and rope stages outside expanded mode. The camera, choice buttons and game rules stay in place. The [layout experiment](../layout/README.md) shows the five viewport sizes. We verified all 35 states directly from the final stylesheet, including the two zoom levels, expansion, returning to the rope clue and going back to the start. Both live screenshots match the private trial byte for byte.

[The release comparison](verification.json) checked 28 story stops, all 16 choices, 16 detour observations and eight framings per input on the preview, then again on ports 5080 and 5081. The 12 raw samples from portrait and expanded desktop views matched the art build. The four regular desktop views resized. At 2× each seal has at least two bright pixels above the slit and the cord retains light samples. At the more distant 1× Sealed flasks view the glints blend into the wax. Use 2× to inspect them. Physical touch devices and an open journal remain untested.

The [clean startup](portable.json) has one file change relative to the [art commit](https://github.com/Davo1005/ARDA/commit/415a509d0fbf762439cff8c6a81f6342bd98094f). All 24 map revisions and 3,987 compiled method bodies matched. The [team, bot and audio checks](../checks/README.md) and [renderer measurements](../timing.json) are from the art build. The live package was checked on both ports against all 1,145 served assets.

## Repeat

Use `python -B game/qa/waxmark_smoke.py --url http://127.0.0.1:5081` from the repository root for the standard library check. For [the complete layout replay](../../../../qa/waxmark_frame.py) use Chrome, Playwright and Pillow. The first command verifies the saved archive. Use a disposable checkout with the final build on the preview and both player ports for the last two commands, which update evidence.

```text
python -B game/qa/waxmark_frame.py verify
python -B game/qa/waxmark_frame.py capture --scratch .local-check/frame-repeat --preview http://127.0.0.1:7272
python -B game/qa/waxmark_frame.py seal --scratch .local-check/frame-repeat
```
