# Rosevault · where the jug comes into view

The first glimpse is on the market street, before entering the clockmaker’s shop. The first few light pixels at the tower corner give little notice of the route. Look at **street-close** to see the white jug emerge beside the tower. At **bend** the arrow points along the wall towards the potters. The return walk initially presents the jug almost edge-on. The clock on the other wall supplies a second reference.

## Reading the photographs

Both folders have the same 48 WebGL views at 640 × 360, encoded with lossless WebP and decoded back to identical RGB. A file such as `after/ret-yard-s-1x.webp` uses **s** for standing or **c** for crouching and the real Explore magnification. These are normal eye heights, with no overlays. The separate clock story lifts the eye by 0.93 m to centre its dial at 2×. The **ret-story** walking control keeps the same X, Z and yaw with no lift, so the upper edge can fall outside the frame.

| Frame | Camera |
| --- | --- |
| street, street-close | Walking west at Z 27 near X −14.5 and −16 |
| clock, bend, approach | Walking out of the shop, rounding the tower and approaching the tiled wall |
| turn | Looking directly at the jug from X −35 |
| ret-far, ret-yard, reverse | Walking back from the workshop, the yard and the wicket |
| return | Glancing at the jug beside the corner |
| ret-close, ret-story | Looking towards the new clock from the wicket and from Z 38.42 |

## Measurement

`visibility.json` pairs photographs by key. The walking tracks are native Cyan and Amber positions at 60 Hz. Only the board is tested, with no passing players. The team-independent photographs use the Cyan walk. Each frame uses the game’s regular daylight with shadow detail enabled. The `plain` control sets environment detail to zero to remove the dynamic shadow pass. Rosevault has one authored sun direction.

The jug comparison removes the profile, handle and copper band only, leaving the four tiles and arrow. The second comparison removes the new return sign. A strong pixel has a maximum RGB channel difference of at least 32. A box is the projected, frame-clipped envelope of a sign in pixels, including any obscured portion. Rebuilding the world can alter small colour values elsewhere. We therefore keep a conservative threshold of four strong pixels as a first signal and report its individual frames separately from visual recognition. Neither this measurement nor the room’s direct line to a single point guarantees that a person can read the sign.

The movement check rejects poses whose whole jug lies outside the wider 1× horizontal field. For earlier views towards the tiles, the script projects the relevant opaque world triangles onto an enlarged rectangle enclosing the jug. Each triangle removes the area it covers. If a portion remains, the script checks consecutive actual frames through the first strong signal. This ensures early views down the street are included even when the room reports a blocked centre ray.

| Direction and stance | First signal at 1× | First signal at 2× |
| --- | ---: | ---: |
| To potters, standing | 337 | 335 |
| To potters, crouching, Cyan | 657 | 656 |
| To potters, crouching, Amber | 656 | 655 |
| Return, standing | 73 | 73 |
| Return, crouching | 140 | 140 |

All 32 combinations of team, direction, stance, zoom and detail kept their first jug signal. At the first standing view down the return lane, the jug projects into just two columns at 1×. Removing the jug changes 11 strong pixels. The return board changes 353. At 2× the figures are 41 and 1,454. The nearby post still obscures part of the face. Look for the arrow before the dial.

`changes` independently compares the two real photographs without diagnostic removal. It records the number of strong differences and their enclosing pixel bounds, with exclusive right and bottom edges. Empty change bounds mean that no difference reached that threshold. The `shots` records contain the separate isolation measurements. A handful of pixels can vary with GPU and texture loading.

## Repeat

Use the game QA Python environment with Pillow, Playwright and Chrome. Serve Homewake and Pinion locally on the example ports. The route archive retains the verified common walk. Run from the repository root and direct output to a new folder.

```powershell
python game/qa/pinion_tiles.py http://127.0.0.1:5081 http://127.0.0.1:6962 game/verification/arda-worlds/pinion/routes/walk.json.gz .local-check/pinion-replay
```
