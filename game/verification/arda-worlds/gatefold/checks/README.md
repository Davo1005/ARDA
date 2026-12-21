# Gatefold · release checks

[Results](regression.json) compare Wayfinder and Gatefold. Two Explore entrances used to put the player inside a solid. Frostwheel now starts beside the aid station and Rime Ferry on the quay. Both the lobby and Explore use the adjusted starting poses. The other 22 Explore entrances retained their position, heading and initial movement paths. The 384 combat starts stayed fixed.

| Entrance or stop | Wayfinder | Gatefold |
| --- | --- | --- |
| Frostwheel, 320 × 568 | [Before](before-frostwheel-320.jpg) | [After](after-frostwheel-320.jpg) |
| Frostwheel, 568 × 320 | [Before](before-frostwheel-568.jpg) | [After](after-frostwheel-568.jpg) |
| Frostwheel, 1120 × 790 | [Before](before-frostwheel-1120.jpg) | [After](after-frostwheel-1120.jpg) |
| Frostwheel, aid station stop | [Before](before-frostwheel-aid.jpg) | [After](after-frostwheel-aid.jpg) |
| Rime Ferry, 320 × 568 | [Before](before-quay-320.jpg) | [After](after-quay-320.jpg) |
| Rime Ferry, 568 × 320 | [Before](before-quay-568.jpg) | [After](after-quay-568.jpg) |

## Clearance and view

At Frostwheel, the aid station chest used to fill almost the entire portrait view. We rendered the same frame with that one object removed and again with it restored. The original image had to return exactly. At 320 × 568 the chest contributed 54,386 visible WebGL pixels before the move and none afterwards. At the guided Aid station stop the chest remained visible, with 12,250 WebGL and 12,008 Canvas pixels in both releases. We excluded the Expand button and pixels outside the visible panel.

We opened Explore on all 24 sectors in both WebGL and Canvas. At 568 × 320 the old entrance overflowed by 46–96 px. The updated controls, movement hint and 24 distinct crew signs fit on screen. Before scrolling, 15 entrances had at least one control whose centre could not be tapped. All 24 now pass the same check. Chrome emulated touch and rotation.

Clearance uses the same 450 mm horizontal expansion on each axis as the game’s camera sweep. Negative values place the camera inside an expanded obstacle. Frostwheel went from −525 mm to +825 mm and Rime Ferry from −4,950 mm to +1,475 mm. The smallest new starting clearance is 200 mm. On each renderer we replayed 12 ticks at 60 Hz from each live entrance in four directions, walking, sprinting and crouching. In Wayfinder, 24 trials per renderer had an overlap. In Gatefold all 288 trials moved without a measured overlap. A zero margin means a wall touch to millimetre precision. For the same starting pose, simulated forward and reverse touch inputs produced the exact keyboard paths. These checks cover the first 200 ms.

## Play and rendering

- Both builds matched 150 cover positions, 3,072 opening results, 2,368 fixed bot visits, 384 pursuits with six existing contacts and 2,211,840 sight samples including 596,772 clear. They each passed 31 live rooms. Navigation records were paired by world.
- We traversed every bridge from both directions at three speeds. All 20,530 steps in 144 runs matched the collision and display floors.
- Breakwater matched 120 routes, 128 opening races, 72 actor masks, 120,336 room shots, 7,808 moving shots and 122 focused shots. All 64 controlled clock windows matched. In 48 room checks, 53,260 player records kept all 37 compared fields. Independent live samples can vary.
- The rendering checks covered 480 static frames, 48 lighting views, 139,152 floor samples and 196,788 frames on 286 directed paths. The 22 guided walks kept 76 stops, 9,002 frames and 98 saved states.
- Ten atlas trips per build covered postcards, dismissal, delayed responses, an unavailable destination and a changed revision. Ambience and steps started silent. All four saved settings, mute, hidden-tab cutoff and silent exit passed.

Only `yard.css`, `assets/lobby-look/landmark-poses.js` and their compressed copies changed in the web package. Server build labels advanced from ab4b72049 to 465e5c0fb. All 3,994 method bodies and managed resources matched. We repeated browser checks on the final package and kept native runs from its byte-identical server build.

Four alternating pairs of fresh native processes replayed all fixed visits. Median wall time went from 1,848.08 to 1,870.73 ms and CPU time from 1,898.44 to 1,929.69 ms. Breakwater took 114.49 and 116.00 ms respectively. These local simulation timings exclude network and client rendering costs.

## Repeat

Serve both packages independently. Run the [driver](../../../../qa/gatefold_checks.py) with .NET 10 SDK, Node 22+, Python, Playwright, Pillow and Chrome.

```powershell
python -B game/qa/gatefold_checks.py .local-check/wayfinder-r2 .local-check/gatefold-r2 .local-check/gatefold-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7310
```

The `verified` directory under the scratch folder receives the report and twelve photographs.
