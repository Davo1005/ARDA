# Quillfire · routes and kiln sightlines

## Coalclay

Pinwing and Quillfire returned identical movement and impact records. The static scene grew from 70,720 to 71,450 triangles. The original 11 ledgers match the [Imprint archive](../../imprint/routes/) byte for byte after replacing the two publication stamps and the two scene triangle counts. `comparison.json` stores the measured hashes.

Both teams walked the drying yard in both directions, standing and crouched. The eight paths used 13,232 updates at 60 Hz, with no wall contact. The minimum margin at the jar was 49 mm. All 84 bot visits used a single plan, including 42 outside controls. Checks also covered 224 door crossings, 60 patrol legs, nine rooms, 14 ping returns and 192 departure offsets.

The counts below apply independently to Cyan and Amber, standing and low. Across all four combinations, 80 shots reached the intended player and 140 met cover. All 21,600 van segments agreed with solid surfaces. The 936 gate tangents stayed clear.

| Room shot set | Intended | Stopped |
| --- | ---: | ---: |
| Gate grazing | 8 | 4 |
| Block 11 | 1 | 4 |
| Block 47 | 2 | 3 |
| Van perimeter | 9 | 24 |

## Kiln badge

Both teams walked from their own spawns to the raised deck near (16.78, −23) and back in each stance. The walker settles at navigation cells, so its approach time measures the test path. At the Cold kilns and Feather kiln headings, the sequence is centre, 40 cm left, 40 cm right, centre, 1 m forward, centre. The 48 stops and return times matched.

The three `rkNick` quads come directly from each published `markedKiln()`. All 144 eye-to-centre rays cleared server cover, first struck their intended face in the static scene and stayed in frame at 2×. At 800 × 450 and 1×, projected quad area divided by longest edge increased from 0.63–0.79 to 1.44–1.73 pixels. This geometric width estimate excludes raster sampling, contrast and moving characters.

## Coil Market · private opening replay

Each package ran 2,080 shots in fresh 16-seat rooms. The two participants moved forward for 400 ms, when C8 met the wall at (0, −22.275). C8 then stopped, tapped a side for one 50 ms update, or kept stepping sideways. The far participant released forward input or continued advancing. The other 14 remained at spawn. We sampled both firing directions every 50 ms from 400 to 1,000 ms, with actual movement, protection and damage rules. Each replay sampled signed offsets plus a heading fan and fired the first selectable heading, falling back to centre. A clear path can still lead to a different recipient.

| Live C8 input | C8 can hit A1 (ms) | C8 can hit A8 (ms) |
| --- | --- | --- |
| Stop or tap either way | Never sampled | Never sampled |
| Hold left | 550–850 | 600–700 |
| Hold right | 600–900 | 600–850 |

These windows held under either far-player input. At rest and after either tap (56.25 mm), both opponents could hit C8 throughout. At 550 ms on the left, 72 headings reached A8 geometrically, none selected A8 and the centre shot hit A1. At 600 ms the ±0.60 m positions admitted just two headings to A8 with released input and one while advancing.

All 48 bot traces per layout matched [Pinwing](../../pinwing/routes/), including movement bytes, turns, plans and timing. Swapping whole spawn banks in memory reproduced every outcome with reversed team labels. The independent 349 mm and 25 mm pair of plates delayed the first leftward C8 shot at A1 by 50 ms, without removing any sampled A1 or A8 hit window against C8. Keep the shipped layout. A useful follow-up would repeat the A8 shots at 550, 600, 750 and 900 ms with A1 moving away and absent.

## Repeat

Run in the repository root. The offline check reads the existing historical archives and these five compressed ledgers. The two Coil ledgers differed only in publication stamps, so `sides.json.gz` carries the later one.

```powershell
python -B game/qa/quillfire_routes.py verify game/verification/arda-worlds/quillfire/routes
```

For fresh measurements, use Python, the game’s .NET SDK, Node and the two published directories. Replace the sample package paths if necessary. The output here goes to scratch.

```powershell
$check = 'game/qa/quillfire_routes.py'
python -B $check before .local-check/pinwing-live
python -B $check side .local-check/pinwing-live before
python -B $check after .local-check/quillfire-live
python -B $check side .local-check/quillfire-live after
python -B $check seal .local-check/quillfire-nav/report
python -B $check verify .local-check/quillfire-nav/report
```
