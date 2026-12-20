# Rosevault · station to the jar yard

At the [north gate](north.webp) a flat pink strip fills the space between the paving and the foothills. [At the arch](arch.webp) and [past it](beyond.webp) the nearest building appears to float. Turn left and the [return lane](path.webp) has an abrupt edge. The same band runs behind the [fired jar](yard.webp). This is visible at normal standing height on the prepared WebGL background. The static probes accept the positions at floor zero. They do not prove continuous movement or identify a collision fault.

## Walk the route

| Stretch | Captured views |
|---|---|
| Leave the platform | [Start](approach.webp) · [Clock](clock.webp) · [Square](turn.webp) |
| Visit the clockmaker | [Entrance](shop.webp) · [Enamel dial](bench.webp) · [Side door](side.webp) |
| Find the jug | [Shutter](threshold.webp) · [Behind the tower](tower.webp) · [Jug](jug.webp) |
| Follow the lane | [Shutters](shutters.webp) · [Timber gate](timber.webp) · [House door](door.webp) |
| Inspect the shelf | [Pottery](shelf.webp) · [Look back](return.webp) · [North exit](north.webp) |
| Turn behind the workshop | [Under the arch](arch.webp) · [Beyond](beyond.webp) · [Paving](path.webp) |
| Return through the side gate | [Bend](curve.webp) · [Vessel](yard.webp) · [Home](home.webp) |

## Next tests

1. Start at x −36.55, z 57.15 facing +Z. Check the floor through z 59.12 to 61.25 and the turn west to x −42.60. Compare the normal panorama with fallback geometry. Inspect the paving limits and scene boundaries. The walkable map has a 64 m half-size. Preserve the open return, outer sightlines and gates. Rebuild the visual ground beyond the bend without adding barriers.
2. The [side doorway](side.webp) frames the distant jug. After turning right, a [shutter](threshold.webp) fills the view and the next left is easy to miss. Use the clockmaker's bird to signal the turn while leaving the jug visible from the bench.
3. Carry the bird's enamel colours to the fired jar. Keep the second jar unfinished. Verify both doors, both teams, the clockwork sequence, existing walk and combat sightlines.

The [21 standing cameras](cameras.json) use the existing arena key `yerevan`. Goldfold has the same Rosevault revision as Inkferry. Reproduce with Chrome, Python, Pillow and Playwright from the repository root.

```powershell
python -B game/qa/goldfold_scout.py http://127.0.0.1:5081 .local-check/rose-survey
```
