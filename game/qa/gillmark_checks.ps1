# From the repository root with Playwright installed.
param(
    [string]$Before = '.local-check/skythread-sky-live',
    [string]$After = '.local-check/gillmark-key-live',
    [string]$Old = 'http://127.0.0.1:7101',
    [string]$New = 'http://127.0.0.1:7211',
    [string]$Scratch = '.local-check/gillmark-qa'
)
$QA = $PSScriptRoot
$Native = "$Scratch/native"
$ErrorActionPreference = 'Stop'
function Assert-GillmarkRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-GillmarkRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-GillmarkRun
python -B -X utf8 "$QA/goldfold_checks_local.py" fixtures "$Scratch/pairs.json"
Assert-GillmarkRun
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
    Assert-GillmarkRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-GillmarkRun
    }
    dotnet build "$QA/goldfold_checks.csproj" -p:Publication="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/room-obj-$stage" -o "$Scratch/room-$stage" -v:q
    Assert-GillmarkRun
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/room-$stage/" -Force
    dotnet "$Scratch/room-$stage/BotNavigationChecks.dll" $package "$Scratch/pairs.json" "$out-damage.json"
    Assert-GillmarkRun
    python -B -X utf8 "$QA/shutterfin_checks_side.py" fixtures "$Scratch/sides.json"
    Assert-GillmarkRun
    dotnet "$Scratch/room-$stage/BotNavigationChecks.dll" $package "$Scratch/sides.json" "$out-shots.json"
    Assert-GillmarkRun
    python -B -X utf8 "$QA/inkflight_checks_workshop.py" fixtures "$Scratch/workshop.json"
    Assert-GillmarkRun
    dotnet "$Scratch/room-$stage/BotNavigationChecks.dll" $package "$Scratch/workshop.json" "$out-print.json"
    Assert-GillmarkRun
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-GillmarkRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-GillmarkRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-GillmarkRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-GillmarkRun
    $label = if ($stage -eq 'before') { 'Skythread' } else { 'Gillmark' }
    $bin = "$Native/bin-$stage"
    $stem = "$Native/sealed/$stage"
    $roomName = if ($stage -eq 'before') { 'before-coil-rooms' } else { 'coil-rooms' }
    New-Item -ItemType Directory -Force -Path "$Native/sealed" | Out-Null
    dotnet build "$QA/ParallaxArrivals/Parallax.csproj" -c Release --artifacts-path "$Native/compiler-$stage" -o $bin -p:GameDir="$(Resolve-Path $package)" -v:q
    Assert-GillmarkRun
    dotnet "$bin/BotNavigationChecks.dll" $package $stem $label coil --north
    Assert-GillmarkRun
    dotnet "$bin/BotNavigationChecks.dll" --coil-walk $package "$stem-coil-walk.json"
    Assert-GillmarkRun
    dotnet "$bin/BotNavigationChecks.dll" --coil-couriers $package "$stem-coil" $label
    Assert-GillmarkRun
    dotnet $bot --coil-sight $package "$out-shelter.json"
    Assert-GillmarkRun
    dotnet $bot --coil-encounters $package "$Native/sealed/$roomName.json"
    Assert-GillmarkRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-GillmarkRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-GillmarkRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-GillmarkRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-GillmarkRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-GillmarkRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-GillmarkRun
    python -B -X utf8 game/qa/goldfold_checks_local.py $url "$out-local.json" "$Native/sealed" $stage
    Assert-GillmarkRun
    python -B -X utf8 "$QA/shutterfin_checks_side.py" $url "$out-side.json" "$Native/sealed" $stage
    Assert-GillmarkRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world tokyo --channel chrome --evidence "$out-walk"
    Assert-GillmarkRun
    python -B -X utf8 "$QA/inkflight_checks_workshop.py" $url "$out-workshop.json" "$Native/sealed" $stage
    Assert-GillmarkRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world tokyo
    Assert-GillmarkRun
    python -B -X utf8 "$QA/waxwing_tour_check.py" $url "$out-mail"
    Assert-GillmarkRun
    python -B -X utf8 "$QA/pinwing_checks_rays.py" $url "$out-rays.json"
    Assert-GillmarkRun
}
python -B -X utf8 "$QA/shutterfin_checks_aim.py" $Scratch $Old $New
Assert-GillmarkRun
node "$QA/threadwell_checks_walk.mjs" $Before $After "$Scratch/progress.json"
Assert-GillmarkRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-GillmarkRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-GillmarkRun
dotnet $bot --moving-sight tokyo $Before $After "$Scratch/sight.json"
Assert-GillmarkRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-GillmarkRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-GillmarkRun
python -B -X utf8 "$QA/gillmark_checks.py" $Scratch $Before $After
Assert-GillmarkRun
