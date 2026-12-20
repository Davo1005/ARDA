# Pinwing · Coil Market

[Compare the couriers and the two turns](index.html) · [Play the market](http://127.0.0.1:5081/?world=tokyo) · [Set up another computer](../../../../context/START-HERE.md)

[![Folded kingfisher shoulders in the umbrella yard](views/after/kingfisher-webgl.webp)](index.html)

The market dyers fold the blue courier bird's wings into the shoulders of both teams' rain capes. A gold binding separates the two layers. Each tip repeats the runner's crew colour. Look for the teal point beside the left post of the umbrella yard in **Բակի դուռ**. Switch to **Անցում** to see the kitchen angle that still hides a crouched runner. The paired crops show the same place at the same scale.

In a match, look at a teammate or rival in Coil Market. In Explore, follow Market walk from the fish counter through the curtains to the kitchen to visit the route. The outfit is worn by other team players. The comparison works offline and includes both renderers, both teams and all three models.

## A visible shoulder and a registered hit

| Recorded outcome | Inkflight | Pinwing |
| --- | ---: | ---: |
| Targets visible at the 38 accepted offsets on both renderers | 0 | 36 |
| Extended shot lines touching the posed body at those offsets | 0 | 26 |
| Accepted straight and east-gap controls with a visible body | 508 | 508 |
| Accepted samples without body pixels in the motion replay, WebGL | 149 | 14 |
| Accepted samples without body pixels in the motion replay, Canvas | 153 | 15 |

[Motion replay](motion/README.md) covers 656 recorded positions, including repeated starts. 430 samples accepted the shot. At the yard, the first step now shows the rival immediately. In the kitchen, the two initial rays pass 449.99 mm from the centre of a 450 mm target. Both crouched targets remain hidden. In the standing-to-crouched sidestep the body appears on update 3 in WebGL and 4 in Canvas, previously 6. No hand or weapon mask changed.

[Game checks](checks/README.md) show all 523,200 occupied-room shot results unchanged. Fifteen blocked centre views now show some clothing beside cover, including a narrow counter edge that remains protected at every sampled angle. A visible tip alone cannot tell a player whether a shot will land. Match rules, physical cover, the 310 mm opening and saved sound preferences remain intact.

[Movement and cover](routes/README.md) include 1,312 bot legs and 39,380 movement updates per package. The new sleeve cleared every tested wall under normal movement and at the highest reaction used in play. A deliberately stronger, unreachable pose penetrated one collision box by 1.05 mm. The additional depth trials for C8 changed no routes and still left incoming angles exposed. Keep the published geometry.

## Presentation and cost

[Portraits](views/comparison.json) use unmodified game rendering at 960 × 540. The same cyan runner visits Switchyard and returns to the market in a single tab. The Switchyard images match between builds and both market repeats match their first images. [First-person movement photographs](motion/comparison.json) use the original held item at 640 × 360. The local page opened offline at 1220 and 320 CSS pixels with all 48 visible source images verified by digest.

[Timing](timing.json) compares 2,160 synchronised WebGL frames per edition at 800 × 450 on the same Windows computer. Five cameras include an empty view and three runners together. Both browser load orders and both draw orders were tested at three detail levels and two zooms. Overall median completion went from 12.4 to 12.3 ms and p95 from 17.8 to 17.9 ms. The median difference across paired six-frame blocks was +0.1 ms. Individual views varied. No performance gain is established.

[Local release](release.json) records the four changed client files. The shared renderers contribute to all 24 revisions. Only the market supplies the new outfit. All [72 fresh atlas photographs](plates.json) matched across the two builds. One Salt Archive machine view differed from its older stored image in both runs and again in a separate repeat. The [144 stored images](atlas.json) retain their hashes. [Live walk](live.json) covers keyboard and emulated touch, resume, reload and replay. [Clean startup](portable.json) used 1,314 files from the Git index on this Windows machine. A second physical device remains untested.

## Repeat the comparisons

Follow the [room](checks/README.md), [motion](motion/README.md) and [navigation](routes/README.md) instructions with the previous and current builds served separately. Use the same host and Chrome for both. The following PowerShell example assumes Inkflight on 7101 and Pinwing on 7200. The viewer test works without servers.

```powershell
$prior = 'http://127.0.0.1:7101'
$current = 'http://127.0.0.1:7200'
$out = '.local-check/pinwing-review'
python -B game/qa/pinwing_views.py $prior $current "$out/views"
python -B game/qa/pinwing_cost.py $prior $current "$out/timing.json"
python -B game/qa/pinwing_viewer.py --output "$out/gallery"
python -B game/qa/sunplume_checks.py fire $current "$out/kilns"
```

## Next stop · Coalclay

[Eight kiln pairs](kilns/fire.json) establish the current cold, lit and restored states. Compare [cold](kilns/canvas-all-1-cold.png) and [lit](kilns/canvas-all-1-lit.png) at 1×. The next step is to recover the [auxiliary return view](../rekindle/art/canvas-return-1.jpg) and check the thin feather shafts separately at both zooms. The new baseline covers the two main cameras only.
