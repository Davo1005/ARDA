# Clasp • Reading the van corner

The van faces south. The grille, headlights and windscreen are at the end nearest Z −24.75. The jars run along the sides. In the west view the copper feather is on the viewer’s left and the exposed part of the opponent is on the right. Compare `after/line-open-west-s-1x.webp` with `after/line-blocked-west-s-1x.webp` to see what less than two centimetres of movement changes.

## What changed

Of 52 paired views, 48 have different RGB pixels. The four 2× detail views of the side panels (`display` and `far-side`, both stances) match exactly. The new metalwork narrows the view around both ends of the bonnet. All eight actor views retain part of the opponent. In the two standing and two crouched open views, the full body silhouette has fewer visible pixels than in Sunplume. The room still awards the shot. The table counts distinct screen positions occupied by the opponent with their held prop omitted.

| Camera and posture | Open, Sunplume → Clasp | Blocked, Sunplume → Clasp |
| --- | ---: | ---: |
| West, standing | 6,001 → 3,825 | 5,975 → 3,307 |
| East, standing | 6,037 → 3,735 | 6,009 → 3,215 |
| West, crouched | 3,959 → 3,284 | 3,716 → 2,798 |
| East, crouched | 4,131 → 3,194 | 3,883 → 2,706 |

The room tests one line through the target. A blocked shot can leave the head, shoulder or boot visible beside the van. The eye and room firing heights also differ. Coverage counts alone cannot establish whether someone can recognize the opponent.

## Cameras and evidence

- `before/` holds Sunplume (ddb361ae), `after/` holds Clasp (28a01e92). The frames are lossless 640 × 360 WebP captures of the game canvas at 4,500 ms, WebGL with full scene detail, small-screen smoothing disabled. There is no added reticle or colour overlay.
- Eleven inspection poses each use standing (`s`) and crouching (`c`) eye heights at 1× and 2×. `approach` and `return` use the movement heading from the archived walk on leg 6. The other nine views stand on the surrounding walkable floor, checked against the layout with 45 cm clearance. Use `south-west` and `south-east` for the front corners, `north-west` and `north-east` for the back, and `nose` for the central clasp. The two `graze` angles look along the front edge.
- The eight active 1× `line` views use Sunplume’s native probe records 0–3 and 20–23. The same records matched both Clasp runs. C1 looks east from the west and A1 looks west from the east. The open pair is around Z −24.758 and the blocked pair around −24.738. Each uses its exact native coordinates and shooter yaw. The pictures stage a two-person duel with Wayfinder and slot 19, the other player facing the viewer, and the local weapon drawn. The other fourteen seats are omitted in the pictures. The room outcomes are reported separately from this visual reconstruction.
- `visibility.json` lists filename stems under `views`. In each edition, shots include camera pose in metres and radians, image SHA-256 and, for duels, native outcome and actor coverage. A separate diagnostic render preserves cover depth and reads actor alpha without ground shadows. `actor.body` omits the remote prop, `actor.full` includes it. Mask hashes cover sorted pixel indices from top left in compact JSON. `actor.rgb` counts all changed RGB pixels on removing that opponent, including shadows. `actor.onFull` counts only those in the equipped silhouette. The diagnostic page must reproduce each ordinary actor image byte for byte after RGB decoding.
- `changes` measures differences between the two whole frames. `pixels` counts any RGB difference and `strong` requires 32 or more levels in at least one channel. Rectangles use left, top, exclusive right and exclusive bottom.

## Repeat

From the repository root, use Python with Pillow, Playwright and Chrome. Serve the two published builds locally. To write a fresh comparison outside this archive run

```powershell
python game/qa/clasp_views.py http://127.0.0.1:5081 http://127.0.0.1:6994 .local-check/clasp-replay
```

The script reads the shared [walk](../../sunplume/routes/walk.json.gz) and [native probes](../../sunplume/routes/probes.json.gz). Image encoders, graphics drivers and edge sampling can change exact hashes and counts on other computers.
