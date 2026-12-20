# Sailcloth · two ways to the sail

Northreed and Sailcloth produced identical movement, protective cover, bot visits, sight and damage results. `comparison.json` records both published server hashes and map revisions. The runner compares the entire native dictionaries before saving one copy of the identical values, with publication IDs separated. The two geometry ledgers are distinct.

## Reproduce

Run from the repository root using Python 3, .NET 10, Node 24 and the two unpacked publications. The last command works offline from the checked-in receipts alone.

```powershell
python -B game/qa/sailcloth_routes.py before .local-check/northreed-eight
python -B game/qa/sailcloth_routes.py after .local-check/sailcloth-live
python -B game/qa/sailcloth_routes.py seal .local-check/sailcloth-routes/verified
python -B game/qa/sailcloth_routes.py verify game/verification/arda-worlds/sailcloth/routes
```

## Access

* `local.json.gz` contains 7,120 native movement samples at 60 Hz, each ordered as tick, X, feet Y, Z, yaw in radians. Both teams entered and returned by both ramps standing and crouched. Samples start after walking from spawn to the street stop. Quay rises 1.6 m over 6 m. Market rises 1.6 m over 4.8 m and turns on the landing. Both pass 0.8 m at halfway. The last stop at Z −11.94 asks for 25 mm clearance from the bench. Standing momentum briefly takes the player tangent to the bench once per trip. All four crouched trips keep at least 26 mm clearance. Everyone returns within 2 mm of spawn.
* All 16 seats used each entrance to reach the work area, turn and return home. These 32 prescribed circuits used the published bot planner and steering for 512 legs. Each needed one plan per leg with zero contacts. The final close inspection is player only.
* `return.json.gz` retains the full Spindle return suite. Four city circuits, 224 seat and door round trips, two 35-leg bot patrols, and 256 directed opposing spawn checks passed. No opening sight or pulse reached an opposing spawn.

## Patch and cover

`rays.json.gz` stores 1,360 directed torso segments, including 72 actual room shots. For the latter, two players walk from C1 and A1 to nine pairs of positions. The other seats are removed and the clock and loadout reset for independent damage tests. Each pair fires both ways at all four standing and crouched combinations. Twenty-four shots hit across the floor and through the two doors. All 48 cover controls stayed blocked, including eight across the sewing machine where cover starts at the bench or opposite rail. The other 1,288 segments are geometry probes at 10 cm stations, with four unoccupiable stations skipped. Each start and end is in XYZ order. End is at target cylinder entry. Sight tests continue to the centre.

The props ledgers intersect finite segments with both sides of the published static triangles. They exclude actors and camera effects. All 112 open shots remained clear. The new 173 faces meet eight bench lines already blocked in both native cover and the base mesh. Forty direct eye bearings to the bilinear patch centre now reach thread before the original tab. These are directed geometric checks without a field-of-view or pixel claim.

**Existing rail issue.** Among 1,248 server stops, 1,022 lines have no static triangle before the cylinder. The sample deliberately targets gaps in the railings. The original blocks stop a pulse at the XZ boundary and clamp its impact height to the solid top. For example, the standing quay-rail case from (−22.20, −23.40) across to (−19, −23.40) stops at #71 near Y 1.305 m. Six of eight such room lines pass through mesh openings. Eight of eight market-rail lines pass through openings at #79, and two standing lane-window lines pass #64. A useful follow-up would test a clearly marked guard on the existing rail boundaries against these room views and all 112 open controls, preserving collision.

## Separate east loft turn

`east.json.gz` restricts the original Wheeltrack visitor replay to both lofts. Its extra observations record zero-based 60 Hz ticks after stepping, previous and current feet, cursor and nearest expanded wall face. All 32 visits finish on the first plan. The western repair loft has zero contacts. At the separate east loft all 16 touch south wall #20 around (21.801, 14.790). Thirteen then touch north wall #21 around (22.596, 19.210), exactly 126 ticks later. C1, C6 and C7 skip the second contact. The residual gaps are below 10 nanometres. A useful next test would vary the steering handoff into both parallel runs with small lateral offsets and compare arrivals and contacts at 20 and 60 Hz. No planner changes were made.
