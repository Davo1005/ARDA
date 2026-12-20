# Pinion · Rosevault station route

Both teams walked the 15 signed points from the platform to the clockmaker and Potters Lane, came back by the same doors and returned to spawn. The eight 60 Hz tracks in Homewake and Pinion were identical after excluding publication identifiers. There were **zero unintended contacts in 18,959 movement ticks**. The smallest horizontal margins after allowing 45 cm for the player were 73 cm at the dial bench and 134 cm at the regulator.

## What the visitor approaches

Each tick below starts at zero at that end of the signed walk. The test traces from the default torso to the jug body or the return clock and requires the player to be on the painted side. These are physical clearance windows. Read the sight gallery for rendered pixels, zoom and lighting. A corner of the art can emerge before the selected centre is clear.

| Direction and target | Standing, either team | Crouched, Cyan | Crouched, Amber |
| --- | --- | --- | --- |
| Outbound jug | 587–661, 803–1603 | 1146–1288, 1565–3137 | 1145–1287, 1564–3136 |
| Return clock | 232–460 | 444–892 | 444–892 |

The first standing line to the jug opens near the bench at (−15.912, 32.412). It closes on approach to the side door, then opens again near the west turn. On return the clock first clears from (−36.344, 47.266) standing and (−36.338, 47.317) crouched. The one-tick difference outbound comes from the approaches to the platform. The trace retains the actual starting feet within 2 mm of the mark.

## Doors, furniture and bots

- The market doorway allows a 1.60 m span for player centres and the side doorway allows 0.84 m. The tests aim at each centre and 10 mm either side of both limits. Approach tolerance is 3 mm. In both directions and stances, 48 passes cleared, 32 deliberate contacts stopped once and all released.
- Eight intentional approaches to the bench and regulator each stopped and backed away cleanly. Both intercept a horizontal pulse at either stance. The older station collision rule caps the standing contact on the bench at its 0.98 m top even though the torso is at 1.21 m. A crouched contact is at 0.83 m.
- Both bots followed the ordered goals out and back using the game's route planner and steering. All 58 goals needed one plan apiece with zero wall contacts. The largest final distance to an authored point was 30.3 cm after the planner selected a grid node. Human movement used the explicit waypoints from the original station walk.
- The proposed bird view at (−15.72, 30.00) overlaps the east jamb by 25 mm. The final position at Z 30.20 clears by 175 mm. The tiled jug and return clock views clear by 780 and 500 mm. Each valid view passed a quarter-metre step and return with both teams and stances.

## Explore mechanism

The Pinion-only check evaluates the actual polygons at 52 winding and 119 flight samples, spaced by the animation's 40 ms quantization. All winding states stay behind the bench. The flight projects south of its Z 33.73 face at heights 1.5845–2.2315 m. Its closest tip is at (−15.605, 2.010, 33.416) at 1,600 ms. That leaves 3.216 m along Z from the bird camera and at least 0.416 m beyond the signed route's player footprint, rounded to millimetres.

At deliberate bench contact the player centre stops at Z 33.28. The ornament stays at least 136 mm beyond that centre. Its horizontal projection can overlap the leading 314 mm of the player's square at X −15.20. Such overlap requires Z at least 32.966 and X within the conservative range −16.6935 to −14.6642. No projected portion crosses either tested torso height. This is a geometric bound for the Explore display, without a new collider or a match actor.

## Repeat

From the repository root, use .NET 10, Node and Python 3 with the two publications. The final command can also verify the stored results alone.

```powershell
python game/qa/pinion_routes.py before .local-check/homewake-quay .local-check/pinion-routes
python game/qa/pinion_routes.py after .local-check/pinion-clock .local-check/pinion-routes
python game/qa/pinion_routes.py seal .local-check/pinion-routes .local-check/pinion-routes/report
python game/qa/pinion_routes.py verify game/verification/arda-worlds/pinion/routes
```

`comparison.json` records SHA-256 digests for both publications, the labelled stops and every inclusive tick range. The compressed walk, clock and probe files retain one copy of each trace. Verification reconstructs the previous identifiers and checks both original digests. The separate flight file covers the new ornament only.
