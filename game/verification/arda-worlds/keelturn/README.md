# Keelturn · two turns at Spindle Quay

[Open the offline comparison](index.html) · [Start on a second computer](../../../../context/START-HERE.md) · [Local release](release.json)

In the eastern house the lower run leads to the stairs. At the top most visitors double back along a second wall. A 10 mm gap left little space to lose sideways velocity. [Bot steering](../../../work/full-game/PrismYard.Server/BotRoute.cs) now checks where a turn leads into a longer straight run. When the forward margin is blocked, it eases off the throttle on approach and uses at most a quarter of the normal input for the first 75 mm after the turn.

Tideguard `850fbfe3dd64` is the baseline. Only the server steering changed at runtime. The navigation mesh, player movement, collision, cover, weapons, sound choices and map content are unchanged. The same map revision can therefore appear on both builds. See the server fingerprints in [the two-build report](checks/regression.json).

## Results

| Check | Tideguard | Keelturn |
|---|---:|---:|
| East wall contacts per 16 visits at each of 20, 30, 40, 50 and 60 Hz | 29 | 0 |
| Western workshop contacts at each rate | 0 | 0 |
| Contacts across all 2,368 fixed destinations at 60 Hz | 59 | 27 |
| Pursuit contacts across 384 chases | 7 | 6 |
| First-plan arrivals on 2,048 irregular visits | 2,048 | 2,048 |
| Contacts at the two targeted walls on irregular visits | 1,856 | 0 |

* [Motion and timing](traces/README.md) · On the 16 eastern visits, arriving took 8–11 more ticks at 60 Hz. In four isolated timing passes steering added about 9 µs per entire east visit, with no managed allocation measured in steering. The tightest measured margins along the two turns are 12.45 and 11.52 mm. In the irregular schedule containing 100 ms steps, 64 runs still brushed the stair divider and the east wall. These are separate locations from the two targeted turns.
* [Game checks](checks/README.md) · Every fixed visit used one plan. The path cells were preserved. The other 2,349 visits retained the entire recorded trajectory. Two visits to Rosevault, one in Dyer’s Cut and one Cinder Library pursuit took three extra ticks each and lost one contact each. Three sampled Rosevault moments changed visibility during the altered visits. All 3,072 races and 2,211,840 early moving sight checks matched. Of 27 remaining fixed-visit contacts, 26 are in Frostwheel and one in Ink Junction.
* [Photos](views/README.md) · Each of the 11 cameras shows two versions in WebGL and Canvas. The photo labels give clearance at the pictured tick. The line chart shows measurements at 60 Hz near the same event. The minimum uses the full visit. Clearance is the horizontal gap from the player’s expanded collision boundary along a separating axis. It does not measure distance to a sleeve or weapon.
* [Local verification](live.json) · The 24 world revisions and all 3,094 client files including compressed copies match. The two player ports served 1,144 checked assets each. A [fresh runtime](portable.json) launched from 1,318 Git files on the same Windows machine. The Harbour walk passed again with a keyboard and emulated touch, including resume and replay. Physical handset results remain open.

## Quick check

From the repository root use Python 3 and the .NET 10 SDK. The command publishes into a temporary directory and exercises 160 loft visits and two street approaches without a browser or account.

```powershell
python game/qa/keelturn_smoke.py
```

To test an existing publication, append its directory to the command. See [traces](traces/README.md), [gameplay checks](checks/README.md) and [photographs](views/README.md) for the full suite.

## Recreate the two street recordings

Build each runner against the corresponding publication. The station trace uses the second Cyan seat and the Dyer’s Cut trace uses the sixth Amber seat.

```powershell
$base = ".local-check/keelturn-extra"
$proof = "game/verification/arda-worlds/keelturn"
$games = @{ before = ".local-check/tideguard-trim"; after = ".local-check/keelturn-live" }
foreach ($phase in "before", "after") {
    $game = (Resolve-Path $games[$phase]).Path
    dotnet build game/qa/keelturn_turns.csproj -c Release --artifacts-path "$base/obj-$phase" -p:GameDir="$game" -o "$base/$phase"
    dotnet "$base/$phase/BotNavigationChecks.dll" $game "$proof/turns" $phase
}
```

The following checks work from the archived files. They use Python with Playwright, Chrome, Pillow and psutil. Run the chart script without `--verify` after taking new photos to regenerate the offline measurements.

```powershell
python -B game/qa/keelturn_traces.py verify game/verification/arda-worlds/keelturn/traces
python -B game/qa/keelturn_views.py verify
python -B game/qa/keelturn_chart.py --verify
python -B game/qa/keelturn_viewer.py
```
