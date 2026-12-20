# Drydock regression checks

[Paired measurements](regression.json) compare the [Icebound baseline](../../icebound/checks/regression.json) with Drydock. The checks ran against separate published servers and separate browser profiles. All candidate checks ran against the final release after the sign and sill revisions, with Spindle Quay revision `d02d67c8abe6`. Icebound measurements were retained from the original pair after verifying the server hash and client manifest. Both servers returned identical map layouts and features once the verified revision strings were separated from the response. The shared `arena.js` participates in 11 current revision hashes. The remaining 13 use the historical renderer input in `ArenaVersion.cs`. The only changed client files were `arena.js`, `assets/worlds/cape-town/scene.js`, `assets/worlds/cape-town/rain.js` and their compressed versions. All 144 atlas photographs were unchanged.

## Gameplay

Both teams retained access from all 384 starting seats across 24 maps. The 2,368 fixed-goal visits, 384 pursuits, 3,072 opening races and 160 fixed-rate visits to the two Quay lofts matched. The single pre-existing deck contact in Ink Junction and six pursuit contacts remained unchanged. All direct visits reached their goals with one plan.

The independent six-second opening replay ran both deck assignments on each server at 60 Hz. All 276,480 moving positions and 2,211,840 directed sight decisions matched, including 596,852 clear samples. The separate Spindle Quay test matched 15,936 clear samples out of 92,160 with no exposed or blocked changes. Neither test models rain particles as ballistic cover.

| Check | Coverage per release |
|---|---|
| Global geometry | 150 cover sites, 96 deck traces and 22 pulse controls |
| Quay access | 136 directed routes, 24 room entries, 224 door returns within 2 mm and 70 bot legs |
| Quay sight | 256 protected-start probes, 16 open lines and 24 blocked lines |
| Live play | 31 general rooms and four additional 90-second Spindle Quay rooms |
| Movement | 286 directed paths and 196,788 matching camera frames |
| Guided walks | 22 walks, 76 stops, 9,002 matching camera frames and 98 saved states |
| Station controls | 144 fixed images, 720 actor masks and 720 unoccluded controls |
| Static rendering | 480 frames, 139,152 floor samples and 48 lighting headings |

Both Classic and Gun Game produced device activity and bot-on-bot impacts in both Quay samples. Room clocks and event totals vary. Saved-state, geometry, deterministic motion, station and actor comparisons require exact matches. The static checks cover retained scenery and character masks. Rain-specific trials are separate.

## Browser controls

The keyboard and emulated-touch Harbour walks visited Market ramp, Stitched sail and Quay landing. Both restored the raised loft after the excursion, resumed progress from the journal and passed reload and restart. At widths of 320 and 1,120 pixels the tests followed 61 water story steps, 42 rescue steps and 34 hall steps, plus the sail and crane postcards. All 24 story entry controls returned to the original camera.

Chrome started with ambient sound and footsteps off. Saved choices persisted. Enabling footsteps alone kept ambient sources off and turning in place generated no steps. Mute, navigation cutoff and waiting-room silence passed.

## Repeat

Use the .NET 10 SDK, Python 3.10 or later with Playwright and Pillow, Chrome, Node 22+ and PowerShell. Serve both publications on separate loopback ports with distinct absolute `ECONOMY_DB_PATH` and `SOCIAL_DB_PATH` values and `Identity__Mail__Mode=loopback`. From the repository root run

```powershell
./game/qa/drydock_checks.ps1 -Before .local-check/icebound-live -After .local-check/drydock-final-live -Old http://127.0.0.1:7256 -New http://127.0.0.1:7259 -Scratch .local-check/drydock-repeat
```

The driver runs the checks sequentially and writes `verified/regression.json` under the scratch directory. The archived measurements ran independent tests in parallel with separate copies of the published binaries.
