# Hoist · Cerulean Lift

[Play locally](http://127.0.0.1:5081/?world=lisbon) · [Before and after](index.html) · [Repeat the checks](../../../../context/TECHNICAL.md#hoist-checks)

The red clamp grips the cable drum on both faces. Look up from the market for the car stranded behind the grille. Follow the gold steps under the red cross to find where the porters have taken the medical bundles. The car, steps and lock are scenery. The existing ramps, floor and market entrances carry the player.

## Take the two detours

Skip the opening and choose **Explore world → Visit front line**. The two views are optional. Start from the first stop each time.

| Route | Phone at 1× | Phone at 2× | Return |
|---|---|---|---|
| Machine log → Brake drum | [Cable](brake-drum-320-1x.png) | [Clamp](brake-drum-320-2x.png) | [Lift brake](brake-drum.json) → Back to route |
| Visit crossing → Visit outpost → Crew mark → Clinic pulleys | [Clinic](clinic-pulleys-320-1x.png) | [Bundles](clinic-pulleys-320-2x.png) | [Lift steps](clinic-pulleys.json) → Back to route |

The 2× clinic lens rises to 4.45 m to show the medical marking. The top rim extends beyond the close crop. The player's feet stay at ground level. [Touch](tour-320.json) and [keyboard](tour-1120.json) checks cover the route controls. All ten scenic stops across the game returned to the correct views on both layouts.

## What changed from Cadence

- [Image comparison](cerulean.json) uses 13 cameras, two zooms and two renderers. Of 52 pairs, 48 changed. The four waterward ramp comparisons are unchanged controls. The suite checked 156 native views across three detail levels. All 72 WebGL player masks kept the same visible pixels.
- [Four circuits](cerulean-return.json) cover both teams standing and crouched. Each includes 50 directed walks, seven rooms, both ramps and the level return. The route from Lift brake through the market to Lift steps is 67.88 m. The 1.15 m deck screens a crouched torso while the standing ray clears it. Both market doors give a 15.24 m sight line. Two bots ran 26 legs without replanning.
- [Moving sight on Cerulean Lift](sight.json) and [Resonance](music-sight.json) each matched all 92,160 samples. [Recorded walks](paths.json) matched all 196,022 frames across 286 paths. [Both approaches](crossings.json) retain 144 traversals. The shared art hook advances all 24 map revisions. Only Cerulean Lift changed its [submission counts](views.json).
- The 24 [route checks](routes.json) cover 384 spawn positions and 132 cover pieces. [Navigation and races](races.json) include 2,368 bot trips and 31 rooms. [Audio](audio.json) starts with background and footsteps silent and restores saved preferences. These checks do not measure human match balance.

## Rendering cost

Across 20 fixed views, draws stayed at 377. Ranges grew from 1,029 to 1,062 and submitted vertices from 1,643,970 to 1,697,178. The next cost pass should check hidden faces against the gallery, [static frames](static.json) and masks.

The [16-seat replay](performance.json) compares the two submission paths within Hoist at 800 × 450. The multi-draw median and 95th percentile were 1.0 / 1.8 ms on high, 1.0 / 2.1 ms on balanced and 0.9 / 2.0 ms on low. This is local frame time through WebGL finish. A phone-width test in a desktop browser cannot predict phone GPU performance.

## Why a third bot sometimes holds fire at Dyer’s Cut

The [Cadence](dyers-cadence.json) and [Hoist](dyers-contact.json) trial records match for each controlled schedule. No bot fired by 14 seconds. Three bots fired in the 35 and 40 ms trials. Two fired in the 41 ms trial and the repeating 35, 44, 42, 37, 36, 43 ms trial.

At 41 ms per tick, cyan/1 selected amber/0 at 19.434 s. After the 643 ms delay, the first check at 20.090 s found the target 0.54 m away and 93.28° off aim. At 20.828 s aim was within 0.04° but the shot was blocked. The other 35 checks had no selected target. This reproduces a possible cause. The original match's elapsed times were never recorded. Live steering, weapon timing and collision are unchanged.
