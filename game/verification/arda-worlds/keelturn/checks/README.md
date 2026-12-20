# Keelturn gameplay checks

[Paired results](regression.json) compare the published Tideguard and Keelturn server assemblies against the same client. Each server was bound to a separate loopback port and isolated test databases. The harness verifies the loaded server DLL and the SHA-256 digest of every file in `wwwroot`, including compression variants. It queries all 24 map revisions on both servers. All 144 atlas photos and client files matched.

## Turns

All 2,368 fixed-goal visitors reached their target with one plan. Of those visits, 2,349 matched the entire earlier trajectory, including the cursor, contact count and sight probes. The other 19 kept the same path cells and no longer touched a wall. The contact count fell from 59 to 27. Across all visits the test recorded 169 extra 60 Hz steps.

| Destination | Changed seats | Contacts before → after | Added ticks per visit |
|---|---|---:|---:|
| Spindle Quay, eastern loft | Both teams, all seats | 29 → 0 | 8–11 |
| Rosevault, station waiting room | Cyan 1 and 5 | 2 → 0 | 3 |
| Dyer’s Cut, opposing spawn | Amber 5 | 1 → 0 | 3 |

The longest same-tick position difference was 1.157 m on an east loft approach. This includes the time shift between the two runs. All 27 remaining contact visits matched exactly, with 26 at Frostwheel and one at Ink Junction. `turns.unchangedContacts` lists them. An empty block array means the resolved position was outside all expanded block bounds at the end of the step.

Each 60 Hz visit starts from rest. Wheeltrack records the planned cell list, cursor, position, heading, wall-contact sequence and two directions of visibility to the matching opposing spawn. The paired checker compares every trajectory hash. For every original visit with a contact, it also compares individual path cells and samples. `changedVisits` records the before and after rows, first differing tick, peak same-tick displacement, arrival delta, contact coordinates and every changed sight observation. The trajectory ends on the frame the controller reports arrival. This can add one final observation between the regular six-tick samples.

Each row in `sightDelta` gives the zero-based tick, previous mask and new mask. Bit 0 means the visitor can see the start and bit 1 means the opposite direction. A null is an unsampled tick. These fixed-goal visitors have no moving opponent. The moving-racer test below measures server visibility and aimed pulses separately.

Sight changed at three shared sampling ticks. In Rosevault, Cyan 1 lost both directions at tick 342 and gained both at tick 354. Cyan 5 lost both at tick 468. Every other differing row represents a shifted endpoint or an extra sample during the longer run. Across all visits, 167,564 of 660,274 directed samples were clear before and 167,566 of 660,324 after.

## Cadence

The eastern target is the sailmakers’ loft (20.2, 18.95). The western target is the sail repair loft (−17.9, −14). At each fixed rate all 16 seats approached each loft separately. Every arrival required a single plan. At 60 Hz the 32 traces matched the corresponding full Wheeltrack visits in each build. `spindle.cadence.hz` records both arrivals for each seat. Slots, ticks and block numbers are zero-based.

| Rate | Eastern contacts before → after | Western contacts before → after | Eastern arrival delta in ticks |
|---:|---:|---:|---:|
| 20 Hz | 29 → 0 | 0 → 0 | +2 to +5 |
| 30 Hz | 29 → 0 | 0 → 0 | +5 to +7 |
| 40 Hz | 29 → 0 | 0 → 0 | +8 to +12 |
| 50 Hz | 29 → 0 | 0 → 0 | +7 to +11 |
| 60 Hz | 29 → 0 | 0 → 0 | +8 to +11 |

The earlier visitors touched wall 20 on all 16 eastern routes and wall 21 on 13 routes at every tested rate. Cyan slots 0, 5 and 6 missed wall 21. These trials hold cadence constant and exclude competing traffic.

## Gameplay and presentation

All 384 pursuits completed, with 8,296 plans and no empty plans. Exactly one trace changed. In Cinder Library, Cyan 3 reached the moving target at tick 829 instead of 826. The single contact disappeared. Both versions acquired sight at tick 154, required 14 plans and ended within 0.40 m. The six remaining contacts are listed under `pursuits.retainedTouches`.

The 3,072 paired races kept their first contacts, deck arrivals and travel distances. Separate deck centre measurements in six of those worlds also matched. Both teams retained all 384 starts, 150 cover sites, 96 deck probes and 22 pulse geometry checks.

The six-second opening test used a separate process for each publication. Every 60 Hz step recorded all 16 positions and both directions of the server visibility and aimed-pulse test for each opposing pair. Both mark assignments ran on all 24 maps. All 276,480 positions and 2,211,840 directional outcomes matched, including 596,852 clear samples. Spindle Quay contributed 92,160 outcomes, including 15,936 clear.

Both builds traversed Spindle Quay with two teams and two stances. All 256 directed opposing spawn probes stayed protected. Seven doors admitted 224 return trips across the 16 starting seats and both postures. The four circuits covered 136 routes, 24 room entries and 360 surface measurements. The 40 close-range shots had 16 clear paths and 24 obstructions. Two bot circuits covered 70 legs. Each server ran 31 general rooms and four additional 90-second Quay rooms. The report records both sets of live observations. Elapsed wall time, travel, sample counts, device use, score and impacts vary between runs.

The 286 routes matched across 196,788 movement frames. The 22 guided walks preserved 76 stops, 9,002 camera frames and 98 saved states. Fresh Chrome checks verified that ambience and footsteps started off, restored player choices persisted, steps could play independently, mute stopped playback, and hidden pages and waiting rooms stayed quiet.

The [Tideguard receipt](../../tideguard/checks/regression.json) supplies 144 fixed station frames, 720 actor silhouettes and 720 depth controls from the same client and revisions. These renderings and the Harbour story input tests were carried forward by exact file identity. Keelturn's browser run tested sound and the HTTP revisions. The movement and race tests ran independently on each server assembly.

## Reproduce

Use the .NET 10 SDK, Node, PowerShell, Python with Playwright and Pillow, and Chrome. From each publication directory, run `dotnet PrismYard.Server.dll --urls http://127.0.0.1:PORT` with separate absolute `ECONOMY_DB_PATH` and `SOCIAL_DB_PATH` values and `Identity__Mail__Mode=loopback`. Use 7256 for Tideguard and 7259 for Keelturn. Then run from the repository root.

```powershell
./game/qa/keelturn_checks.ps1 -Before .local-check/tideguard-trim -Old http://127.0.0.1:7256 -After .local-check/keelturn-live -New http://127.0.0.1:7259 -Scratch .local-check/keelturn-repeat
```

The script generates both sets of test data and `verified/regression.json` under scratch. It reads the original Tideguard report to check baseline provenance.
