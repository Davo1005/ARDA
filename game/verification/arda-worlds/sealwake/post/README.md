# Opal Viaduct · two strips on the crew's post

Private browser test. The player build retains its 78 mm divider.

[Release overview](../README.md) · [Earlier kite route](../../kitewire/README.md) · [Widths](dividers.json) · [Fixed frames](frames.json.gz) · [Small turns](yaw.json) · [Turn samples](yaw.json.gz)

## Read the two marks

At A8's approach to post 30, the two gold strips project to a combined width of about 2.85 pixels on a 360 × 204 surface. We kept the steel footprint, circular punches and flush face. Above and below the punches the trial leaves more of the dark backing visible. The trial pictures use a 124 mm divider in those bands.

| Renderer | Distant A8 at tick 42 | Looking straight at the same post |
|---|---|---|
| 360 WebGL | [Approach](webgl-360-ab-a8-aim-42.jpg) | [Near](webgl-360-post-north.jpg) |
| 360 WebGL with smoothing | [Approach](webgl-360-smooth-ab-a8-aim-42.jpg) | [Near](webgl-360-smooth-post-north.jpg) |
| 360 Canvas | [Approach](canvas-360-ab-a8-aim-42.jpg) | [Near](canvas-360-post-north.jpg) |
| 640 WebGL | [Approach](webgl-640-ab-a8-aim-42.jpg) | [Near](webgl-640-post-north.jpg) |
| 640 Canvas | [Approach](canvas-640-ab-a8-aim-42.jpg) | [Near](canvas-640-post-north.jpg) |
| 1280 WebGL | [Approach](webgl-1280-ab-a8-aim-42.jpg) | [Near](webgl-1280-post-north.jpg) |

The [width test](../../../../qa/sealwake_post.py) runs eleven widths against the same 18 poses from [Kitewire](../../kitewire/marks/marks.json). It changes the post module only inside each test tab. The original camera and actor poses, both assignments and six drawing modes stay fixed. We used the full pose sequence for every width. Replaying just a subset also changed a smoothed sample on the unrelated teal marker. The full runs agree on the control posts.

The [original measurement](../../../../qa/kitewire_marks.py) requires one row away from the holes where both gold columns exceed the centre by 32 luma levels. At 78 mm, A8 meets that test on 26 of 36 frames. The first tested width reaching all 36 is 124 mm. C8 keeps all 36. All seven punch locations and the unprinted side of the other post remain intact. The gold and teal readings retain their opposite colours. Punch counting at that distance is still unreliable.

## The fixed views miss four losses

The [turn test](../../../../qa/sealwake_yaw.py) adds 17 yaw offsets in sixteenths of a pixel, from −0.5 to +0.5. Across two seats, both assignments, three ticks and three 360 × 204 modes, that gives 612 comparisons for each candidate.

| Divider above and below the holes | New positive readings | Lost positive readings | Positive total |
|---|---:|---:|---:|
| 78 mm, current | 0 | 0 | 374 |
| 124 mm | 80 | 4 | 450 |
| 128 mm | 82 | 4 | 452 |
| 132 mm | 94 | 6 | 462 |
| 140 mm | 98 | 8 | 464 |
| 148 mm | 98 | 8 | 464 |
| 164 mm | 96 | 6 | 464 |

At 124 mm the four losses are A8 at tick 42, both assignments and both half-pixel endpoints in unsmoothed WebGL. The measured contrast there falls from 32.54 to 8.21. Colour and hole counts still match in every turn sample. Test a tapered edge or a second cue at another height before changing the game. A real handset test is still needed to establish what a player can identify.

With Python, Chrome, Pillow and Playwright, verify the saved data or repeat against the local release.

```powershell
python -B game/qa/sealwake_post.py
python -B game/qa/sealwake_yaw.py
python -B game/qa/sealwake_post.py --url http://127.0.0.1:5081 --out .local-check/opal-widths
python -B game/qa/sealwake_yaw.py --url http://127.0.0.1:5081 --out .local-check/opal-widths
```
