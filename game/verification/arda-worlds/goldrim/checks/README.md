# Goldrim release checks

[Recorded comparison](regression.json) between Amberfold and Goldrim, served separately in Chrome. Both publications ran the same native fixtures against their own map data and server binary.

The final landscape adjustment changed four of 3,104 packaged files from the first Goldrim build. They were `yard.css`, its two compressed copies and the static asset endpoint manifest. We kept the native results because the server assembly and all maps were byte-identical. The final publication repeated the browser, static scene and lighting checks.

## Dyer’s Cut

The public **Find the forgery** route took 18 steps on keyboard at 1120 × 790 and 18 by emulated touch at 320 × 568. **Notched** opened the original jar, **Try again** restored the census lens, and **Smooth** identified the copy. Comparing the two and leaving the route restored the expected camera. Hidden jars and Census lens both supported a one-metre step, postcard and return. Dyers’ walk resumed from its first stop, completed all four stops, survived reload and replayed.

The mask test renders the same poses and lenses directly in both builds. At 480 × 270, 15 poses at two zoom levels produced 180 fully visible WebGL silhouettes across standing and crouching targets and three detail levels. With the rival alternately present and absent, all 60 pairs in each renderer had a visible contribution and matched their earlier frames. These checks isolate game rendering from the journal’s responsive layout.

| Native probe | Result per publication |
| --- | --- |
| Cover | Four positions, both ramps and the ground bypass. Minimum clearances of 2.027 m for Cyan and 4.305 m for Amber |
| Player returns | 288 door returns and 96 shelter returns within 2 mm |
| Bots | 86 patrol legs, 128 visits without wall contacts, 16 pursuits with one existing wall contact |
| Paired races | 63 Cyan and 65 Amber first arrivals. Median first contact at 10.917 s and first entry at 13.367 s |
| [Arrival replay](../../../../qa/DyerArrivals/README.md) | 32 walks, 28,402 positions, 7,808 accepted shots |
| [Starting shots](../../../../qa/BotNavigationChecks/DyerRoomDamage.cs) | 124,696 trials. All 1,144 centre shots missed. The same 1,424 off-centre shots did damage |
| Sight | 92 of 128 circuit rays clear. All 92,160 moving samples matched, including 7,938 clear rays |

In four 90-second rooms per build, all three bots used devices. Gun Game recorded 11 and 12 bot impacts on Amberfold, then five twice on Goldrim. Classic recorded five twice, then four twice. Snapshot counts also varied. In a separate test, we ran both server assemblies against both asset sets using eight fixed schedules in each mode. The 64 runs matched under the same clocks.

## All 24 worlds

- 384 starts, 150 cover positions, 96 deck rays, 3,072 matched races and 31 live rooms per build.
- 2,368 fixed visits with no wall contacts. All 384 pursuits arrived, with six existing contacts.
- 596,772 clear samples among 2,211,840 directional tests at 276,480 positions.
- 22 guided walks, 76 stops, 9,002 camera frames, 98 saved states and 196,788 matching frames along 286 directed paths.
- 480 static frames, 139,152 floor probes and 48 lighting headings. Dyer’s Cut used 479 draw calls, 826 ranges and 715,260 submitted vertices across its 20 static frames on each build. Counts measure rendering work. They do not predict device frame rate.

All 24 revisions, combat meshes and placement records matched. Ambience and steps began silent. Saved choices, isolated footsteps, turning in place, mute, tab hiding and returning to a silent waiting room all passed.

## Repeat

Run the [driver](../../../../qa/goldrim_checks.py) from the repository root with .NET 10, Node 22+, Python 3.11+, Playwright, Pillow and Chrome. Supply both published directories and the addresses serving them.

```powershell
python -B game/qa/goldrim_checks.py .local-check/amberfold-live .local-check/goldrim-ready .local-check/goldrim-repeat --old http://127.0.0.1:7297 --new http://127.0.0.1:7296
```

For a split run, append `--suite native`, then `--suite browser`, then `--suite verify`. The report is `verified/regression.json` under scratch. Use the same browser version and graphics backend for both runs. Physical phones and human match outcomes remain untested.
