# Wayfern · Greenhouse turn and clinic lockers

Open the [comparison page](index.html) from a checkout. Choose the greenhouse, north locker or south locker. Drag the divider or choose a whole image with the buttons. The photos, controls and labels work offline. To try the scenes, [run ARDA](../../../../context/START-HERE.md) and open [Cloudbell](http://127.0.0.1:5081/?world=cloudbell-conservatory) or [Saffron](http://127.0.0.1:5081/?world=saffron-tideworks).

## Finding the turn

In Cloudbell the climate relay has taken control of the greenhouse. The growers marked both approaches to the manual pump with fern leaves. Walk from the east arch at (12, 3) to the gold seed at (8, 3), then face the centre. On the way out, look for the matching leaves on cabinet 19. The [measured path](../fernspring/route.html) shows why a straight approach with eight-direction keyboard steering can catch the cabinet. The player still has to make the turn.

At the Saffron quay the rescue crew marked the two cases on the route to the clinic. A pair of 64 mm stripes climbs around the green locker and descends on the blue one. Both places split the existing faces to apply colour. The floor query uses the original tile faces. Collision, bot logic, weapon handling and sound settings are unchanged.

## Same camera, different markings

[Before](photos/before/poses.json) and [after](photos/after/poses.json) contain position, heading, zoom, clearance and file hashes. Each of 16 poses has three WebGL sizes and a 960 × 540 Canvas view. All 128 lossless WebP files were checked against their decoded RGB captures. At 360 × 204 with no actors the [pixel comparison](photos/compare.json) counts 12,292 changed pixels from the arch, 2,429 in the north lane and 2,162 in the south. This counts any RGB difference. The [locker report](saffron/README.md) also measures changes of at least six levels per channel. These measurements alone cannot tell whether people understand the markings.

The [offline browser test](gallery.json) opens each pair at viewport widths 320 and 1120 and checks the comparison buttons, keyboard and page width. The [game atlas](atlas.json) retains all 72 viewpoints and both eras. Only the current Cloudbell front and machine plates changed. The Reedline entry catches up with the earlier nursery work.

## Play checks and limits

- The [world and actor checks](checks/README.md) compare the routes on 24 maps, visits by both teams, bot paths, opening shots and the Cloudbell turn. All 2,160 approaches through the turn passed. Fixed-yaw direct approaches still caught the cabinet 100 times. No tested opponent vanished. At Cloudbell 21 of 17,712 silhouette masks differ at pixel edges. The floor alone reproduced all 21. One 640-wide sample lost one partially covered pixel, from 7,725 to 7,724. All other masks retained or gained coverage by pixel count.
- The [Saffron and Cinder tests](saffron/README.md) retain all 6,416 open samples. All 34 C8 shots also hit in play. The 374 Saffron and 36 Cinder probes that previously stopped without meeting a visible surface still do so. The paint leaves the physical edges in place.
- The [six story runs](stories/tours.json) cover 178 visits at 320 and 1120 pixels, including [the air pump](stories/pump-webgl-320-still-gold.jpg), [the skiff](stories/skiff-webgl-1120-still-clinic.jpg) and [the case](stories/locker-clinic-320.jpg). These were desktop Chrome runs with touch emulation at the narrow width. A physical phone and first-time visitor recognition remain untested.
- For Saffron the isolated [inspection timings](saffron/inspection.json) at 800 × 450 High have a median of 5.1 ms before and 5.3 ms after, with 95th percentiles of 8.9 and 8.8 ms. The separate match replay does not show these corners. Use the two reports for their respective scenes.

## Next stop at Kestrel

[The existing signal test](kestrel/highbeam.json) covers 56 visits per width, the eight reply patterns, retry, reduced motion, both zooms and restoring the camera. At **Check car** the passenger acknowledges the reply but the gondola is still suspended. Compare [the narrow view](kestrel/highbeam-320-safe.jpg) with [the desktop view](kestrel/highbeam-1120-safe.jpg). Keep Send again and New watch available when introducing the return journey. At 320 pixels the image is only about 143 pixels high at this stop. Check that the cable and passenger remain visible before adding controls.

## Delivery

The [local release](release.json) compares the served game on ports 5080 and 5081 with the candidate. It records 24 map revisions, five changed asset hashes, 1,197 packaged files and 1,105 files served per port. The [live controls](controls.json) cover both ports after switching. [Reproduction commands](../../../../context/TECHNICAL.md#wayfern-checks) use a separate profile.
