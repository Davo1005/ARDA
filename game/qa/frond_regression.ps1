# From the repository root with both isolated builds served as in checks/README.md.
[CmdletBinding()]
param(
    [string]$Before = '.local-check/haulback-landing',
    [string]$After = '.local-check/frond-brass',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:6922',
    [string]$Scratch = '.local-check/frond-regression',
    [string]$Output = '.local-check/frond-regression/verified'
)
$ErrorActionPreference = 'Stop'
function Assert-FrondRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$world = 'cloudbell-conservatory'
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-FrondRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-FrondRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Haulback' }
    else { $package = $After; $url = $New; $label = 'Frond' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-FrondRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-FrondRun
    }
    dotnet $bot --cloudbell-encounters $package "$out-rooms.json"
    Assert-FrondRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-FrondRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-FrondRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-FrondRun
    python -B -X utf8 game/qa/fernspring_regression_cards.py $url "$out-postcards"
    Assert-FrondRun
    python -B -X utf8 game/qa/ParallaxArrivals/run.py $stage $package "$Scratch/native" $label --world cloudbell
    Assert-FrondRun
    python -B -X utf8 game/qa/wayfern_regression_visibility.py --floor $url "$Scratch/floors" $stage
    Assert-FrondRun
    python -B -X utf8 game/qa/haulback_regression_views.py $url "$out-views.json"
    Assert-FrondRun
    $atlas = if ($stage -eq 'before') {'wayfern'} else {'frond'}
    python -B -X utf8 game/qa/glint_atlas_check.py $url "game/verification/arda-worlds/$atlas/atlas.json" "$out-atlas"
    Assert-FrondRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-FrondRun
    python -B -X utf8 game/qa/petal_tour_check.py $url "$out-tour"
    Assert-FrondRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world $world
    Assert-FrondRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json"
    Assert-FrondRun
}
node game/qa/fernspring_regression_return.mjs "$Before/wwwroot" "$After/wwwroot" "$Scratch/sweep.json"
Assert-FrondRun
dotnet $bot --moving-sight $world $Before $After "$Scratch/sight.json"
Assert-FrondRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-FrondRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-FrondRun
python -B -X utf8 game/qa/frond_regression_shots.py $Before $After $Scratch
Assert-FrondRun
python -B -X utf8 game/qa/cloudbell_pressure_check.py $Old $New "$Scratch/pressure"
Assert-FrondRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-FrondRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-FrondRun
python -B -X utf8 game/qa/sidelight_timings.py $Old $New "$Scratch/inspection.json" --petal
Assert-FrondRun
$tape = 'game/verification/arda-worlds/petal'
python -B -X utf8 game/qa/frontline_replay_check.py $Before --candidate $After --compare-artwork --tier high `
    --scratch "$Scratch/match" --world $world --output "$Scratch/replay.json" --rounds 3 --block-frames 12 `
    --check-load --tape "$tape/$world.json.gz" --capture-proof "$tape/performance.json" `
    --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
Assert-FrondRun
python -B -X utf8 game/qa/frond_regression.py $Scratch $Output
Assert-FrondRun
