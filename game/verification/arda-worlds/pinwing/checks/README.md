# Pinwing checks

In Coil Market, both renderers now show a rival at **36 of the 38 formerly blind firing angles**. The room accepted all 38 shots in each publication. Two crouched targets still produce no visible samples at the tested angle. [The paired results](regression.json) compare Inkflight and Pinwing.

## What changed at the doors

The test uses native shots, scene triangles and two 480 × 270 browser renders per body pose. It removes the held item while preserving the actor's model, pose and equipped slot, then repeats the 38 door angles with the item visible. The WebGL figures count covered pixels. Canvas counts include additional samples near the centre. `coil.trim` retains both the group totals and the individual door results.

| Angles | Native hits on each build | Body visible in both renderers, before → after | Native shot line intersects a posed body triangle, before → after |
| --- | ---: | ---: | ---: |
| Direct | 400 | 400 → 400 | 400 → 400 |
| East gap offsets | 108 | 108 → 108 | 66 → 78 |
| Doorway offsets | 38 | 0 → 36 | 0 → 26 |

No opaque scene triangle crossed any of these 546 rays before their first entry into the target radius. The triangle counts record the native line extended through the posed body. A visible shoulder may appear beside the reticle, and a hit inside the 450 mm target radius can miss every displayed triangle. These three measurements answer different questions.

* All 36 `return/0` views show the previously hidden target across both stances, with 62–89 WebGL pixels and 84–187 Canvas samples in the body-only test. The two `lane/0/amber` poses at heading index 107 remain hidden with and without equipment. Both have a crouching target.
* The wider silhouette also appears beside cover at 15 previously blank, blocked centre poses. These comprise the four `return/0` postures, ten movement samples and `counter/5/amber/SC/0/8` with 8 WebGL pixels and 4 Canvas samples. This last case brings the counter total to 6 partial views in 72 blocked centre shots. None of those centre shots changed recipient. Ten accepted moving offset shots also gained a visible target.
* No body-only count fell across 860 poses. The separate equipped checks compare 3,888 WebGL and 1,296 Canvas samples from the original approaches, side gaps and C2/A2 moving and stopped contacts. A further 768 samples cover the print workshop, including both streets and both doors. No counts fell here or at the 432 retargeted samples. This compares counts and visibility states, without assuming identical pixel locations.

## Broader checks

The 523,200 stationary room shots retained their recipients across three models, both teams and four posture pairs. This total counts the common spawn suite once. All 16 courier circuits and 92,160 moving sight samples also agreed. Both keyboard and emulated touch followed Market walk, including resume, completion, reload and restart. The two Carry mail tours followed the same 43 transitions per layout.

Across 24 worlds, the checks retained 384 starts, 150 cover positions, 2,368 bot visits, 384 pursuits, 3,072 races, 31 active room checks and all 196,788 frames on 286 paths. The 22 guided walks retain 76 stops, 9,002 camera frames and 98 saved states. Ambience and footsteps start silent. The saved choices, mute, steps alone and return to the waiting room passed.

Both renderer files changed, so all 24 arena revisions changed. The remaining client changes are confined to the Coil Market scene and its new outfit module, including served compressed copies. All 144 atlas photographs and 144 station background renders matched. The 690 station actor masks in the other 23 worlds matched exactly. Coil Market's 30 station poses all gained visible coverage.

## Replay

Start separate published games with their own local databases. From the repository root, use PowerShell, .NET 10 SDK, Node, Python with Playwright, and Chrome. Replace the example paths and URLs with the two running builds.

```powershell
./game/qa/pinwing_checks.ps1 -Before .local-check/inkflight-live -Old http://127.0.0.1:7101 -After .local-check/pinwing-live -New http://127.0.0.1:7200 -Scratch .local-check/pinwing-repeat
```

The script rebuilds the comparison and writes `verified/regression.json` under the scratch path. The recorded run reused [Inkflight's paired measurements](../../inkflight/checks/regression.json) after checking the server hash, complete client manifest, route and race records, visits, steering, pursuit, actor digests, audio and room data. It recaptured the 860 body poses and 38 equipped doorway views on both served builds, using the same native [Nutfall poses](../../nutfall/checks/coil.json.gz). The joint probe passes the prepared scene's outfit function to the same rig selector used by the renderer. Room timings and the exact feet positions reached with real-time input can vary.
