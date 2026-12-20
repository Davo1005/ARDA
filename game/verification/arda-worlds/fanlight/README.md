# Fanlight · the night porters’ lamp

[Open the Armenian comparison](index.html) from a checkout. The **Փողոց** and **Նշաններ** tabs pair WebGL and Canvas views. Choose **Տեսադաշտ → Ուրվագիծ** to compare the visible part of a player. Move the slider or use the arrow keys. The link above the frame opens the current full-size shot. All photographs work offline.

In [Cerulean Lift](http://127.0.0.1:5081/?world=lisbon), open **Explore world → Light path**. The porters have carried their gold mark up the south face. Red enamel on the east side follows the machine eye. Choose **Gold → Three → Moon → Clinic → Stars** to send the cell uphill. Follow **Carry supplies** separately to check the sling and the handover.

![The framed lamp between the clinic and the tiled boat](views/after/corner-webgl.webp)

## What changed at the corner

The old shaft was 10.5 cm across. The server has always used the whole 44 cm square. Four iron bars now rise from the corners, with two narrow rails and a fan of enamel below the glass. The single new mesh adds 280 faces and 544 triangles inside the existing footprint. Its highest point is 3.233 m above the street. [Paired captures and mesh digests](views/comparison.json) cover five standing views and four elevated or lowered inspection lenses. All 43 previous mesh digests agree. The clinic tile, crescent, machine eye, arrows and timed effects are unchanged.

| What the player can see or do | Measured outcome |
| --- | --- |
| Judge the occupied width | Of 2,376 torso lines stopped by the lamp, 1,038 now meet visible metal, up from 577. The remaining 1,338 pass through a visual opening. **The server still stops those shots.** All 94,668 clear lines missed the new frame. [Inspect the replay](routes/README.md). |
| See a moving player | Of 11,178 WebGL observations, the same 5,259 show a target. The frame removes some pixels in 876. The uphill recipient drops from 19 pixels to 15 in a small unsmoothed view. A solid replacement leaves six. None of the 360 focused WebGL or 120 Canvas controls loses a previously visible player completely. [Compare the silhouettes](edges/README.md). |
| Understand an intercepted shot | A3 takes the shot aimed at A6 on four ticks in both assignments. On the return line A3 fully hides C8 at ticks 36–39. [With A3](edges/after/overlap-36-crop.png) and [without A3](edges/after/clear-36-crop.png) show the same lamp on tick 36. |
| Reach the clinic | Both teams walked the routes in both stances. Eight additional supply and tram circuits made 84 stops without a wall contact. First deck entries split 63 to 65 on both builds. [Story and movement results](checks/README.md) include all 22 Light path choices. |

The [private Coil Market replay](routes/README.md#coil-market--isolated-interception) separates another player from cover. With the left step at 550 ms, A1 takes all 72 possible shots at A8. At 900 ms the left step yields no clear heading even with A1 absent. No combat, movement or map layout code changed.

## Rendering time

The [five-view run](timing.json) measured 2,160 frames per build at 800 × 450. Both load orders, three levels of detail and both zooms are represented. Timing includes synchronous completion and readback. The median completion time moved from 12.95 ms to 12.90 ms and p95 from 28.9 ms to 29.1 ms. The median of the paired six-frame block differences was +0.10 ms.

| Approach | First run, paired ms | [Repeat in reversed order](approaches.json), paired ms |
| --- | ---: | ---: |
| Towards the steps | +0.800 | −0.325 |
| From the east | −0.650 | −0.200 |
| Returning | +0.425 | −0.125 |

The repeat used 1,296 more frames per build. The increase towards the steps did not persist. These are local Chrome measurements. Touch was emulated. Physical phones and a second GPU remain untested.

## Release and replay

[All 24 worlds](checks/regression.json) retained their routes, 22 guided walks and 98 saved states. Background ambience and footsteps start off and respect saved settings. Existing bot wall contacts are recorded in the [gameplay report](checks/README.md). Only Cerulean Lift changed revision. Exactly one of 144 [atlas photographs](atlas.json) changed. The final package and the first tested candidate differ in that plate alone.

The [clean startup](portable.json) used 1,316 files read from the Git index and a disposable account directory on this Windows host. [Release checks](release.json) verified 1,234 web files and 1,142 HTTP responses on each player port. Both [Bakery walk replays](live.json) restored progress and restarted after completion. To continue on another computer, follow [the handoff](../../../../context/START-HERE.md). Account data and local browser progress are separate from the checkout.

For reproduction, serve the [prior build](https://github.com/Davo1005/ARDA/commit/6d82068a3d79a3373e9750cb65041259cea6e13c) and this build on separate ports with disposable data. From the repository root, use Chrome, Python, Pillow and Playwright. Adjust the URLs to the two test servers.

```powershell
$prior = 'http://127.0.0.1:7101'
$current = 'http://127.0.0.1:7201'
$proof = '.local-check/fanlight-repeat'
New-Item -ItemType Directory -Force $proof | Out-Null
python -B game/qa/fanlight_views.py $prior $current "$proof/views"
python -B game/qa/fanlight_cost.py $prior $current "$proof/timing.json"
python -B game/qa/fanlight_cost.py $prior $current "$proof/approaches.json" --approaches
python -B game/qa/fanlight_viewer.py
python -B game/qa/fanlight_routes.py verify game/verification/arda-worlds/fanlight/routes
```
