# From the repository root with Playwright available in PYTHONPATH.
param(
    [string]$Before = '.local-check/rimshift-run',
    [string]$After = '.local-check/fifthnote-run',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:7082',
    [string]$Scratch = '.local-check/fifthnote-checks'
)
$QA = $PSScriptRoot
$Native = "$Scratch/native"
$ErrorActionPreference = 'Stop'
function Assert-FifthnoteRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-FifthnoteRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-FifthnoteRun
foreach ($stage in 'before','after') {
    $out = "$Scratch/$stage"
    if ($stage -eq 'before') {
        $package = $Before
        $url = $Old
    } else {
        $package = $After
        $url = $New
    }
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-FifthnoteRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-FifthnoteRun
    }
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-FifthnoteRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-FifthnoteRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-FifthnoteRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-FifthnoteRun
    $label = if ($stage -eq 'before') { 'Rimshift' } else { 'Fifthnote' }
    python -B -X utf8 game/qa/ResonanceArrivals/run.py $stage $package $Native $label
    Assert-FifthnoteRun
    dotnet $bot --resonance-sight $package "$out-shelter.json"
    Assert-FifthnoteRun
    dotnet $bot --resonance-encounters $package "$out-encounters.json"
    Assert-FifthnoteRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-FifthnoteRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-FifthnoteRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-FifthnoteRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-FifthnoteRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-FifthnoteRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-FifthnoteRun
    python -B -X utf8 game/qa/fifthnote_checks_masks.py $url "$out-workshop.json"
    Assert-FifthnoteRun
}
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-FifthnoteRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-FifthnoteRun
dotnet $bot --moving-sight rio-de-janeiro $Before $After "$Scratch/sight.json"
Assert-FifthnoteRun
dotnet $bot --resonance-room-damage $Before $After "$Scratch/damage.json"
Assert-FifthnoteRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-FifthnoteRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-FifthnoteRun
python -B -X utf8 "$QA/fifthnote_checks.py" $Scratch $Before $After
Assert-FifthnoteRun
