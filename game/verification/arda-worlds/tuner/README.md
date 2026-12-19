# Resonance · Tuner

[Compare the photos offline](index.html) · [Cyan and amber starts](starts.jpg) · [Reproduce the checks](../../../../context/TECHNICAL.md#tuner-checks) · [Previous release](../dock/README.md)

The musicians repaired their tape with a red splice. Look under the radio grille for two reels and brass rollers. Across the crossing, the middle speaker feeds the same splice through a powered clamp. The five unequal keys and four uniform pulses still tell different stories. Neither fitting plays audio.

| In Explore world | Phone | Desktop |
|---|---|---|
| Visit front line → Crew mark → Radio lane → 2× → Five beats | [Radio lane](radio-lane-320.jpg) | [Radio lane](radio-lane-1120.jpg) |
| Visit front line → Visit crossing → Visit machine → Machine log → Centre strip → Carrier loop | [Centre strip](centre-strip-320.jpg) | [Centre strip](centre-strip-1120.jpg) |

## What changed on the street

Cyan 1 starts behind the eastern speakers at (5.25, −13.5). The original (1, −14) position remains walkable. Amber 1 stays at (1, 19). The street, the two workshop approaches and the other 15 starts retain their layout. Compare [Dock](../dock/resonance.jpg) with [Tuner](starts.jpg).

- [Opening views](starts.json) show the opposite lead in 24 of 24 images on Dock and none on Tuner. Each direction covers four stance combinations and three detail settings. All 112 standing views between stationary seats match. Seven partial silhouettes remain. [Fifty-six aimed shots on each release](tuner-edges.json) missed every intended target. On Dock four struck cyan 1 in front of cyan 5. On Tuner none hit a player.
- [Moving sight](sight.json) compared 92,160 directions over six seconds. Moving one runner screened 1,568 samples and opened eight. The other 15 tracks match. In the [standing lead race](resonance-sight.json), first contact moved from tick 0 to 136 at 60 Hz. Both crouching, it moved to 233. The two paths to shelter per stance combination remain accessible.
- [Timing](tuner-timing.json) records 112 unchanged first contacts, 14 later and two earlier. Cyan 1 meets amber 5 at tick 247 instead of 248 on both assignments. All 32 deck times match, including cyan 1 at 377. [Deck control](signal-races.json) stays 63 cyan to 65 amber. The independent lead duel opened fire at 181 instead of 157, fired six shots in six seconds instead of five, and finished with 12 instead of 17.
- [Four 90-second rooms](resonance-rooms.json) produced 5–18 bot hits against [8–9 on Dock](resonance-earlier.json). First hits occurred at 6.353 s and 6.368 s respectively. The rooms vary with player roles and bot choices. Do not infer a general reduction in combat from the direct sight test.
- [Return routes](resonance-return.json) match the [prior circuits](earlier-return.json) across 26 legs for each team and stance. Only the cyan connection to its new start changes. Each released bot also reached 11 turns. [Equipment photos](tuner.json) test 14 cameras at both zooms in WebGL and Canvas, 168 material checks and 72 depth masks. The [existing radio test](radio-visibility.json) adds 144 feature views and 108 actor masks.

## Rendering and coverage

Across [20 matching views per world](views.json), Resonance adds 2,832 submitted vertices and 12 ranges with the same 480 draw calls. [The replay](performance.json) uses the same Tuner build with multi-draw on and off. The actor and world comparisons match. The [Canvas repeat](tuner-repeat.json) compares releases. Its local median after decode was 29.0 ms on Dock and 29.6 ms on Tuner. These short timings depend on the machine and concurrent load.

On Breakwater the [housing change](dock-cost.json) removes 47 enclosed faces. Over 20 views this saves 3,810 vertices with multi-draw and 4,770 without. Submissions stayed level. The 112 photo pairs, actor masks, depth and shadow matched. Timings varied. In the [earlier host comparison](dock-hosts.json) cyan 2 delivered every first bot hit. Seven matched impact totals rose and five fell.

All 24 worlds retain [132 cover volumes, both ramps and ground bypasses](routes.json). The [286 directed walks](paths.json) matched for 196,788 frames. The [crossing checks](crossings.json) cover both approaches at three detail levels. [Desktop](tour-1120.json) and [phone](tour-320.json) exercise both cover directions and both inspection routes per map. [Audio checks](audio.json) verify silent default background and footsteps, persisted choices, mute and hidden-page behavior.

## Remaining opening on Opal Viaduct

[One of 1,536 opposing pairs](balance.json) still has a clear opening shot. Both [lead views](opal.jpg) span 40 m. [All eight pulses](opal-edges.json) cost the target 50 armor on Dock. The map revision, masks and [sight test](opal-sight.json) match on Tuner. Keep the [footpath returns](opal-return.json) and [64/64 deck split](dispatch-races.json).

[Two trial positions](opal-candidates.json) preserve both cyan deck ticks at 918 in a separate movement simulation. The first delays initial contact to tick 106 but exposes 524 new directional samples. The second delays it to 151 and exposes 708. Test actual hits and body masks before choosing. Neither position ships in the game.
