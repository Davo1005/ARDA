# Glaze Circuit · before and after sowing

[Play in the local game](http://127.0.0.1:5081/?world=seoul). Enter **Mend the bowl**. Either take the shard and find the gold, or collect the gold first. Choose **Check stamp → Fit leaves**. The growers’ bowl is joined. Save a postcard now. Select **Sow seeds** and save the planted tray from the second camera. Try **Before**, **After**, **Start again**, and **Return to start**. The two planting stages use different positions.

| Joined bowl | Sprouting bowl |
| --- | --- |
| ![The mended vessel with the stamp](after-webgl-320-repair-2.png) | ![The five shoots and their shadows](after-webgl-320-grow-2.png) |
| [Earlier joined tray](before-webgl-320-repair-2.png) | [Earlier planted tray](before-webgl-320-grow-2.png) |

[Paired records](tour.json) include 27 story stops, three returns and two walks on each of four profiles per release. Chrome ran WebGL and Canvas in emulated touch at 320 px and keyboard at 1120 px. The gameplay, pose within floating-point precision, camera bounds, button hit areas and one-metre probes all match. The joined and planted meshes have 581 and 621 faces in the salvage model. The camera returns after a direct exit while the bare tray is visible.

Each profile saved both stages with the regular and expanded frames at 1× and 2×. Every PNG matched the current frame and its counterpart from Goldrim byte for byte. This includes eight cards saved immediately at the two stage transitions. The [offline gallery](../index.html) also shows the eight full-screen JPEG pairs. On two touch screens the surrounding lobby and button highlight differed. The comparison checks the interior of the picture, inset 18 pixels to avoid JPEG block bleed. The PNG check covers the full image.

[Installed replays](../live.json) repeat both WebGL paths. Run `python -B game/qa/claylight_story.py verify` to check saved results or use `live --url http://127.0.0.1:5081` for a fresh replay. To recapture the pairs, run `before --url <Goldrim URL>` and `after --url <Claylight URL>` followed by `seal`. Sealing replaces this archive.
