# FRONTLINES-CONTROL · Breakwater

**A3 has the closest sampled hit to centre.** With C2 and A3 at their original starts, the occupied room registers damage at −42.9 mm and a miss at −42.8 mm. From C7 to A8 the change is between +102.8 and +102.9 mm. Both releases produced identical recipients at every sampled angle. [Results](angles.json) list Goldrim first and Claylight second.

## At spawn

The [standard replay](../../../../qa/BotNavigationChecks/BreakwaterRoomDamage.cs) accepted 120,336 shots per release. All 1,104 centre shots missed. All 2,040 damaging shots hit the intended seat. A3 accounted for 672 and A8 for 336. The two full uniform crews each contributed 1,020 hits. The separate mixed and isolated controls at C1→A8 and C2→A5 stayed clear.

| Aim | Standard hits | Damaging chord offsets, mm | Yaw relative to centre |
| --- | ---: | ---: | ---: |
| C1 → A3 | 208 | −449.9 to −240.7 | −1.40607° to −0.75221° |
| C2 → A3 | 400 | −449.9 to −42.9 | −1.19677° to −0.11411° |
| C3 → A3 | 64 | −449.9 to −393.4 | −1.28898° to −1.12708° |
| C7 → A8 | 336 | +102.9 to +449.9 | +0.20589° to +0.90022° |
| A3 → C2 | 168 | +134.4 to +310.1 | +0.35749° to +0.82486° |
| A3 → C8 | 96 | −449.9 to −357.1 | −1.10425° to −0.87646° |

The counts use the standard 109 headings per ordered seat pair and stance combination. The ranges come from a separate scan of 89,990 shots in full standing Wayfinder rooms. We sampled ten directions every 0.1 mm from −449.9 to +449.9 mm. The four remaining directions A3→C1, A3→C3, A8→C7 and C8→A3 had no hits. Another 1,584 shots repeated both sides of each transition, the centre and the two ends with all nine ordered model pairs in four stance combinations. All agreed.

The bounds are inclusive samples. The exact tangents and ±449.99 mm belong to the standard control. In `offsetMmAndYawDeg`, each pair gives a signed offset and a turn from centre in degrees. Chord turns use asin(offset / range). Legacy turns use atan2(offset, range). Both lengths must use the same units. Start triples store x and z in metres and heading in radians.

## First forward input

We took 480 independent centre shots in occupied rooms. Only C2 moving forward with A3 parked opened reciprocal hits, on ticks 10–14 at 60 Hz. Tick 15 closed again. Over these five ticks C2 travelled from z = −9.5833 m to −9.2000 m at x = −4 m. A separate native torso trace agreed with all seven centre shots from tick 9 through tick 15. The `c2Forward` heading uses radians. In `walkTicks` each character is the victim seat number or a dot for a miss from tick 0 to 15. Each moving player held forward along the initial heading, then the shooter aimed at the target’s current centre.

For the next test, compare visible body pixels from both cameras at ticks 9–15 with all bystanders present. Record ticks 9 and 15 as blocked controls and test the two neighbouring offsets around the C2→A3 boundary. This can use the existing starts and routes. The current checks cover native room shots and movement. They do not measure human aim, rendered visibility or contested time on deck.

## Repeat

From the repository root with Python 3.11+, .NET 10 and both published folders, run the [driver](../../../../qa/claylight_angles.py). It runs the [native probe](../../../../qa/claylight_angles.cs) offline. The compact report goes to `angles.json` under scratch.

```powershell
python -B game/qa/claylight_angles.py .local-check/goldrim-ready .local-check/claylight-live .local-check/claylight-angles
```
