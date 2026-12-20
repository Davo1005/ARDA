# Homewake · Saffron Tideworks locker edges

A7 can hit C5 at **+350 mm** with all five tested headings, even when A5 stands between them. Returning fire from C5 at the corresponding side of A7 damages A5. Removing only A5 sends that shot to A7. With aim 15 and the full roster, the reverse shot first reaches A5 at +298 mm and switches to A3 at +472 mm. The change occurs at the same offsets with A7 standing or crouched.

## Paired findings

Underleaf `abb323a16677` and Homewake `fd8f7bf3fbf8` produced identical results apart from map and server identifiers. Each publication supplied 44,040 accepted moving-room commands and 113 stationary controls. The 34 C8 → A7 controls all hit, for a combined 1,700 health and armour points.

| Intended line | Direct openings | Blocked by cover | Blocked without a matching triangle | First damage with 16 seats | First damage without A5 |
| --- | ---: | ---: | ---: | --- | --- |
| A7 → C5 | 4,348 | 6,662 | 374 | 4,348 C5 | 4,348 C5 |
| C5 → A7 | 2,526 | 8,484 | 190 | 1,758 A5 and 768 A3 | 1,758 A7 and 768 A3 |

All 6,874 direct openings clear the dressed static scene. The 374 forward gaps in Bookcloth still stop damage. Reversing the aim at those exact positions leaves 188 covered by locker 20. At the other 186 offsets the reverse shot hits A5, or A7 without A5. A separate reverse-only gap near locker 20 spans 19 integer offsets per aim and stance between +278 and +299 mm. These 190 samples are additional controls. The server blocked every one. A gap here means a finite torso segment encountered gameplay cover without intersecting a static triangle. It says nothing by itself about a character's visibility on screen.

The first cover contact falls near two corners. World coordinates below are in metres, rounded outward to approximately 0.01 mm. Use the native stop distance along the horizontal aim and interpolate torso height at that distance.

| Direction and locker | X | Z | Y with A7 crouched |
| --- | --- | --- | --- |
| A7 → C5, 20 | 4.10004 to 4.12340 | −22.625 | 1.21893 to 1.21905 |
| A7 → C5, 19 | 7.9 | −16.87488 to −16.84462 | 1.16504 to 1.16524 |
| C5 → A7, 20 | 4.1 | −22.65704 to −22.62560 | 1.21902 to 1.21923 |

Standing contacts lie at Y 1.25. The reverse approach enters locker 20 on the adjacent face.

## How to reproduce

Run at the repository root with the two published game folders, .NET 10, Node and Python 3. The final command also works independently on the checked-in evidence.

```powershell
python game/qa/homewake_edges.py before .local-check/underleaf-bed .local-check/homewake-edges
python game/qa/homewake_edges.py after .local-check/homewake-quay .local-check/homewake-edges
python game/qa/homewake_edges.py seal .local-check/homewake-edges .local-check/homewake-edges/check-report
python game/qa/homewake_edges.py verify game/verification/arda-worlds/homewake/edges
```

Both players move together along the right vector of A7's original centre heading. Six 60 Hz acceleration ticks lead into a 3 m/s traverse. Fifty starting positions, each 1 mm apart, interleave the 50 mm steps to sample −550 through +550 mm. Adjacent millimetres belong to different walks. C5 stands throughout. A7 uses half standing input or full crouched input. Stance letters list the shooter first. The reverse headings mirror the signed corrections for Loomlight aims 15, 97, 98, 99 and 100 so both observers aim toward the same physical side of their respective targets. They trace different segments.

The test uses Wayfinder in all seats. It freezes feet at each sampled tick, fires independent M4A4 commands through the room, reads the damaged seat and restores loadouts. A second room omits only A5 while retaining the other seats. The static cast runs up to intended target cylinder entry even if an intervening player receives damage first. The 50,937 triangles exclude players. The 230 forward Bookcloth poses and original label fields matched exactly.

## Evidence

- `comparison.json` lists the inclusive integer windows, room totals and uncompressed SHA-256 digests for both publications. The compressed files hold one copy. Verification restores the two previous identifiers and checks both sets of digests.
- `native.json.gz` holds the 100 movement tracks, shot headings, direct cover tests and actual recipients. `geometry.json.gz` records the first triangle as mesh, face, material, distances from each end and XYZ, or null. `static.json.gz` retains stationary controls.
- `poses.json.gz` holds 1,284 active camera samples covering the original cadence in both directions, the old residual offsets and their neighbours. `extra-poses.json.gz` adds the 190 reverse controls. Each contains all 15 peers plus a separately sampled 20 Hz rival pose. A5 removal in the room is recorded in `labels[].withoutA5`.
