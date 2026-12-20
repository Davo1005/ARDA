# Replay Cerulean Lift against two published games, from the repository root.
param(
    [string]$Before = '.local-check/quillfire-live',
    [string]$After = '.local-check/fanlight-atlas-live',
    [string]$Old = 'http://127.0.0.1:7101',
    [string]$New = 'http://127.0.0.1:7201',
    [string]$Scratch = '.local-check/fanlight-qa'
)
New-Item -Force -ItemType Directory $Scratch | Out-Null
$ErrorActionPreference='Stop'
function Assert-FanlightRun {
 if ($LASTEXITCODE -ne 0) { throw "Failed $LASTEXITCODE" }
}
$QA=$PSScriptRoot
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
$bot="$Scratch/bot/BotNavigationChecks.dll"
$city="$Scratch/city/CityDistrictRoutes.dll"
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-FanlightRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-FanlightRun

foreach ($stage in 'before','after') {
    $out = "$Scratch/$stage"
    if ($stage -eq 'before') {
        $url = $Old
        $package = $Before
    } else {
        $url = $New
        $package = $After
    }
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-FanlightRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-FanlightRun
    }
    dotnet $bot --cerulean-encounters $package "$out-rooms.json"
    Assert-FanlightRun
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-FanlightRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-FanlightRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-FanlightRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-FanlightRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-FanlightRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-FanlightRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-FanlightRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-FanlightRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-FanlightRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-FanlightRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world lisbon --channel chrome --evidence "$out-walk"
    Assert-FanlightRun
    python -B -X utf8 game/qa/wickglass_tour_check.py $url "$out-light"
    Assert-FanlightRun
    python -B -X utf8 game/qa/handline_tour_check.py $url "$out-lift"
    Assert-FanlightRun
    python -B -X utf8 game/qa/lisbon_wayfinding_check.py $url "$out-way" --channel chrome
    Assert-FanlightRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world lisbon
    Assert-FanlightRun
}
node "$QA/threadwell_checks_walk.mjs" $Before $After "$Scratch/progress.json"
Assert-FanlightRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-FanlightRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-FanlightRun
dotnet $bot --moving-sight lisbon $Before $After "$Scratch/sight.json"
Assert-FanlightRun
dotnet $bot --cerulean-room-damage $Before $After "$Scratch/damage.json"
Assert-FanlightRun
python -B -X utf8 game/qa/cerulean_stairs_check.py $Old $New "$Scratch/stairs.json"
Assert-FanlightRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-FanlightRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-FanlightRun
python -B -X utf8 "$QA/fanlight_checks.py" $Scratch $Before $After $New
Assert-FanlightRun
