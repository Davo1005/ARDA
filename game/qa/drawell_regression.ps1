# From the repository root with both isolated builds served as in checks/README.md.
[CmdletBinding()]
param(
    [string]$Before = '.local-check/frond-brass',
    [string]$After = '.local-check/drawell-well',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:6932',
    [string]$Scratch = '.local-check/drawell-regression',
    [string]$Output = '.local-check/drawell-regression/verified'
)
$ErrorActionPreference = 'Stop'
function Assert-DrawellRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$world = 'salt-archive'
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-DrawellRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-DrawellRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Frond' }
    else { $package = $After; $url = $New; $label = 'Drawell' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-DrawellRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-DrawellRun
    }
    dotnet $bot --salt-encounters $package "$out-rooms.json"
    Assert-DrawellRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-DrawellRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-DrawellRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-DrawellRun
    python -B -X utf8 game/qa/ParallaxArrivals/run.py $stage $package "$Scratch/native" $label --world salt
    Assert-DrawellRun
    python -B -X utf8 game/qa/haulback_regression_views.py $url "$out-views.json"
    Assert-DrawellRun
    $atlas = if ($stage -eq 'before') {'frond'} else {'drawell'}
    python -B -X utf8 game/qa/glint_atlas_check.py $url "game/verification/arda-worlds/$atlas/atlas.json" "$out-atlas"
    Assert-DrawellRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-DrawellRun
    python -B -X utf8 game/qa/brinefold_tour_check.py $url "$out-tour"
    Assert-DrawellRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world $world
    Assert-DrawellRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json"
    Assert-DrawellRun
}
dotnet $bot --moving-sight $world $Before $After "$Scratch/sight.json"
Assert-DrawellRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-DrawellRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-DrawellRun
dotnet $bot --salt-room-damage $Before $After "$Scratch/damage.json"
Assert-DrawellRun
python -B -X utf8 game/qa/salt_register_check.py $Old $New "$Scratch/fixtures" --retained
Assert-DrawellRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-DrawellRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-DrawellRun
python -B -X utf8 game/qa/wellmark_timings.py $Old $New "$Scratch/inspection.json" --exact
Assert-DrawellRun
$tape = 'game/verification/arda-worlds/wellmark'
python -B -X utf8 game/qa/frontline_replay_check.py $Before --candidate $After --compare-artwork --tier high `
    --scratch "$Scratch/match" --world $world --output "$Scratch/replay.json" --rounds 3 --block-frames 12 `
    --check-load --tape "$tape/$world.json.gz" --capture-proof "game/verification/arda-worlds/counterfoil/performance.json" `
    --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
Assert-DrawellRun
python -B -X utf8 game/qa/drawell_regression.py $Scratch "$Scratch/native/sealed" $Before $After $Output
Assert-DrawellRun
