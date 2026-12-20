# Icebound gameplay checks

[Paired measurements](regression.json) compare the released [Breakwater baseline](../../breakwater/checks/regression.json) with Icebound. Each process loaded the server binary from its own publication. All 24 world revisions and all 3,094 files under the client root matched, including the 144 atlas plates.

## Frostwheel steering

All 2,368 fixed-goal visits finished in a single plan. Only the 26 expected Frostwheel traces changed. They are all eight Cyan starts to Transom Studio, all eight Amber starts to each of the green parlour and kitchen, and the opposing-spawn trip from slot 1 of each team. The discrete route cells stayed the same. All 26 prior wall contacts disappeared. Seven visits took one more tick, 13 took two more and six took three more at 60 Hz. The largest position difference at a common tick was 0.35193 m.

The additional 22-leg story patrol had one timing change. Cyan’s first leg from (−6, −19) to (7.226, 16.555) took 751 ticks instead of 749. Both runs finished 0.2112 m from the intended point. The next leg began less than 3 × 10⁻¹³ m apart and had the same duration and arrival error.

The extra contact on the Ink Junction deck approach by Amber slot 4 remains. Its positions, route, contact tick and sight checks matched. All six existing pursuit contacts also remain.

## Opponent visibility

Every 60 Hz step on the 26 affected approaches was replayed against eight stationary opponents at their individual spawn points. The server tested direct torso sight and an aimed pulse in each direction. Each comparison used one opponent at a time. The probes measure potential exposure without other players in the line of fire. Recorded feet, yaw and route cursor match the uninstrumented traces. The same-slot opponent also matched the regular sight test at every sixth tick and on arrival.

All 416 directed pairings retained all 600 windows of visibility. The shortest lasted 16 ticks in both versions. First exposure was unchanged in 144 directions, later by one tick in 170, and later by two in 102. For 196 windows, the duration was unchanged. Another 62 shortened by one tick, 286 lengthened by one and 56 lengthened by two.

The two methods agreed on every sample. Breakwater had 115,162 clear out of 367,520 directed probes, Icebound 115,498 out of 368,336. At ticks where both visits were still running, 938 samples became clear and 678 became blocked. The longer visits contributed 76 more clear samples after the old arrival tick.

In `changedVisits`, each `observerDelta` interval gives the first and last tick inclusive and the old and new 16-bit masks. Bits 0–7 mean the visitor sees that opposing slot. Bits 8–15 mean the reverse. A null mask means the shorter route has ended. `firstExposureDelta` lists only the bits whose first visible tick moved. Tick zero is the first completed movement step. Slot numbers start at zero.

Across all 24 maps the separate six-second opening test runs with each assignment of the two deck goals. All 276,480 moving positions and 2,211,840 directed sight decisions matched, with 596,852 clear.

## Control coverage

| Check | Per publication |
|---|---|
| Teams and cover | 384 starts, 150 cover locations, 96 deck traces, 22 pulse probes |
| Movement | 3,072 opening races, 384 pursuits and 160 fixed-rate visits to both Quay lofts |
| Frostwheel travel | 112 routes, 20 room entries, 16 deck crossings, 8 direct sight controls and 22 bot legs |
| Walking and running | 24 Frostwheel trail trials, 12,212 matching frames |
| Guided routes | 22 walks, 76 stops, 9,002 matching camera frames and 98 saved states |
| Directed paths | 286 paths and 196,788 camera frames |
| Visual controls | 144 station frames, 720 actor masks, 720 unoccluded controls, 480 static frames, 139,152 floor samples and 48 lighting headings |
| Live play | 31 general rooms and four additional 90-second Frostwheel rooms |

Live play uses wall-clock time. Snapshot counts, travel and impact totals can vary. Both samples in each of Classic and Gun Game showed device use and bot-on-bot impacts. The Bicycle walk reached all four stops with keyboard and emulated touch, including reloading and resuming the journal. The medics story replay covered 60 steps at each of 320 and 1,120 pixels. All 24 story entry tests returned to the original camera. Chrome started with ambient sound and footsteps off, retained saved options and passed checks for footsteps alone, stationary turning, mute, navigation cutoff and silence in the waiting room.

## Reproduce

Use the .NET 10 SDK, Python 3.10 or later with Playwright and Pillow, Node 22+, Chrome and PowerShell. Serve each published build on its own loopback port with separate absolute `ECONOMY_DB_PATH` and `SOCIAL_DB_PATH` values and `Identity__Mail__Mode=loopback`. From the project root run

```powershell
./game/qa/icebound_checks.ps1 -Before .local-check/breakwater-live -After .local-check/icebound-live -Old http://127.0.0.1:7256 -New http://127.0.0.1:7259 -Scratch .local-check/icebound-repeat
```

The script writes `verified/regression.json` under the scratch directory. It runs the individual checks in sequence. The archived measurements used independent processes in parallel with separate build directories for the two releases.
