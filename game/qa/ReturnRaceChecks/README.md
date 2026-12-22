# Returning to a held seat

Use .NET 10 from the repository root. Point `$player` to the extracted build under test. Use a separate build directory and new output file for each package. The project references the shipped server DLL. The harness matches the loaded assembly SHA-256 against the DLL in the specified folder. The [offline checks](../../verification/arda-worlds/returnrace/README.md) match the saved results to the verified release receipts.

```powershell
$player = (Resolve-Path .local-check/returnrace/player).Path
$build = Join-Path $PWD .local-check/returnrace/native/replay
dotnet build game/qa/ReturnRaceChecks -c Release "-p:GameDir=$player" --artifacts-path $build
if ($LASTEXITCODE) { throw "Build failed" }
dotnet "$build/bin/ReturnRaceChecks/release/BotNavigationChecks.dll" $player "$build/report.json"
```

To reproduce the pre-fix behavior, point the build to `.local-check/seatclock/player` and append `--reference` to the last command. This asserts the old movement, recoil and sample behavior. Both modes require correct seat ownership.

## Concurrent returns

Each two-seat Yerevan room uses real directory joins and in-memory session checks. Two distinct connection objects representing the same player reach a barrier and attempt to reclaim a held seat with the same welcome data. Exactly one must succeed. The earlier connection and the unsuccessful contender must be unable to move, fire or release that seat. The winner must still be able to move, fire, disconnect and return again. No session or welcome data is saved.

A stopped room stopwatch controls simulation time. An injected monotonic clock controls the reconnect window. At 29,999 ms the original player must return, while at 30,000 ms an available seat on the prior team must be a new player. This exercises admission at expiry directly, independently of the background timer.

The shooter fires once and starts reloading before each disconnect. Holding a seat must cancel that reload. In movement trials the shot's 350 ms kick finishes before sprinting begins. The horizontal displacement in `driftMm` spans the first 800 ms after return without new input. An airborne player keeps the vertical arc and lands once. Separate trials disconnect immediately after firing. The short hold leaves 250 ms of the original recoil, or 89 mm of displacement, while a four-second hold leaves none.

## Delayed samples

Separate fixtures use a real state at 100 ms and a returned state at 350 ms in the same life. The winning session sends movement, fire or jump using either timestamp. Both timestamps fall within the ordinary input age limit. The report records the actual effect after a 50 ms tick through motion, height, pulse count and loaded rounds. The directory accepting the connection alone does not establish a successful action.

The report contains the server digest, reference flag, 12 race rows and 12 timestamp trials. The winning thread may vary. The outcomes must reproduce byte for byte on a repeat of the same build.
