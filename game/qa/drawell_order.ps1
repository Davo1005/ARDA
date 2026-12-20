# Recheck the release pair in reverse and then render the newer package twice.
[CmdletBinding()]
param(
    [ValidateSet('cloudbell-conservatory','salt-archive')][string]$World,
    [Parameter(Mandatory)][string]$Prior,
    [Parameter(Mandatory)][string]$Current,
    [Parameter(Mandatory)][string]$Work
)
$ErrorActionPreference = 'Stop'
$archive = 'game/verification/arda-worlds'
if ($World -eq 'cloudbell-conservatory') {
    $recording = 'petal'
    $layout = 'petal'
} elseif ($World -eq 'salt-archive') {
    $recording = 'wellmark'
    $layout = 'counterfoil'
} else {
    throw 'Choose the world that corresponds to the two packages'
}
New-Item -Path $Work -ItemType Directory -Force | Out-Null
foreach ($trial in 'reverse','identical') {
    $other = $Current
    $options = @()
    if ($trial -eq 'reverse') {
        $other = $Prior
        $options = @('--compare-artwork')
    }
    python -B -X utf8 game/qa/frontline_replay_check.py $Current --candidate $other @options --tier high `
        --scratch "$Work/$trial" --world $World --output "$Work/$trial.json" --rounds 3 --block-frames 12 `
        --check-load --tape "$archive/$recording/$World.json.gz" --capture-proof "$archive/$layout/performance.json" `
        --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
    if ($LASTEXITCODE) { throw "Replay failed in $trial" }
}
