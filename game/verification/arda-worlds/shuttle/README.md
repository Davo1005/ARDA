# Shuttle · Paper Hall, Glaze Circuit

19 December 2026 · [Bellcrank](../bellcrank/README.md) (`68ed105`) to Shuttle · [Run the checks](../../../../context/TECHNICAL.md#shuttle-checks)

Open [the comparison](index.html) from disk. Drag across the frame or focus the divider and use the arrow keys. Choose WebGL or Canvas. The 18 camera positions each have two zoom settings. In the game, follow **Explore world → Visit front line → Crew mark → Seed tray** to visit the growers. Choose **Sprouting bowl → Back to route** to return.

## Both sides of the kiln

The growers mend cracked pots with gold seams and plant them. A folded white courier marks their side. From the other entrance an inspection eye sits above a pair of clamps. Red crosses show which pots the sorter rejected.

![Growers’ side of the kiln before and after repair](webgl-courier-1.jpg)

![The sorting arm and inspection eye from the other door](webgl-sorter-1.jpg)

A [blue and white upright](webgl-upright-1.jpg) covers the western slit. It measures 9 × 12 cm at the base and stands 1.85 m tall. The [placement trials](placement.json) isolated cover without the finished artwork. A longer version caught a returning walker. The final layout kept the [four walks, 36 patrol turns and four studio traces](glaze-return.json) identical to [the previous layout](earlier-return.json). The residential preview also loads the kiln fittings.

## Which player took damage?

In the [24-map comparison](survey.json) each edition accepted 208,896 shots. Only Glaze Circuit changed. Its 8,704 samples went from **84 damaging shots to 24**. Forty shots stopped reaching the intended target and 20 stopped hitting an intervening player. No sample gained a victim or transferred damage. Across all maps, 1,959 shots reached the intended player and 144 hit another player.

[Four directions remain](summary.json). At 360 and 800 pixels wide the occupied room showed no pixels of the actual victim in all 24 cases. With only the world between the players, 22 stayed hidden. See the [actor masks](edges.json) and [centre views](all-seats.json). Each letter identifies the team, Amber or Cyan, followed by the starting seat.

| Direction | Lateral offsets | Hits | View before | View after |
|---|---|---:|---|---|
| A2 → C2 | +37.8 and +43.2 cm | 8 | [Before](before-a2-to-c2.jpg) | [After](after-a2-to-c2.jpg) |
| A6 → C2 | +37.8 and +43.2 cm | 8 | [Before](before-a6-to-c2.jpg) | [After](after-a6-to-c2.jpg) |
| A5 → C3 | +43.2 cm | 4 | [Before](before-a5-to-c3.jpg) | [After](after-a5-to-c3.jpg) |
| A7 → C1 | +43.2 cm | 4 | [Before](before-a7-to-c1.jpg) | [After](after-a7-to-c1.jpg) |

The [denser Glaze Circuit replay](damage.json) tested 124,696 shots per edition with different player models and offsets. These fixtures overlap the survey. Count them separately.

| Fixture | Accepted shots | Damaging before → after | Intercepted before → after |
|---|---:|---:|---:|
| Wayfinder | 55,808 | 548 → 144 | 136 → 0 |
| Fitter | 55,808 | 548 → 144 | 136 → 0 |
| Three mixed-roster directions | 11,772 | 1,584 → 0 | 1,116 → 0 |
| Same lines with the intervening player removed | 1,308 | 172 → 0 | 0 → 0 |

The next cover trial should start with C2. The [other maps checked for hidden victims](next.json) include eight Breakwater hits on C1 → A8 and C2 → A5.

## Movement and rendering

- [128 races](sightlines-races.json) kept the same deck results. Cyan reached it first 66 times and Amber 59 times, with three ties. Median first contact moved from 1.067 to 1.183 s. [Moving sight](sight.json) found 332 screened samples out of 92,160 and no new exposure.
- [286 walks](paths.json) matched for 196,788 frames. The [24-map route check](routes.json) includes 142 cover pieces. Both [desktop](tour-1120.json) and [phone](tour-320.json) tours returned through all 48 cover approaches. [Sound](audio.json) starts with ambience and footsteps off and restores saved choices.
- [72 paired views](shuttle.json) include separate masks for the bird, leaves and rejection marks. At all three levels of detail the art matched the plain cover silhouette for 36 actor placements. [Lighting](lighting.json), [fallback rendering](fallback.json) and [repeat visits](shuttle-repeat.json) also passed.
- [Fixed views](views.json) kept 533 draws and 958 ranges for Glaze Circuit. Submitted vertices rose from 1,004,391 to 1,011,129. The other 23 maps kept their counts. A separate [Switchyard cost trial](bellcrank-cost.json) left the visible undersides in place.
- The [15-bot recording](seoul.json.gz) contains 145 frames at 800 × 450. [Two rounds per detail level](performance.json) compared single and multi-draw on the same release. World pixels, actor identification and depth masks matched. These measurements cover the recorded route and local machine.
