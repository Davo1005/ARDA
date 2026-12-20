# From the repository root with Playwright installed.
param(
    [string]$Before = '.local-check/wickflash-live',
    [string]$After = '.local-check/nightferry-live',
    [string]$Old = 'http://127.0.0.1:7101',
    [string]$New = 'http://127.0.0.1:7198',
    [string]$Scratch = '.local-check/nightferry-checks'
)
$QA = $PSScriptRoot
$world = 'salt-archive'
$ErrorActionPreference = 'Stop'
function Assert-NightferryRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-NightferryRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-NightferryRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Wickflash' }
    else { $package = $After; $url = $New; $label = 'Nightferry' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-NightferryRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-NightferryRun
    }
    dotnet $bot --salt-encounters $package "$out-rooms.json"
    Assert-NightferryRun
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-NightferryRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-NightferryRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-NightferryRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-NightferryRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-NightferryRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-NightferryRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-NightferryRun
    python -B -X utf8 game/qa/ParallaxArrivals/run.py $stage $package "$Scratch/native" $label --world salt
    Assert-NightferryRun
    python -B -X utf8 "$QA/nightferry_checks_masks.py" $url "$Scratch/native/sealed" $stage "$out-masks.json"
    Assert-NightferryRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-NightferryRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-NightferryRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-NightferryRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-NightferryRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world yerevan --channel chrome --evidence "$out-rose"
    Assert-NightferryRun
    python -B -X utf8 game/qa/drawell_survey.py "$out-survey" --url $url
    Assert-NightferryRun
    python -B -X utf8 game/qa/brinefold_tour_check.py $url "$out-tour"
    Assert-NightferryRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world $world
    Assert-NightferryRun
}
node "$QA/threadwell_checks_walk.mjs" $Before $After "$Scratch/progress.json"
Assert-NightferryRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-NightferryRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-NightferryRun
dotnet $bot --moving-sight salt-archive $Before $After "$Scratch/sight.json"
Assert-NightferryRun
dotnet $bot --salt-room-damage $Before $After "$Scratch/damage.json"
Assert-NightferryRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-NightferryRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-NightferryRun
python -B -X utf8 "$QA/nightferry_checks.py" $Scratch "$Scratch/native/sealed" $Before $After
Assert-NightferryRun
