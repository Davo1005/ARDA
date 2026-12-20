# Reuse Wheeltrack's paired suite, then run moving-target controls on the same assemblies.
param(
    [string]$Before = '.local-check/wheeltrack-run',
    [string]$After = '.local-check/rimshift-run',
    [string]$Old = 'http://127.0.0.1:5081',
    [string]$New = 'http://127.0.0.1:7072',
    [string]$Scratch = '.local-check/rimshift-checks'
)
$ErrorActionPreference = 'Stop'
$QA = $PSScriptRoot
& "$QA/wheeltrack_checks.ps1" -Before $Before -After $After -Old $Old -New $New -Scratch $Scratch
foreach ($stage in 'before','after') {
    $out = "$Scratch/$stage"
    $package = if ($stage -eq 'before') { $Before } else { $After }
    dotnet build "$QA/rimshift_checks.csproj" -p:GameDir="$(Resolve-Path $package)" -c Release --artifacts-path "$Scratch/chase-obj-$stage" -o "$Scratch/chase-$stage" -v:q
    if ($LASTEXITCODE) { throw "$stage pursuit failed." }
    dotnet "$Scratch/chase-$stage/BotNavigationChecks.dll" $package "$out-chase.json"
    if ($LASTEXITCODE) { throw "$stage pursuit failed." }
}
python -B -X utf8 "$QA/rimshift_checks.py" $Scratch
if ($LASTEXITCODE) { throw "Rimshift comparison failed." }
