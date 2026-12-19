# Kestrel Cableway · Windbreak

[Open the comparison album](index.html) · [Lead seats before](before.jpg) · [Lead seats after](after.jpg) · [Remaining flank before](before-flank.jpg) · [Remaining flank after](after-flank.jpg)

The rescue crew cut the two orange panels loose from the network. On the other end of the case a blue reader still repeats the passenger’s short, long, short signal. The [hoist](webgl-lift-1.jpg), [beacon](webgl-beacon-1.jpg) and [reader](webgl-scanner-1.jpg) cap existing cases at their original height. Their depth ranges from 126 to 280 mm. Each plate is solid on the server.

In [Kestrel Cableway](http://127.0.0.1:5081/?world=kestrel-cableway), skip the film and choose **Explore world → Visit front line → Crew mark → Rescue watch → 2×**. Choose **Rescue gondola** to return. At the other end, use **Visit crossing → Visit machine → Machine log → Return flash**. The [phone](rescue-watch-320.jpg) and [desktop](return-flash-1120.jpg) views use the in-game controls. To use the offline album, keep the whole directory together.

## What changed at the starts

The baseline is [Baffle](../baffle/README.md) at `927b74a`. The sixteen starting positions stayed fixed. The [occupied-room test](damage.json) restores the players between shots and records actual armor or health loss, including hits on a different opponent. Both sides used the Fitter model. Each release received the same 55,808 shots covering 128 directed pairs, four stance combinations and 109 aim samples. The grid includes two offset conventions. Counts apply to these samples only.

| Test | Baffle | Windbreak |
|---|---:|---:|
| Shots causing damage | 768 | 168 |
| Shots hitting an intervening opponent | 124 | 0 |
| Original 136 lead checks causing damage | 12 | 0 |
| [Visible Wayfinder stance cases](edges.json) per detail tier | 29 | 8 |
| Centre shots causing damage in 512 Wayfinder cases | 0 | 0 |

No newly damaging samples appeared. Amber 6 and cyan 7 can still hit each other at an offset. They account for 120 and 48 damaging samples respectively. With both crouched neither damaged the other on this grid. The smaller raster still shows a single pixel in each direction. All [17 additional cabinet positions](placements.json) for this pair were tried independently against Baffle. Each disturbed 8 to 14 of the 32 paths to the deck. None shipped.

## Route and rendering checks

- The [moving sight test](sight.json) examined 92,160 samples over six seconds. The plates screened 240, exposed zero and changed no sampled positions. In [128 swapped deck races](relay-races.json) first contact came later in 50 trials and earlier in none. The median moved from 2.183 to 2.200 seconds. All arrival ticks and the 56 cyan to 72 amber split held.
- [Native returns](kestrel-return.json) matched the [baseline](earlier-return.json) on 192 door trips, four circuits and 50 bot turns. [Four 90-second rooms](kestrel-rooms.json) covered both classic and gun-game. Each recorded device use and bot impacts. [Earlier rooms](kestrel-earlier.json) used independent wall clocks.
- The [camera report](windbreak.json) covers 17 positions at two zooms in WebGL and Canvas. The 68 pairs include unchanged controls. We checked 204 feature views and 36 panel views. All 108 depth masks match the original scene with three opaque reference boxes. Extra snow banks had hidden four boot pixels beyond the steel at the back of the case. Keeping one bank per case restored those pixels.
- Across [20 fixed views](views.json), Kestrel adds 24,564 submitted vertices and three ranges, with draw calls unchanged at 217. [Parallax](baffle-cost.json) saves 228 submitted vertices and one range by removing an enclosed underside. Its [receiver](baffle.json) still passes both renderers. [Twelve matched room comparisons](baffle-rooms.json) give identical sampled events and positions when the host and clock schedule match.
- The [16-seat replay](performance.json) uses this [recording](kestrel-cableway.json.gz) at 800 × 450 on Intel UHD 770. It compares multi-draw off and on in Windbreak. Actor IDs, masks and images agree across both paths. With multi-draw on, 95th percentile frame times were 1.51, 1.42 and 1.60 ms on High, Balanced and Low. These are local replay measurements. See the separate [Canvas trials](windbreak-repeat.json) for Baffle versus Windbreak.

## All 24 maps

Shared assets changed all revision IDs. Only Kestrel’s cover layout changed. [286 walks](paths.json) matched over 196,788 frames. [Both ramp directions and the ground bypass](routes.json), [24 sector tours](crossings.json), [320 px](tour-320.json) and [1120 px](tour-1120.json) controls, [lighting](lighting.json), [static rendering](static.json) and [fallback rendering](fallback.json) were checked. The bot checks cover 2,368 navigation trips and 31 rooms plus [relay](relay-races.json), [dispatch](dispatch-races.json), [signal](signal-races.json) and [other openings](races.json). [Audio](audio.json) starts with background and footsteps off and honors explicit settings.

The [Wayfinder survey](survey.json) fired 208,896 shots per release across all 24 maps. All sampled hit and victim results outside Kestrel matched. In Saffron Tideworks, standing cyan 7 and amber 6 can hit each other at centre aim. The [balance check](balance.json) uses two Fitters. The [72-shot follow-up](saffron-centre.json) found that the side of the ramp reaches 1.221 m. The 1.21 m Fitter line stops there. The 1.25 m Wayfinder line clears the ramp. Eight of nine standing model pairings hit in each direction. All 54 samples with either party crouched missed. This release leaves that ramp unchanged. Switchyard has 16 directions with offset exposure.

[Reproduction commands](../../../../context/TECHNICAL.md#windbreak-checks) · [Next tasks](../../../../tasks/engineering/city-exploration.md#next-in-line)
