# Ferrule · workshop passage

**The live route is unchanged.** The [comparison](comparison.json) pairs Spokeguard with Ferrule. The separate [east deck steering experiment](east/README.md) uses an isolated assembly and is excluded from the game.

The original four-stop guide ran in Chrome on keyboard and portrait touch. It preserved hide and reopen, checkpoint resume, reload after completion, replay, the journal and the older saved checkpoint. The extra walk returned from the yard through the rear door, approached the mechanic and studio, then returned to the repair stand. Both ground-level tracks are included in [keyboard](keyboard.json.gz) and [touch](touch.json.gz). Frame counts vary with browser scheduling.

| Control | Result |
| --- | --- |
| Keyboard and portrait routes | 54.744 m and 55.614 m. Both crossed the rear door twice. |
| Workshop aisle | 1.51 m of usable centre travel. 72 passes and 24 expected stops at the fixtures. All 4,033 movement samples matched. |
| New faces | 98 on the stand and 102 on the bench. All 356 vertices lie within their own solid box to 10⁻¹² m. The maximum observed difference was 1.34 × 10⁻¹⁵ m or less. |
| Paired native runs | 20,441 poses, 128 assignments, identical first-entry and sight windows. |
| Both teams, both stances | 774,000 movement ticks over 112 routes. 256 door returns, 96 shelter returns and 11 patrol legs per side matched. |

The [aisle](aisle.json.gz) uses the published SoloCamera and [surface bounds](surfaces.json.gz) use the additional mesh directly. A rectangular solid is convex, so containing all vertices of one face in the same box also contains the full face. This test covers physical clearance. It does not measure colour or camera visibility.

## Reproduce

Run from the repository root using the two published folders named below. The candidate should already be serving on the chosen port. Capture requires the normal game QA tools, Chrome and Playwright. The archived check reads [Spokeguard's ledgers](../../spokeguard/routes/comparison.json) to avoid another copy of the baseline.

```powershell
$work = '.local-check/ferrule-nav'
python -B game/qa/ferrule_nav_walk.py capture $work --origin http://127.0.0.1:7052 --publications .local-check/spokeguard-tools .local-check/ferrule-rack
python -B game/qa/ferrule_nav_walk.py seal $work
python -B game/qa/ferrule_nav_walk.py verify game/verification/arda-worlds/ferrule/routes
```

The capture command composes the original guide, Goldspoke field checks and native arrival runner. The archived run split these independent steps across the browser and navigation testers before sealing.
