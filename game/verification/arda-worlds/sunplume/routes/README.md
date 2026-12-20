# Sunplume · Coalclay drying rack

Detent and Sunplume produced identical movement, bot and damage records after excluding publication IDs. Cyan and Amber each crossed the east ramp and the 1.4 m deck, turned west past the gold bowl, visited the mended jar, approached the rack and walked back. Standing and crouched runs covered **13,232 simulation ticks at 60 Hz with no player wall contacts**. The narrowest player margin around the van was 49 mm. Both teams reached every stop.

## What clears the line

The copper target is 55% along the central quill at (−31.12663, 0.99524, −22.54437). The test follows an eye-height line to it and to the golden bowl, plus three points on each gate sign. Tick zero starts each direction. These windows measure server cover. The separate photographs assess what the screen actually shows.

| Target | Standing out | Crouched out | Standing back | Crouched back |
| --- | --- | --- | --- | --- |
| Gold bowl | 0–369 | 0–712 | 705–1117 | 1380–2192 |
| Copper quill | 728–1117 | 1424–2190 | 0–347 | 0–669 |

Both teams see the same physical openings. The outgoing line clears the corner of cover 47 at X −22.60, Z −21.25. The rack is scenery outside the walking boundary. The inspection position (−25.322, −19.025) leaves 228 mm of westward clearance. At yaw 4.023461 both stances cleared a quarter-metre step and the sightlines at 3.31 m and 5.2 m. Continued movement met X −25.55 once and released normally.

## Gate and jar controls

The 88 room shots produced 44 hits and 44 stops in each release. Every successful segment cleared static triangles. Two stopped shots in both versions lack a matching surface at the back of the jar van near Z −24.738. These are opposite standing Wayfinder shots. The server still blocks them.

The gatehouse ends at X ±1.95. Raising both signs by 16 cm put their lowest points at Y 1.29. A test-only translation back to the original height crosses 452 of the 936 near-parallel lines and eight of the successful room shots. The final signs clear them all. One example runs from X 1.9502, Z −20.75 to X 1.956, Z −8.45. The native walker uses a collision-checked device adjustment for its last 2 mm or less on these precision controls. The 936-line grid is geometric. Only the room shots measure health or armour changes.

## A recoverable bot delay

All 42 additional bot goals were reached. On the explicit rack route each team brushed the van once each way and replanned at tick 96. The grid rounds the Z −20.75 targets onto the inflated boundary Z −20.8. The outward touch occurs at X −20.95 on tick 17, the return at X −23.05 on tick 24. Moving only goals 6 and 7 to Z −20.40 in a control pass cleared all 42 goals without retries. The two affected legs fell from 166 and 158 ticks to 67 each. This control leaves production paths unchanged.

The existing suite also passed 224 door returns from all 16 seats, 12 firing-door sightlines from the deck and 60 original bot legs. The kilns stand beyond the east boundary and are inspected from the playable deck.

## Repeat

From the repository root, use .NET 10, Node and Python 3. The last command verifies the archived results independently.

```powershell
python game/qa/sunplume_routes.py before .local-check/detent-still .local-check/sunplume-routes
python game/qa/sunplume_routes.py after .local-check/sunplume-kiln .local-check/sunplume-routes
python game/qa/sunplume_routes.py seal .local-check/sunplume-routes .local-check/sunplume-routes/report
python game/qa/sunplume_routes.py verify game/verification/arda-worlds/sunplume/routes
```

`comparison.json` lists the stops, inclusive windows and uncompressed SHA-256 digests. Unchanged native records share one compressed copy. Verification reconstructs the two baseline publication identifiers and checks both digests. Each build retains its own triangle report.
