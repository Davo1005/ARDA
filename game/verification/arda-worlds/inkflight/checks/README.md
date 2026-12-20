# Inkflight checks

The comparison uses the published Leafpress and Inkflight games. Only the Coil Market client art is allowed to change. `regression.json` binds the server assemblies, client manifests, arena revisions and atlas fingerprints. It includes the results below.

## Replay

Start the two published games locally on separate ports and databases. From the repository root, use PowerShell with the .NET SDK, Node, Python, Playwright for Python and Chrome available. Supply the actual folder and port for each build. Raw logs and images stay in the scratch directory.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File game/qa/inkflight_checks.ps1 -Before .local-check/leafpress-live -After .local-check/inkflight-live -Old http://127.0.0.1:7101 -New http://127.0.0.1:7200 -Scratch .local-check/inkflight-repeat
```

The script rebuilds the checks against both published folders and writes `verified/regression.json`. The recorded run reused the global Leafpress baseline from its prior verified run, matching the full client manifest, server assembly, routes, visits, opening outcomes, actor and camera hashes, active rooms, chasing, steering and audio against [that regression](../../leafpress/checks/regression.json). The Coil-specific recordings ran on both releases. Wall-clock statistics and the exact points at which manual controls reach a stop may vary.

## Coverage

* Both teams at all 384 starts across 24 worlds, 150 cover positions, 2,368 bot visits, 384 pursuits, 3,072 races, 31 active rooms and 286 paired paths. The station checks cover 720 actor masks, the empty depth controls, 144 station frames and both WebGL and Canvas. There were also 480 static frame checks, 139,152 floor samples and 48 lighting headings. All 144 atlas files matched by hash.
* All 22 guided walks retain 76 stops, 9,002 camera frames and 98 saved states. The keyboard and portrait touch tests follow Market walk from Fish counter through Indigo curtains to Soba kitchen, hide and resume, reload completion, restart and restore the prior Rosevault checkpoint. Carry mail also checks both choices, the wrong turns, the receipt, exit and reduced motion across 43 visits per layout. Audio starts with both ambience and footsteps off and respects saved options. Touch tests use Chrome emulation.
* Coil Market runs both assignments for 64 seat pairs, holds the first arrival separately, checks 16 courier circuits and compares 92,160 moving sight samples. The native room records 167,424 shots from spawn, 177,888 on the original approaches, 115,104 at the counter and 62,784 at the workshop. Repeated spawn controls count once. The 109 headings per case include the centre at index 8. The results match across all 523,200 deterministic room trials.
* The 24 new workshop pairs cover street-to-street through both openings, each street to the interior, the press and the outside of the south windows. At centre, 432 of 576 trials reached the rival across three models, both directions and four posture combinations. The other 144 were blocked. The 192 directional posture combinations agree with the centre result in three WebGL settings and Canvas. All 768 actor masks and 33 floor readings match the baseline. Coordinates, sampled floors, shot and mask digests are under `coil.workshop`.
* The Gatefoil controls trace 400 straight and 108 offset hits against the rendered scene before target entry. Both builds recapture all 860 body-only controls. All 508 showed body pixels on both renderers, with no intervening opaque surfaces. The other controls include an existing discrepancy. At `lane/0` and `return/0`, the same 38 offset hits have no visible body pixels on either renderer in both releases. At the counter five partial silhouettes remain in 72 blocked views. These measurements are in `coil.trim`. The 108 re-aimed views are in `coil.retargeted`. A further 3,888 WebGL and 1,296 Canvas samples, including C2/A2 in motion and stopping at the first arrival, matched exactly in `coil.comparison`.
