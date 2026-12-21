# Dyer’s Cut · The ring beneath the feather

Choose **Explore Dyer’s Cut → Find the forgery → Hidden jars → Dyed screens → Water census → Census lens**. Select **Notched**, or choose **Smooth → See original**. Switch to 1×. On the small jar at the centre, look for the gold ring below the feather. Both answers now show the same street and the full ring at 1120 × 790.

| 1× view | Presswell | Waystitch | Bottom clearance in pixels |
| --- | --- | --- | --- |
| Notched | [Earlier](before-original1-1120.jpg) | [Current](after-original1-1120.jpg) | −7.075 → 9.386 |
| See original | [Earlier](before-match1-1120.jpg) | [Current](after-match1-1120.jpg) | −8.049 → 9.386 |
| Notched, expanded | [Earlier](before-originalExpanded-1120.jpg) | [Current](after-originalExpanded-1120.jpg) | −8.049 → 10.679 |
| See original, expanded | [Earlier](before-matchExpanded-1120.jpg) | [Current](after-matchExpanded-1120.jpg) | 16.619 → 16.619 |
| Notched at 1280 × 720 | [Earlier](before-original1-1280.jpg) | [Current](after-original1-1280.jpg) | −6.370 → 8.451 |
| Notched at 1440 × 900 | [Earlier](before-original1-1440.jpg) | [Current](after-original1-1440.jpg) | −8.613 → 11.427 |
| Touch at 320 × 568 | [Earlier](before-original1-320.jpg) | [Current](after-original1-320.jpg) | 10.022 → 10.022 |

## Framing and movement

At 1× the single-answer toolbar now lets the street view fit below it. At 1120 the canvas for **See original** changes from 1044 × 628 with 76 px of panel overflow to 1044 × 552 with none. Its horizontal field grows from 67.25° to 74.22°, matching **Notched**. No tested view lost horizontal field.

Only the standing, south-facing story stop on a fine pointer supplies the display adjustment. In both ordinary and expanded 1× views, the rendered eye lowers by 0.7 m per unit of canvas aspect ratio above 1.53, up to 55 mm. The feet, heading and saved pose stay put. Crouching, turning and walking release the adjustment. Returning to the start or closing and reopening clears the jar state. The [test](../../../../qa/waystitch_jar.py) records keyboard actions and the actual eye, yaw and focal length seen by each renderer. Separate synthetic draws inject a 55 mm offset to verify that active play and magnification ignore it. Those draws test rendering only.

## What was measured

The [records](tour.json) compare two answers at 1× and 2×, with and without expansion. WebGL covered 11 desktop sizes from 900 × 700 through 2560 × 1440 and six emulated touch sizes from 320 × 568 through 421 × 660. Canvas repeated 1120 × 790 and 320 × 568. Of the 136 paired WebGL observations, 30 previously clipped the carving. Of the 16 paired Canvas observations, three previously clipped it. All 152 now fit. The narrowest measured margin was 7.125 px. The vertical projection uses 98 face references on the gold and orange inlay, including shared corners.

All 48 WebGL touch records and all 44 desktop 2× records preserved their poses, dimensions and controls. Ten desktop **See original** cases at 2× still need vertical panel scrolling. This existing limitation is separate from the 1× fix. The exact keyboard turn and step lengths vary with frame timing.

[WebGL postcard before](before-original1-1120.png) · [WebGL postcard after](after-original1-1120.png) · [Canvas before](before-canvas-original1-1120.png) · [Canvas after](after-canvas-original1-1120.png)

All 16 downloads matched the canvas at the click. In the 1120 postcards, four sample points on the gold ring measure 226 in WebGL and 212–226 in Canvas on an 8-bit grayscale scale. The dark centre measures 12 and 18 respectively. The optional pixel check samples the top, right, bottom, left and centre on the saved image at (527,535), (530,539), (527,541), (524,538) and (527,538).

## Repeat

Use Python from the repository root. The first command checks both sets of observations, the measurements and all archived JPEG and PNG hashes without a browser. The second uses Pillow for the independent ring readings.

```powershell
python -B game/qa/waystitch_jar.py verify
python -B game/qa/waystitch_jar.py ring
```

For a fresh recording, use Chrome and Playwright with the matching Presswell and Waystitch publications. Only `seal` replaces this archive.

```powershell
python -B game/qa/waystitch_jar.py http://127.0.0.1:5081 .local-check/waystitch-jar/repeat/before
python -B game/qa/waystitch_jar.py http://127.0.0.1:7286 .local-check/waystitch-jar/repeat/after
python -B game/qa/waystitch_jar.py seal .local-check/waystitch-jar/repeat
```

The `builds` and `canvas` arrays are grouped by publication. `matches` lists the previously clipped views and the 1× layout overflows. Prefix any of the 22 `photos` keys with `before-` or `after-` for the JPEG. The [Quill route](../../../../qa/quill_tour_check.py) retains 18 identical visits per input. The [Presswell recorder](../../../../qa/presswell_jar.py) reran its 56 views on each publication. Its older projection reads the player height alone, so the replay checks its controls and poses and computes the projection independently from the draw call.

For a single serving check, import `waystitch_jar` from `game/qa` and call `live(url, touch, folder)` with a new scratch folder. This checks eight WebGL views and two downloads for that input against the final publication.
