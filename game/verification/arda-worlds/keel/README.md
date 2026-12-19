# Keel · Breakwater

[Open the comparison album](index.html) · [Visit the pier](http://127.0.0.1:5081/?world=harbor) · [Run from a new checkout](../../../../context/START-HERE.md)

Choose **Skip → Explore world → Visit front line → Visit crossing → Cover view → Water run → 2×**. Two fresh-water barrels ride under the pilot tug’s white flag. At the pressure gauge, follow the tern with the brass key to the patrol eye. The far wall reveals why the machine missed the tug.

| Stop | Where to look |
|---|---|
| [Water run](webgl-after-tug-2x.png) | Below the first window, two blue barrels carry the pilots’ white drop. |
| [Brass key](webgl-after-key-2x.png) | Beside the gauge, a tern holds the pump key in its beak. |
| [Patrol eye](webgl-after-eye-2x.png) | Across the door, the sensor repeats the patrol’s red signal. |
| [Paper boat](webgl-after-boat-2x.png) | A paper decoy leads the patrol away from the water run. |

**Life ring** loops back to the case. **Back to route** restores the approach, zoom and clue. **Other side** reverses the route. The magnifier lowers the eye at both murals and keeps it level at the two seals. The [touch view](visit-tug-320.jpg) and [desktop view](visit-boat-1120.jpg) show the controls in use.

## What changed

The first sketch on the east wall left most of the tug behind the life ring case. The finished paintings sit below the windows at opposite ends of the loft. The original pressure gauge, wooden battens, door, collision shapes, starts and routes remain. The [eight photo pairs](panels.json) use identical angles in Pinwheel (`867d8d64`) and Keel. The [three-dimensional scene](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/harbor/keel.js) shares the existing loft mesh.

- [Both circuits](tours.json) passed on keyboard and emulated touch. Each of the 20 Breakwater camera checks allowed a full metre of forward movement. Both routes returned from scenic mode and postcard export.
- The [server](damage.json) recorded the same outcomes for 120,336 shots on each release. All 552 [target mask comparisons](quay-pixels.json) matched at 360 × 204 and 800 × 450. The seven most fragile views from Amber 2 to Cyan 4 still show just one pixel each at the smaller size. That does not guarantee recognition on a physical phone.
- Four [team and stance circuits](dock-return.json) of 30 legs each and two 21-leg patrols matched [Pinwheel](dock-earlier.json). [Four bot rooms](dock-rooms.json) recorded hits between bots. [Moving visibility](sight.json) stayed identical at 92,160 samples. The [deck and cover check](dock-sight.json) includes both approaches.
- [All 24 crossings](crossings.json) were photographed in both directions. The 23 unchanged maps matched the original JPEGs. [Desktop](tour-1120.json) and [touch](tour-320.json) returned from 72 detours each. All 3,456 opening comparisons and [286 walks](paths.json) matched. [Audio](audio.json) starts with ambience and steps off and restores player preferences.
- At five [fixed cameras](views.json), Breakwater used 151 draw calls in both versions. Submitted vertices rose from 874,656 to 889,632. The [two rendering paths](performance.json) produced equal pixels at the fixed pose within Keel. [Lighting](lighting.json), [static views](static.json) and [Canvas](fallback.json) cover all 24 maps. Timings are local browser samples.

## Rejected cover trials

At Breakwater the near fin blocked 60 of 204 reciprocal shots from Amber 2. The rear fin preserved those shots but changed two Cyan deck approaches and the first five Amber patrol legs. All [29 rear placements](fin-trials.json) changed at least two approaches. These are experimental results and the fins are absent from the playable map.

At Coil Market, the [safe extension](coil-trials.json) blocked no further hidden hits. Reaching the next angle shifted four approaches. The detached piece exposed 590 additional moving samples. Keep the existing lip while investigating the [31 locker and 23 teammate cases](../pinwheel/remaining.json).

[Reproduce the checks](../../../../context/TECHNICAL.md#keel-checks) · [Next task](../../../../tasks/engineering/city-exploration.md#next-in-line) · [Previous album](../pinwheel/index.html)
