# From the repository root with both isolated builds served as in checks/README.md.
[CmdletBinding()]
param(
    [string]$Before = '.local-check/underleaf-bed',
    [string]$After = '.local-check/homewake-quay',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:6952',
    [string]$Scratch = '.local-check/homewake-regression',
    [string]$Output = '.local-check/homewake-regression/verified'
)
$ErrorActionPreference = 'Stop'
function Assert-HomewakeRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$world = 'saffron-tideworks'
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-HomewakeRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-HomewakeRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Underleaf' }
    else { $package = $After; $url = $New; $label = 'Homewake' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-HomewakeRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-HomewakeRun
    }
    dotnet $bot --saffron-encounters $package "$out-rooms.json"
    Assert-HomewakeRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-HomewakeRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-HomewakeRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-HomewakeRun
    python -B -X utf8 game/qa/ParallaxArrivals/run.py $stage $package "$Scratch/native" $label --world saffron
    Assert-HomewakeRun
    python -B -X utf8 game/qa/haulback_regression_views.py $url "$out-views.json"
    Assert-HomewakeRun
    $atlas = if ($stage -eq 'before') {'underleaf'} else {'homewake'}
    python -B -X utf8 game/qa/glint_atlas_check.py $url "game/verification/arda-worlds/$atlas/atlas.json" "$out-atlas"
    Assert-HomewakeRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-HomewakeRun
    python -B -X utf8 game/qa/tideprint_tour_check.py $url "$out-tour"
    Assert-HomewakeRun
    python -B -X utf8 game/qa/drawell_survey.py "$out-orchard" --url $url
    Assert-HomewakeRun
    python -B -X utf8 game/qa/underleaf_tour.py "$out-bed" --url $url
    Assert-HomewakeRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world $world
    Assert-HomewakeRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-HomewakeRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json"
    Assert-HomewakeRun
}
dotnet $bot --moving-sight $world $Before $After "$Scratch/sight.json"
Assert-HomewakeRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-HomewakeRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-HomewakeRun
dotnet $bot --saffron-room-damage $Before $After "$Scratch/damage.json"
Assert-HomewakeRun
python -B -X utf8 game/qa/saffron_vane_check.py $Old $New "$Scratch/fixtures" --retained
Assert-HomewakeRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-HomewakeRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-HomewakeRun
python -B -X utf8 game/qa/sidelight_timings.py $Old $New "$Scratch/inspection.json" --tideprint
Assert-HomewakeRun
$tape = 'game/verification/arda-worlds/skiff'
python -B -X utf8 game/qa/frontline_replay_check.py $Before --candidate $After --compare-artwork --tier high `
    --scratch "$Scratch/match" --world $world --output "$Scratch/replay.json" --rounds 3 --block-frames 12 `
    --check-load --tape "$tape/$world.json.gz" --capture-proof "game/verification/arda-worlds/brinefall/performance.json" `
    --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
Assert-HomewakeRun
python -B -X utf8 game/qa/homewake_regression.py $Scratch "$Scratch/native/sealed" $Before $After $Output
Assert-HomewakeRun
