# Dyer’s Cut · Jar carving

At 320 × 568 the 1× camera now shows the feather tip and about ten pixels of clay beneath it. Presswell fits the tools in three rows on a short portrait touch screen. The camera, zoom and carving stay in place.

| 320 × 568 at 1× | Giltbarb | Presswell |
| --- | --- | --- |
| Notched | [Before](before-original1-320.jpg) | [After](after-original1-320.jpg) |
| Smooth → See original | [Before](before-match1-320.jpg) | [After](after-match1-320.jpg) |
| Downloaded postcard | [Before](before-original1-320.png) | [After](after-original1-320.png) |
| Expanded | [Before](before-originalExpanded-320.jpg) | [After](after-originalExpanded-320.jpg) |

## Player route

Open **Explore Dyer’s Cut → Find the forgery → Hidden jars → Dyed screens → Water census → Census lens**. Pick **Notched** or **Smooth → See original**. From the [default close view](after-original-320.jpg) use the magnifier to return to 1×. The notch is on the left edge of the feather. Save a postcard, try expand and restore, then use **Return to start** or exit exploration. Reopening starts with the ordinary toolbar.

## Measurements

The [paired records](tour.json) cover 56 poses per build. Each of seven viewport sizes has both answers at 1× and 2×, ordinary and expanded. The test uses muted Chrome with reduced motion, emulated touch for portrait and keyboard at 1120 × 790. The tag only applies to the jar. The compact grid requires a coarse pointer, portrait orientation, width up to 420, height up to 660, 1×, closed journal, ordinary view and no station walk.

| Viewport | Canvas, before → after | Lowest reference above the bottom, px |
| --- | --- | --- |
| 320 × 568 | 288 × 137 → 288 × 202 | −1.756 → 10.022 |
| [360 × 640](after-original1-360.jpg) | 328 × 257 → 328 × 274 | 24.886 → 33.386 |
| 420 × 660 | 388 × 270 → 388 × 287 | 12.433 → 20.933 |

The two answers give the same three changes. All six changed layouts have at least 44 × 44 CSS pixels per measured button, no button text overflow, no vertical panel overflow and no controls beyond the viewport. The rest of the poses, including 375 × 667, 390 × 844 and 421 × 660, retain the measured dimensions and camera. The lens, machine copy, both returns and direct close followed by reopening clear the jar tag. Each downloaded PNG matched the canvas at the click.

The [probe](../../../../qa/presswell_jar.py) transforms the live mesh’s 98 gold and orange face references into world coordinates and computes their vertical projection with the recorded camera. These are vertex references, including shared corners. At 320, 13 previously fell below the frame and all 98 now fit. This measures vertical fit only. The [desktop 1× view](after-original1-1120.jpg) still clips 13 references at the bottom in both builds. The deficits are 7.075 px for Notched and 8.049 px for See original. Desktop framing is a separate follow-up.

## Replay

From the repository root run the offline archive and hash check with Python.

```powershell
python -B game/qa/presswell_jar.py verify
```

With the original publications, Playwright and Chrome, record to scratch first. Only `seal` replaces the archive.

```powershell
python -B game/qa/presswell_jar.py http://127.0.0.1:5081 .local-check/presswell-jar/repeat/before
python -B game/qa/presswell_jar.py http://127.0.0.1:7284 .local-check/presswell-jar/repeat/after
python -B game/qa/presswell_jar.py seal .local-check/presswell-jar/repeat
```

Import `presswell_jar` from `game/qa` and call `live(url, touch, folder)` with a separate scratch folder per input to check an active Presswell publication. In `tour.json`, `builds` contains the two runs per publication and `matches` lists the changed poses. Prefix each of the 18 keys in `photos` with `before-` or `after-` for the corresponding JPEG.
