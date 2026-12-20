# Caprail · controls outside the changed approach

[Results](regression.json) compare [Sailframe](../../sailframe/checks/README.md) with Caprail. The [interval study](../traces/README.md) covers the irregular steps around the quay walls. This report tests the other approaches and checks for changes to existing movement, cover and visibility.

## Spindle Quay

On the native circuits both teams walked and crouched through the workshop. The four runs covered 136 routes, 24 room entries and both ramps. All 224 doorway returns were within 2 mm. The 40 sight tests gave 16 clear and 24 blocked views. All 256 spawn protection checks held.

At the ordinary 60 Hz clock, the 128 local visits and 16 local pursuits had the same routes and times, with zero wall contacts. The 70 bot legs and 160 loft visits at five fixed rates matched the earlier build. The 128 opening races split evenly between Cyan and Amber.

On keyboard and touch the Harbour walk reached Market ramp, Stitched sail and Quay landing. After leaving for another sector the player returned to the same 1.6 m loft checkpoint. Hiding the guide, journal resume, reloading and replaying the walk passed on each build.

## 24 worlds

| Comparison | Result |
|---|---|
| 384 starting seats, 150 cover positions, 96 deck rays | Same routes, cover access and sight results |
| 2,368 fixed visits | 1,963,292 steps, one plan per visit, no wall contacts |
| 384 pursuits | All arrived, same six existing contacts outside Spindle Quay |
| 3,072 opening races | Same times and outcomes with both team assignments |
| 276,480 moving positions | 2,211,840 sight decisions matched, including 596,852 clear samples |
| 22 guides and 76 stops | 9,002 camera frames and 98 saved states matched |
| 286 paths and 24 story exits | 196,788 matching path frames, original cameras restored |

The 31 live rooms ran on each build. Event counts can vary with scheduling. The fixed replays compare movement and plan hashes. The two publications served matching arena layouts and revisions, with all 3,097 packaged client files unchanged.

The camera checks retained all 720 actor masks, 720 unobstructed controls, 144 station photos and 48 colour captures per renderer. The separate static checks covered 480 frames, 139,152 floor samples and 48 lighting headings. Chrome started with both ambience and footsteps silent. Independent footsteps, turning, mute, saved preferences, hidden-page cutoff and waiting-room silence passed.

## Two sensitive turns

An early steering trial intervened in two ordinary 60 Hz turns. At Dyer’s Cut the Amber runner in seat eight was still moving sideways at 0.89874 m/s as it turned toward the opposing spawn. That trial delayed arrival by one update. At Switchyard the Amber pursuer in seat five was moving sideways at 0.89712 m/s. The trial changed the recorded route without changing its arrival time.

The installed builds have identical full movement hashes for both cases. The `sensitiveRoutes` records retain Dyer’s Cut’s arrival at step 1,036 and Switchyard’s first sight at step 652, with 13 plans and arrival at step 728. Indices start at zero. The timing and hash comparisons use published assemblies. The trial speeds come from separate diagnostic replays.

## Timing controls in the other sectors

Each build replayed [Ink Junction](../../typebar/traces/README.md) and [Frostwheel](../../freewheel/traces/README.md). All 9,356 visits matched their archived plans, trajectory hashes, timings and contacts. The comparison checks the build and map identifiers separately because Sailframe changed the shared renderer after the two archives were recorded.

| Control | Visits |
|---|---:|
| Ink Junction deck approaches | 1,184 |
| Ink Junction starting offsets | 444 |
| Frostwheel main clocks | 4,736 |
| Frostwheel interval variations | 2,992 |

## Repeat

Use Python 3.10+ with Playwright and Pillow, Chrome, Node 22+ and the .NET 10 SDK. Run the [driver](../../../../qa/caprail_checks.py) from the repository root. Supply the Sailframe publication, the candidate and a fresh scratch directory. The QA servers use ports 7256 and 7259 with separate temporary databases and loopback mail.

```powershell
python -B game/qa/caprail_checks.py .local-check/sailframe-live .local-check/caprail-live .local-check/caprail-repeat
```

The driver writes `verified/regression.json` in the scratch folder. For separate jobs run the `native`, `intervals` and `browser` suites with `--stage before` first, then `--stage after`. Finish with `--suite verify` to check those captures and the served responses. Historical file and image hashes use the recorded Sailframe publication and browser.
