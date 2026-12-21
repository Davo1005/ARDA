# Rain Gardens · Find tray nine

Choose **Explore Rain Gardens → Find tray nine**. Leave 2× on and look just above the six turquoise drops. The pale veins branch from the centre of each blade. On a small display, expand the view using the upper-right icon. Tapping 2× switches to a wider 1× view with the large drop and the flowers on the cart. The planter has 13 blades. Some overlap or sit behind the wooden rim from this angle.

| Input | First view at 2× | Expanded 2× | Wide 1× |
| --- | --- | --- | --- |
| 1120 × 790 keyboard | [Earlier](before-leaf-1120.jpg) · [Now](after-leaf-1120.jpg) | [Earlier](before-expanded-1120.jpg) · [Now](after-expanded-1120.jpg) | [Earlier](before-wide-1120.jpg) · [Now](after-wide-1120.jpg) |
| 320 × 568 emulated touch | [Earlier](before-leaf-320.jpg) · [Now](after-leaf-320.jpg) | [Earlier](before-expanded-320.jpg) · [Now](after-expanded-320.jpg) | [Earlier](before-wide-320.jpg) · [Now](after-wide-320.jpg) |

## Follow the growers

Choose Lens → Wall → Low. Compare the [covered tray](after-cloth-320.jpg) and [Lift cloth](after-open-320.jpg). Look → [Bird](after-bird-320.jpg) → [Seal](after-marks-320.jpg) → Three → Pink leads to the [pink cosmos](after-bed-320.jpg). Following Two leads to the [blue bed](after-blue-320.jpg).

The [driver](../../../../qa/dewlace_tour.py) runs the [existing route](../../../../qa/dewmark_tour_check.py) in muted Chrome. Each input on each build visits 53 stops and takes both choices at each of the 12 stops. It checks Top → Retry, Eye → Back and Two → Retry, then the correct answers, Again, Return to start, the other branches, exit and re-entry. The manual 1× route uses reduced motion. At 36 visits a separate SoloCamera advances for ten 60 Hz steps. All pass the 0.45 m clearance and 0.25 m travel thresholds.

Fourteen extra observations per input cover framing and the cloth. Lift → Lower → Lift → Look changes the tray mesh from 436 faces to 426, 436, 426 and back to 436. Both zooms preserve the camera while the cloth moves. Look hides and resets the switch. No page errors occurred on either route. Touch was emulated in Chrome.

## Live canvas readings

Each cell gives changed RGB pixels followed by the brighter green subset, sampled with reduced motion before JPEG compression.

| Width | 2× | Expanded 2× | 1× | Expanded 1× |
| --- | --- | --- | --- | --- |
| 1120 | 27,360 / 5,460 | 35,263 / 7,100 | 9,074 / 1,549 | 11,677 / 2,035 |
| 320 | 1,772 / 284 | 3,360 / 586 | 608 / 70 | 1,130 / 150 |

The rectangles bound all 13 original triangles projected into the public view. Counts include shaded faces and antialiased edges. A bright green pixel needs green above 145, red plus 25, blue plus 47 and the earlier green plus 20. This approximates vein contrast. It cannot establish how many individual veins a player can distinguish. The one, two and three drop labels retain identical positions and RGB (42, 190, 202) at all 48 sampled centres.

[The report](tour.json) stores visits and camera readings under `builds.before` and `builds.after`, ordered keyboard then touch. The `matches` array contains the measured changes. The 30 screenshot pairs have SHA-256 digests in `photos`. Each compressed RGBA rectangle has a digest of its unpacked bytes in `wide[].samples`.

## Verify

Run from the repository root with Pillow and Playwright available. Verification reads the archive offline. A live check uses Chrome and writes only to scratch. Omit `--touch` for keyboard. Fresh counts must match the archived preview within 5% or ten pixels, whichever is larger.

```sh
python -B game/qa/dewlace_tour.py verify
python -B game/qa/dewlace_tour.py live .local-check/dewlace-story/live-touch --url http://127.0.0.1:5081 --touch
```

To reproduce, replace OLD_URL and NEW_URL with the addresses of separate Cobaltshift and Dewlace publications. Only the final command replaces the archive.

```sh
python -B game/qa/dewlace_tour.py OLD_URL .local-check/dewlace-story/story-before
python -B game/qa/dewlace_tour.py NEW_URL .local-check/dewlace-story/story-after
python -B game/qa/dewlace_tour.py seal .local-check/dewlace-story
```
