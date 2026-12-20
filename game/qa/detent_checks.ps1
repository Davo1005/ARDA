# From the repository root with both isolated builds served as in checks/README.md.
[CmdletBinding()]
param(
    [string]$Before = '.local-check/pinion-clock',
    [string]$After = '.local-check/detent-still',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:6972',
    [string]$Scratch = '.local-check/detent-checks',
    [string]$Output = '.local-check/detent-checks/verified'
)
$ErrorActionPreference = 'Stop'
function Assert-DetentRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$world = 'yerevan'
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-DetentRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-DetentRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old }
    else { $package = $After; $url = $New }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-DetentRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-DetentRun
    }
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-DetentRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-DetentRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-DetentRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-DetentRun
    $atlas = if ($stage -eq 'before') {'pinion'} else {'detent'}
    python -B -X utf8 game/qa/glint_atlas_check.py $url "game/verification/arda-worlds/$atlas/atlas.json" "$out-atlas"
    Assert-DetentRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-DetentRun
    python -B -X utf8 game/qa/pinion_tour.py "$out-bird" --url $url
    Assert-DetentRun
    python -B -X utf8 game/qa/pinion_regression_lane.py $url "$out-lane.json"
    Assert-DetentRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-DetentRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-DetentRun
}
dotnet $bot --moving-sight $world $Before $After "$Scratch/sight.json"
Assert-DetentRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-DetentRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-DetentRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-DetentRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-DetentRun
python -B -X utf8 game/qa/detent_checks.py verify $Scratch $Before $After $Output
Assert-DetentRun
