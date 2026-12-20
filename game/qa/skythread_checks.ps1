# From the repository root with Playwright installed.
param(
    [string]$Before = '.local-check/reedtip-brass-live',
    [string]$After = '.local-check/skythread-sky-live',
    [string]$Old = 'http://127.0.0.1:7101',
    [string]$New = 'http://127.0.0.1:7201',
    [string]$Scratch = '.local-check/skythread-qa'
)
$QA = $PSScriptRoot
$world = 'yerevan'
$Native = "$Scratch/native"
$ErrorActionPreference = 'Stop'
function Assert-SkythreadRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-SkythreadRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-SkythreadRun
python -B -X utf8 "$QA/brassline_checks_platform.py" fixtures "$Scratch/pairs.json"
Assert-SkythreadRun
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
    Assert-SkythreadRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-SkythreadRun
    }
    dotnet $bot --rosevault-encounters $package "$out-rooms.json"
    Assert-SkythreadRun
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-SkythreadRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-SkythreadRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-SkythreadRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-SkythreadRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-SkythreadRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-SkythreadRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-SkythreadRun
    dotnet build "$QA/claywing_checks.csproj" -p:Publication="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/room-obj-$stage" -o "$Scratch/room-$stage" -v:q
    Assert-SkythreadRun
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/room-$stage/" -Force
    dotnet "$Scratch/room-$stage/BotNavigationChecks.dll" $package "$Scratch/pairs.json" "$out-damage.json"
    Assert-SkythreadRun
    $label = if ($stage -eq 'before') { 'Reedtip' } else { 'Skythread' }
    $bin="$Native/bin-$stage"
    New-Item -ItemType Directory -Force -Path "$Native/sealed" | Out-Null
    dotnet build "$QA/RosevaultArrivals/Rosevault.csproj" -c Release --artifacts-path "$Native/compiler-$stage" -o $bin -p:GameDir="$(Resolve-Path $package)" -v:q
    Assert-SkythreadRun
    dotnet "$bin/BotNavigationChecks.dll" $package "$Native/sealed/$stage" $label
    Assert-SkythreadRun
    python -B -X utf8 game/qa/claywing_checks_local.py $url "$out-local.json" "$Native/sealed" $stage
    Assert-SkythreadRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-SkythreadRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-SkythreadRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-SkythreadRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-SkythreadRun
    python -B -X utf8 "$QA/skythread_checks_sky.py" $url "$out-sky.json"
    Assert-SkythreadRun
    python -B -X utf8 game/qa/pinion_tour.py "$out-pinion" --url $url
    Assert-SkythreadRun
    python -B -X utf8 game/qa/waymark_tour_check.py $url "$out-waymark"
    Assert-SkythreadRun
    python -B -X utf8 "$QA/brassline_checks_platform.py" $url "$out-platform.json"
    Assert-SkythreadRun
    python -B -X utf8 "$QA/larkstamp_checks_edges.py" $url "$out"
    Assert-SkythreadRun
}
node "$QA/threadwell_checks_walk.mjs" $Before $After "$Scratch/progress.json"
Assert-SkythreadRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-SkythreadRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-SkythreadRun
dotnet $bot --moving-sight yerevan $Before $After "$Scratch/sight.json"
Assert-SkythreadRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-SkythreadRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-SkythreadRun
python -B -X utf8 "$QA/skythread_checks.py" $Scratch $Before $After
Assert-SkythreadRun
