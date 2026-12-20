# From the repository root with Playwright installed.
param(
    [string]$Before = '.local-check/nightferry-live',
    [string]$After = '.local-check/leafpress-live',
    [string]$Old = 'http://127.0.0.1:7101',
    [string]$New = 'http://127.0.0.1:7199',
    [string]$Scratch = '.local-check/leafpress-qa'
)
$QA = $PSScriptRoot
$world = 'yerevan'
$Native = "$Scratch/native"
$ErrorActionPreference = 'Stop'
function Assert-LeafpressRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-LeafpressRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-LeafpressRun
python -B -X utf8 "$QA/brassline_checks_platform.py" fixtures "$Scratch/pairs.json"
Assert-LeafpressRun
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
    Assert-LeafpressRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-LeafpressRun
    }
    dotnet $bot --rosevault-encounters $package "$out-rooms.json"
    Assert-LeafpressRun
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-LeafpressRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-LeafpressRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-LeafpressRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-LeafpressRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-LeafpressRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-LeafpressRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-LeafpressRun
    dotnet build "$QA/claywing_checks.csproj" -p:Publication="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/room-obj-$stage" -o "$Scratch/room-$stage" -v:q
    Assert-LeafpressRun
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/room-$stage/" -Force
    dotnet "$Scratch/room-$stage/BotNavigationChecks.dll" $package "$Scratch/pairs.json" "$out-damage.json"
    Assert-LeafpressRun
    $label = if ($stage -eq 'before') { 'Nightferry' } else { 'Leafpress' }
    $bin="$Native/bin-$stage"
    New-Item -ItemType Directory -Force -Path "$Native/sealed" | Out-Null
    dotnet build "$QA/RosevaultArrivals/Rosevault.csproj" -c Release --artifacts-path "$Native/compiler-$stage" -o $bin -p:GameDir="$(Resolve-Path $package)" -v:q
    Assert-LeafpressRun
    dotnet "$bin/BotNavigationChecks.dll" $package "$Native/sealed/$stage" $label
    Assert-LeafpressRun
    python -B -X utf8 game/qa/claywing_checks_local.py $url "$out-local.json" "$Native/sealed" $stage
    Assert-LeafpressRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-LeafpressRun
    python -B -X utf8 game/qa/detent_checks.py capture $url "$out-views.json"
    Assert-LeafpressRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-LeafpressRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-LeafpressRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world salt-archive --channel chrome --evidence "$out-salt"
    Assert-LeafpressRun
    python -B -X utf8 game/qa/pinion_tour.py "$out-pinion" --url $url
    Assert-LeafpressRun
    python -B -X utf8 game/qa/waymark_tour_check.py $url "$out-waymark"
    Assert-LeafpressRun
    python -B -X utf8 "$QA/brassline_checks_platform.py" $url "$out-platform.json"
    Assert-LeafpressRun
    python -B -X utf8 "$QA/ParallaxArrivals/run.py" $stage $package "$Scratch/salt" $label --world salt
    Assert-LeafpressRun
    python -B -X utf8 "$QA/nightferry_checks_masks.py" $url "$Scratch/salt/sealed" $stage "$out-masks.json" 2
    Assert-LeafpressRun
    python -B -X utf8 "$QA/larkstamp_checks_edges.py" $url "$out"
    Assert-LeafpressRun
}
node "$QA/threadwell_checks_walk.mjs" $Before $After "$Scratch/progress.json"
Assert-LeafpressRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-LeafpressRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-LeafpressRun
dotnet $bot --moving-sight yerevan $Before $After "$Scratch/sight.json"
Assert-LeafpressRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-LeafpressRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-LeafpressRun
dotnet $bot --salt-room-damage $Before $After "$Scratch/salt-damage.json"
Assert-LeafpressRun
dotnet $bot --moving-sight salt-archive $Before $After "$Scratch/salt-sight.json"
Assert-LeafpressRun
python -B -X utf8 "$QA/leafpress_checks.py" $Scratch $Before $After
Assert-LeafpressRun
