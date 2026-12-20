# From the repository root with Playwright installed.
param(
    [string]$Before = '.local-check/pinwing-live',
    [string]$After = '.local-check/quillfire-live',
    [string]$Old = 'http://127.0.0.1:7101',
    [string]$New = 'http://127.0.0.1:7200',
    [string]$Scratch = '.local-check/quillfire-qa'
)
$QA = $PSScriptRoot
$Native = "$Scratch/native"
$ErrorActionPreference = 'Stop'
function Assert-QuillfireRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-QuillfireRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-QuillfireRun
$world = 'gyumri'
foreach ($stage in 'before','after') {
    $out = "$Scratch/$stage"
    if ($stage -eq 'before') {
        $package = $Before
        $url = $Old
        $label = 'Pinwing'
    } else {
        $package = $After
        $url = $New
        $label = 'Quillfire'
    }
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-QuillfireRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-QuillfireRun
    }
    $races = "$out-coalclay.json"
    if ($stage -eq 'before') {
        dotnet $bot --openings --suite coalclay $races "$out-paired.json" $package "$out-nav.json"
        Assert-QuillfireRun
        $races = "$out-paired.json"
    }
    dotnet $bot --coalclay-approaches $package $races "$out-approaches.json"
    Assert-QuillfireRun
    dotnet $bot --coalclay-turn $package "$out-turns.json"
    Assert-QuillfireRun
    dotnet $bot --coalclay-encounters $package "$out-rooms.json"
    Assert-QuillfireRun
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-QuillfireRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-QuillfireRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-QuillfireRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-QuillfireRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-QuillfireRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-QuillfireRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-QuillfireRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-QuillfireRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-QuillfireRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-QuillfireRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-QuillfireRun
    python -B -X utf8 game/qa/CoalclayEast/run.py $stage $package "$Scratch/native" $label
    Assert-QuillfireRun
    python -B -X utf8 game/qa/sunplume_checks.py gate $url "$Scratch/native/sealed/$stage" "$out-gate.json"
    Assert-QuillfireRun
    python -B -X utf8 game/qa/rekindle_tour_check.py $url "$out-story"
    Assert-QuillfireRun
    python -B -X utf8 game/qa/sunplume_checks.py fire $url "$out-fire"
    Assert-QuillfireRun
    python -B -X utf8 game/qa/sunplume_tour.py "$out-glaze" --url $url
    Assert-QuillfireRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world $world
    Assert-QuillfireRun
    python -B -X utf8 "$QA/quillfire_checks_deck.py" $url $Scratch $stage
    Assert-QuillfireRun
}
node "$QA/threadwell_checks_walk.mjs" $Before $After "$Scratch/progress.json"
Assert-QuillfireRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-QuillfireRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-QuillfireRun
dotnet $bot --moving-sight gyumri $Before $After "$Scratch/sight.json"
Assert-QuillfireRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-QuillfireRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-QuillfireRun
python -B -X utf8 "$QA/quillfire_checks.py" $Scratch $Before $After
Assert-QuillfireRun
