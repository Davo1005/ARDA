# Fenders · Breakwater

19 December 2026 · [Slipcase](../slipcase/README.md) (`29b711cd`) to Fenders · [Repeat the checks](../../../../context/TECHNICAL.md#fenders-checks)

Open [the album](index.html) from disk. Move the divider with a finger or the arrow keys. The 22 views each have two zoom levels and both WebGL and Canvas captures.

## A route past the scanner

The tug crew painted a sail inside the life ring. Pinned courses on either side guide the next crew to the water pump. The scanner on the west wall of the north net locker faces the crossing. Its red cables connect to the identification plate below.

![Sail and course pins on the rescue hatch](webgl-cutter-2.jpg)

![West wall of the north net locker before and after](webgl-lens-2.jpg)

The two [corner](webgl-shoe-1.jpg) [guards](webgl-guard-1.jpg) are each 6 × 10 cm at the base. The first rises 1.85 m beside the life ring and the second 1.55 m beside the locker. Their colour bands distinguish the equipment at a distance. A [4 cm test piece](../slipcase/breakwater.json) still let the extreme angle reach Amber 5.

To see the supply line in the game, choose **Breakwater → Explore world → Visit front line → Crew mark → Transfer hose**. Choose **Water tug → Back to route** to return.

## What changed at the starting seats

In the [24-map comparison](survey.json), each edition accepted 208,896 shots. Breakwater dropped from 168 to 160 damaging hits in 8,704 samples. No other map changed and no new shot reached a player. Across all maps 1,927 shots reached the intended player and 144 hit someone else. This survey samples 17 offsets.

The [denser replay](damage.json) samples 109 angles in four stance combinations. It also covers the outer ±0.44999 m chords. Each of the two uniform rosters had the same result.

| Direction | Damaging before | After | Camera |
|---|---:|---:|---|
| Cyan 1 → Amber 8 | 20 | 0 | [Before](before-c1-to-a8.jpg) · [After](after-c1-to-a8.jpg) |
| Cyan 2 → Amber 5 | 28 | 0 | [Before](before-c2-to-a5.jpg) · [After](after-c2-to-a5.jpg) |
| Cyan 1 → Amber 5 | 8 | 0 | [Additional angle](summary.json) |
| All 128 directions | 1,076 | 1,020 | 55,808 shots per roster |

The full replay contains 120,336 shots per edition. The two uniform rosters contribute 111,616. In 7,848 mixed-model shots on the first two directions, damaging samples fell from 432 to zero. In 872 shots with only the original shooter and intended victim left, they fell from 48 to zero. The tests kept both original starting coordinates. No victim changed.

[Independent visibility checks](edges.json) repeated the openings with occupants removed one at a time. All 54 damaging samples with no target pixels at **either** 360 or 800 pixels wide disappeared. At 360, [20 remaining hits](summary.json) have no visible target pixels. Sixteen come from Cyan 3 → Amber 3, four from Cyan 4 → Amber 2. At 800 each has 1–6 pixels. The [512 centre views](all-seats.json) kept their actor masks in both sizes and all three detail levels. The stationary results describe finite samples.

## Movement and timing

- [The two patrols](breakwater-return.json) kept 21 turns each. Four team and stance walks, [eight moving traces and eight shelter walks](breakwater-sight.json) matched Slipcase. [286 directed walks](paths.json) matched for 196,788 frames across 24 arenas.
- The [six-second comparison](sight.json) found 60 additional screened samples among 92,160. No previously screened sample gained exposure. All sampled player positions matched.
- [128 deck races](races.json) kept 63 first arrivals per team and two ties. Fourteen contact measurements became later and none earlier. Median first contact remained 2.15 s and median first deck entry 5.017 s.
- [Classic and gun-game](breakwater-rooms.json) each ran in two occupied-room trials. [Desktop](tour-1120.json) and [phone](tour-320.json) checks include both approaches, every scenic detour and recovery of the original camera and zoom. [Audio](audio.json) starts with the background and footsteps off and retains independent choices.

## Rendering and follow-up

[88 matched pictures](fenders.json) cover both rendering paths. The 54 actor placements matched the plain boxes at three detail levels. Dedicated colour masks distinguish the sail, route pins, two bands, cyan rim, red eye and wiring. [Lighting](lighting.json) and [fallback rendering](fallback.json) passed across all 24 maps.

[Fixed camera counts](views.json) kept 151 draws on Breakwater. Ranges rose from 381 to 401 and vertices from 869,088 to 874,656, a 0.64% increase. The other 23 maps retained their counts.

The [15-bot replay](performance.json) uses the same [130 frames](harbor.json.gz) for both rendering modes at three detail levels. Two local rounds per tier produced matching world pixels, actor IDs and depth masks. High-detail medians were 1.4 ms with single draws and 1.3 ms with multi-draw. The corresponding 95th percentiles were 3.00 and 3.05 ms. These are within-build measurements on one computer.

[Slipcase](slipcase-cost.json) retains its gate faces after the close-up tests. [Switchyard](east.json) remains unchanged pending a trial that preserves the complete patrols. The [next investigation](next.json) concerns Rosevault. When Cyan 5 aims at Amber 7, the shot hits an invisible Amber 3 in all four tested stance combinations.
