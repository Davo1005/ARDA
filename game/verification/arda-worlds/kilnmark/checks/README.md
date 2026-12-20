# Kilnmark · paired checks

[The comparison](regression.json) covers the Fifthnote and Kilnmark publications. Changed client files were confined to the Glaze Circuit scene and new art module, the Resonance side-gate module and their compressed copies.

## Glaze Circuit

Across the [eight pre-existing viewpoints](../../fifthnote/glaze/cameras.json), 25 pairs of positions exercise both directions, each combination of standing and crouched and three graphics detail settings. Cameras use the original bearings going forward and point at the other player coming back. The 600 retained-depth and 600 empty-depth WebGL masks matched at 480 × 270. This covers selected sightlines near the rack, sample shelf, kiln and courtyard.

The Goldleaf checks sampled 2,042 additional actor views at 640 × 360. They include the 48 two-sided equipment walks and ticks 28–41 of the two opening pairs on both assignments. Exact duplicates share one draw within a build. The native 60 Hz positions and displayed 20 Hz poses, occupied-room views, omitted players and posture controls all retained the original actor masks and colour support. The posture controls change the rendered stance only.

**The first interception still happens before A2 becomes visible.** On both assignments C1 points at A6 and hits A2 on ticks 29–38. A2 contributes 0, 1, 2, 6, 7, 9, 21, 39, 53 and 72 coloured actor pixels in those ten frames. At tick 29, A6 still contributes 49 pixels. For that same occupied view removing the shuttle exposes 74 of A2’s 80 unobstructed pixels, removing the clasp exposes six and removing both exposes all 80. The original masks return when both are restored. Direct sight aimed at parked A2 opens at tick 37. These renderer substitutions are diagnostics only.

The two stationary spawn checks accepted 124,696 and 129,056 shots and recorded no damage. The two suites repeat the same Wayfinder and Fitter controls, so their counts overlap.

## Resonance and common checks

The 792 workshop comparisons at 480 × 270 retained every actor mask and every floor control from Fifthnote. All 129,056 stationary firing outcomes were unchanged, including 792 damaging angles. On each of the two maps, all 92,160 moving sight samples and 7,808 targeted room shots matched the earlier build. Each build ran four 90-second encounters on each map in addition to the 31 standard rooms. Room activity depends on scheduling.

All 24 maps passed the 384 starting seats, 150 cover positions, 2,368 fixed visits, 384 pursuits, 3,072 races, 286 directed paths, 22 guided walks and 24 returns from stories. Tests include actor masks at the ordinary stations, WebGL and Canvas frames with and without a rival, silent audio defaults, saved choices, waiting-room mute and stopping audio on navigation. The static-renderer test uses the same final scene with both renderers to compare their implementations.

## Repeat

From the repository root on Windows use .NET 10, Node, Python 3.11+, Pillow, Playwright with Chrome and two isolated published games.

```powershell
./game/qa/kilnmark_checks.ps1 -Before .local-check/fifthnote-run -Old http://127.0.0.1:7101 -After .local-check/kilnmark-run -New http://127.0.0.1:7102
```

The runner rebuilds both Glaze Circuit native feeds by default. To share an existing verified pair as in this run, supply `-Glaze .local-check/kilnmark-nav/native/sealed`. Output goes to `.local-check/kilnmark-checks/verified/regression.json`.
