# From the repository root with both isolated builds served as in checks/README.md.
[CmdletBinding()]
param(
    [string]$Before = '.local-check/sunplume-kiln',
    [string]$After = '.local-check/clasp-release',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:6994',
    [string]$Native = '.local-check/clasp-nav',
    [string]$Scratch = '.local-check/clasp-checks',
    [string]$Output = '.local-check/clasp-checks/verified'
)
$ErrorActionPreference = 'Stop'
function Assert-ClaspRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$world = 'gyumri'
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-ClaspRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-ClaspRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Sunplume' }
    else { $package = $After; $url = $New; $label = 'Clasp' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-ClaspRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-ClaspRun
    }
    $races = "$out-coalclay.json"
    if ($stage -eq 'before') {
        dotnet $bot --openings --suite coalclay $races "$out-paired.json" $package "$out-nav.json"
        Assert-ClaspRun
        $races = "$out-paired.json"
    }
    dotnet $bot --coalclay-approaches $package $races "$out-approaches.json"
    Assert-ClaspRun
    dotnet $bot --coalclay-turn $package "$out-turns.json"
    Assert-ClaspRun
    dotnet $bot --coalclay-encounters $package "$out-rooms.json"
    Assert-ClaspRun
    python -B -X utf8 game/qa/CoalclayEast/run.py $stage $package "$Scratch/native" $label
    Assert-ClaspRun
    python -B -X utf8 game/qa/sunplume_checks.py gate $url "$Scratch/native/sealed/$stage" "$out-gate.json"
    Assert-ClaspRun
    python -B -X utf8 game/qa/clasp_checks.py van $stage $package $url "$Scratch/van"
    Assert-ClaspRun
    python -B -X utf8 game/qa/clasp_checks.py edge $stage $url "$Native/$stage" $Scratch
    Assert-ClaspRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-ClaspRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-ClaspRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-ClaspRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-ClaspRun
    $atlas = if ($stage -eq 'before') {'sunplume'} else {'clasp'}
    python -B -X utf8 game/qa/glint_atlas_check.py $url "game/verification/arda-worlds/$atlas/atlas.json" "$out-atlas"
    Assert-ClaspRun
    python -B -X utf8 game/qa/rekindle_tour_check.py $url "$out-story"
    Assert-ClaspRun
    python -B -X utf8 game/qa/sunplume_checks.py fire $url "$out-fire"
    Assert-ClaspRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world $world
    Assert-ClaspRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-ClaspRun
    python -B -X utf8 game/qa/pinion_tour.py "$out-bird" --url $url
    Assert-ClaspRun
    python -B -X utf8 game/qa/pinion_regression_lane.py $url "$out-lane.json"
    Assert-ClaspRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-ClaspRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-ClaspRun
}
dotnet $bot --moving-sight $world $Before $After "$Scratch/sight.json"
Assert-ClaspRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-ClaspRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-ClaspRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-ClaspRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-ClaspRun
python -B -X utf8 game/qa/sidelight_timings.py $Old $New "$Scratch/inspection.json" --eastwind
Assert-ClaspRun
$tape = 'game/verification/arda-worlds/sunplume/checks/gyumri.json.gz'
if (-not (Test-Path -LiteralPath $tape)) { throw 'Missing the verified Rekindle tape' }
python -B -X utf8 game/qa/frontline_replay_check.py $Before --candidate $After --compare-artwork --tier high `
    --scratch "$Scratch/match" --world $world --output "$Scratch/replay.json" --rounds 3 --block-frames 12 `
    --check-load --tape $tape --capture-proof game/verification/arda-worlds/rekindle/performance.json
Assert-ClaspRun
python -B -X utf8 game/qa/clasp_checks.py verify $Scratch $Before $After $Output
Assert-ClaspRun
