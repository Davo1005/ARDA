# Run paired Frostwheel checks from the repository root.
param(
    [string]$Before = '.local-check/breakwater-live',
    [string]$After = '.local-check/icebound-live',
    [string]$Old = 'http://127.0.0.1:7256',
    [string]$New = 'http://127.0.0.1:7259',
    [string]$Scratch = '.local-check/icebound-checks'
)
New-Item -Force -ItemType Directory $Scratch | Out-Null
$ErrorActionPreference='Stop'
function Assert-IceboundRun {
 if ($LASTEXITCODE -ne 0) { throw "Failed $LASTEXITCODE" }
}
$QA=$PSScriptRoot
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
$bot="$Scratch/bot/BotNavigationChecks.dll"
$city="$Scratch/city/CityDistrictRoutes.dll"
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-IceboundRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-IceboundRun

foreach ($stage in 'before','after') {
    $out = "$Scratch/$stage"
    if ($stage -eq 'before') {
        $url = $Old
        $package = $Before
    } else {
        $url = $New
        $package = $After
    }
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-IceboundRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-IceboundRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-IceboundRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-IceboundRun
    dotnet build "$QA/tideguard_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/edge-obj-$stage" -o "$Scratch/edge-$stage" -v:q
    Assert-IceboundRun
    dotnet "$Scratch/edge-$stage/BotNavigationChecks.dll" $package "$out-edge.json"
    Assert-IceboundRun
    dotnet build "$QA/keelturn_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/sight-obj-$stage" -o "$Scratch/sight-$stage" -v:q
    Assert-IceboundRun
    dotnet "$Scratch/sight-$stage/BotNavigationChecks.dll" $package "$out-directions.json" "$Scratch/before-motion.json"
    Assert-IceboundRun
    dotnet build "$QA/icebound_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/observe-obj-$stage" -o "$Scratch/observe-$stage" -v:q
    Assert-IceboundRun
    dotnet "$Scratch/observe-$stage/BotNavigationChecks.dll" $package "$out-directions.json" "$out-observers.json"
    Assert-IceboundRun
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-IceboundRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-IceboundRun
    }
    dotnet $bot --frostwheel-encounters $package "$out-rooms.json"
    Assert-IceboundRun
    dotnet $bot --frostwheel-return $package "$out-frostwheel.json"
    Assert-IceboundRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-IceboundRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-IceboundRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-IceboundRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-IceboundRun
    python -B -X utf8 "$QA/detent_checks.py" capture $url "$out-views.json"
    Assert-IceboundRun
    python -B -X utf8 "$QA/bellflower_departures.py" $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-IceboundRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world montreal --channel chrome --evidence "$out-walk"
    Assert-IceboundRun
    python -B -X utf8 game/qa/spokeline_tour_check.py $url "$out-medics"
    Assert-IceboundRun
}
python -B -X utf8 game/qa/frostwheel_trail_check.py $Old $New "$Scratch/trail.json"
Assert-IceboundRun
node "$QA/threadwell_checks_walk.mjs" $Before $After "$Scratch/progress.json"
Assert-IceboundRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-IceboundRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-IceboundRun
python -B -X utf8 "$QA/frontline_static_check.py" $New $Old "$Scratch/static.json"
Assert-IceboundRun
python -B -X utf8 "$QA/frontline_lighting_check.py" $New --output "$Scratch/lighting.json"
Assert-IceboundRun
python -B -X utf8 "$QA/icebound_checks.py" $Scratch $Before $After $Old $New
Assert-IceboundRun
