# Bobbin · Rosevault

[Compare the photographs](index.html) · [Change the occupied seats](centre.html) · [Play locally](http://127.0.0.1:5081/?world=yerevan) · [Start on another computer](../../../../context/START-HERE.md) · [Repeat the tests](../../../../context/TECHNICAL.md#bobbin-checks)

Choose **Skip trailer → Explore world → Visit front line → Visit crossing → Cover view**. From the relay, press **Next sign** twice to pass the station name and reach **Departure board**. Zoom to **2×**. On the porters’ side, the small clock reads four. The tape records five pulses from the relay. The fourth is unusually short. Choose **Back to route → Other side** and repeat the visit. The sorting machine has replaced the clock with an aperture and crossed out that pulse. The porters still use 04 and 17 as call signs.

[Porters at 320 px](board-zoom-first-320.jpg) · [Sorter at 320 px](board-zoom-return-320.jpg) · [Porters at 1120 px](board-first-1120.jpg) · [Sorter at 1120 px](board-return-1120.jpg)

The album compares Sightglass (`33880920`, map `2b3c0279`) with Bobbin (map `2b8d7489`). Four close photographs precede the two approaches to each of the 24 crossings. Only Rosevault’s revision changed. The [equipment comparison](boards/bobbin.json) covers 28 camera positions, both zooms, WebGL and Canvas. The [interactive visits](panels.json) include keyboard and emulated touch, 32 stops, four postcards, four scenic returns and four returns to a saved crossing. [Radio link](radio-link.json) and [Sorter pause](sorter-pause.json) still work. The original movement, combat, spawn points, barriers and audio preferences remain in place.

## Who takes the centre shot?

**All eight occupied centre shots still hit Amber 3.** From Cyan 1 and Cyan 5, firing at Amber 7 hits a nearer player in all four combinations of standing and crouching. The [seat viewer](centre.html) switches among eight recorded standing views, with counts from [the same camera and firing direction](rosevault-centre.json). A cyan-coloured mask identifies the intended target. Orange marks the nearer player.

| Shooter and room | Amber 3 visible pixels | Amber 7 visible pixels | Actual damage |
|---|---:|---:|---|
| [Cyan 1, full room](after-c1-to-a7-occupied.jpg) | 153 | 39 | 50 to Amber 3 |
| [Cyan 5, full room](after-c5-to-a7-occupied.jpg) | 0 | 0 | 50 to Amber 3 |
| [Cyan 5, remove Cyan 1](after-c5-to-a7-omit-c1.jpg) | 129 | 32 | 50 to Amber 3 |
| [Cyan 5, remove Amber 3](after-c5-to-a7-omit-a3.jpg) | Absent | 0 | Miss |
| [Cyan 5, duel](after-c5-to-a7-duel.jpg) | Absent | 104 | Miss |

These measurements use standing Wayfinders at 800 × 450 on High. The [Cyan 1](rosevault-c1-centre.jpg) and [Cyan 5](rosevault-c5-centre.jpg) sheets pair earlier and later photographs. Removing the other cyan player changes the view from Cyan 5. Removing Amber 3 changes the recipient outcome for both shooters.

### Why the board stayed in place

The [grounded-cover calculation](after-grounded-shielding.json) leaves only 2 mm between the board’s west edge and a player walking to the house. Reaching the nearer ray would require 24.039 mm. The farther one needs 30.214 mm. Behind Cyan 1 a 200 mm gap between the two starting clearances falls inside Cyan 5’s movement on both routes at tick 47. A new solid rising from the ground anywhere on either line before the hit would obstruct a recorded walk or a starting clearance. All 32 approaches matched the [earlier tracks](before-grounded-shielding.json) across 12,354 positions.

### What the tests establish

The samples below overlap. Repeated poses and model assignments account for the different centre totals.

- [Actual recipients](after-rosevault-recipients.json) matched in 9,936 commands including reverse headings, posture changes and omitted players. In the reverse direction Amber 7 can still hit Cyan 1 at +54 mm.
- [Stationary comparison](waybill-damage.json) preserved 50,600 damaging commands out of 202,016, with zero new hits, transfers or removals. The [original extension test](bindings.json) also passed against Fenders. The [west approach](west.json) remains closed.
- The [strict centre test](room-damage.json) still exits 1. Its 32,976 commands include 456 centre hits across the expanded roster and posture fixtures, split evenly between the two shooters. No new or transferred sample appeared.
- [Recipient visibility](rosevault-sight.json) matched at 360 × 204 and 800 × 450 across all three graphics settings. The 17,280 comparisons include targets, unobstructed controls and alternate rosters. Of 1,348 damaging occupied poses, 828 already had no visible recipient at each size. The tested photographs and pixel counts cannot establish visibility at untested angles or in network play.

## Movement, audio and cost

[Both teams](rosevault-return.json) kept four native trips, 32 door returns and two 53-leg bot patrols. All [92,160 moving sight samples](sight.json), [286 directed walks](paths.json) and 3,456 opening races across all 24 worlds matched their earlier results. Each team still led 64 of [128 Rosevault arrivals](races.json). Median first contact was 1.992 seconds. [Four 90-second rooms](encounters.json) recorded 48 bot-to-bot impacts, compared with 61 in [the earlier rooms](encounters-earlier.json). These independent rooms vary from run to run. [Audio](audio.json) retained silent initial ambience and footsteps, saved choices and mute behaviour.

The [five fixed views](views.json) kept 641 draws and 1,763 ranges. Submitted vertices rose from 2,762,160 to 2,768,586. In the [two magnified views](board-times.json), 360 frames per release gave local median times of 1.2 ms on Sightglass and 1.1 ms on Bobbin, with 95th percentiles of 2.5 and 1.6 ms. These figures describe a single desktop run. A [separate replay](performance.json) toggled multi-draw within Bobbin and matched the fixed views at all settings. A physical phone remains untested.
