# Eastwind · Coalclay

Open the [paired photographs](index.html) or the [interactive route comparison](step.html) in a local checkout. Keep `walks.js` and the photos beside the HTML. The replay starts on Amber 7 → A. Choose **Start → Play** for the whole walk or **Sight** to jump to the first clear view. The two strips show when either walker could see the selected opponent. The white cursor follows the same clock on both routes.

## What to look for

Face the east ramp and find the fired tile above the twin windows. The potters painted a flame in a gold bowl. Look back from the deck. Two orange terminals mark the break in the power feed above the middle kiln. The AI sends that power to the five cells in the street. The bowl and cut feed occupy existing trim and add 85 triangles. The guide retains all stops and camera positions.

[East approach](eastwind-approach-1.png) · [Cold kilns](eastwind-kilns-2.png) · [Both zooms and renderer checks](east-views.json)

## Why the bots walk west

All 32 automatic routes took the west ramp. It had a lower navigation cost on 25 routes. Seven Amber starts to B tied, seats 2 through 8. On each tie, changing the order of neighbour checks could select east without changing any edge weights. The game still uses its original order.

The test guided a second walk from each start by requiring east entry in the test planner. The published steering and collision rules moved the players. Each reached the assigned mark within 2 mm and descended to a target 30 cm beyond the east ramp. No walk stopped or touched a wall. The original [128 openings](index.html#27) still give 49 Cyan first arrivals, 78 Amber and one tie.

| Comparing the east walk to automatic | Earlier | Same | Later |
|---|---:|---:|---:|
| First step on the flat deck | 5 | 0 | 27 |
| Reached the assigned mark | 4 | 0 | 28 |
| First clear sightline against each of eight opponents | 118 | 69 | 69 |

On **Amber 7 → A**, east adds 2.557 m before the deck but removes four large turns and 36 slow ticks. The player reaches the deck 43 ticks earlier and the mark 52 ticks earlier. First sight against Cyan 5 → B moves from tick 601 to 727. **Cyan 1 → B** illustrates a different outcome. It enters the deck two ticks earlier and reaches the mark seven ticks later. Keep both approaches available.

The two populations have different median first sight times, 518.5 ticks west and 356 east. The median of the 256 paired changes is zero. Sight is measured in either direction through the observer’s deck arrival. These walks do not simulate combat. [Full results](comparison.json) · [Per-seat findings](after-east-summary.json) · [Search and movement methods](../../../qa/CoalclayEast/README.md)

## Release checks against Kilnthread

- Both releases matched on **59,987 movement samples**, including 25,213 archived automatic positions. [Patrols and entrances](after-east-returns.json) include 16 spawn points, four edge visits, four workshop returns and 30 patrol legs per team. Each of the four [room observations](coalclay-rooms.json) recorded device use and bot hits.
- [Body masks and contrast](eastwind-motion.json) matched in all 2,484 paired samples, including 24 moving tracks and four fixed stances at Cold kilns. [View the crops](step.html#comparison) or [inspect the original poses](gallery.json). The [92,160 moving sight samples](sight.json) had no change in geometry or exposure.
- [All 24 worlds](crossings.json) kept 286 walks and [196,788 matching frames](paths.json). Across suites there were 3,456 [opening comparisons](first-arrivals.json), 3,072 distinct. At [320 px](tour-320.json) and [1120 px](tour-1120.json), all 72 detours returned to the original camera and zoom. [Sound](audio.json) starts with ambience and footsteps muted and preserves the player’s choices.
- The [fixed views](views.json) retained 307 draws and rose from 1,064,748 to 1,067,430 submitted vertices. With readback at 800 × 450 High, the [first run](inspection-times.json) measured 4.10 → 3.95 ms median and 8.2 → 8.0 ms p95. The [repeat](inspection-quiet.json) measured 4.30 → 4.40 ms and 7.0 → 7.2 ms. Each used 288 samples per release. The [batching comparison](performance.json) tests the new release in both modes. These are desktop Chrome measurements. A physical phone remains untested.

[Reproduce the checks](../../../../context/TECHNICAL.md#eastwind-checks) · [Previous release](../kilnthread/README.md) · [Next investigation at Tideglass Works](index.html#19)
