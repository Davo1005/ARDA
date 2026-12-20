# From the repository root with both isolated builds served as in checks/README.md.
[CmdletBinding()]
param(
    [string]$Before = '.local-check/clasp-release',
    [string]$After = '.local-check/imprint-press',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:7002',
    [string]$Scratch = '.local-check/imprint-checks',
    [string]$Output = '.local-check/imprint-checks/verified'
)
$ErrorActionPreference = 'Stop'
function Assert-ImprintRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$world = 'gyumri'
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-ImprintRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-ImprintRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Clasp' }
    else { $package = $After; $url = $New; $label = 'Imprint' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-ImprintRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-ImprintRun
    }
    $races = "$out-coalclay.json"
    if ($stage -eq 'before') {
        dotnet $bot --openings --suite coalclay $races "$out-paired.json" $package "$out-nav.json"
        Assert-ImprintRun
        $races = "$out-paired.json"
    }
    dotnet $bot --coalclay-approaches $package $races "$out-approaches.json"
    Assert-ImprintRun
    dotnet $bot --coalclay-turn $package "$out-turns.json"
    Assert-ImprintRun
    dotnet $bot --coalclay-encounters $package "$out-rooms.json"
    Assert-ImprintRun
    python -B -X utf8 game/qa/CoalclayEast/run.py $stage $package "$Scratch/native" $label
    Assert-ImprintRun
    python -B -X utf8 game/qa/sunplume_checks.py gate $url "$Scratch/native/sealed/$stage" "$out-gate.json"
    Assert-ImprintRun
    dotnet $bot --ink-encounters $package "$out-ink-rooms.json"
    Assert-ImprintRun
    python -B -X utf8 game/qa/InkArrivals/run.py $stage $package "$Scratch/ink" $label
    Assert-ImprintRun
    node game/qa/imprint_checks_turn.mjs "$package/wwwroot" "$out-bend.json"
    Assert-ImprintRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-ImprintRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-ImprintRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-ImprintRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-ImprintRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world melbourne
    Assert-ImprintRun
    python -B -X utf8 game/qa/imprint_checks_walk.py $url "$out-walk"
    Assert-ImprintRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-ImprintRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-ImprintRun
}
dotnet $bot --moving-sight $world $Before $After "$Scratch/sight.json"
Assert-ImprintRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-ImprintRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-ImprintRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-ImprintRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-ImprintRun
dotnet $bot --moving-sight melbourne $Before $After "$Scratch/ink-sight.json"
Assert-ImprintRun
dotnet $bot --ink-room-damage $Before $After "$Scratch/ink-damage.json"
Assert-ImprintRun
python -B -X utf8 game/qa/ink_sight_check.py $Old $New "$Scratch/ink-damage.json" "$Scratch/ink-samples.json"
Assert-ImprintRun
python -B -X utf8 game/qa/imprint_checks.py $Scratch $Before $After $Output
Assert-ImprintRun
