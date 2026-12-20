# From the repository root with both isolated builds served as in checks/README.md.
[CmdletBinding()]
param(
    [string]$Before = '.local-check/bookcloth-release',
    [string]$After = '.local-check/moonwake-release',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:6898',
    [string]$Scratch = '.local-check/moonwake-regression',
    [string]$Output = '.local-check/moonwake-regression/verified'
)
$ErrorActionPreference = 'Stop'
function Assert-MoonwakeRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$world = 'reedline-conservatory'
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-MoonwakeRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-MoonwakeRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Bookcloth' }
    else { $package = $After; $url = $New; $label = 'Moonwake' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-MoonwakeRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-MoonwakeRun
    }
    dotnet $bot --reedline-encounters $package "$out-rooms.json"
    Assert-MoonwakeRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-MoonwakeRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-MoonwakeRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-MoonwakeRun
    node game/qa/wildleaf_weave_check.mjs "$package/wwwroot"
    Assert-MoonwakeRun
    python -B -X utf8 game/qa/ParallaxArrivals/run.py $stage $package "$Scratch/native" $label --world reedline
    Assert-MoonwakeRun
    python -B -X utf8 game/qa/wildleaf_visibility.py $Old $New $Before $After "$Scratch/native/sealed" "$Scratch/motion" --stage $stage
    Assert-MoonwakeRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-MoonwakeRun
    python -B -X utf8 game/qa/wildleaf_tour_check.py $url "$out-tour"
    Assert-MoonwakeRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world $world
    Assert-MoonwakeRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json"
    Assert-MoonwakeRun
}
dotnet $bot --moving-sight $world $Before $After "$Scratch/sight.json"
Assert-MoonwakeRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-MoonwakeRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-MoonwakeRun
python -B -X utf8 game/qa/wildleaf_visibility.py $Old $New $Before $After "$Scratch/native/sealed" "$Scratch/motion" --stage seal
Assert-MoonwakeRun
python -B -X utf8 game/qa/frontline_cover_tour_check.py $New $Old "$Scratch/cover" --retained --renderer-only $world
Assert-MoonwakeRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json" --compare-poses "$Scratch/views.json"
Assert-MoonwakeRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-MoonwakeRun
python -B -X utf8 game/qa/glint_atlas_check.py $New game/verification/arda-worlds/bookcloth/atlas.json "$Scratch/atlas"
Assert-MoonwakeRun
python -B -X utf8 game/qa/sidelight_timings.py $Old $New "$Scratch/inspection.json" --wildleaf
Assert-MoonwakeRun
$tape = 'game/verification/arda-worlds/dewpoint'
python -B -X utf8 game/qa/frontline_replay_check.py $Before --candidate $After --compare-artwork --tier high `
    --scratch "$Scratch/match" --world $world --output "$Scratch/replay.json" --rounds 3 --block-frames 12 `
    --check-load --tape "$tape/$world.json.gz" --capture-proof "$tape/performance.json" `
    --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
Assert-MoonwakeRun
python -B -X utf8 game/qa/moonwake_regression.py $Scratch $Output
Assert-MoonwakeRun
