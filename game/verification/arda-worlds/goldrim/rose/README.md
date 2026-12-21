# Rosevault first steps

**Keep the released departure board and starts.** Amberfold and Goldrim have identical Rosevault measurements. Neither of the two centre-line interceptions occurs at rest. The movement of Amber 7 opens both angles in the first two ticks. A private wider board bought one tick for one angle and changed an unrelated contact.

[Native results](steps.json) include all eight movement combinations, the crossed pursuit tests and three private controls. The [paired checker](../../../../qa/goldrim_rose.py) uses each publication's own server assembly. The preview on port 7295 returned the same Rosevault revision, `f63e07c0cd24`.

## What first exposes Amber 3

A fresh 16-person room of standing Fitters uses the actual steering inputs and player movement for Cyan 1 or 5, Amber 3 and Amber 7. Each independently moves toward its assigned deck mark or holds its start. The two Amber actors head for the same mark opposite Cyan. Each pose tests three isolated shots with restored armour and health. One aims at A7, one aims at A3, and A7 returns fire at the Cyan shooter. The probe identifies the player who loses armour or health.

Two shooters, two mark assignments, 61 samples, eight movement combinations and three shots give **5,856 accepted shots per build**. Tick zero is the starting pose. The two mark assignments agree through tick 60. The earlier two-runner fixture, with A3 stationary, matched all 488 recorded recipients on each of Raincurl and Amberfold.

| Actors moving while Cyan aims at A7 | First A3 hit from C1 | First A3 hit from C5 |
|---|---:|---:|
| None | None | None |
| A3 only | None | None |
| Cyan only | 27 | 20 |
| A7 only | 1 | 2 |
| Cyan and A7 | 1 | 2 |
| A3 and A7 | 1 | 2 |
| All three | 1 | 2 |

A7 steps 4.167 mm west on tick one. At the far face of the departure board the C1 ray moves from 1.841 mm inside the edge to 1.683 mm clear. C5 starts 8.486 mm inside, remains 4.911 mm inside on tick one and clears the board by 5.670 mm on tick two.

When A3 stays put and A7 advances, A3 takes the early hits through tick 20. The victim becomes A7 on tick 21. When A3 also advances, A3 continues to intercept through tick 60. With all three moving, direct aim at A3 first reaches A3 at ticks five and six. A7's return shot first damages C1 on tick four, including when aiming at C5. The results cover sampled headings and movements under a fixed 60 Hz clock. They do not predict human reactions.

## Why C3 and C7 see their targets sooner

In the [pursuit fixture](../../../../qa/rimshift_checks.cs), each Amber runner heads toward the deck centre. Its same-numbered Cyan opponent steers toward the runner. Both move before the sight test at index zero. Sight means a clear 1.21 m line in the navigation mesh. No shot is fired in this test.

| First sight index | C3 pursuing A3 | C7 pursuing A7 |
|---|---:|---:|
| Raincurl | 330 | 358 |
| Amberfold and Goldrim | 145 | 171 |
| Current pursuer with earlier runner positions | 146 | 172 |
| Earlier pursuer with current runner positions | 331 | 357 |
| Current actors with earlier pursuit planning times through index 52 | 145 | 220 |
| Current actors with earlier pursuit planning times through index 399 | 331 | 357 |

The first different pursuer position occurs at index 50. At that point the earlier target had moved 1.0064 m from the initial plan goal. A3 and A7 now move 0.9840 and 0.9629 m respectively. The original plan exceeded the navigator's one-metre replanning threshold. The new plans first exceed it at 51 and 52. Subsequent replanning times also change. Replaying the old planning times on new positions nearly restores the old sight times. Each forced plan in this private test still uses the current target position.

At first sight the new C3 and C7 positions are 3.883 and 5.640 m from their earlier positions at the same index. The new early windows last 38 and 63 ticks before cover intervenes again. Both pursuits still finish, at indices 508 and 603.

## Private controls

The three experiments run in unserved copies. Each uses the same 109-angle stationary grid, three models, four stance combinations and all 128 directions. Its 167,424 samples include the centre. In the JSON a dot means no damage, an asterisk means the intended target and a digit identifies a different enemy seat.

* **Full panel.** Extend the west side 1 mm and the side toward A3 by 60 mm. All 32 deck trajectories, both pursuits, 416 door returns and 106 patrol turns match. Both angles now open at tick two. The dense test drops from 2,652 hits to 2,640. The independent 32,976-shot room test drops from 468 to 456. Neither has new or transferred damage. The remaining travel clearance at the west edge is only 1 mm. The C1/A3 and C8/A4 contacts each move one tick later. Each inspection circuit gains about 0.915 m, adding 104 ticks standing and 204 crouched.
* **Narrow end cap.** A grounded 120 × 60 mm extension at the same corner preserves the unrelated C8/A4 contact and the full panel's shot results. The signed inspection of the added solid cannot reach its approach at (−1.489, 9.955). The checker treats this obstruction as a rejection.
* **A7 another 7 mm east.** Interceptions begin at ticks two and three. Both A7 trajectories change despite identical entry ticks. The dense hit total stays the same, hiding twelve new C1 hits on A7 at −450 mm and twelve removed C5 hits on A3 at −10 mm. The added damage rules out this option.

The paired release checks retain zero stationary centre hits, 468 other hits, no transfers and the same 128 Rosevault races with 64 first entries per team. Breakwater and Rime Ferry also match. The next useful cover experiment would keep the current single solid and its inspection lines, with particular attention to C8/A4 and the one-millimetre clearance. None of these private controls was published.

## Reproduce

From the project root, use Python 3.10+, .NET 10, the three unmodified publication folders and a fresh scratch directory. The script writes private copies and detailed traces only in scratch. Allow about 300 MB.

```powershell
python -I -B game/qa/goldrim_rose.py .local-check/raincurl-live .local-check/amberfold-live .local-check/goldrim-live .local-check/rose-repeat
```
