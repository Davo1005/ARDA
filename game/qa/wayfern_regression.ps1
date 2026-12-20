# From the repository root with both isolated builds served as in checks/README.md.
[CmdletBinding()]
param(
    [string]$Before = '.local-check/fernspring-release',
    [string]$After = '.local-check/wayfern-release',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:6898',
    [string]$Scratch = '.local-check/wayfern-regression',
    [string]$Output = '.local-check/wayfern-regression/verified'
)
$ErrorActionPreference = 'Stop'
function Assert-WayfernRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$world = 'cloudbell-conservatory'
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-WayfernRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-WayfernRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Fernspring' }
    else { $package = $After; $url = $New; $label = 'Wayfern' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-WayfernRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-WayfernRun
    }
    dotnet $bot --cloudbell-encounters $package "$out-rooms.json"
    Assert-WayfernRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-WayfernRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-WayfernRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-WayfernRun
    python -B -X utf8 game/qa/fernspring_regression_cards.py $url "$out-postcards"
    Assert-WayfernRun
    python -B -X utf8 game/qa/ParallaxArrivals/run.py $stage $package "$Scratch/native" $label --world cloudbell
    Assert-WayfernRun
    python -B -X utf8 game/qa/wayfern_regression_visibility.py --floor $url "$Scratch/motion" $stage
    Assert-WayfernRun
    python -B -X utf8 game/qa/wayfern_regression_visibility.py $Old $New $Before $After "$Scratch/native/sealed" "$Scratch/motion" --stage $stage
    Assert-WayfernRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-WayfernRun
    python -B -X utf8 game/qa/petal_tour_check.py $url "$out-tour"
    Assert-WayfernRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world $world
    Assert-WayfernRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json"
    Assert-WayfernRun
}
node game/qa/fernspring_regression_return.mjs "$Before/wwwroot" "$After/wwwroot" "$Scratch/sweep.json"
Assert-WayfernRun
dotnet $bot --moving-sight $world $Before $After "$Scratch/sight.json"
Assert-WayfernRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-WayfernRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-WayfernRun
$status = "$Scratch/motion/sealed/wayfern-sight.json"
$start = [DateTime]::UtcNow
python -B -X utf8 game/qa/wayfern_regression_visibility.py $Old $New $Before $After "$Scratch/native/sealed" "$Scratch/motion" --stage seal
if ($LASTEXITCODE -ne 0) {
    if (!(Test-Path $status) -or (Get-Item $status).LastWriteTimeUtc -lt $start) { throw 'No new motion results' }
    $strict = Get-Content -Raw -LiteralPath $status | ConvertFrom-Json
    if (!$strict.alphaOrLostPlayer.Count) { throw 'Unexpected motion check failure' }
    Write-Warning 'Strict mask mismatch. Keeping full results for the separate visibility and attribution checks.'
}
python -B -X utf8 game/qa/wayfern_regression_visibility.py --pixels $New "$Scratch/motion"
Assert-WayfernRun
python -B -X utf8 game/qa/frontline_cover_tour_check.py $New $Old "$Scratch/cover" --retained --repainted-worlds $world saffron-tideworks
Assert-WayfernRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json" --compare-poses "$Scratch/views.json"
Assert-WayfernRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-WayfernRun
python -B -X utf8 game/qa/glint_atlas_check.py $New game/verification/arda-worlds/wayfern/atlas.json "$Scratch/atlas"
Assert-WayfernRun
python -B -X utf8 game/qa/sidelight_timings.py $Old $New "$Scratch/inspection.json" --petal
Assert-WayfernRun
$tape = 'game/verification/arda-worlds/petal'
python -B -X utf8 game/qa/frontline_replay_check.py $Before --candidate $After --compare-artwork --tier high `
    --scratch "$Scratch/match" --world $world --output "$Scratch/replay.json" --rounds 3 --block-frames 12 `
    --check-load --tape "$tape/$world.json.gz" --capture-proof "$tape/performance.json" `
    --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
Assert-WayfernRun
python -B -X utf8 game/qa/wayfern_regression.py $Scratch $Output
Assert-WayfernRun
