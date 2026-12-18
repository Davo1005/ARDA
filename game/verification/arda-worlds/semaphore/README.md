# Semaphore · Switchyard

[Compare the views](index.html) · [Play locally](http://127.0.0.1:5081/?world=depot) · [Repeat the checks](../../../../context/TECHNICAL.md#semaphore-checks)

The last tram carried children out of the yard. The drivers left a board with two gold rails on the evacuation cab. Find the same mark on the station clock. Its striped signal points back to the cab. A machine has locked the siding, but the drivers covered the scanner on the ramp side of the interlock.

## Walk the line

Start each detour with **Skip → Explore world → Visit front line**.

| From the evacuation van | Narrow view | At 2× | Return |
|---|---|---|---|
| Crew mark → Taped lens | [Ramp side](taped-lens-320-1x.png) | [Tape and cut leads](taped-lens-320-2x.png) | [Last tram](taped-lens.json) → Back to route |
| Visit crossing → Visit machine → Machine log → Raised signal | [South approach](raised-signal-320-1x.png) | [Clock and gold tip](raised-signal-320-2x.png) | [Rail lock](raised-signal.json) → Back to route |

On the far side of the interlock the [cyan scanner](webgl-scanner-2.jpg) is still active. The [amber padlock](webgl-lock-2.jpg) sits on the small assembly arm, directly above the broken branch of the track diagram. The suspended gripper beside the clock belongs to the larger crane. Compare the [interlock](taped-lens-1120.jpg) and [clock](raised-signal-1120.jpg) on a wider display. Zooming at Raised signal puts the inspection lens at 2.85 m. Both player positions remain at ground level.

## What stayed playable

[Drawdown](../drawdown/README.md) at `1fdbbdb` is the baseline. [Four native circuits](switchyard-return.json) cover both teams standing and crouched. Each circuit includes both directions of the 137.4 m route from the cab along the outer tracks, past the interlock and on to the siding. The two bots finished 26 legs altogether on their original plans.

- All 34 rail round trips per stance passed. The two panels retain their 20 cm extensions. The centre path has 17.5 cm of clearance, with 5.5 cm on the offset line.
- Four starting pairs see each other. Both teams reached the deck first 64 times. All 128 first-contact ticks matched [Brass](../brass/races.json). Median first contact stayed at 1.892 seconds. Both [Switchyard](sight.json) and [Breakwater](tug-sight.json) retained every one of 92,160 directional sight samples.
- [Fourteen cameras](switchyard.json) at two zooms produced 56 comparison plates across WebGL and Canvas. All 168 feature samples passed. The cab, scanner cabinet and assembly arm keep their original bounds, with identical standing and crouching silhouettes in 108 trials. The new overhead bracket reaches 3.615 m above the yard. The 2× return shot remains unchanged in both renderers.

## Rendering cost

[Twenty fixed views per sector](views.json) show the following submission totals.

| Scene | Vertices before → after | Calls before → after |
|---|---:|---:|
| Switchyard with multi-draw | 1,082,769 → 1,086,651 | 242 → 242 |
| Breakwater with multi-draw | 867,258 → 861,858 | 151 → 151 |
| Breakwater without multi-draw | 1,275,834 → 1,246,050 | 180 → 174 |

[Removing ten enclosed faces](breakwater-cost.json) saved 5,400 vertices with multi-draw and 29,784 without it. Removing additional mooring caps would have increased submissions from individual angles. The retained design matches all 56 signed photos, 168 raw frames, 68 depth comparisons, 108 actor trials and the baked shadow. Cinder Library shares the folio module and keeps its previous rendering totals.

The [16-seat replay](performance.json) compares the two submission paths on Semaphore at 800 × 450. Local median / 95th percentile frame times with multi-draw were 0.8 / 2.69 ms on high, 0.8 / 2.39 ms on balanced, 0.9 / 2.68 ms on low. These measurements include WebGL completion and other local test activity. Testing a phone-width layout in a desktop browser does not predict a phone GPU’s frame rate.

## All 24 maps

[The crossing suite](crossings.json) covered both approaches in three movement modes for 144 trips. [286 directed walks](paths.json) retained 196,022 matching movement frames. The [132 cover positions](routes.json) and [11 exposed pairs among 1,536](balance.json) were unchanged. [Opening races](races.json) and [folio races](folio-races.json) compare 384 starts each, including the same Breakwater cohort. The gameplay checks cover 2,368 bot routes and 31 rooms. [Automated encounters](encounters.json) provide no human win-rate data.

The [320 px](tour-320.json) and [1120 px](tour-1120.json) tours each passed 72 stops and 48 cover visits. [Lighting](lighting.json), [static rendering](static.json), [Canvas](fallback.json) and [audio](audio.json) passed. Ambience and local steps start muted, and the browser remembers the player’s settings.
