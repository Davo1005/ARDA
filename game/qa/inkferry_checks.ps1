# From the repository root with Playwright available in PYTHONPATH.
param(
    [string]$Before = '.local-check/kilnmark-run',
    [string]$After = '.local-check/inkferry-live',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:7122',
    [string]$Scratch = '.local-check/inkferry-checks'
)
$QA = $PSScriptRoot
$Native = "$Scratch/native"
$ErrorActionPreference = 'Stop'
function Assert-InkferryRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-InkferryRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-InkferryRun
python -B -X utf8 "$QA/inkferry_checks_local.py" fixtures "$Scratch/pairs.json"
Assert-InkferryRun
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
    Assert-InkferryRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-InkferryRun
    }
    dotnet build "$QA/inkferry_checks.csproj" -p:Publication="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/room-obj-$stage" -o "$Scratch/room-$stage" -v:q
    Assert-InkferryRun
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/room-$stage/" -Force
    dotnet "$Scratch/room-$stage/BotNavigationChecks.dll" $package "$Scratch/pairs.json" "$out-damage.json"
    Assert-InkferryRun
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-InkferryRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-InkferryRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-InkferryRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-InkferryRun
    $label = if ($stage -eq 'before') { 'Kilnmark' } else { 'Inkferry' }
    python -B -X utf8 game/qa/ParallaxArrivals/run.py $stage $package $Native $label --world rime
    Assert-InkferryRun
    dotnet $bot --rime-encounters $package "$out-encounters.json"
    Assert-InkferryRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-InkferryRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-InkferryRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-InkferryRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-InkferryRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-InkferryRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-InkferryRun
    python -B -X utf8 game/qa/inkferry_checks_local.py $url "$out-local.json" "$Native/sealed" $stage
    Assert-InkferryRun
}
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-InkferryRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-InkferryRun
dotnet $bot --moving-sight stockholm $Before $After "$Scratch/sight.json"
Assert-InkferryRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-InkferryRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-InkferryRun
python -B -X utf8 "$QA/inkferry_checks_colour.py" $Old $New $Scratch
Assert-InkferryRun
python -B -X utf8 "$QA/inkferry_checks.py" $Scratch $Before $After
Assert-InkferryRun
