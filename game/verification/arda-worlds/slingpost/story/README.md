# Cerulean Lift · A parcel for the clinic

Choose **Explore Cerulean Lift → Carry supplies → Take stairs → Follow tiles → Hook sling**. Pull twice and watch the case reach the landing. **Lower** works halfway up and at the landing. **Hand over** leaves the hook clear. Follow **See brake** to check the locked car or choose **New parcel** to restart.

| 320 × 568 touch emulation | Quillmark | Slingpost |
| --- | --- | --- |
| Hook sling | [Before](before-hook-320.jpg) | [After](after-hook-320.jpg) |
| Pull once | [Before](before-half-320.jpg) | [After](after-half-320.jpg) |
| Pull twice | [Before](before-top-320.jpg) | [After](after-top-320.jpg) |
| Hand over | [Before](before-sent-320.jpg) | [After](after-sent-320.jpg) |

Compare [the ground view](after-half1-320.jpg), [the expanded view](after-halfExpanded-320.jpg) and [the keyboard view](after-half-1120.jpg). The small parcel relief over the door stays in place throughout.

## The red cross in the photograph

The lossless [hook](after-hook-320.png), [halfway](after-half-320.png) and [landing](after-top-320.png) cards each carry a 288 × 141 scene. The cross moves up by 27 pixels per pull, measured at the top of its bounding box. The [delivery card](after-sent-320.png) has a 288 × 146 scene because the controls change.

| Window and stop | Exact #cc2e1f pixels before | After | Rows occupied after, inclusive |
| --- | ---: | ---: | --- |
| 320 · Low | 0 | 22 | 113–119 |
| 320 · Halfway | 0 | 22 | 86–92 |
| 320 · Landing | 0 | 24 | 59–66 |
| 320 · Delivered | 0 | 0 | — |
| 1120 · Halfway | 0 | 424 | 335–366 |
| 1120 · Delivered | 0 | 0 | — |

The exact colour comes from the red panels on the moving parcel. The test searches the whole PNG. Quillmark has no pixels of that colour in the six matched cards. The first three 320 canvas readings in this Quillmark run were identical. Other readings varied slightly between frames, so the check uses the cross and actual parcel geometry to locate the load.

## Evidence

- [Handline](../../../../qa/handline_tour_check.py) runs 27 visits covering all 16 choices including the start. It checks the brake and drum, all three ways to reach the steps, ascent and descent, a second handover with reduced motion, restart, the two saved zoom levels and reopening. Seven one-metre movement probes use the ground camera at the aid chest and hook.
- A fresh visit follows eight rope steps with reduced motion, then the same eight with normal motion. The probe records the actual scene faces returned to the renderer. At each stop the camera stays at x 21.75, z −30, yaw −0.76093. The magnified inspection uses y 4.45. The 1× views return to ground level.
- The CSS badge still raises the parcel 10 units per pull and lowers the grip equally. The centre of the parcel’s cream body rises from 3.152 m to 4.692 m to 6.232 m. The delivery frame keeps the pulley and removes the six parcel faces and four red cross panels immediately. Reduced motion reaches each stop on the first observed frame.
- A further pull, reversal and re-pull interrupt travel before halfway. Slingpost recorded 282 keyboard frames and 277 touch frames during normal travel, plus 36 per input during the interruption. **Return to start** clears the load during motion and restores the exact starting pose. Opening the front line and reopening Explore leave the story inactive.

## Repeat

The [record](tour.json) lists keyboard first (1120 × 790), then touch emulation (320 × 568). `photos` maps each gallery name to the two JPEG hashes. Prefix the name with `before-` or `after-`. The first five photos per run come from the full route. The original Handline records retain their scratch filenames inside `visits`. Use the `photos` index for the saved photographs. Rope and exit photos use the reduced-motion run. `samples` holds the eight still readings. `travel` and `interrupted` retain the variable-length normal-motion frame sequences. Each downloaded postcard was compared against the original canvas at the moment of the click. The saved PNGs let the offline check repeat the before/after RGB comparison. A whole-frame change can include time-dependent scenery. The `redBounds` entries in `cardChanges` use exclusive right and lower coordinates.

Run the offline check from the repository root with Python and Pillow.

```powershell
python -B game/qa/slingpost_story.py verify
```

For fresh recordings use Chrome, Playwright and the two matching builds. Only `seal` replaces the archive. The ports below were used for capture. A serving check can import `slingpost_story` from `game/qa` and call `live(url, touch, folder)` with a scratch `Path`. A browser emulating touch does not establish performance on a physical phone.

```powershell
python -B game/qa/slingpost_story.py http://127.0.0.1:5081 .local-check/slingpost-story/repeat/before
python -B game/qa/slingpost_story.py http://127.0.0.1:7281 .local-check/slingpost-story/repeat/after
python -B game/qa/slingpost_story.py seal .local-check/slingpost-story/repeat
```
