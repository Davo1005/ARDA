# Reedtip · the cooks’ mark at Coil Market

[Open the Armenian comparison](index.html) from the checkout. In **Անկյուն**, look immediately left of the red umbrella sign. Compare the shoulder tip and the brass straps with the slider. **Շարժում** follows the two observers from first person. The 56 offline photographs use both WebGL and Canvas. The link above the slider opens the selected new frame at its original size.

[![The reed at the kitchen gate](views/after/jamb-webgl.webp)](index.html)

In [Coil Market](http://127.0.0.1:5081/?world=tokyo) follow **Explore world → Market walk** from the fish counter through the indigo curtains to the kitchen. The night cooks have cut the red wire to the machine eye. Their mark is a reed growing through its lens. Walk around the end of the wall to see the other side of the passage. The rival in the comparison is a match actor.

## The original problem

At one heading a shot clears the cedar by 1.034 mm and grazes the edge of a crouched courier's 450 mm target radius. The old wall hid every body pixel from both standing and crouching observers. [Removing the tile alone](edges/README.md) revealed part of the courier only to the standing observer. Removing the counter had no effect.

The new cedar end slopes back from the loading lane above the original shoe. The tile follows the cut. Two pairs of brass straps retain the old square edge at the height of the firing lines. [The paired scenes](views/comparison.json) show a change of 66 faces and 152 triangles in the kitchen. Only `lantern-court.js` changed in the game. The character mesh, room rules, sign, 310 mm counter recess and movement boundaries are intact.

| Version | Previously stopped rays passing through the visual cut |
| --- | ---: |
| Unbound sloping end | 655 |
| Narrow tabs | 238 |
| Full-width brass | 0 |

[The directional sweep](routes/README.md) includes 90,688 server outcomes. The triangle comparison uses 3,948 native rays and 85,404 reconstructed ones. It excludes 1,336 exact tangencies with uncertain entry points. All 546 open doorway, direct and east-offset controls remained clear. The wider sweep still finds 30 older successful angles touching opaque geometry on the return. Those need a separate check.

## What a player can see

* In the [doorway checks](checks/README.md) both renderers show a body at all 38 accepted offsets, up from 36. The two new glimpses are beside the aim point. The native shot intersects the posed body in 26 cases, as before.
* The [three-outfit test](tangent.json) repeats [the original hidden poses](../kitchen-tangent/README.md). All 324 readings at tick zero now include part of a body. All 36 sidestep controls stay visible. The lowest count is three Canvas samples at 360 × 204. Counts measure coverage. They cannot establish reliable recognition on a phone.
* The [moving replay](edges/comparison.json) shows a target for every one of the 430 accepted samples in each renderer. The same corner also exposes a sliver of clothing on five more stopped poses in both renderers. A sixth gains two WebGL pixels alone. A shot can still meet cover.
* The [navigation replay](routes/README.md#interception) preserves 1,312 bot legs. In the separate full-room drill, A8 overtakes retreating A1 at 750 ms in both directions at 20 Hz. Braking A8 prevents the transfer through 900 ms.

## Performance and release

[Paired Chrome measurements](timing.json) cover four viewpoints, three detail tiers and two zooms with both load orders. Each build produced 1,728 draws at 800 × 450. Completion including readback had a median of 12.5 ms and p95 of 16.9 ms on both. The median paired block difference was 0.0 ms overall. The kitchen view rose 0.35 ms, while the other three views fell by 0.10 to 0.175 ms. These are local measurements. Physical phones and a second GPU remain untested.

[All 24 worlds](checks/regression.json) retained their routes, 22 walks and 98 saved states. The 523,200 room shots retained their outcomes. Background audio and footsteps start silent and continue to respect independent saved settings. All 144 [atlas images](atlas.json) remained identical.

[The clean startup](portable.json) used 1,316 Git files and a disposable data directory on the same Windows host. [Both local ports](release.json) matched 1,234 web files and 1,142 HTTP assets apiece. [Market walk](live.json) resumed and restarted with keyboard and emulated touch. For another computer use [the handoff](../../../../context/START-HERE.md). Local account and browser data stay separate.

## Reproduce

Serve [Fanlight](https://github.com/Davo1005/ARDA/commit/79bd1a78f058b73c6869aca6671634b283c85a04) and this release on distinct ports with disposable data. Run from the repository root with Python, Playwright, Chrome, Pillow and NumPy. Substitute your ports. Run timings separately from other browser workloads. The linked reports document the .NET and Node tests.

```powershell
$old = 'http://127.0.0.1:7101'
$new = 'http://127.0.0.1:7202'
$out = '.local-check/reedtip-repeat'
New-Item -ItemType Directory -Force $out | Out-Null
python -B game/qa/reedtip_views.py $old $new "$out/views"
python -B game/qa/reedtip_tangent.py $old $new "$out/tangent.json"
python -B game/qa/reedtip_routes.py verify game/verification/arda-worlds/reedtip/routes
python -B game/qa/reedtip_viewer.py
python -B game/qa/reedtip_cost.py $old $new "$out/timing.json"
```
