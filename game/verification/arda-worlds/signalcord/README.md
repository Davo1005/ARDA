# Signalcord · Switchyard

[Compare the station photographs](index.html) · [Step through a shot](step.html) · [Repeat the checks](../../../../context/TECHNICAL.md#signalcord-checks)

Open the HTML files from a local checkout. They read the photographs beside them and work offline.

## One cord for two riders

In [Switchyard](http://127.0.0.1:5081/?world=depot), choose **Explore world → Visit front line → Visit crossing → Cover view → Hand switch → Ticket punch → 2×**. The conductor wound a long loop and a short loop above the family ticket. Follow the copper turns to the red crank. At **Fare scan**, the cord is cut. A steel clamp holds the pin, and the machine has caught the small loop between two red stops.

[The windings](webgl-punch-2.jpg) · [The cut ends](webgl-fare-2.jpg) · [Touch view](ticket-punch-first-320-2x.jpg) · [Opposite bench](fare-scan-first-320-2x.jpg)

The new [spindles](spindle.json) add 422 triangles to the two existing bench mounts. Both stay within the depth of the drawer handles. WebGL and Canvas show both loops, the crank, jaws and warning stops through two zooms and three detail levels. The older [ticket panels and steel strip](twinfare.json) and [eastern flags](equipment/flagman.json) passed their own checks. All six station views retained the same player pixels behind cover, beside it and in front. The [walk](spindle-tour.json) includes both directions, 28 visits, 24 postcard downloads and four saved returns at 320 and 1120 pixels.

## The first shot on the east track

[Compare frames 0–3](step.html). Select Cyan 5, standing, 432 mm and the 360 px display. At frame zero, the server registers 50 damage against Amber 5. The first body colour reaches this view at frame three. On the 800 px display, the first three pixels at frame two come from map paper and metal on the torso. In the opposite direction at frame zero, Amber 5 can already see the coat on Cyan 5’s right upper arm and the seam on the forearm.

The [server](after-first-hit.json) checks the horizontal distance to the target centre against a radius of 450 mm. It checks intervening cover on a line between torso heights. The game camera sits 80 mm higher. The coloured column in the viewer illustrates that radius across the equipped character’s height. The production test has no upper or lower cap. The 360 mm control measures the perpendicular distance from the shot line to the target centre. The 378 and 432 mm values specify aim offsets at the target plane.

| Aim from either end at frame zero | Clearance at the guard | Outcome |
|---|---:|---|
| 360 mm | −0.970 mm | Blocked in all four postures |
| 378 mm | +6.450 mm | Hit for 50 |
| 432 mm | +28.800 mm | Hit for 50 |

On the first eastward step the 360 mm control clears the guard by 1.471 mm. The open segment of the horizontal disk grows from 5.01% at frame zero to 9.99% at frame three. All 28,832 sampled lines agreed with the calculated boundary.

- All 64 shots at the wider offsets entered the disk and missed the equipped model’s triangles. The line reaches the front left of Amber 5 and the front right of Cyan 5. In [model space](switchyard-joints.json), both hands extend beyond the disk, as does the left forearm when crouched. The right hand reaches about 65 cm standing and 70 cm crouched. Across all 288 display cases, no exposed body pixel lay outside the projected column.
- Of 96 independent shots, 88 hit and eight were blocked. Of those hits, 31 had no target colour at 360 px under either smoothing setting and 20 had none at 800 px. The [baseline](before-first-hit.json) and [current run](after-first-hit.json) matched. The [display evidence](switchyard-first-hit-sight.json) also retained all 1,152 [archived colour samples](switchyard-signed.json). Removing only the steel strip in the isolated renderer reproduced all [prior removal controls](switchyard-rollback.json).
- These are controlled Chrome renders of real server states. They measure pixels and shot geometry. Recognition, player reaction and physical handset performance remain unmeasured. The release preserves the hit rule, guard, steel strip and the player’s smoothing choice.

## Movement and timing

[4,424 shot commands](after-switchyard-step.json) retained all recipients. The [wider room sweep](room-damage.json) kept 143,008 shots and the same 3,424 damaging samples. All 32 deck tracks, 68 rail returns and both 494-tick patrol legs matched. [Four bot rooms](encounters.json) recorded impacts and device use. The [moving sight check](sight.json) matched 92,160 samples.

The [fixed views](views.json) retained 242 draw calls. Submitted vertices rose from 1,183,485 to 1,187,703. Each inspection run used 288 frames per release at 800 × 450 High, with a one-pixel readback. On the [first pass](inspection-times.json) the median went from 4.8 to 4.7 ms and p95 from 8.3 to 7.9 ms. On the [second pass](inspection-quiet.json) the median went from 6.6 to 6.1 ms and both p95 values were 9.6 ms. The separate [submission test](performance.json) compares two rendering modes of Signalcord on the same recording. The fixed camera, pixel and candidate counts matched.

## All 24 maps

[Every crossing](index.html#13) has paired views, the reverse approach and a breakdown of who reached the deck first. All [16 spawns per map](routes.json), [24 cover stops](retained/cover.json) and [286 walks](paths.json) passed. The ten opening suites ran 3,456 trials including repeat coverage of Switchyard and Breakwater. The [map summary](first-arrivals.json) counts each sector once, giving 3,072 distinct paired-side runs. The [audio test](audio.json) verified silent first entry and the player’s saved choices.

[Coalclay](index.html#27) shows the largest gap in first arrivals. Amber reached the deck first 78 times, Cyan 49 times, with one tie. The [paired walks](coalclay-races.json) use controlled standing movement. They do not predict match wins. Trace where the extra 0.700 seconds of median Cyan travel arise before changing routes.
