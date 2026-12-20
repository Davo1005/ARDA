# Haulback · Rescue at Kestrel Cableway

[Watch the return or compare 24 stills](index.html) in a browser from a checkout. The page opens on a static frame. Choose **▶ Դիտել** to play the silent, 12-second [in-engine film](film/haulback.webp). The [offline test](gallery.json) verifies both renderers, both zooms and the comparison controls at widths 320 and 1120.

## At the rescue yard

1. [Run ARDA](../../../../context/START-HERE.md) and open [Kestrel Cableway](http://127.0.0.1:5081/?world=kestrel-cableway). Choose **Skip trailer → Explore world → Signal car**.
2. Follow **Read lamp → Find cases → Check lens → Twin peaks**. Answer **Short → Long → Short**. Select **Check car**. The passenger’s steady lamp confirms the reply. **Send again** and **New watch** still work.
3. Choose **Bring home**. Tap the car window to see the passenger’s signal again, or use **Read lamp**. After **Back to brake**, enter the same three beats. A wrong beat sets the brake. Retry with **Reset brake**.
4. The scanner closes its two shutters. Tap the red winch or choose **Winch in**. The line takes up slack, the cabin swings slightly under acceleration, then brakes at the landing. With reduced motion the safe landing appears immediately. In the winch view, keys **1**, **2** and **3** activate the corresponding visible choices with the canvas focused.
5. **Replay** repeats the journey. **Again** resets the brake. **New watch** returns to the radio. **Return to start** restores the original camera and zoom.

## Geometry and controls

The original 588 cabin faces travel along the rope in a separate Explore scene. The parked car, walking surfaces and combat geometry remain in the normal world. The first berth at segment 4 of 48 put the rear sill inside the existing zinc roof. The final berth at segment 6 clears the roof by at least 174.7 mm and the snow lip by at least 36.1 mm in [1,221 sampled poses](film/README.md). Restoring the normal scene reproduced the original pixels at both zooms in both renderers.

[Six runs](controls/controls.json) each exercised 33 choices. These include all three points where an incorrect signal trips the brake, the scanner, direct taps on the car and winch, replay, a second trip, and return. Four WebGL runs exported a postcard with exact scene pixels. See [the brake](controls/webgl-320-still-alarm.jpg), [the moving cabin](controls/webgl-1120-motion-crossing.jpg) and [the landing postcard](controls/webgl-1120-motion-postcard.png). The two Canvas runs use reduced motion. Desktop Chrome emulated phone touch. We have no physical handset measurements.

## Performance and retained play

At the same 960 × 540 lookout at 2×, [122 synchronized WebGL readings per condition](cost.json) give the following frame times on this desktop. Each pair of passes ran in opposite order. The measurement includes a one-pixel readback and excludes scene switching and image encoding.

| Scene | Median | 95th percentile |
|---|---:|---:|
| Parked car | 6.10 ms | 7.0 ms |
| Moving rescue car | 5.95 ms | 8.5 ms |

The rescue adds 1.5 ms at the 95th percentile in this sample. [Match replay and route tests](checks/README.md) cover both teams, cover, bot visits, sightlines, the existing dispatch route, audio settings and the other 23 maps. The [atlas](atlas.json) retains all 144 photos. Only Kestrel’s map revision changed.

The [Cloudbell experiment](edge/README.md) restores the 21 earlier silhouette differences with a shorter fern. A review from both directions is still needed before changing the live trail.

[Release hashes](release.json) · [Live checks](live.json) · [Reproduction commands](../../../../context/TECHNICAL.md#haulback-checks)
