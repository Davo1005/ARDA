# From the repository root with both isolated builds served as in checks/README.md.
[CmdletBinding()]
param(
    [string]$Before = '.local-check/wayfern-release',
    [string]$After = '.local-check/haulback-landing',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:6910',
    [string]$Scratch = '.local-check/haulback-regression',
    [string]$Output = '.local-check/haulback-regression/verified'
)
$ErrorActionPreference = 'Stop'
function Assert-HaulbackRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$world = 'kestrel-cableway'
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-HaulbackRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-HaulbackRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Wayfern' }
    else { $package = $After; $url = $New; $label = 'Haulback' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-HaulbackRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-HaulbackRun
    }
    dotnet $bot --kestrel-encounters $package "$out-rooms.json"
    Assert-HaulbackRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-HaulbackRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-HaulbackRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-HaulbackRun
    python -B -X utf8 game/qa/KestrelArrivals/run.py $stage $package "$Scratch/native" $label
    Assert-HaulbackRun
    python -B -X utf8 game/qa/haulback_regression.py --capture $url $package $Scratch $stage
    Assert-HaulbackRun
    python -B -X utf8 game/qa/haulback_regression_views.py $url "$out-views.json"
    Assert-HaulbackRun
    python -B -X utf8 game/qa/glint_atlas_check.py $url game/verification/arda-worlds/wayfern/atlas.json "$out-atlas"
    Assert-HaulbackRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-HaulbackRun
    python -B -X utf8 game/qa/highbeam_tour_check.py $url "$out-tour"
    Assert-HaulbackRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world $world
    Assert-HaulbackRun
    python -B -X utf8 game/qa/highbeam_light_check.py $url "$out-lamp"
    Assert-HaulbackRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json"
    Assert-HaulbackRun
}
dotnet $bot --moving-sight $world $Before $After "$Scratch/sight.json"
Assert-HaulbackRun
dotnet $bot --kestrel-room-damage $Before $After "$Scratch/damage.json"
Assert-HaulbackRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-HaulbackRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-HaulbackRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-HaulbackRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-HaulbackRun
python -B -X utf8 game/qa/sidelight_timings.py $Old $New "$Scratch/inspection.json" --lampline
Assert-HaulbackRun
$tape = 'game/verification/arda-worlds/windbreak'
python -B -X utf8 game/qa/frontline_replay_check.py $Before --candidate $After --tier high `
    --scratch "$Scratch/replay-landing" --world $world --output "$Scratch/replay.json" --rounds 3 --block-frames 12 `
    --check-load --tape "$tape/$world.json.gz" --capture-proof "$tape/performance.json" `
    --focus-frame 97 --focus-frame 98 --focus-frame 99 --focus-frame 100 `
    --focus-frame 102 --focus-frame 103 --focus-frame 104 --focus-frame 105
Assert-HaulbackRun
python -B -X utf8 game/qa/haulback_regression.py $Scratch $Output
Assert-HaulbackRun
