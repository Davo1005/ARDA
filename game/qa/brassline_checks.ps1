# From the repository root with Playwright installed.
param(
    [string]$Before = '.local-check/claywing-live',
    [string]$After = '.local-check/brassline-live',
    [string]$Old = 'http://127.0.0.1:7101',
    [string]$New = 'http://127.0.0.1:7155',
    [string]$Scratch = '.local-check/brassline-checks'
)
$QA = $PSScriptRoot
$Native = "$Scratch/native"
$ErrorActionPreference = 'Stop'
function Assert-BrasslineRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-BrasslineRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-BrasslineRun
python -B -X utf8 "$QA/brassline_checks_platform.py" fixtures "$Scratch/pairs.json"
Assert-BrasslineRun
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
    Assert-BrasslineRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-BrasslineRun
    }
    dotnet build "$QA/claywing_checks.csproj" -p:Publication="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/room-obj-$stage" -o "$Scratch/room-$stage" -v:q
    Assert-BrasslineRun
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/room-$stage/" -Force
    dotnet "$Scratch/room-$stage/BotNavigationChecks.dll" $package "$Scratch/pairs.json" "$out-damage.json"
    Assert-BrasslineRun
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-BrasslineRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-BrasslineRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-BrasslineRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-BrasslineRun
    $label = if ($stage -eq 'before') { 'Claywing' } else { 'Brassline' }
    $bin="$Native/bin-$stage"
    New-Item -ItemType Directory -Force -Path "$Native/sealed" | Out-Null
    dotnet build "$QA/RosevaultArrivals/Rosevault.csproj" -c Release --artifacts-path "$Native/compiler-$stage" -o $bin -p:GameDir="$(Resolve-Path $package)" -v:q
    Assert-BrasslineRun
    dotnet "$bin/BotNavigationChecks.dll" $package "$Native/sealed/$stage" $label
    Assert-BrasslineRun
    dotnet $bot --rosevault-encounters $package "$out-rooms.json"
    Assert-BrasslineRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-BrasslineRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-BrasslineRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-BrasslineRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-BrasslineRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-BrasslineRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-BrasslineRun
    python -B -X utf8 "$QA/brassline_checks_platform.py" $url "$out-platform.json"
    Assert-BrasslineRun
    python -B -X utf8 game/qa/claywing_checks_local.py $url "$out-local.json" "$Native/sealed" $stage
    Assert-BrasslineRun
    python -B -X utf8 game/qa/claywing_checks_edges.py $url "$out"
    Assert-BrasslineRun
}
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-BrasslineRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-BrasslineRun
dotnet $bot --moving-sight yerevan $Before $After "$Scratch/sight.json"
Assert-BrasslineRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-BrasslineRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-BrasslineRun
python -B -X utf8 "$QA/brassline_checks_contact.py" $Scratch $Old $New
Assert-BrasslineRun
python -B -X utf8 "$QA/brassline_checks.py" $Scratch $Before $After
Assert-BrasslineRun
