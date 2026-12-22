# ARDA · Interrupted reloads and saved city previews

December 22 in Yerevan. [Compare the reloads](index.html) or [open the preview captures](#saved-city-previews). The [local game](../mapretry/player.json) and [internal server](../mapretry/internal-server.json) still use [fefb406afd9c](https://github.com/Davo1005/ARDA/commit/fefb406afd9c8c851a7f50d53cf88542a7260e94). Changes to the preview launcher only affect temporary copies of archived city scenes.

## Reload interruptions

Two Chrome clients played Casual in Depot. Each team took each role. The first reload was interrupted. In six cases, each client received one completion cue for the second reload and none for the first.

* [Defeat](defeat/summary.json) interrupted the M4A4 after 500 or 512 ms of a 1,200 ms reload. The player fired again before the old deadline. Both seats saw 11 loaded and 24 in reserve until a fresh reload transferred one round. Across 906 frames, the tests checked the controls and the magazine, receiver and supporting hand during reload. The third capture shows the new reload in progress.
* [Round changes](round/summary.json) interrupted the M4A4 and scoped AWP. The two clients reported 266 states across the four abandoned deadlines. The AWP was reselected before the original deadline. It stayed at 5/10 until the next shot. After a new shot and reload the AWP had 5/9 and the M4A4 had 12/23. Each third capture shows the completed reload.
* [Exact timings](native.json) used the packaged assembly and a controlled room clock. All 17 firearms, 24 worlds and both teams crossed a respawn or a host restart one millisecond before, exactly at and one millisecond after the deadline. The room processed a due transfer before resetting the inventory. An unfinished transfer stayed in the old life. The replacement magazine started with fresh counters. A repeated command left its timer intact. The 4,896 cases produced [identical results on both extracted packages](pair.json). All 3,153 player files and 3,141 internal files matched their respective archives before and after the tests.

[Two Yerevan audio profiles](levels.json) stayed quiet in hidden tabs. The new settings applied on return with no queued cue. A fresh shot used the selected volume. Only measurements are saved for that run. Ambience and steps remain off by default. Tests used Chrome on Windows, emulated touch and local connections. Physical phones, speakers, independent off-site players, art permissions, production mail and hosting remain open.

The [24-map check](worlds.json) matched 384 starts, 3,072 races, 150 cover checks, 2,211,840 visibility samples, 2,368 fixed bot visits and 384 pursuits. No spawn was exposed. The six prior pursuit contacts remained. Travel in the first second stayed at 5.40 m walking, 7.22 m sprinting, 2.85 m crouched and 8.52 m with the knife while sprinting.

## Saved city previews

The [launcher](../../../../tools/run_local.py) refused seven saved previews because [seven release file hashes](previews/history.json) in six cities referred to older commits. The Stockholm variants share a check. Each old hash matched its earlier Git file, and each replacement matched the current player. The original 50 saved file records and the selected versions remain intact.

After reconciling those records, Lisbon, Melbourne, Montreal and Tokyo still failed to open in Explore. The current shared artwork needed newer materials. Melbourne also needed two press fittings. Four small modules now supply those dependencies inside the temporary preview. The launcher validates their hashes and loads each original scene beside its module. No saved house or live map is overwritten.

Each [preview](previews/summary.json) compiled from an isolated copy with warnings treated as errors. The test checked the 24-world list and selected arena revision, opened Explore in Chrome, captured the view and exited. Room-by-room tours remain outside this check.

| City | View |
| --- | --- |
| Cape Town | [Saved](previews/cape-town.jpg) |
| Lisbon | [Saved](previews/lisbon.jpg) |
| Marrakesh | [Earlier](previews/marrakesh.jpg) · [Later](previews/marrakesh-later.jpg) |
| Melbourne | [Saved](previews/melbourne.jpg) |
| Montreal | [Saved](previews/montreal.jpg) |
| Rio de Janeiro | [Saved](previews/rio-de-janeiro.jpg) |
| Seoul | [Saved](previews/seoul.jpg) |
| Stockholm | [Earlier](previews/stockholm.jpg) · [Working copy](previews/stockholm-working.jpg) |
| Tokyo | [Saved](previews/tokyo.jpg) |

## Repeat

From a Git checkout with Python 3.10 or later, the first two commands validate the saved files and reports. Use the port option to compare the installed service. These checks include the [previous release tests](../newlife/README.md).

```text
python -B tools/run_local.py --check-drafts
python -I -B game/qa/reloadcut_check.py
python -I -B game/qa/reloadcut_check.py --port 5081
```

Fresh tests require .NET 10, Chrome and Playwright. Replace PLAYER with the extracted game and RECEIPT with the matching player.json. Use new output directories. The Yerevan test also uses the Python websockets package.

```text
python -B game/qa/reloadcut_defeat.py PLAYER RECEIPT defeat
python -B game/qa/reloadcut_round.py PLAYER RECEIPT round
python -B game/qa/ratchet_audio.py PLAYER levels --receipt RECEIPT
python -B game/qa/city_draft_previews.py previews
```

The [native test](../../../qa/NewLifeChecks/ReloadTransitions.cs) extends the previous command checks. Run from PowerShell with a fresh output directory for each extracted package.

```powershell
$player = (Resolve-Path PLAYER).Path
dotnet build game/qa/NewLifeChecks/NewLifeChecks.csproj -c Release --artifacts-path .local-check/cut/obj -p:GameDir="$player" -p:TreatWarningsAsErrors=true -o .local-check/cut/bin
dotnet .local-check/cut/bin/BotNavigationChecks.dll "$player" .local-check/cut/lives.json .local-check/cut/reloads.json
```
