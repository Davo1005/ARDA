# Run under PowerShell with Chrome, Python 3, Playwright, NumPy and Pillow.
[CmdletBinding()]
param(
  [Parameter(Mandatory)][string]$Pinion,
  [Parameter(Mandatory)][string]$Detent,
  [Parameter(Mandatory)][string]$Work
)
$ErrorActionPreference='Stop'
$archive='game/verification/arda-worlds'
$focus=@()
foreach ($i in 57,58,59,62,64,66,76,77,78,79,82,83,84) { $focus += @('--focus-frame', $i) }
foreach ($order in 'forward','reverse') {
  $a,$b=$Pinion,$Detent
  if ($order -eq 'reverse') { $a,$b=$b,$a }
  python -B -X utf8 game/qa/frontline_replay_check.py $a --candidate $b --tier high `
    --scratch "$Work/$order" --world salt-archive --output "$Work/$order.json" --rounds 6 --block-frames 12 `
    --check-load --tape "$archive/wellmark/salt-archive.json.gz" --capture-proof "$archive/counterfoil/performance.json" @focus
  if ($LASTEXITCODE) { throw "Replay failed in $order" }
}
