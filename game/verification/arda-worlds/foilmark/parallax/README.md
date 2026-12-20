# Parallax · Sunletter preflight

**The default Mirror lane close-up loses the snow trail.** Follow *Send a letter → Follow trail → Find mirrors*. The lane clue asks the player to follow gold triangles through the snow. At 1× the ground markers run beside the mirror rack. At 2× only a partial marker remains on the right at 360 px and the ground trail disappears at 1120 px. The three triangular labels on the rack remain visible. The near end facing the incoming player has a blank dark panel.

| Player stop | Touch 360 × 740 | Keyboard 1120 × 790 |
|---|---|---|
| Mirror lane | [2×](360-lane-2x.webp) · [1×](360-lane-1x.webp) | [2×](1120-lane-2x.webp) · [1×](1120-lane-1x.webp) |
| Mirror crates | [2×](360-wax-2x.webp) · [1×](360-wax-1x.webp) | [2×](1120-wax-2x.webp) · [1×](1120-wax-1x.webp) |

## Proposed change

Repeat the gold trail motif on the end panel as a small enamel marker with three triangles, one for each mirror. Keep their sizes equal so the red wax seal remains the clue. Fit the marker in the existing plate and keep the original silhouette. Limit the change to the Parallax Sunletter fitting.

The [live geometry and camera records](photos.json) identify `frontline-screen-2` on zero-based arena block 7, the fifth cover. The outward rubber face 471 is on local x = 0.5. In world coordinates its z is −3.6675 m, x ranges from −2.34625 to −1.90375 m, and y from 0.74555 to 1.14515 m. The 1120 px 1× crate view shows narrow vertical stripes near the panel edge. The steel backing face 465 occupies the same plane. Cut the steel around the plate to avoid depth conflicts. Check both renderers, movement past the end, both mirror choices and actor visibility before accepting a change.

## Repeat

From the repository root with Playwright and Chrome available, run the [capture script](../../../../qa/foilmark_parallax.py) against the Foilmark publication.

```powershell
python -B game/qa/foilmark_parallax.py .local-check/foilmark-live .local-check/parallax-repeat
```

The driver uses a private database on port 7257. It operates the visible controls and records full, unedited browser viewports at both magnifications. Both runs returned to their starting camera. Snow and focus indicators can vary between captures. This preflight records the original views only.
