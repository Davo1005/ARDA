# Postbell · Rosevault

[Open the station album](index.html) · [Compare the two moving teammates](step.html) · [Run the checks](../../../../context/TECHNICAL.md#postbell-checks)

Open the HTML files locally from a clone. The album includes the two faces of the luggage desk, the unchanged Platform 02 mail slot and both approaches to all 24 crossings.

## The porters’ signal

Choose **Explore world → Visit front line → Visit crossing → Cover view** in [Rosevault](http://127.0.0.1:5081/?world=yerevan). Press **Next sign** four times and choose **2×**. Trace the wire over the cases from the brass bell to the radio coil. Return by **Back to route → Other side → Cover view** and follow the same walk. The machine has clamped the bell. Look above the cases for the two bare ends.

[Porters’ side](webgl-bell-2.jpg) · [Machine side](webgl-clamp-2.jpg) · [Touch view](bell-zoom-first-320.jpg) · [Return view](bell-zoom-return-320.jpg)

The bell is silent. The [luggage checks](postbell.json) measure 374 additional triangles inside the same cover bounds. In WebGL and Canvas, the bell, clapper, red pull, copper coil, jaws, light and split wire survived both zooms and all three detail levels. All 72 comparisons of players behind, beside and in front of the cover matched. The [keys and letter](lastpost.json), [optical gate](gates/sidelight.json) and [both board bindings](boards/bobbin.json) passed their separate checks. The [walk](panels.json) covered 32 visits, eight postcard downloads and four saved returns at 320 and 1120 pixels.

## One missing update

Cyan 5 aims at Amber 7 in a 16-player room. Cyan 1 crosses the view and Cyan 3 moves diagonally nearby. The nearer Amber 3 takes 50 damage in all 248 occupied shots, including frame zero. Each shot starts from an independent state. The [server run](after-room-snapshot.json) includes 1,240 shots with both teammates moving and 1,400 shots with one mover and controls. The [initial package](before-room-snapshot.json) gave the same outcomes. [Two independent runs](repeat.json) reproduced the compressed frames byte for byte.

The [renderer comparison](rosevault-snapshot.json) follows the published client at 60 Hz with room updates at 20 Hz. The selected update arrives on time, two display frames late or never. In the rightward pass, Cyan 5 crouches and Amber 7 stands. A first glimpse counts any colour contribution from the body of Amber 3. Continuous visibility requires colour on every remaining frame through 30.

| Update | First glimpse | Continuous from | First hit |
|---|---:|---:|---:|
| On time | 5 | 10 | 0 |
| Cyan 1 late | 10 | 10 | 0 |
| Whole room late | 10 | 10 | 0 |
| Cyan 1 omitted | 7 | 10 | 0 |
| Whole room omitted | 7 | 10 | 0 |

All 2,480 target samples and 352 [second mover comparisons](rosevault-c3.json) matched across releases. Disturbing the whole room instead of just Cyan 1 shifted Cyan 3 by up to 20 cm when late and 30 cm when omitted. Each change lasted five display frames. Compare the right edge of [Cyan 1 only](photos/after-360-on-right-CS-c1-drop-6.png) and [the whole room](photos/after-360-on-right-CS-room-drop-6.png). At frame six, 6,241 pixels changed on Cyan 3 at 360 px and 27,926 at 800 px. Amber 3’s body and colour counts stayed the same between the matched policies.

The [98 pairs of photographs](rosevault-photos.json) show selected transitions. [Frame controls](rosevault-frames.json) retain boot shadows while isolating body colour. These runs used deterministic local arrival times and desktop Chrome at 360 px with smoothing enabled and 800 px with smoothing disabled. A visible pixel alone cannot establish that a player recognised the target. Physical handset performance and network jitter remain unmeasured.

## Play and performance

- Both teams reached the ramps, ground bypass and cover from all [16 spawns on each map](routes.json). [286 walks](paths.json) matched for 196,788 movement frames. All [24 cover stops](retained/cover.json) retained their target and one metre of forward movement. The ten opening suites matched across 3,456 trials. The [crossings](crossings.json) show a revision change only in Rosevault.
- [Both patrols](rosevault-return.json) retained 53 turns each, and 32 door returns matched. [Four live encounters](encounters.json) recorded bot impacts and device use. [92,160 moving sight samples](sight.json) matched.
- [202,016 retained shots](waybill-damage.json) produced no new or removed damage. The [west approach](west.json) retained zero west hits and the same 456 centre interceptions in 32,976 shots.
- Across [five fixed views](views.json), draw calls stayed at 645. Submitted vertices rose from 2,803,392 to 2,813,406. The [first timing pass](inspection-times.json) measured 9.25 to 9.90 ms median and 16.2 to 16.1 ms p95. The [repeat](inspection-quiet.json) measured 8.20 to 7.95 ms median and 15.6 to 15.2 ms p95. Each pass used 192 High frames per build at 800 × 450 with readback. The median changed direction between runs.
- The separate [draw submission comparison](performance.json) uses Postbell on both sides with the same tape. The fixed views matched for camera, candidate count and pixels. [Audio checks](audio.json) confirmed silent ambience and footsteps on first entry and retained player choices.

The [fresh checkout instructions](../../../../context/START-HERE.md) start the game without copying a profile. Only the original internal world key is needed in saved links.
