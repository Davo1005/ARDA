# From the repository root with both isolated builds served as in checks/README.md.
[CmdletBinding()]
param(
    [string]$Before = '.local-check/drawell-well',
    [string]$After = '.local-check/underleaf-bed',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:6942',
    [string]$Scratch = '.local-check/underleaf-regression',
    [string]$Output = '.local-check/underleaf-regression/verified'
)
$ErrorActionPreference = 'Stop'
function Assert-UnderleafRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$world = 'rain-gardens'
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-UnderleafRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-UnderleafRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Drawell' }
    else { $package = $After; $url = $New; $label = 'Underleaf' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-UnderleafRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-UnderleafRun
    }
    dotnet $bot --rain-encounters $package "$out-rooms.json"
    Assert-UnderleafRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-UnderleafRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-UnderleafRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-UnderleafRun
    python -B -X utf8 game/qa/ParallaxArrivals/run.py $stage $package "$Scratch/native" $label --world rain
    Assert-UnderleafRun
    python -B -X utf8 game/qa/haulback_regression_views.py $url "$out-views.json"
    Assert-UnderleafRun
    $atlas = if ($stage -eq 'before') {'drawell'} else {'underleaf'}
    python -B -X utf8 game/qa/glint_atlas_check.py $url "game/verification/arda-worlds/$atlas/atlas.json" "$out-atlas"
    Assert-UnderleafRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-UnderleafRun
    python -B -X utf8 game/qa/brinefold_tour_check.py $url "$out-tour"
    Assert-UnderleafRun
    python -B -X utf8 game/qa/drawell_survey.py "$out-orchard" --url $url
    Assert-UnderleafRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world $world
    Assert-UnderleafRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-UnderleafRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json"
    Assert-UnderleafRun
}
dotnet $bot --moving-sight $world $Before $After "$Scratch/sight.json"
Assert-UnderleafRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-UnderleafRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-UnderleafRun
dotnet $bot --rain-room-damage $Before $After "$Scratch/damage.json"
Assert-UnderleafRun
python -B -X utf8 game/qa/rain_tray_check.py $Old $New "$Scratch/fixtures"
Assert-UnderleafRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-UnderleafRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-UnderleafRun
python -B -X utf8 game/qa/sidelight_timings.py $Old $New "$Scratch/inspection.json" --dewmark
Assert-UnderleafRun
$tape = 'game/verification/arda-worlds/afterrain'
python -B -X utf8 game/qa/frontline_replay_check.py $Before --candidate $After --compare-artwork --tier high `
    --scratch "$Scratch/match" --world $world --output "$Scratch/replay.json" --rounds 3 --block-frames 12 `
    --check-load --tape "$tape/$world.json.gz" --capture-proof "game/verification/arda-worlds/dripline/performance.json" `
    --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
Assert-UnderleafRun
python -B -X utf8 game/qa/underleaf_regression.py $Scratch "$Scratch/native/sealed" $Before $After $Output
Assert-UnderleafRun
