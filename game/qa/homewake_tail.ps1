# Isolate the Salt Archive match from the optional orchard in Explore.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Frond,
    [Parameter(Mandatory)][string]$Drawell,
    [Parameter(Mandatory)][string]$Work
)
$ErrorActionPreference = 'Stop'
$archive = 'game/verification/arda-worlds'
New-Item -Path $Work -ItemType Directory -Force | Out-Null
$cases = @(
    @{name='forward'; a=$Frond; b=$Drawell},
    @{name='frond'; a=$Frond; b=$Frond},
    @{name='reverse'; a=$Drawell; b=$Frond},
    @{name='drawell'; a=$Drawell; b=$Drawell}
)
foreach ($case in $cases) {
    $name=$case.name
    $options=@()
    if ($case.a -ne $case.b) { $options=@('--compare-artwork') }
    Write-Output "Starting $name"
    python -B -X utf8 game/qa/frontline_replay_check.py $case.a --candidate $case.b @options --tier high `
        --scratch "$Work/$name" --world salt-archive --output "$Work/$name.json" --rounds 6 --block-frames 12 `
        --check-load --tape "$archive/wellmark/salt-archive.json.gz" --capture-proof "$archive/counterfoil/performance.json" `
        --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
    if ($LASTEXITCODE) { throw "Replay failed in $name" }
}
