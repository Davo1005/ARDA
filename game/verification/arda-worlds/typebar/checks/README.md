# Typebar gameplay checks

[Paired measurements](regression.json) use [Drydock](../../drydock/checks/regression.json) on port 7256 (`c8159a61`) and Typebar on port 7259 (`1ee78278ad56`), each with separate scratch databases. The report records both full server SHA-256 hashes. Both publications served the same 24 layout responses, including revision hashes. All 3,097 client files matched, including the 144 atlas photos.

## Ink Junction

The direct 60 Hz test changed one of 2,368 visits. Amber slot 4, the fifth seat, previously touched block 51 at tick 65 on the way to the raised deck. Both servers used the same cell plan and reached the destination at tick 365. Typebar removed that contact at (6, 0, 16). All 2,368 visits across the 24 worlds now reach their goals without contact. The two runs had equal totals of 1,963,292 ticks, 660,340 sight probes and 167,578 clear probes.

The server replay aimed from the visitor to each standing Cyan spawn and back at every step. The two releases and both methods, direct torso sight and an aimed pulse, agreed on all 5,856 decisions. There were 452 clear samples. In `deckTurn`, the first eight lists give the visitor’s visibility windows against slots 0–7, the next eight the reverse. Endpoints are inclusive and tick zero is the first completed movement step.

One of 384 pursuit hashes changed. The fifth Cyan seat followed this Amber runner. All 624 chaser frames, 13 plans and 624 sight decisions matched. The chaser saw the runner at ticks 215–219 and 304–623 and arrived at 623, as before. The runner’s position and yaw changed by at most 9.992 mm and 0.176°. The contact counter no longer increments. The final separation differed by less than a nanometre. The other 383 pursuit replays matched exactly. The six unrelated pursuit contacts remain.

| Local control | Result per release |
|---|---|
| Ink arrivals | 32 approaches, 17,468 signed positions, 128 pairings and 20 patrol legs |
| Moving-room shots | 244 in duels and 244 with the other seats occupied |
| Stationary shots | 115,976 accepted shots and 25 occupied angle controls at three rendering tiers |
| Guided browser tests | Three Book walk stops on keyboard and emulated touch, including reload and replay |
| Press stories | 66 register steps, six edition runs, three exact postcards and both outpost returns |

The opening race measures the first deck entry, while the direct visit goes to the destination. Amber 5 reached the ramp at tick 304 and the deck at 331 on both marks. The two opening lengths increased by 7.845 mm each, from 19.492 to 19.500 m rounded. All other race fields and the other 30 local approach tracks matched.

The historical Ink recorder writes distance to a grid cell. On the initial straight run, Typebar steers to a point 10 mm east of that cell. The check preserves raw tracks and verifies grid distance, actual yaw and input response against the shifted target for steps 1–106 on each affected mark. It then checks the original ground, timing, patrol, return and shot constraints. The separate ink-sight probe’s zero relocations count reflects its own detector. Exact position differences are reported under `positionChanges`.

## Retained controls

All 4,736 Frostwheel trials kept their plans and results across 2,697,232 steps. All 2,048 irregular Quay arrivals and 160 fixed-rate visits reached both lofts without contact. The Quay controls covered 224 door returns, 256 protected-start probes, 16 clear lines and 24 blocked lines. The Drydock rain smoke check ran 22 camera settings on each renderer.

All 3,072 opening races kept their outcomes and all 2,211,840 directed opening sight decisions matched. Of 276,480 sampled positions, 718 changed. They belong to the same Amber runner at ticks 1–359 on both marks in Ink Junction. The maximum shift was 9.992 mm at tick 111. The all-world controls also checked 384 starting seats, 150 cover sites, 96 deck traces, 22 pulse controls and 286 paths with 196,788 matching camera frames.

Thirty-one general rooms and four 90-second samples each for Ink Junction and Spindle Quay passed. Both Classic and Gun Game showed bot device use and impacts. Elapsed-time rooms may produce different snapshot and event counts.

All 720 actor masks, 720 unoccluded controls, 144 station frames and 480 static frames matched. There were 139,152 floor samples and 48 lighting headings. The walk comparison covered 22 guides, 76 stops, 9,002 camera frames and 98 saved states. Every world’s story entry returned to the original camera. Chrome started with ambience and footsteps off. Saved choices, steps alone, turning without footsteps, mute, hidden-page cutoff and waiting-room silence passed.

## Repeat

Use the .NET 10 SDK, Chrome, Python 3.10 or later with Playwright and Pillow, Node 22+ and PowerShell. Serve both published builds on loopback ports with distinct absolute `ECONOMY_DB_PATH` and `SOCIAL_DB_PATH` values and `Identity__Mail__Mode=loopback`. From the repository root run

```powershell
./game/qa/typebar_checks.ps1 -Before .local-check/drydock-final-live -After .local-check/typebar-live -Old http://127.0.0.1:7256 -New http://127.0.0.1:7259 -Scratch .local-check/typebar-repeat
```

The driver runs each check in sequence and writes `verified/regression.json` under the scratch folder. The archived measurements ran separate jobs in parallel with independent copies of the two server assemblies.
