# From the repository root with Playwright installed.
param(
    [string]$Before = '.local-check/larkstamp-live',
    [string]$After = '.local-check/wickflash-live',
    [string]$Old = 'http://127.0.0.1:7101',
    [string]$New = 'http://127.0.0.1:7197',
    [string]$Scratch = '.local-check/wickflash-checks'
)
$QA = $PSScriptRoot
$world = 'salt-archive'
$ErrorActionPreference = 'Stop'
function Assert-WickflashRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-WickflashRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-WickflashRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Larkstamp' }
    else { $package = $After; $url = $New; $label = 'Wickflash' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-WickflashRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-WickflashRun
    }
    dotnet $bot --salt-encounters $package "$out-rooms.json"
    Assert-WickflashRun
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-WickflashRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-WickflashRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-WickflashRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-WickflashRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-WickflashRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-WickflashRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-WickflashRun
    python -B -X utf8 game/qa/ParallaxArrivals/run.py $stage $package "$Scratch/native" $label --world salt
    Assert-WickflashRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-WickflashRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-WickflashRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-WickflashRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-WickflashRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world yerevan --channel chrome --evidence "$out-rose"
    Assert-WickflashRun
    python -B -X utf8 game/qa/drawell_survey.py "$out-survey" --url $url
    Assert-WickflashRun
    python -B -X utf8 game/qa/brinefold_tour_check.py $url "$out-tour"
    Assert-WickflashRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world $world
    Assert-WickflashRun
}
node "$QA/threadwell_checks_walk.mjs" $Before $After "$Scratch/progress.json"
Assert-WickflashRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-WickflashRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-WickflashRun
dotnet $bot --moving-sight salt-archive $Before $After "$Scratch/sight.json"
Assert-WickflashRun
dotnet $bot --salt-room-damage $Before $After "$Scratch/damage.json"
Assert-WickflashRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-WickflashRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-WickflashRun
python -B -X utf8 "$QA/wickflash_checks.py" $Scratch "$Scratch/native/sealed" $Before $After
Assert-WickflashRun
