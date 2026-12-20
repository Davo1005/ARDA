# Tideguard · Spindle Quay

[Open the Armenian comparison](index.html) · [Compare two players](index.html#test) · [Print the three windbreaks](Spindle-Quay.svg) · [Start on another computer](../../../../context/START-HERE.md)

Open **Explore world → Harbour walk**. The water crew painted over the scanner eyes on the lower posts. Follow the boat past the lighthouse on one handrail and the water towers on the other. Find the same sails on the short market panel. Look through the lane window for the enamel tide scale. The three scheduled stops still lead from Market ramp to Stitched sail and Quay landing.

The [release](release.json) advances Spindle Quay alone from Sailcloth `e3fa6aabbc20` to `53e1a98c55bd`. The only runtime file edited is [repair-loft.js](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/cape-town/repair-loft.js). The old collision, room rules, bot movement, audio and saves remain in use.

## What the guards cover

* [Navigation and shooting](routes/README.md) · The game stopped shots at several gaps between the old rails. Geometry now intersects 1,022 additional blocked segments, including 16 actual room shots. All 1,248 tested stops have a visible surface along the line. All 112 free lines stay clear. A separate 1 mm sweep checks 120,456 stops and 2,368 open probes. Cutting two posts and their collars flush with the street removed all 200 previously recorded intersections on open probes. Eight end cases lie in the plane of a cap and receive a separate check.
* [Target visibility](sight/README.md) · The 24 shots that hit and all 368 moving views keep their exact masks in each of three display modes. On 36 other free lines a smaller part of the rival is visible. Every free line retains a target. The new guards can leave a rival's head or feet in view while the torso is protected. The measurements apply to the tested centres and poses.
* [Paired photos](views/comparison.json) · The album compares the same 14 standing cameras in WebGL and Canvas. The two-player controls show 64 of the [96 additional frames](sight/comparison.json), covering both directions, both rails, both stances independently and two renderers. The vector sheet flattens the outer panels of the [actual meshes](views/panels.json) at a shared scale.
* [Play and bots](checks/README.md) · 24 worlds, 22 walks, 98 progress states, 2,368 visits, 384 pursuits, 3,072 opening races, 144 unchanged atlas photos. The existing 29 contacts in the eastern loft recur at 20, 30, 40, 50 and 60 Hz. Each rate has 16 first-plan arrivals per loft and no contacts in the western workshop. Both ambient sound and steps start off. Saved settings remain independent.
* [Paired frame times](timing.json) · Six standing views, two zooms, three tiers, reversed load order. Desktop Chrome at 800 × 450 measured 1,728 draws per build. Median completion changed from 5.6 to 5.7 ms and p95 from 8.2 to 8.3 ms. The paired median difference was +0.10 ms. The largest was +0.45 ms at the eastern windbreak. A real handset was unavailable.
* [Fresh copy](portable.json) and [live walk](live.json) · A fresh runtime made from 1,318 Git files started on this Windows host. All 24 revisions matched. Both player listeners served the same 1,144 checked files. The three stops, resume, hide, reopen, reload and replay passed with a keyboard and emulated touch.

## Repeat

Use Python 3 with Pillow and Playwright, installed Chrome, .NET 10 SDK and Node 24. The [room](routes/README.md), [mask](sight/README.md) and [regression](checks/README.md) guides give their individual commands. From the repository root the first three commands work without running a game server.

```powershell
python -B game/qa/tideguard_routes.py verify game/verification/arda-worlds/tideguard/routes
python -B game/qa/tideguard_sight.py verify
python -B game/qa/tideguard_viewer.py
```

For new photos and timing, serve Sailcloth at the first URL and Tideguard at the second. Capture both packages on the same machine.

```powershell
$old = "http://127.0.0.1:7256"
$new = "http://127.0.0.1:7259"
$proof = "game/verification/arda-worlds/tideguard"
python -B game/qa/tideguard_views.py $old $new "$proof/views"
python -B game/qa/tideguard_print.py
python -B game/qa/tideguard_cost.py $old $new "$proof/timing.json"
```
