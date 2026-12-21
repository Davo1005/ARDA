# Objective rounds · 21 December 2026

The development build and the [extracted Windows preview](verification.json) passed the same test. Their serialized results agree on every recorded field apart from the two assembly identities. [Check program](../../../../qa/RoundtripModes/Program.cs)

The checker loads the publication's game assembly and world files, verifies its SHA-256, then exercises two native room seats. The test controls only the room stopwatch and inputs. BotRoute steers the player bodies through real map collisions at 50 ms intervals. Time skips are used to probe the 999/1000 ms ownership and 89999/90000 ms timeout boundaries. The two seats must receive identical latest serialized state after each sample. There is no network or browser in this test.

The [report](modes.json) covers 12 finished rounds in three independent 1v1 series. Zone Control on Opal Viaduct and Cinder Library gave no points during two seconds of contested control and ended each winning round at 10 points. Relay Run on Opal Viaduct credited nine total deliveries for both directions and returned the beacon after each. Every series went from a timeout draw to Cyan, Amber and Cyan victories, then a fresh match. Each series produced exactly one completion callback and a 2–1 result. All 12 immediate restarts replaced the round ID, restored 12 rounds in the default magazine and cleared an active cooldown. The first pulse was accepted immediately after each fresh match began.

Running the same check against Trigger stops at the first Opal Viaduct Zone Control restart. A shot at 89,999 ms left a 219 ms cooldown in the next round. The Roundtrip checker passes that same sample.

With the .NET 10 SDK, run the following from the repository root. Point the first command at the extracted game folder. Use a separate output directory for each game version.

```powershell
$pub = (Resolve-Path -LiteralPath '.local-check/roundtrip-r2').Path
$out = Join-Path $PWD '.local-check/roundtrip-modes'
dotnet build game/qa/RoundtripModes/Modes.csproj -c Release --artifacts-path "$out/art" -o "$out/bin" "-p:GameDir=$pub"
if ($LASTEXITCODE -ne 0) { throw 'Mode checker build failed' }
dotnet "$out/bin/BotNavigationChecks.dll" $pub "$out/modes.json"
```
