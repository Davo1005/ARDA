# Dock · Breakwater

[Open the comparison album](index.html) · [Compare the lead seats](starts.jpg) · [Reproduce these checks](../../../../context/TECHNICAL.md#dock-checks) · [Previous release](../parcel/README.md)

The tug crew bound the split water hose with three strips of sailcloth. Look for the blue drop below the pressure gauge. The same brass coupling sits between the powered cells across the pier. Its red sleeve still carries the cloth bands, but the bank has attached two live leads.

[![The pump repair beneath the pressure dial](webgl-union-1.jpg)](webgl-union-2.jpg)

[![The same fitting held between battery cells](webgl-cell-1.jpg)](webgl-cell-2.jpg)

From **Explore world**, choose **Visit front line → Crew mark → Transfer hose**. Return to **Water tug** for the low gauge. On the far side use **Machine log → Battery feed**, then **Tug reserve**. Compare the [hose](transfer-hose-320.jpg) and the [bank](battery-feed-320.jpg) on a narrow screen.

## The open pier

Cyan 1 moved from (0, −8) to (−2.35, −7.2). Amber 1 moved from (0, 8) to (−4.5, 5.6). The remaining 14 seats, both approach ramps, solids, rooms and walking surfaces stayed in place. Players can still cross the full 16 m centre lane at ground level. The measured approach to the nearest screened point fell from 3.270 to 1.252 m on cyan and from 3.168 to 2.648 m on amber.

The [original starts](earlier-sight.json) allowed a shot from tick zero. [Both new starts](breakwater-sight.json) screen the lead pair through the first second. The [six-second replay](dock-timing.json) uses 60 ticks per second. Both mark assignments gave the same first contact times.

| Cyan / amber | First reciprocal sight on Dock | Ticks of mutual sight in six seconds on Dock |
|---|---:|---:|
| Standing / standing | 101 · 1.68 s | 238 |
| Standing / crouched | 144 · 2.40 s | 216 |
| Crouched / standing | 129 · 2.15 s | 231 |
| Crouched / crouched | 219 · 3.65 s | 141 |

- In [128 races](races.json), each team reached the deck first 63 times with two ties, matching Parcel. The cyan lead reached its marks at ticks 243 and 242 compared with 170 and 169. The amber lead reached its own marks at 244 and 271 compared with 186 and 187. Median first contact rose from 1.867 to 2.150 s.
- Of [92,160 directional samples](sight.json), 3,318 changed from exposed to screened and 474 from screened to exposed. Only the two lead tracks changed. First contact was later in 26 races, unchanged in 99 and earlier in three. Cyan 1 met amber 5 two ticks earlier on each assignment, and amber 7 one tick earlier with cyan on mark B.
- The first standing lead window lasted four ticks. After that initial contact, the measured branches against a stationary opponent screened both probes after nine cyan and 22 amber movement ticks. A separate lead-seat bot duel fired first at tick 349 instead of 37. Six-second shot totals fell from four to two. This is one schedule per pair.
- The [three-bot rooms](breakwater-rooms.json) behaved differently. In two classic and two gun-game observations, first bot impacts occurred near 1.58 s and totals reached 10–11 per room. The [previous observations](breakwater-earlier.json) saw first impacts near 2.41 s with 3–4 per room. All four rooms per release finished within the observation period. Identify which other seats met first before attributing the difference to the lead pair.

## Visibility and travel

The [lead masks](starts.json) went from 24 visible to zero across both directions, four stance combinations and three detail settings. All 98 standing directions between fixed seats were pixel-identical. Among the 126 directions outside the lead pair, partial silhouettes dropped from 23 to 19. The [one new partial view](dock-edges.json) shows eight of 131 pixels from cyan 1 towards amber 5. The north net locker stopped all eight reciprocal test shots with no damage.

The [new fittings](dock.json) appear in 24 of 28 paired WebGL frames and 22 of 28 Canvas pairs. All 168 feature checks passed. The new centre plate closes a visual gap through the solid battery. From opposite sides, the standing body behind it previously showed 69 and 70 pixels. The crouched body showed 16 and 24. Each now shows zero on every tier. The edge, front and pump controls retained identical masks. The [original gauges, hose and rescue locker](tug-visibility.json) also passed their 108 controls.

The [previous](earlier-return.json) and [current](breakwater-return.json) route checks agree on all 120 directions across teams and stances. These include the 23.32 m route from the life ring to the pump and bank, the centre walk, the net shed doors and the pilot landing. Each bot completed 21 turns. All [176 entrance trips](pier.json) and 34 rail return trips passed.

## Cost and wider checks

| Check | Result |
|---|---|
| [20 fixed views](views.json) | Breakwater went from 861,858 to 872,898 submitted vertices and 373 to 381 ranges. Both editions made 151 draws. |
| [16-seat playback](performance.json) | Replaying the same 137 Dock frames with and without multi-draw preserved pixel and actor masks across all three tiers. High median stayed at 1.4 ms and p95 moved from 2.7 to 2.8 ms. |
| [Canvas repeats](dock-repeat.json) | The median render time for eight decoded samples per release was 18.45 ms on Parcel and 17.35 ms on Dock. Four alternating pairs are a small sample. |
| [Coil Market](coil-cost.json) | Four fully enclosed faces were removed. Both submission paths saved 1,560 vertices across 20 views. All 336 raw frames and 180 actor trials matched. Repeat p95 increased by 0.1 ms with multi-draw and 0.2 ms without it. |
| [Coil Market third seats](coil-edges.json) | The standing characters showed 40 and 31 pixels in opposite directions. Crew cover blocked all eight stance and direction trials with no damage. |

[24 maps](routes.json) retained 132 cover positions, [144 crossing traversals](crossings.json) and [196,217 matching frames over 286 directed walks](paths.json). The [navigation report](races.json) records 2,368 trips, 31 rooms, 96 deck rays and 22 geometry checks. The [phone](tour-320.json) and [desktop](tour-1120.json) tours each checked 72 stops and returns. The 48 optional visits passed at both sizes. [Static rendering](static.json), [lighting](lighting.json), [fallback](fallback.json) and [audio](audio.json) checks passed. Ambience and steps start silent. Saved preferences survive reload.

[Two of 1,536 pairs](balance.json) have a direct starting line, one at Opal Viaduct and one at [Resonance](resonance.jpg). At Resonance the lead pair can fire across 33 m in [all eight opening trials](resonance-sight.json). Preserve the [radio return](resonance-return.json) and compare future changes with the [63/65 reference split](signal-races.json).
