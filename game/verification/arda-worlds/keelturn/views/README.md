# Keelturn · Reading the turns

These 22 before/after pairs show Fitter runners against the unchanged room at the same tick. Each tag has a WebGL and a Canvas view. Open the 640 × 360 lossless WebPs in [before](before) and [after](after) or consult [comparison.json](comparison.json). The [east traces](../traces) and [additional turns](../turns) supply the movement.

| View | Wall and seat | Tick | What to look for |
|---|---|---:|---|
| `c2-entry` | Spindle Quay 20 · Cyan 2 | 1459 | Approach between the bench and stair rail |
| `a1-south`, `c2-south` | 20 · Amber 1, Cyan 2 | 813, 1474 | Shoulder and foot at the lower wall beside the stairs |
| `a1-ramp` | 20 · Amber 1 | 824 | Run toward the stair foot |
| `c2-landing` | 21 · Cyan 2 | 1588 | Upper landing beyond the rail |
| `a1-north`, `c2-north` | 21 · Amber 1, Cyan 2 | 939, 1600 | Turn along the upper wall |
| `a1-return` | 21 · Amber 1 | 944 | First steps toward the upper room |
| `c1-control` | 21 · Cyan 1 | 1228 | A route that already cleared the upper wall |
| `c2-station` | Rosevault 90 · Cyan 2 | 347 | Clearance by the clock on the way to the waiting room |
| `a6-spawn` | Dyer’s Cut 51 · Amber 6 | 569 | Gap between the two cabinets on the opposing spawn route |

The six pictured contact events all cleared in Keelturn. The smallest recorded gaps along the south wall were 12.45 mm for Cyan 2 and 12.62 mm for Amber 1, rounded to hundredths. Both runners left 11.52 mm at the upper wall. Cyan 1’s upper clearance changed from 381.70 to 382.14 mm. The two additional routes cleared their corners by 63.59 and 58.78 mm.

The turn timing explains the most visible differences. For example, at tick 939 Amber 1 had already turned along the upper wall in Tideguard. In Keelturn the runner still faces the wall and turns by tick 944. The gap at tick 939 is 100.18 mm. The closest pass comes later, at tick 988. Every empty room matched exactly within its renderer. Occupied photographs in each pair differ by at least 2,700 pixels at the stronger contrast threshold.

## How to read the evidence

The native recordings are independent runs at 60 Hz. Each frame uses the exact post-step position, yaw, team and active weapon at the zero-based tick. Only stride phase and walk amount come from the client’s `RivalMotion`, observing every third frame. One runner is shown at a time from a fixed, walkable, crouched observer position on the opposing team. These are in-engine replays without the observer’s weapon or HUD. Camera and animation clock are held equal across releases. A turn can occur later even when the destination stays the same.

* `touch` records a change in the wall contact counter on the pictured tick. `contacts` is cumulative.
* `clearanceMm` measures horizontal separation from the wall's movement boundary after expanding both axes by 450 mm, using the larger signed axis gap. `nearest` finds the smallest such clearance across the full recorded run. It samples post-step centres. It does not measure clothing, sub-step motion or weapon overlap.
* `webgl` and `canvas` compare the runner against the empty room, including equipment and any shadows. `pixels` counts changed RGB pixels and `strong` counts a change of at least 32 in one channel. `boundsLTRB` uses top-left pixels, right and bottom exclusive. `difference` compares the two occupied photos within each renderer. The background SHA-256 covers the empty RGBA buffer. The file hash covers the encoded WebP.

## Reproduce

Use Python, Pillow, Playwright and Chrome. From the repository root, use the two running releases and the archived ledgers. The final command alone verifies the saved files offline, including the uncompressed ledger hashes, recorded actor coordinates and yaw, clearances and frame differences.

```powershell
python -B game/qa/keelturn_views.py before --url http://127.0.0.1:5081
python -B game/qa/keelturn_views.py after --url http://127.0.0.1:7240
python -B game/qa/keelturn_views.py compare
python -B game/qa/keelturn_views.py verify
```
