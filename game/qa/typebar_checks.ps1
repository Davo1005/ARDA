# Run paired Ink Junction checks from the repository root.
param(
    [string]$Before = '.local-check/drydock-final-live',
    [string]$After = '.local-check/typebar-live',
    [string]$Old = 'http://127.0.0.1:7256',
    [string]$New = 'http://127.0.0.1:7259',
    [string]$Scratch = '.local-check/typebar-checks'
)
New-Item -Force -ItemType Directory $Scratch | Out-Null
$ErrorActionPreference='Stop'
function Assert-TypebarRun {
 if ($LASTEXITCODE -ne 0) { throw "Failed $LASTEXITCODE" }
}
$QA=$PSScriptRoot
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
$bot="$Scratch/bot/BotNavigationChecks.dll"
$city="$Scratch/city/CityDistrictRoutes.dll"
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-TypebarRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-TypebarRun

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
    Assert-TypebarRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-TypebarRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-TypebarRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-TypebarRun
    dotnet build "$QA/tideguard_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/edge-obj-$stage" -o "$Scratch/edge-$stage" -v:q
    Assert-TypebarRun
    dotnet "$Scratch/edge-$stage/BotNavigationChecks.dll" $package "$out-edge.json"
    Assert-TypebarRun
    dotnet build "$QA/keelturn_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/sight-obj-$stage" -o "$Scratch/sight-$stage" -v:q
    Assert-TypebarRun
    dotnet "$Scratch/sight-$stage/BotNavigationChecks.dll" $package "$out-directions.json" "$Scratch/before-motion.json"
    Assert-TypebarRun
    dotnet build "$QA/typebar_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/observe-obj-$stage" -o "$Scratch/observe-$stage" -v:q
    Assert-TypebarRun
    dotnet "$Scratch/observe-$stage/BotNavigationChecks.dll" $package "$out-directions.json" "$out-observers.json"
    Assert-TypebarRun
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-TypebarRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-TypebarRun
    }
    dotnet $bot --spindle-encounters $package "$out-rooms.json"
    Assert-TypebarRun
    dotnet $bot --spindle-return $package "$out-spindle.json"
    Assert-TypebarRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-TypebarRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-TypebarRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-TypebarRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-TypebarRun
    python -B -X utf8 "$QA/detent_checks.py" capture $url "$out-views.json"
    Assert-TypebarRun
    python -B -X utf8 "$QA/bellflower_departures.py" $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-TypebarRun
    dotnet $bot --ink-encounters $package "$out-ink-rooms.json"
    Assert-TypebarRun
    if ($stage -eq 'before') {
        python -B -X utf8 "$QA/InkArrivals/run.py" before $package "$Scratch/ink" Drydock
        Assert-TypebarRun
    } else {
        # Typebar's two new path lengths differ from the Lampline archive.
        # Capture the original data, then verify against both builds below.
        $inkRoot = (Resolve-Path "$Scratch/ink").Path
        $inkPackage = (Resolve-Path $package).Path
        dotnet build "$QA/InkArrivals/Ink.csproj" -p:GameDir="$inkPackage" -c Release --artifacts-path "$inkRoot/compiler-after" -o "$inkRoot/bin-after" -v:q
        Assert-TypebarRun
        dotnet "$inkRoot/bin-after/BotNavigationChecks.dll" $inkPackage "$inkRoot/sealed/after" Typebar
        Assert-TypebarRun
    }
    python -B -X utf8 "$QA/typebar_checks.py" --stress $out $package
    Assert-TypebarRun
    python -B -X utf8 "$QA/station_walk_check.py" $url --world melbourne --channel chrome --evidence "$out-walk"
    Assert-TypebarRun
    python -B -X utf8 "$QA/ferry_banks_check.py" $url "$out-panels" --world melbourne
    Assert-TypebarRun
    python -B -X utf8 "$QA/register_tour_check.py" $url "$out-register"
    Assert-TypebarRun
    python -B -X utf8 "$QA/imprint_tour.py" "$out-imprint" --url $url
    Assert-TypebarRun
    python -B -X utf8 "$QA/drydock_smoke.py" $url
    Assert-TypebarRun
}
dotnet $bot --moving-sight melbourne $Before $After "$Scratch/ink-sight.json"
Assert-TypebarRun
dotnet $bot --ink-room-damage $Before $After "$Scratch/ink-damage.json"
Assert-TypebarRun
python -B -X utf8 game/qa/ink_sight_check.py $Old $New "$Scratch/ink-damage.json" "$Scratch/ink-samples.json"
Assert-TypebarRun
node "$QA/threadwell_checks_walk.mjs" $Before $After "$Scratch/progress.json"
Assert-TypebarRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-TypebarRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-TypebarRun
python -B -X utf8 "$QA/frontline_static_check.py" $New $Old "$Scratch/static.json"
Assert-TypebarRun
python -B -X utf8 "$QA/frontline_lighting_check.py" $New --output "$Scratch/lighting.json"
Assert-TypebarRun
python -B -X utf8 "$QA/typebar_checks.py" $Scratch $Before $After $Old $New
Assert-TypebarRun
