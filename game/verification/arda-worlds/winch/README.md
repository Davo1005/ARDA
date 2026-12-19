# Opal Viaduct · Winch

[Open the offline album](index.html) · [Compare the starting views](starts.jpg) · [Reproduce the checks](../../../../context/TECHNICAL.md#winch-checks) · [Previous release](../tuner/README.md)

The survey crew has drawn a striped rescue cradle on the station chart. Find the same three pale stripes under the stranded carriage. The ropes run up to the two pulleys on the beam. Above the footbridge, the machine still projects a straight route through the broken span.

| In Explore world | Phone | Desktop |
|---|---|---|
| Visit front line → Crew mark → Footpath chart → 2× → Broken span | [Chart](footpath-chart-320.jpg) | [Chart](footpath-chart-1120.jpg) |
| Visit front line → Visit crossing → Visit machine → Machine log → Stranded car → 2× → Span survey | [Car](stranded-car-320.jpg) | [Car](stranded-car-1120.jpg) |

## The last direct opening

[Before Winch](../tuner/opal.jpg), the leads could hit each other at 40 m. Cyan 1 now starts at (−5, −19.25), behind the existing western screen. All 15 other starts and all headings remain unchanged. The centre street is still open.

- [All seats](winch-edges.json) cover 128 directed pairs, four stance combinations and three detail levels. On Tuner, eight of 512 shots hit their targets and eight struck another player. On Winch, no shot damaged a player. The opposite lead disappeared from all [24 opening views](starts.json). All 1,344 fixed-seat actor and control comparisons match. Eight partial standing views remain.
- Both [candidate positions](../tuner/opal-candidates.json) screened the leads. A opened 524 new samples and screened 484. B screened 744 and opened 708 over [92,160 directional samples](sight.json). B also delayed the first standing encounter to tick 151 rather than 106. The first second stays clear.
- [First contact](winch-timing.json) moved later in 16 races and stayed unchanged in 112. Every one of the 32 arrival times matched. [Deck control](dispatch-races.json) stayed 64/64. The first independent bot duel shot moved from tick 133 to 205. Both versions fired five times in six seconds and 17 times in the full duel.
- [Room samples](opal-rooms.json) recorded 15–19 bot hits per 90 seconds, within the [prior range](opal-earlier.json). First bot hits occurred after 13.659–13.674 s, slightly earlier than 13.766 s on Tuner.

### Visibility while moving

The [stance test](opal-sight.json) uses 60 ticks per second. Counts below are ticks with sight in the first six seconds on each assignment. The delay to first sight comes with longer total exposure when only amber crouches.

| Cyan | Amber | Tuner | Winch | First Winch tick |
|---|---|---:|---:|---:|
| Standing | Standing | 78 | 28 | 151 |
| Standing | Crouched | 76 | 101 | 152 |
| Crouched | Standing | 102 | 0 | 674 or 678 |
| Crouched | Crouched | 142 | 53 | 262 |

## Routes and rendering

[Native walks](opal-return.json) start at real spawns. They walk cyan 1 to the original southern gate before timing the two historic lanes. The approach takes 109 standing or 197 crouched ticks. The walk home takes 88 or 153 ticks. Across both teams, [the original gate times](earlier-return.json) remain 540/964 ticks in the centre and 820/1,468 on the eastern return. The 16 cabinet legs, four circuits, 32 seat and stance returns and two 45-turn bot routes pass.

[The cradle test](winch.json) checks 56 photo pairs, 168 material views and 108 actor masks. The [original survey checks](bridge-visibility.json) still cover the three pins, forecast line, carriage windows, loop and signal flags. Of the 56 pairs in the album, 20 changed. Other views serve as controls.

Across [20 matched views](views.json), the cradle adds 510 submitted vertices and six ranges with the same 136 draw calls. On Resonance, drawing the shore fixtures together [saves 2,112 vertices and five ranges](tuner-cost.json) with 104 matching pairs and unchanged depth and shadow. [Twelve matched Resonance room comparisons](tuner-hosts.json) produced three higher, eight equal and one lower bot hit total. Host side and timing both matter.

[Full-room replay](performance.json) compares Winch with multi-draw on and off. World and actor checks match. In the [Canvas comparison](winch-repeat.json) local median decoded time was 21.9 ms on Tuner and 21.2 ms on Winch. These short samples depend on machine load.

## All 24 maps

The [standing opening test](balance.json) found no direct shot among 1,536 opposing pairs. This measures shots from the starting positions. It does not guarantee every opponent is invisible. [132 cover volumes](routes.json), [286 directed walks with 196,788 matching frames](paths.json), [144 crossing runs](crossings.json), [phone](tour-320.json) and [desktop](tour-1120.json) inspection routes passed. Background and footsteps [start silent](audio.json) and saved choices persist.

## Next investigation on Rime Ferry

[Both leads are visible](rime-starts.jpg) across the canal. [All 512 aimed shots](rime-edges.json) stopped before hitting anyone. The central canal intercepted 480 and the quays intercepted 32. [TracePulse](../../../work/full-game/PrismYard.Server/Worlds/PulseTrace.cs) tests legacy footprints in plan view, including the 0.1 m water block. The bridge and both market approaches must stay accessible. Try a visible ferry screen tied to the existing water boundary and compare standing, crouched and deck views.

The player retains [48/80 deck control](races.json), [native returns](rime-return.json) and [four room samples](rime-rooms.json). In a [separate trial](rime-trial.json), cyan 7 moved to (−12, −19.5) and amber 5 to (10.5, −13). Both marks together gave 64/64 and median first contact stayed at 3.4 s. Test the new 187-tick fast approach and the 388-tick slow one, including bot recovery, before adopting either move.
