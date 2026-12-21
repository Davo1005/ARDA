# ARDA · Firearm artwork · 21 December 2026

[All 17 models and in-game pairs](index.html) · [Before and after](compare.jpg) · [Profile sheet](profiles.jpg) · [Player build](player.json) · [Internal server](internal-server.json)

CO accepted the local art revision requested by the founder. CTO coordinated the rifle and compact model assignments, the hand view and integration. QA used disposable profiles and kept the previous ZIP for rollback. [Release plan](../../../../tasks/engineering/release-dec24.md)

## What changed

* The seventeen original ARDA meshes now have individual silhouettes, sights, controls, stocks and grip surfaces. Studio lighting distinguishes steel, wood, polymer, fabric and glass. The inventory and shop draw the same models on a lighter ground.
* The first-person camera projects the held model, gloves and shot origin together. The larger view and the compact view share a cache of up to 20 images. Recoil, movement and reload reuse the cached artwork. The scope hides the foreground.
* The model commit is [e1d59f82abee](https://github.com/Davo1005/ARDA/commit/e1d59f82abeeeb4c9160abb4a8a22ff619f29d8b). The final [b485f705bfde](https://github.com/Davo1005/ARDA/commit/b485f705bfde9ded8716b3d3f5a60f968f8f5621) also improves thumbnail contrast. No gameplay rule, profile format, audio default, map revision or account credential changed.

## Evidence

[Tokyo before](old/checks.json) and [Tokyo after](new/checks.json) contain game canvas captures from a two-player room. The older player package is [004126bc74cd](../safestop/distribution/verification.json). The gallery shows the same spot in Coil Market. Select a weapon or use the arrow keys, toggle the full frame, and open any image at native size. The side profiles are separate orthographic renders from the same game meshes. They fit the frame independently.

* The normal and reduced-motion replays cover all 17 firearms, all four knives, accepted shot origins, dry fire, swaps and interrupted reloads. 30, 60 and 144 Hz replays agree. The maximum projected shot error was below 0.001 px.
* Both peers agreed across 34 sampled states. Live automatic and single-shot checks used the M4A4 and Five-SeveN. The live rack pass equipped all seventeen. The script also tested crouch, sprint, jump, resume and returning to the primary.
* [Finish renders](finishes.json) count distinct drawings of the base plus ten existing skins in the shop and both team hand views. The browser drew 187 shop previews and 374 hand views in a separate client test. The last two CSS changes affect the background outside the canvas.
* In Yerevan, [WebGL](scope/webgl/result.json) and [software](scope/software/result.json) each covered ordinary and reduced motion with independent local profiles. See the [open AWP](scope/webgl/normal-open.jpg) and [centered 3× reticle](scope/webgl/normal-aim.jpg). The test also switched weapons, paused, reconnected, fired and checked the peer's ammunition count.
* The [46 browser files](assets.json) match the newly extracted package. Each package checks all 24 world revisions and five modes. Re-run full release performance and physical device checks on the frozen candidate. The browser runs here use desktop Chrome.

## Repeat on Windows

Run from the repository root. Model checks use Node 22.7+ with ES module detection, or Node 24. To regenerate only the 17 HUD PNGs, add `--write` to the portrait command. The browser run uses Python with Playwright and installed Chrome. Give it a new output folder. The archived results can be checked offline without opening a room.

```powershell
node game/qa/firearm_portraits.mjs
python -B game/qa/gunmetal_check.py
python -B game/qa/gunmetal_check.py --port 5081
$rev = 'b485f705bfde9ded8716b3d3f5a60f968f8f5621'
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint safestop --out .local-check/weapon-release
python -B game/qa/dispatch_stage.py --commit $rev --out .local-check/weapon-server
```

Extract the single new player ZIP into a fresh folder, for example `.local-check/weapon-player`. Run `python -B game/qa/firearm_views.py .local-check/weapon-player .local-check/weapon-views`. The script starts an isolated server, uses a temporary profile outside the install, and closes the server. Use `--reference` with an older extracted build to record only the comparison frames.

For a local run of the internal scope test, point the existing scope checker at this release's manifest. Each backend gets its own temporary game and mailbox.

```powershell
@"
import sys
from pathlib import Path
sys.path.insert(0, 'game/qa')
import carryover_scope as scope
server = Path('.local-check/weapon-server').resolve()
scope.REFERENCE = server / 'verification.json'
for kind in ('webgl', 'software'):
    dest = Path('.local-check/weapon-scope-' + kind).resolve()
    scope.run(server, dest, kind == 'software')
    scope.verify(dest, kind)
"@ | python -B -
```

The ZIPs stay outside Git. Check the SHA-256 recorded in the appropriate JSON before using a saved copy. The player build includes the opening film. The internal server omits it and was tested using local mail. To roll back, stop the test process, keep a separate backup of the profile, and start the earlier verified package from its own folder. Public hosting and live mail remain pending.
