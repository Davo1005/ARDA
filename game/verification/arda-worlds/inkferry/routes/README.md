# Rime Ferry · chart table to print room

At the chart table, go left of the chest, take the wide opening, then turn right down the quay. The narrow gap admits a level shot even though a player cannot pass through. Crouching gives the same result.

## Paired checks

Kilnmark and Inkferry used identical route inputs. The two native records match byte for byte after replacing the publication and map identifiers. The archive stores the Inkferry record and both original digests.

| Check | Result in each publication |
| --- | --- |
| Ferry walk, print bench and bridge | 49.34799 m one way. Standing and crouching in both directions took 2,990 Explore steps. |
| Chart turn alone | The original 21.68 m control reproduced all 1,310 steps and all four blocked approaches. |
| Native players | Cyan and Amber each walked out and back in both stances. No wall contacts along the prescribed path in 16,078 steps. The closest approach was 99.77 mm from the expanded porch bench. |
| Inspection positions | All 14 cameras were reached on both teams in both stances. Minimum clearance was 98.18 mm. Return error at spawn stayed below 2 mm. |
| Cover and sight | Of 104 reciprocal level rays, 56 cleared and 48 met the expected post, chest or jamb first. |
| Assigned bot legs | All 16 seats followed the route out, back and home. All 544 legs arrived within 0.5 m with one plan and no wall contact. |
| Direct bot goals | At both 20 and 60 Hz the same seats received a goal straight across the narrow gap. All 64 crossings used the wide passage in either direction without intermediate goals. The 128 legs including approach and return had no contact or retry. |
| Crossing and nursery | At 1120 px keyboard and 320 px emulated touch, the receiver loop and both tray orders passed, including wrong and occupied slots, reduced motion, saved crossing, scenic return, eight postcard downloads and reopening. |

## Why the gap matters

The posts leave 3.07 m on the left and 0.74 m by the paper chest. Walking straight into the narrow gap for two seconds stopped the body at x −7.74 from the pavilion and −9.36 from the quay on both teams in either stance. The engine reserves 0.45 m on each side of a player's centre.

At every millimetre midpoint, the test sweeps the player footprint and sends a separate horizontal torso ray in each direction. The wide opening admits 2,170 of 3,070 body centres. The narrow gap admits none of 740. All 30,480 torso rays across these two openings passed. This checks static collision and cover. It does not measure actor visibility, match damage or the appearance of signs.

The direct bot trips crossed the post line x −8.72 at z −8.0393 to −8.0201. Those values interpolate adjacent feet positions. In `printer.json.gz`, `detours[]` identifies the team, slot and tick rate. For slot 1, `legs[1].turn` and `legs[2].turn` hold the outward and return samples with tick, x, z, yaw and cursor. The per-seat trace hashes cover position, yaw, route cursor and wall-contact sequence. These runs use production steering with assigned goals, one seat at a time.

## Repeat

Run from the repository root with Python, Playwright and Chrome, Node and .NET 10. Use published folders and matching live URLs. The last command checks the archive offline.

```sh
python -B game/qa/inkferry_routes.py before .local-check/kilnmark-run http://127.0.0.1:7101
python -B game/qa/inkferry_routes.py after .local-check/inkferry-live http://127.0.0.1:7122
python -B game/qa/inkferry_routes.py seal .local-check/inkferry-nav/proof
python -B game/qa/inkferry_routes.py verify game/verification/arda-worlds/inkferry/routes
```

The full camera path uses `SoloCamera` at 60 Hz, with shorter steps at the ends of legs. Native players use real movement inputs with acceleration and braking and approach each point to within 2 mm. The comparison uses the unmodified Kilnmark turn replay and ferry and Seedwake tour checks. Both raw story histories are retained. Browser screenshots stay in scratch.
