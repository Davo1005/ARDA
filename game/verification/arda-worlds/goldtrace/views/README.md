# Parallax · Keep the trail visible at the rack

[Interactive view](../index.html) · [Photo hashes and poses](capture.json) · [Sweep](sweep.json) · [Earlier study](../../foilmark/mirror/README.md)

The former steel and rubber caps shared one plane. Each end now has four steel surround faces, four bevel faces, a recessed bed and twelve painted polygons. Four old faces were removed. The other 598 faces on this rack stayed in order. The [geometry check](../../../../qa/goldtrace_views.py) verifies outward winding, projected area, depth, bounds, placement and all seven ground markers. The two new motifs stay behind the old edges.

| Camera | Before | After | Width 360, triangle pixels from left to right |
|---|---|---|---|
| Lane 2× | [Foilmark](narrow-before-lane2.webp) | [Goldtrace](narrow-after-lane2.webp) | 82 / 95 / 102 |
| Lane 1× | [Foilmark](narrow-before-lane1.webp) | [Goldtrace](narrow-after-lane1.webp) | 22 / 30 / 28 |
| Crates 1× | [Foilmark](narrow-before-wax1.webp) | [Goldtrace](narrow-after-wax1.webp) | 22 / 28 / 26 |
| Crates 2× | [Foilmark](narrow-before-wax2.webp) | [Goldtrace](narrow-after-wax2.webp) | 90 / 0 / 0 |
| South centre | [Foilmark](narrow-before-south3.webp) | [Goldtrace](narrow-after-south3.webp) | 96 / 102 / 99 |
| North approach | [Foilmark](narrow-before-north1.webp) | [Goldtrace](narrow-after-north1.webp) | 100 / 92 / 90 |

The 2× crate view intentionally frames the letter. Only part of the end sign remains at the left edge. At 1× all three triangles are visible. The [full player screens](../tour/README.md) include the buttons, prompts and dial.

## Between the two stops

The [sweep driver](../../../../qa/goldtrace_sweep.py) samples a straight line and interpolates heading between the two player cameras. These are inspection samples. The driver does not change the game's camera controls or prescribe a player path. Each camera passes the standing clearance and floor checks. Separate dark and coloured renders isolate the triangles, envelope flap and wax. An increase of at least 48 in the assigned channel counts as a visible pixel. The published photographs use the actual colours.

| Surface | At least one triangle, both zooms | All three at 1× / 2× | Wax at 1× / 2× |
|---|---:|---:|---:|
| WebGL 800 | 122 / 122 | 61 / 54 | 50 / 50 |
| WebGL 360 | 122 / 122 | 61 / 54 | 46 / 49 |
| Canvas 640 | 122 / 122 | 61 / 54 | 46 / 49 |

When looking straight into the end of the rack, the far sides of the cabinet hide the wax. The new marker remains visible during that turn. A pixel count alone cannot establish that a person understands the symbol. The 108 lossless frames include seven standing positions on either side and the four tour views. Each photograph was drawn twice before saving.

To repeat use `goldtrace_views.py capture --before URL1 --after URL2 --out FOLDER`, then `goldtrace_sweep.py --url URL2 --out FOLDER` with the same new directory. Match Chrome and the graphics driver for exact pixels.
