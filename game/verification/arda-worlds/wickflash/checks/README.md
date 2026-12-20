# Wickflash compared with Larkstamp

The [paired report](regression.json) contains results from both published games. The client change is confined to `arena.js`, `loadout-view.js`, `long-emitter-view.js`, `long-emitter-feedback.js` and their compressed copies. All 144 atlas photographs and all map and cover layouts match.

## Why 11 map revisions change

[ArenaVersion.cs](../../../../work/full-game/PrismYard.Server/ArenaVersion.cs) includes `arena.js` among the files that identify a map. For 13 archived worlds, including Salt Archive, the server uses the historical renderer fingerprint. The 11 others, including Rosevault, use the current file. The three other changed scripts are outside the map manifest. The report lists both groups under `stations` and checks each map’s revision against its running game and native records.

## Results

- **Movement and opponents.** All 384 starting positions and 150 cover locations pass. The two builds agree on 2,368 bot visits, 384 pursuit runs and 3,072 opening races. The 24 active rooms in each build are checked for player movement and activity. Match scores and wall-clock timings can vary.
- **Views.** The 144 station views and 720 equipped actor masks match, with 720 unoccluded references. Separate WebGL and Canvas views check opponent visibility. These samples exercise the world and players. The HUD feedback test is separate.
- **Guides.** Both clients agree over 196,788 frames along 286 movement paths, 9,002 guide frames at 76 stops, and 98 saved states in 22 walks. Salt Archive and Rosevault were also walked in Chrome with keyboard and emulated touch, including resume, reload and replay controls.
- **Sound.** Background and footsteps are silent on a clean visit. Opting into them persists on reload. The checks also exercise steps alone, muting, leaving Explore and hiding the page. This checks browser audio state without changing system volume.
- **Salt Archive.** Four additional active room runs per build accompany 23,366 native position samples, 160 door checks, 96 shelter returns and 49 patrol legs per team. All 92,160 moving sight comparisons agree. The 124,696 accepted shots per release cover four model and seating arrangements. Salt Archive also retains the drawer and dish returns, both clue routes and the six survey postcards across 240 states.

## Reproduction

Use PowerShell, the .NET 10 SDK, Node, Chrome and Python with Playwright and Pillow. Serve each published build with separate local data. From the repository root, with the URLs adjusted to those servers, run

```powershell
./game/qa/wickflash_checks.ps1 -Before .local-check/larkstamp-live -Old http://127.0.0.1:7101 -After .local-check/wickflash-live -New http://127.0.0.1:7197
```

The script regenerates both sides and writes `.local-check/wickflash-checks/verified/regression.json`. The archived comparison reused authenticated Larkstamp records for movement, pursuit, station views, story returns, city routes and guide output. The prior server and client fingerprints match [Larkstamp’s report](../../larkstamp/checks/regression.json). Both sets of active rooms, races, audio, Salt circuits, live station walks and survey controls were run for this comparison.
