# Run paired Spindle Quay checks from the repository root.
param(
    [string]$Before = '.local-check/northreed-eight',
    [string]$After = '.local-check/sailcloth-live',
    [string]$Old = 'http://127.0.0.1:7101',
    [string]$New = 'http://127.0.0.1:7240',
    [string]$Scratch = '.local-check/sailcloth-checks'
)
New-Item -Force -ItemType Directory $Scratch | Out-Null
$ErrorActionPreference='Stop'
function Assert-SailclothRun {
 if ($LASTEXITCODE -ne 0) { throw "Failed $LASTEXITCODE" }
}
$QA=$PSScriptRoot
$world='cape-town'
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
$bot="$Scratch/bot/BotNavigationChecks.dll"
$city="$Scratch/city/CityDistrictRoutes.dll"
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-SailclothRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-SailclothRun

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
    Assert-SailclothRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-SailclothRun
    }
    dotnet $bot --spindle-encounters $package "$out-rooms.json"
    Assert-SailclothRun
    dotnet $bot --spindle-return $package "$out-spindle.json"
    Assert-SailclothRun
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-SailclothRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-SailclothRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-SailclothRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-SailclothRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-SailclothRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-SailclothRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-SailclothRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-SailclothRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-SailclothRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-SailclothRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world cape-town --channel chrome --evidence "$out-walk"
    Assert-SailclothRun
    python -B -X utf8 game/qa/gullwing_tour_check.py $url "$out-hall"
    Assert-SailclothRun
    python -B -X utf8 game/qa/breakline_tour_check.py $url "$out-receiver"
    Assert-SailclothRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world $world
    Assert-SailclothRun
    python -B -X utf8 game/qa/tidemark_tour_check.py $url "$out-water"
    Assert-SailclothRun
}
node "$QA/threadwell_checks_walk.mjs" $Before $After "$Scratch/progress.json"
Assert-SailclothRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-SailclothRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-SailclothRun
dotnet $bot --moving-sight cape-town $Before $After "$Scratch/sight.json"
Assert-SailclothRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-SailclothRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-SailclothRun
python -B -X utf8 "$QA/sailcloth_checks.py" $Scratch $Before $After $New
Assert-SailclothRun
