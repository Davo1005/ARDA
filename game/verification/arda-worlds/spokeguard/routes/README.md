# Spokeguard · room to walk

The bicycle stand and the wheel bench still leave **1.51 m of usable width** for the player’s centre. Stand with the bicycle on your left and pass the tools on your right. The amber lamp is ahead. Through the rear door, turn left toward the studio and return by its side door.

## What changed at the two work surfaces

The new decoration has 420 faces. The [geometry check](../../../../qa/spokeguard_nav.mjs) assigns every face to the collision box that contains all its vertices. All 186 stand faces and 234 bench faces fit their original boxes. On the aisle side the nearest points sit 5.00 mm and 5.08 mm inside those boxes, respectively.

The published Explore camera passed 72 trials along X 22.00–23.51, including both exact limits and points 1 mm inside them. Moving 1 mm outside either limit stopped the camera against the appropriate fixture in the other 24 trials. The test used both travel directions at 30 and 60 Hz, walking, crouching and sprinting. All 4,033 sampled positions matched [Goldspoke](../../goldspoke/routes/). The sampled travel is between Z 8.7 and 14.2. These are movement checks. A shot or a visible silhouette uses different geometry.

## Guided and free movement

The [original guide driver](../../../../qa/station_walk_check.py) visited the market aisle, workshop lane, repair stand and delivery yard on keyboard and emulated touch. Both trips earned the stamp and retained the saved checkpoints, journal resume, hide and reopen, completion after reload and restart.

The extra trip used a saved stop-three fixture. From there, normal controls went through the workshop, yard and transom studio and back to the mechanic. The recorded X coordinates interpolate the crossing at Z 16.50. The usable interval for the player's centre is 23.10–24.14.

| Input | Trip length | X leaving | X returning |
| --- | ---: | ---: | ---: |
| [Keyboard](keyboard.json.gz), 1120 × 790 | 54.50 m | 23.672 | 23.721 |
| [Touch](touch.json.gz), 320 × 568 | 55.79 m | 23.574 | 23.690 |

The traces record changed poses as X, Y, Z and yaw in radians. A stop indexes its zero-based frame. The browser runs use real time and can vary. Touch was emulated in desktop Chrome.

## Native controls

The two publications preserved 774,000 movement ticks in four team and stance circuits, 112 directed routes, 256 door returns, 96 cover returns and 11 patrol legs for each team. The 128 assignments retained all 20,441 position samples and the same moving and held sight windows. The [report](comparison.json) uses the archived Goldspoke returns and seat controls. The server and map identifiers vary by release.

## Repeat

Run from the repository root with Python, Playwright, Chrome, Node and the .NET 10 SDK. `capture` reads the published Goldspoke and Spokeguard directories and uses the running Spokeguard game for browser checks. Both publication paths can be supplied in that order with `--publications` for capture and seal. The last command checks the archive without a running server.

```powershell
$qa = 'game/qa/spokeguard_nav.py'
$work = '.local-check/spokeguard-nav'
python -B $qa capture $work --origin http://127.0.0.1:7042
python -B $qa seal $work
python -B $qa verify game/verification/arda-worlds/spokeguard/routes
```
