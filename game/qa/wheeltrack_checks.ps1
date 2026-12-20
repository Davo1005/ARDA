# From the repository root with Playwright available in PYTHONPATH.
param(
    [string]$Before = '.local-check/ferrule-rack',
    [string]$After = '.local-check/wheeltrack-run',
    [string]$Old = 'http://127.0.0.1:7052',
    [string]$New = 'http://127.0.0.1:7062',
    [string]$Scratch = '.local-check/wheeltrack-checks'
)
$QA = $PSScriptRoot
$ErrorActionPreference = 'Stop'
function Assert-WheeltrackRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-WheeltrackRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-WheeltrackRun
foreach ($stage in 'before','after') {
    $out = "$Scratch/$stage"
    if ($stage -eq 'before') {
        $package = $Before
        $url = $Old
    } else {
        $package = $After
        $url = $New
    }
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-WheeltrackRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-WheeltrackRun
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-WheeltrackRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-WheeltrackRun
    }
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-WheeltrackRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-WheeltrackRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-WheeltrackRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-WheeltrackRun
}
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-WheeltrackRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-WheeltrackRun
$run = 0
foreach ($stage in 'before','after','after','before') {
    $package = if ($stage -eq 'before') { $Before } else { $After }
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$Scratch/cost-$run.json"
    Assert-WheeltrackRun
    $run++
}
python -B -X utf8 "$QA/wheeltrack_checks.py" $Scratch $Before $After
Assert-WheeltrackRun
