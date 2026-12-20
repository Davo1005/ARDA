# Run paired Frostwheel checks from the repository root.
param(
    [string]$Before = '.local-check/typebar-live',
    [string]$After = '.local-check/freewheel-live',
    [string]$Old = 'http://127.0.0.1:7256',
    [string]$New = 'http://127.0.0.1:7259',
    [string]$Scratch = '.local-check/freewheel-checks'
)
New-Item -Force -ItemType Directory $Scratch | Out-Null
$ErrorActionPreference='Stop'
function Assert-FreewheelRun {
 if ($LASTEXITCODE -ne 0) { throw "Failed $LASTEXITCODE" }
}
$QA=$PSScriptRoot
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
$bot="$Scratch/bot/BotNavigationChecks.dll"
$city="$Scratch/city/CityDistrictRoutes.dll"
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-FreewheelRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-FreewheelRun

foreach ($stage in 'before','after') {
    $out = "$Scratch/$stage"
    if ($stage -eq 'before') {
        $url = $Old
        $package = $Before
    } else {
        $url = $New
        $package = $After
    }
    dotnet build "$QA/wheeltrack_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/trace-obj-$stage" -o "$Scratch/trace-$stage" -v:q
    Assert-FreewheelRun
    dotnet "$Scratch/trace-$stage/BotNavigationChecks.dll" $package "$out-motion.json"
    Assert-FreewheelRun
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    Assert-FreewheelRun
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    Assert-FreewheelRun
    dotnet build "$QA/tideguard_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/edge-obj-$stage" -o "$Scratch/edge-$stage" -v:q
    Assert-FreewheelRun
    dotnet "$Scratch/edge-$stage/BotNavigationChecks.dll" $package "$out-edge.json"
    Assert-FreewheelRun
    dotnet build "$QA/keelturn_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/sight-obj-$stage" -o "$Scratch/sight-$stage" -v:q
    Assert-FreewheelRun
    python -B -c "import json,pathlib;root=pathlib.Path('game/verification/arda-worlds');v=[c['before'] for name in ('icebound','typebar') for c in json.loads((root/name/'checks/regression.json').read_bytes())['changedVisits']];assert len(v)==27;pathlib.Path('$out-anchors.json').write_text(json.dumps(dict(visits=v)),encoding='utf-8')"
    Assert-FreewheelRun
    dotnet "$Scratch/sight-$stage/BotNavigationChecks.dll" $package "$out-directions.json" "$out-anchors.json"
    Assert-FreewheelRun
    foreach($area in 'typebar','icebound'){
        dotnet build "$QA/${area}_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/$area-obj-$stage" -o "$Scratch/$area-$stage" -v:q
        Assert-FreewheelRun
        dotnet "$Scratch/$area-$stage/BotNavigationChecks.dll" $package "$out-directions.json" "$out-$area-obs.json"
        Assert-FreewheelRun
    }
    python -B -X utf8 "$QA/freewheel_checks.py" --stress $out $package
    Assert-FreewheelRun
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-FreewheelRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-FreewheelRun
    }
    dotnet $bot --frostwheel-encounters $package "$out-rooms.json"
    Assert-FreewheelRun
    dotnet $bot --frostwheel-return $package "$out-frostwheel.json"
    Assert-FreewheelRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-FreewheelRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-FreewheelRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-FreewheelRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-FreewheelRun
    python -B -X utf8 "$QA/detent_checks.py" capture $url "$out-views.json"
    Assert-FreewheelRun
    python -B -X utf8 "$QA/bellflower_departures.py" $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-FreewheelRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world montreal --channel chrome --evidence "$out-walk"
    Assert-FreewheelRun
    python -B -X utf8 game/qa/spokeline_tour_check.py $url "$out-medics"
    Assert-FreewheelRun
}
python -B -X utf8 game/qa/frostwheel_trail_check.py $Old $New "$Scratch/trail.json"
Assert-FreewheelRun
node "$QA/threadwell_checks_walk.mjs" $Before $After "$Scratch/progress.json"
Assert-FreewheelRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-FreewheelRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-FreewheelRun
python -B -X utf8 "$QA/frontline_static_check.py" $New $Old "$Scratch/static.json"
Assert-FreewheelRun
python -B -X utf8 "$QA/frontline_lighting_check.py" $New --output "$Scratch/lighting.json"
Assert-FreewheelRun
python -B -X utf8 "$QA/freewheel_checks.py" $Scratch $Before $After $Old $New
Assert-FreewheelRun
