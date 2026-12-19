# Rain Gardens · Dripline

[Open the offline album](index.html) · [Visit the garden locally](http://127.0.0.1:5081/?world=rain-gardens) · [Run the checks](../../../../context/TECHNICAL.md#dripline-checks)

The growers have tapped a copper line below a pressure dial. Water still reaches their seedlings even though the machine has sealed the ninth outlet. Walk down the narrow aisle south of the western planter to see the handwheel. Circle north to match the eight green contacts and one amber cross with the survey array.

| South aisle | North path | Existing route |
|---|---|---|
| [Copper pipe](webgl-pipe-1.jpg) | [Machine meter](webgl-panel-2.jpg) | [Covered tray](webgl-stitch-2.jpg) |
| [Handwheel](canvas-bypass-1.jpg) | [Locked outlet](canvas-contact-2.jpg) | [Collector](canvas-gauge-2.jpg) |

The album compares [Waybill](../waybill/README.md) at `606d2258` with Dripline on 19 December. It contains 80 comparison plates, covering 20 cameras at two zooms in WebGL and Canvas. The fittings are decorative. Movement, weapons, player settings, entrances and the existing tour stops are unchanged.

## Who takes the damage?

C and A identify the cyan and amber starting seats. The old corner let C4 aim beside A6 and hit A3 instead. Taking A3 out of the room exposed A6. The [new south edge](placement.json) closes both lines while the north face stays fixed. A 44 mm extension left a hit at the outer +450 mm sample. The 45 mm version covers that angle, the +378 mm and +432 mm survey cases, and the other tested offsets. The controlled [geometry trial](geometry-pilot.json) and the final mesh have separate evidence.

[Starting views before](before.jpg) · [Starting views after](after.jpg) · [Without A3 before](before-c4-to-a6-omit-a3-432.jpg) · [Without A3 after](after-c4-to-a6-omit-a3-432.jpg) · [Duel before](before-c4-to-a6-duel-378.jpg) · [Duel after](after-c4-to-a6-duel-378.jpg)

| Sample per build | Shots | Waybill damaging | Dripline damaging |
|---|---:|---:|---:|
| [All 24 maps, 17 offsets](survey.json) | 208,896 | 1,995 | 1,975 |
| [Rain Gardens, 17 offsets](summary.json) | 8,704 | 148 | 128 |
| [Rain Gardens, 109 angles, Wayfinder](edges.json) | 55,808 | 960 | 804 |
| [Mixed and uniform rosters with two removal controls](damage.json) | 116,412 | 2,528 | 1,608 |
| [Separate placement study, 107 offsets](placement.json) | 199,020 | 7,416 | 2,412 |

Each test uses the room’s actual damage response. The samples overlap and should be read separately. The all-map run changed only Rain Gardens. The 109-angle Wayfinder comparison removed 56 intercepted hits and 100 direct hits. The full 116,412-shot test rejects any remaining interception, new hit or change of recipient. It passed in both uniform rosters and in the C4 to A6 fixtures, including all nine ordered player model combinations.

**Remaining visibility limits.** None of the 804 surviving damaging cases newly hid the recipient on any tier at 360 or 800 pixels. Six directed pairings still deal damage. All 92 hits from A6 to C4 already had zero visible recipient pixels at both widths. Six A7 to C6 hits were invisible at 360 only. See [the per-recipient masks](recipient-controls.json), [all seats](all-seats.json) and [the 1,200 roster and stance controls](summary.json). This is a finite local sample. It does not cover every angle, multiplayer latency or every possible moving encounter.

## Access, visibility and frame cost

- [286 walks](paths.json) matched over 196,788 frames. [Four full circuits](rain-return.json) retained 32 door returns, the gauge and covered tray checks, and both 39-leg patrols. Inspection points generated from the south face moved with it. Inspection circuits shortened by four standing ticks and eight crouched ticks per side.
- [Moving sight](sight.json) screened 100 of 92,160 directional samples. No position changed and no new exposure appeared. [128 arrivals](canopy-races.json) split 64 apiece. Median deck arrival stayed at 12.067 seconds. Median first contact moved from 3.567 to 4.075 seconds. Six starting-seat observations saw later contact and none saw earlier contact.
- [Two 90-second rooms per mode](rain-rooms.json) in Classic and Gun Game produced 53 bot-to-bot impacts. [Every sector](routes.json) retains both ramp approaches and a ground bypass. The [audio test](audio.json) confirmed silent ambience and footsteps at startup, saved settings, individual controls and mute.
- [The fitting test](dripline.json) checked the dial, wheel, both sides of the intake, scanner and locked outlet in both renderers. It measures the three machine rows separately so aligned lamps cannot mask a missing light. The previous scene with a solid 45 mm strip matched all 144 actor controls across three detail tiers.
- The planter grew from 586 to 1,145 triangles. The [fixed camera sweep](views.json) submitted 586,188 vertices in place of 572,790 and kept 186 draws. [Static checks](static.json), [lighting](lighting.json), [fallback rendering](fallback.json) and [repeat Canvas runs](dripline-repeat.json) cover the rest of the frame checks.
- The [15-bot tape](rain-gardens.json.gz) contains 143 frames over 12.55 seconds. The [multi-draw replay](performance.json) compared two rendering paths on the same Dripline build. The world pixels and actor depth masks matched. Local median / p95 frame times with multi-draw were High 0.7 / 1.4 ms, Balanced 0.7 / 1.1 ms, Low 0.7 / 1.6 ms. These measurements apply to this test machine.

## What to check next

At [Ink Junction](next.json), A6 can hit C6 at +432 mm with zero target pixels, even in a duel. Removing the street screen at (−7.875, −16.875) restores the silhouette. Test its west edge first. The [Breakwater prototype](breakwater.jpg) matched the [solid reference](breakwater.json) on both tested lanes. The second return would sacrifice 40 visible hits to close four hidden cases. Neither return is in the live build. The [Waybill seam study](waybill-cost.json) retained the existing station surfaces.

A clean index export verified 43 draft versions, launched with fresh local data, and checked all 24 worlds and 48 scenic returns. On another machine, follow the [checkout guide](../../../../context/START-HERE.md). Local accounts and settings stay on the computer where they were created.
