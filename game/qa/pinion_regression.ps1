# From the repository root with both isolated builds served as in checks/README.md.
[CmdletBinding()]
param(
    [string]$Before = '.local-check/homewake-quay',
    [string]$After = '.local-check/pinion-clock',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:6962',
    [string]$Scratch = '.local-check/pinion-regression',
    [string]$Output = '.local-check/pinion-regression/verified'
)
$ErrorActionPreference = 'Stop'
function Assert-PinionRun {
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
$world = 'yerevan'
$suites = 'openings','exposed-approaches','sightlines','relay','signal','dispatch','coalclay','saffron','canopy','folio'
$city = "$Scratch/city/CityDistrictRoutes.dll"
$bot = "$Scratch/bot/BotNavigationChecks.dll"
$routes = 'game/work/full-game/checks/CityDistrictRoutes'
dotnet build $routes -c Release --artifacts-path "$Scratch/city-obj" -o "$Scratch/city" -v:q
Assert-PinionRun
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$Scratch/obj" -o "$Scratch/bot" -v:q
Assert-PinionRun
foreach ($stage in 'before','after') {
    if ($stage -eq 'before') { $package = $Before; $url = $Old; $label = 'Homewake' }
    else { $package = $After; $url = $New; $label = 'Pinion' }
    $out = "$Scratch/$stage"
    Copy-Item -LiteralPath "$package/PrismYard.Server.dll" -Destination "$Scratch/bot/" -Force
    dotnet $bot "$package/wwwroot" "$out-nav.json"
    Assert-PinionRun
    foreach ($suite in $suites) {
        if ($stage -eq 'before') {
            dotnet $bot --openings --suite $suite $package "$out-$suite.json"
        } else {
            dotnet $bot --openings --suite $suite "$Scratch/before-$suite.json" "$out-$suite.json" $package "$out-nav.json"
        }
        Assert-PinionRun
    }
    dotnet $bot --rosevault-encounters $package "$out-rooms.json"
    Assert-PinionRun
    dotnet $city --frontlines $package "$out-routes.json"
    Assert-PinionRun
    node "$routes/frontline-walks.mjs" "$package/wwwroot" --baseline "$Before/wwwroot" > "$out-walks.txt"
    Assert-PinionRun
    node game/qa/guided_walk_exit_check.mjs > "$out-exit.txt"
    Assert-PinionRun
    python -B -X utf8 game/qa/RosevaultArrivals/run.py $stage $package "$Scratch/native" $label
    Assert-PinionRun
    dotnet $bot --rosevault-return $package "$out-return.json"
    Assert-PinionRun
    python -B -X utf8 game/qa/haulback_regression_views.py $url "$out-views.json"
    Assert-PinionRun
    $atlas = if ($stage -eq 'before') {'homewake'} else {'pinion'}
    python -B -X utf8 game/qa/glint_atlas_check.py $url "game/verification/arda-worlds/$atlas/atlas.json" "$out-atlas"
    Assert-PinionRun
    python -B -X utf8 game/qa/station_walk_check.py $url --world $world --channel chrome --evidence "$out-walk"
    Assert-PinionRun
    python -B -X utf8 game/qa/bellflower_tour_check.py $url "$out-train"
    Assert-PinionRun
    python -B -X utf8 game/qa/waymark_window.py $url "$out-window"
    Assert-PinionRun
    python -B -X utf8 game/qa/drawell_survey.py "$out-orchard" --url $url
    Assert-PinionRun
    python -B -X utf8 game/qa/underleaf_tour.py "$out-bed" --url $url
    Assert-PinionRun
    python -B -X utf8 game/qa/pinion_regression_lane.py $url "$out-lane.json"
    Assert-PinionRun
    python -B -X utf8 game/qa/ferry_banks_check.py $url "$out-panels" --world $world
    Assert-PinionRun
    python -B -X utf8 game/qa/bellflower_departures.py $url game/verification/arda-worlds/wickglass "$out-direct.json"
    Assert-PinionRun
    python -B -X utf8 game/qa/frontline_audio_check.py $url --output "$out-audio.json" --waiting-room
    Assert-PinionRun
}
dotnet $bot --moving-sight $world $Before $After "$Scratch/sight.json"
Assert-PinionRun
dotnet $city --balance $Before $After "$Scratch/balance.json"
Assert-PinionRun
node "$routes/frontline-paths.mjs" "$Before/wwwroot" "$After/wwwroot" "$Scratch/paths.json" --all
Assert-PinionRun
dotnet $bot --rosevault-room-damage --west-approach $Before $After "$Scratch/west.json"
Assert-PinionRun
# This long-standing control reports 456 centre hits. Require the full historical pattern below.
dotnet $bot --rosevault-room-damage $Before $After "$Scratch/damage.json"
if ($LASTEXITCODE -ne 1) { throw "Unexpected result for Rosevault centre check" }
python -B -X utf8 game/qa/rosevault_signal_check.py $Old $New "$Scratch/fixtures" --bobbin
Assert-PinionRun
python -B -X utf8 game/qa/frontline_static_check.py $New $Old "$Scratch/static.json"
Assert-PinionRun
python -B -X utf8 game/qa/frontline_lighting_check.py $New --output "$Scratch/lighting.json"
Assert-PinionRun
python -B -X utf8 game/qa/sidelight_timings.py $Old $New "$Scratch/inspection.json" --fourfold
Assert-PinionRun
$tape = 'game/verification/arda-worlds/waymark'
python -B -X utf8 game/qa/frontline_replay_check.py $Before --candidate $After --compare-artwork --tier high `
    --scratch "$Scratch/match" --world $world --output "$Scratch/replay.json" --rounds 3 --block-frames 12 `
    --check-load --tape "$tape/rosevault.json.gz" --capture-proof "game/verification/arda-worlds/waybill/performance.json"
Assert-PinionRun
python -B -X utf8 game/qa/pinion_regression.py $Scratch "$Scratch/native/sealed" $Before $After $Output
Assert-PinionRun
