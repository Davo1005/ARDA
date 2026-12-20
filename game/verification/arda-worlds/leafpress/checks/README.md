# Leafpress compared with Nightferry

The [paired report](regression.json) checks the game on 24 worlds. Only `station-panorama.js` in Rosevault, `nightferry.js` in Salt Archive and their compressed copies changed among client files. All 144 atlas files, 144 station views and 720 station actor masks match Nightferry.

## Playing both sides

- All 384 starts, 150 cover locations, 2,368 bot visits, 384 pursuits and 3,072 opening races are covered. Each release has an active match on each map. Momentary scores and execution times can vary.
- The runs agree on 286 movement paths across 196,788 frames. The 22 guided walks keep their 76 stops over 9,002 frames. The updated guide reads 98 saved progress states.
- Keyboard and emulated touch walks in Rosevault and Salt Archive cover resume, reload and restart. The station’s thread story exercises 20 choices per width. Six bird routes check WebGL, Canvas, motion and still views. Six postcards per build match their rendered frames.
- Both builds start with ambience and footsteps off. Player choices persist on reload. The browser checks also cover footsteps alone, muting and silence after leaving Explore.

## Rosevault contacts

At 120 [fixed shot angles](../../nutfall/checks/regression.json), both renderers reveal the target in 96 cases. The original 24 exceptions at `fired/7/amber` and `north/12/cyan` remain. Here the team in the key is the target. All 480 angle masks match the previous build.

Nearby checks cover 84 workshop and yard pairs, 60 platform pairs, 603 floor probes and 24 moving samples from each C1/A7 and C5/A7 approach in both assignments. The 4,608 WebGL masks and 1,536 software masks include equipment. All masks match.

Four more active matches per release accompany the paired 470,880 stationary shots, 1,952 moving room shots and 92,160 moving sight comparisons.

## Salt Archive

At 236 firing positions the test observes each side in a duel and a full room. It also isolates the actual recipient at 15 interceptions and includes 56 shelf 20 controls from ticks 10–16. The local comparison covers 1,015 observations, with and without weapon meshes, in WebGL and Canvas at 480 × 270. All 4,060 masks match. The same two WebGL views show only equipment when C2 faces A2 at tick 14. The builds agree on 124,696 room shots and 92,160 moving sight samples.

## Reproduce

Use the .NET 10 SDK, PowerShell, Node, Chrome and Python with Playwright and Pillow. Serve the two published packages separately with isolated data. Run this from the repository root, substituting the appropriate local ports.

```powershell
./game/qa/leafpress_checks.ps1 -Before .local-check/nightferry-live -Old http://127.0.0.1:7101 -After .local-check/leafpress-live -New http://127.0.0.1:7199
```

The command regenerates both sides under `.local-check/leafpress-qa` and writes `verified/regression.json`. The archived run reused [Nightferry’s global records](../../nightferry/checks/regression.json) after checking the prior publication, rooms, route signatures, races, visits, pursuits, views and sound settings. Salt Archive’s baseline uses the 4,060 masks recorded in the same Nightferry report. Rosevault’s local tests ran again on both builds. Touch was emulated on a desktop.
