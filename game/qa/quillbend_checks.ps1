# From the repository root with both isolated builds served as in checks/README.md.
[CmdletBinding()]
param(
    [string]$Before = '.local-check/imprint-press',
    [string]$After = '.local-check/quillbend-rail',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:7012',
    [string]$Scratch = '.local-check/quillbend-checks',
    [string]$Output = '.local-check/quillbend-checks/verified'
)
$ErrorActionPreference = 'Stop'
function Assert-QuillbendRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-QuillbendRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-QuillbendRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Imprint' }
    else { $package = $After; $url = $New; $label = 'Quillbend' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-QuillbendRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-QuillbendRun
    }
    dotnet $bot --ink-encounters $package "$out-ink-rooms.json"
    Assert-QuillbendRun
    python -B -X utf8 game/qa/InkArrivals/run.py $stage $package "$Scratch/ink" $label
    Assert-QuillbendRun
    python -B -X utf8 game/qa/quillbend_checks_masks.py $url $Scratch $stage
    Assert-QuillbendRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-QuillbendRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-QuillbendRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-QuillbendRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-QuillbendRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world melbourne
    Assert-QuillbendRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-QuillbendRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-QuillbendRun
}
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-QuillbendRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-QuillbendRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-QuillbendRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-QuillbendRun
dotnet $bot --moving-sight melbourne $Before $After "$Scratch/ink-sight.json"
Assert-QuillbendRun
dotnet $bot --ink-room-damage $Before $After "$Scratch/ink-damage.json"
Assert-QuillbendRun
python -B -X utf8 game/qa/ink_sight_check.py $Old $New "$Scratch/ink-damage.json" "$Scratch/ink-samples.json"
Assert-QuillbendRun
python -B -X utf8 game/qa/quillbend_checks_delta.py $Old $New $Scratch
Assert-QuillbendRun
python -B -X utf8 game/qa/quillbend_checks.py $Scratch $Before $After $Output
Assert-QuillbendRun
