# Coil Market locker step

Use this fixture to replay the 31 original rear-locker poses, the separate +410 mm smoothed duel and the 28 A1/four A2 stationary controls. It reads their original labels and aim definitions from the signed Sightglass and Pinwheel records in the ARDA checkout. All building and measurement run locally against a supplied game publication.

Place this directory at `game/qa/CoilFoot/`. It requires the .NET 10 SDK, Node 22.13 or later and Python 3. The checkout supplies the signed JSON records. The supplied game supplies its server DLL and client interpolation module. If running from another directory tree, add `--repo <ARDA-checkout>`.

```powershell
python game/qa/CoilFoot/run.py before .local-check/lastpost-player .local-check/coil-foot-check Lastpost
python game/qa/CoilFoot/run.py after .local-check/foldline-player .local-check/coil-foot-check Foldline
```

Repeat both commands with `--east-pair` for the two +432 mm eastern continuations at matched world X. The standing shooter reaches +3.9 m at tick 45, the crouched shooter at tick 81. Results go into separate files inside the same output directory. The default run records ticks 0–15 inclusive for every heading in both directions. The optional `--through-tick 45` captures the full grid to tick 45 for exploratory use.

The `sealed/` subdirectory contains one portable receipt and one compressed set of frames per edition and scope. Receipts compare actual damage, the physical line up to target-cylinder entry and the pre-shot camera and actor records. All 32 controls must retain their historical recipients in each applicable roster. The candidate command fails if any outcome changes.

## Reading the records

Use `pose`, `side` and `tick` as stable frame keys. For example, `a8>c8/SS/16` denotes A8 aiming at C8 with both players standing, using the historical target-plane +432 mm offset. `a8>c8/SC/102` is the separate +410 mm cylinder-chord, smoothed-viewport control. Each side starts at the original A8 seat. Positive X means east. The shooter maintains the signed aim at C8 as actual native movement changes its position. All other actors stay in their original seats. Each trial takes an independent shot before damage, recoil or cooldown from a preceding trial can change its outcome.

Use `camera` for the local view and `renderActors` for remote interpolation at 20 Hz snapshots and 60 Hz display. Omit the shooter when drawing. Remove A1 for the omit-A1 room or draw only the aimed rival for a duel. The complete actor arrays are Wayfinder previews. The `nativeByModel` field records independent actual room outcomes for Wayfinder, Fitter and Signal. `shots` is the Wayfinder subset. `firstSolidM` is the distance to a first solid before the target cylinder on that exact signed yaw. A ray that misses the finite cylinder reports `withinCylinder=false`. At +450 mm, finite precision can move a true tangent outside the cylinder. Testing the signed ray alone cannot establish whether a neighbouring pixel legitimately shows a limb around an edge. The renderer fixture checks actual mesh depth, body colour and shadow pixels separately.
