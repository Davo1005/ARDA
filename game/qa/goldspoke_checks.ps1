# From the repository root with both isolated builds served as in checks/README.md.
[CmdletBinding()]
param(
    [string]$Before = '.local-check/punchmark-print',
    [string]$After = '.local-check/goldspoke-loft',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:7032',
    [string]$Scratch = '.local-check/goldspoke-checks',
    [string]$Native = '.local-check/goldspoke-checks/native',
    [string]$Output = '.local-check/goldspoke-checks/verified'
)
$ErrorActionPreference = 'Stop'
function Assert-GoldspokeRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-GoldspokeRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-GoldspokeRun
python -B -X utf8 game/qa/goldspoke_checks_masks.py fixtures "$Scratch/pairs.json"
Assert-GoldspokeRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Punchmark' }
    else { $package = $After; $url = $New; $label = 'Goldspoke' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-GoldspokeRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-GoldspokeRun
    }
    dotnet build game/qa/goldspoke_checks_room/Goldspoke.csproj -c Release -p:Publication="$(Resolve-Path $package)" --artifacts-path "$Scratch/room-obj-$stage" -o "$Scratch/rooms-$stage" -v:q
    Assert-GoldspokeRun
    dotnet "$Scratch/rooms-$stage/BotNavigationChecks.dll" $package "$Scratch/pairs.json" "$out-damage.json"
    Assert-GoldspokeRun
    node game/qa/goldspoke_checks_edges.mjs $package "$Scratch/pairs.json" "$out-damage.json" "$out-edges.json"
    Assert-GoldspokeRun
    python -B -X utf8 game/qa/ParallaxArrivals/run.py $stage $package $Native $label --world frostwheel
    Assert-GoldspokeRun
    python -B -X utf8 game/qa/goldspoke_checks_masks.py $url $Scratch "$Native/sealed" $stage
    Assert-GoldspokeRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-GoldspokeRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-GoldspokeRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-GoldspokeRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-GoldspokeRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-GoldspokeRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-GoldspokeRun
}
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-GoldspokeRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-GoldspokeRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-GoldspokeRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-GoldspokeRun
dotnet $bot --moving-sight gyumri $Before $After "$Scratch/sight.json"
Assert-GoldspokeRun
dotnet $bot --moving-sight montreal $Before $After "$Scratch/frost-sight.json"
Assert-GoldspokeRun
python -B -X utf8 game/qa/goldspoke_checks_crossfire.py $Old $New $Scratch
Assert-GoldspokeRun
python -B -X utf8 game/qa/goldspoke_checks.py $Scratch $Before $After $Output
Assert-GoldspokeRun
