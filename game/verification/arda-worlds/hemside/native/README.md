# Coil Market native replay

Run from the ARDA checkout with Python 3, .NET 10 and Node 22.13 or later. The full check uses the published game on disk. Each independently accepted pulse starts with the original roster. `west380.py` reads the signed CC/99 case from the tracked CoilFoot fixture, invokes the same native runner for 45 ticks, runs the published interpolation module, then saves only the requested westward frames. The loose small west file is for the browser fixture. All portable results are in `sealed/`.

```powershell
$qa = ".local-check/hemside-native"
New-Item -ItemType Directory -Force -Path $qa | Out-Null
Copy-Item game/verification/arda-worlds/hemside/native/*.py $qa
python game/qa/CoilFoot/run.py before .local-check/twinfare-player $qa Twinfare
python game/qa/CoilFoot/run.py before .local-check/twinfare-player $qa Twinfare --east-pair
python "$qa/west380.py" before .local-check/twinfare-player Twinfare
python game/qa/CoilFoot/run.py after .local-check/hemside-player $qa Hemside
python game/qa/CoilFoot/run.py after .local-check/hemside-player $qa Hemside --east-pair
python "$qa/west380.py" after .local-check/hemside-player Hemside
```

Ticks 0–15 are checked against the published Foldline bundles under `game/verification/arda-worlds/foldline`. To independently reproduce the 46-tick west reference, link the existing project against the Foldline publication, then pass the resulting runner to the focused script.

```powershell
$foldline = (Resolve-Path .local-check/foldline-player).Path
dotnet build game/qa/CoilFoot/LockerStep.csproj -c Release --artifacts-path "$qa/foldline-build" -o "$qa/foldline-bin" "-p:GameDir=$foldline"
python "$qa/west380.py" foldline $foldline Foldline --binary "$qa/foldline-bin/BotNavigationChecks.dll"
python "$qa/compare.py" before .local-check/twinfare-player
python "$qa/compare.py" after .local-check/hemside-player
```

The summary counts include 16 overlapping ticks per extended series. The 360-on and 800-off colour counts in the comparison come from the archived Foldline render, while all pose, damage, recipient and collision results come from independent native runs.
