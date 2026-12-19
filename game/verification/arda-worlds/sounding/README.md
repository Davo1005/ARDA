# Sounding · Breakwater

[Before and after](index.html) · [Cabinet experiment](step.html) · [Eight-map comparison](visibility.html) · [Reproduce the checks](../../../../context/TECHNICAL.md#sounding-checks)

In **Explore world → Follow the sand**, choose **Signal tug** at the first or last stop. The pilots need water before the AI patrol returns. Find their signal between the rubber fenders and choose a glass that still measures one pumping interval. Raising and lowering the flag changes the clue and camera. The artwork on the buildings and boat stays fixed.

| Visit | What to inspect |
| --- | --- |
| [Life ring locker](story/sounding-320-locker.jpg) | Find the dark eye and forked tail of the gold fish. The [wide reverse view](art/webgl-reversePennant-2.jpg) shows both tail tips. |
| [Tug reserve](story/sounding-1120-snare.jpg) | Pick the hook to find its source below the machine pickup. Check the locker to try again. |
| [Transfer hose](story/sounding-1120-hoist.jpg) | The fish appears beside a glass on the stern window. |
| [Battery feed](story/sounding-320-trap.jpg) | The tank glass spills sideways. Compare it with the [working pump timer](story/sounding-320-pump.jpg). |
| [Water delivery](story/sounding-1120-water.jpg) | Lower the flag and check the [all-clear](story/sounding-320-clear.jpg). Replay or return to the five original stops. |

[Keyboard and emulated touch](story/sounding.json) passed both entrances, both errors, retries, reduced motion, replay, original zoom and camera restoration. The [sand route](sand/sand.json), [Quay walk](walk/walk.json) and four other story maps retain their own controls.

## Why the shot reaches a hidden player

At 60 Hz, tick 5 is about 83 ms into the opening. A3 aims at C2. The line passes 16.936 mm west of the cabinet and enters parked C1’s collision disk first. Aiming at C1’s centre instead puts the line 110.600 mm inside the cabinet edge. At ticks 30–32 the direct shot hits C1 and the C2 line hits the cabinet. Both marks agree. [Native measurements](after-breakwater-cabinet.json) and [122 independent direct shots](after-breakwater-interception.json).

The [four examples](step.html) use matched cameras. The solid box and object removals exist only in the test. Pixel counts below use the smoothed 360 view and count changes in body colour.

| Camera | In game | Exact box | Cabinet removed |
| --- | ---: | ---: | ---: |
| A3 viewing C1 at 5 | 0 | 0 | 199 |
| A3 viewing C1 at 6 | 7 | 0 | 190 |
| C2 viewing A3 at 29 | 0 | 0 | 0 |

At tick 5 removing the cabinet exposes 204 of 248 silhouette pixels. Removing the crossing as well recovers all 248. At tick 29 removing only teammate C1 reveals 104 colour pixels. Removing both C1 and the cabinet reveals 160. These results separate a cabinet edge from a teammate blocking the view.

The [full-room audit](occupied-cases.json) found 96 hidden recipients in 260 selected hits per display. Two samples involve the cabinet and 94 involve a teammate, counting both mark assignments. These selections do not estimate the frequency in general play. All 12,564 actor comparisons and 1,404 cabinet controls matched [the previous release](sounding-sight.json). [Replay controls](step-checks.json) passed at 320 and 1120 pixels. Tests used a desktop GPU at the specified resolutions. Physical handset and internet sessions remain untested.

## Routes and cost

- [Native comparison](comparison.json) matched 13,140 positions, 32 approaches, 128 races and 7,930 accepted shots per build. Each team arrived first 63 times with two ties. The [stationary sweep](damage.json) found no newly damaging samples in 120,336 shots per build.
- [Four team and stance circuits](breakwater-return.json), two 21-leg patrols, [eight shelter walks](breakwater-sight.json), [four 90-second rooms](breakwater-rooms.json) and [92,160 sightlines](sight.json) passed. The 24-map checks include [286 paths](paths.json), [20 walks](walks.json), [3,456 starts including repeats](first-arrivals.json) and [quiet startup and remembered sound settings](audio.json).
- [Artwork](art/art-check.json) covers 36 photo pairs, 108 material views, 108 actor masks and 312 earlier feature views. All 3,302 inherited faces matched. The auxiliary rear view of the locker crops one tail tip and the eye at 2×. [A second camera](art/locker-reverse.json) shows the complete flag. The five regular stops show the identifying details at both zooms.
- [Twenty poses](cost.json) retained 151 multi-draw and 187 single-draw calls. Submitted vertices increased 2.29% and 2.00% respectively. Multi-draw used one more range. Across three concurrent [first](inspection-first.json), [second](inspection-second.json) and [third](inspection-third.json) samples, median frame time rose by 0.1–0.4 ms. The [isolated repeat](inspection-quiet.json) matched at 5.35 ms median and 7.4 ms p95 over 288 frames per release. The [16-seat replay](performance.json) compares drawing modes on the same release.
- [Coalclay](index.html#27) had the widest split at 49 Cyan firsts, 78 Amber firsts and one tie. [32 approaches](coalclay-approaches.json), [four circuits](coalclay-return.json) and [12 production turns](coalclay-turns.json) provide the next baseline.
