# Turnleaf · release checks

[Results](regression.json) compare Storyglass with Turnleaf. We checked the crew log in Breakwater’s field journal using WebGL and Canvas. Leaving the story or closing and reopening Explore cleared the log. An atlas jump opened the destination without the previous itinerary. Returning to the same map revision restored the log’s text and artwork along with the camera, clue and choices.

We also returned while a destination request was pending and after a simulated 503. Both recovered the original story. When we released the delayed response, the story stayed open. In Salt Archive, a return after 11 choices preserved the last six decisions with the newest first. A changed map revision cleared the previous clue and log. See `itineraries` for visibility records and artwork hashes.

## Regression coverage

- Both teams kept 384 starts, 150 cover positions and 3,072 opening results. Each build passed 31 live rooms, 2,368 fixed bot visits, 384 pursuits with six existing contacts and 2,211,840 sight samples, including 596,772 clear.
- Each renderer passed 288 initial movements across 24 entrances. The Salt Archive and Reedline Conservatory cameras still face open doorways. Both routes cleared the jambs at three speeds. In the 568 × 320 WebGL view we measured 2,806 and 4,041 pixels through the doors respectively. Across 144 bridge traversals, all 20,530 steps matched the collision and display floors.
- Breakwater kept 120 routes, 128 opening races, 72 actor masks and 64 controlled clock windows. All 37 shared fields matched across 53,260 player records. Real-time room samples can vary.
- We matched 480 static frames, 48 lighting views, 139,152 floor samples and 196,788 frames on 286 directed paths. The 22 guided walks preserved 76 stops and 98 saved states.
- Ten additional atlas trips per build covered postcards, pinned images, focus and dismissed clues. The tug frame stayed 288 × 211 at both zoom levels on a 320 × 568 screen. Chrome emulated touch input. Ambience and steps began silent. All four saved combinations, mute, hidden-tab cutoff and silent exit passed.

The web package changed `client.js` and `yard.css`, added `crew-log.js` and included the compressed versions of all three. Server build labels advanced from 561450ef0 to 6fb1e2248. All 3,994 method bodies and managed resources matched. The two follow-up builds changed only stylesheets for narrow skiff, tug and atlas controls. We checked all 3,106 files between builds and fetched the final served assets. We retained the server and browser checks after verifying identical server bytes and confirming that the revised layouts fell outside the samples here.

The first Rosevault run recorded 641 WebGL submissions on both sides. The direct repeat recorded 657 on both sides with the same 3,069,420 vertices. Every paired image matched. The cause of the difference between runs is unknown.

Four alternating pairs of fresh native processes replayed all fixed visits. Median wall time went from 1,814.25 to 1,785.70 ms. Median CPU time was 1,890.625 ms for each release. Breakwater took 111.13 and 110.57 ms respectively. These local simulation timings exclude network and client rendering costs.

## Repeat

Serve both packages independently. The [driver](../../../../qa/turnleaf_checks.py) needs .NET 10 SDK, Node 22+, Python, Playwright, Pillow and Chrome. It writes `verified/regression.json` inside the scratch directory.

```powershell
python -B game/qa/turnleaf_checks.py .local-check/storyglass-r3 .local-check/turnleaf-r3 .local-check/turnleaf-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7323
```
