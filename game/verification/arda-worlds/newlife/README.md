# ARDA · Returning to play

December 22, 2026 in Yerevan. [Compare the two teams and 36 captures](index.html). The [Map retry player](../mapretry/player.json) still runs [fefb406afd9c](https://github.com/Davo1005/ARDA/commit/fefb406afd9c8c851a7f50d53cf88542a7260e94). No gameplay or archive change was needed.

## What the players saw

Two Chrome clients played Casual in Depot. The tests kept the controls down through four combat defeats and eight host-initiated round changes.

| Case | Across the transition | Fresh input |
|---|---|---|
| [M4A4 and lateral movement](fire/summary.json) | Both players saw the victim move before the hit. In each test the victim fired twice before defeat, kept A and Space down for at least 975 ms after returning and stayed still with 12 rounds loaded and 24 in reserve. | Each new press fired once. The 175 mm displacement came after that shot. Both clients recorded the recoil, with zero drift before firing. |
| [AWP at 3×](scope/summary.json) | Right mouse and Space stayed down. Both returns cleared the sight and restored the M4A4. Amber received updates with a 160 ms delay. | The third image shows the AWP reselected with five rounds. A further press fired once, leaving four. The shot, hit and weapon switch events agreed on both clients. |
| [Round changes](round/summary.json) | Both teams sprinted with keyboard or touch and fired the M4A4 or scoped AWP. All eight changes returned the player to the starting position at 1×. No held action restarted. | Each press or tap spent one round. The two seats each recorded that shot once. |

## Command timing

The [native tests](native.json) used the packaged assembly, a controlled clock and both teams on every map. They call the same respawn routine as a defeat or ask the room host to start a new round. Real hits are covered separately in the browser runs.

* In 96 cases, the previous life could no longer move, jump, fire, start a reload, ping or equip. Legacy movement, jump and fire samples from one millisecond before the transition were rejected. At the exact transition time, commands with the old spawn sequence were rejected and fresh controls were accepted. A partially spent magazine made the reload checks meaningful.
* Another 1,632 cases covered all 17 firearms, each reselected with the same slot and equip sequence as before. A defeat preserved the shot interval, including the final millisecond. A round change cleared it. An old shot and reload remained invalid even when their timestamps, slots and equip sequences matched fresh commands. Each new command succeeded. The verifier matches capacities and cadence against the [paired WSS trials](../mapretry/handoff.json).

The [24-map run](worlds.json) matched the previous 384 starts, 3,072 races, 150 cover checks, 2,211,840 visibility samples, 2,368 fixed visits and 384 pursuits. There were no exposed starts or fixed-route contacts. Six prior pursuit contacts remained. First-second travel stayed at 5.40 m walking, 7.22 m sprinting, 2.85 m crouched and 8.52 m sprinting with the knife.

Ambient sound and footsteps remained off by default. [Saved settings and recovery](../mapretry/recovery.json) apply to these same binaries. Checks used loopback and Chrome on Windows with emulated touch for mobile cases. Game events were recorded without testing physical speakers. Physical phones, independent off-site players, artwork permissions, hosting and production mail remain open. Retain the [delayed update](../gapreset/README.md) and [timing checks](../exitclock/README.md) at freeze.

## Repeat

Run from the repository root with Python 3.10 or newer. The offline verifier includes the previous checks and validates [source digests](sources.json). Use the optional port to compare a local installation.

```text
python -I -B game/qa/newlife_check.py
python -I -B game/qa/newlife_check.py --port 5081
```

For the browser runs, use .NET 10, Playwright and Chrome. Replace PLAYER with the extracted player and RECEIPT with its matching player.json. Each output folder must be new.

```text
python -B game/qa/newlife_fire.py PLAYER RECEIPT fire
python -B game/qa/coldframe_respawn.py PLAYER RECEIPT scope
python -B game/qa/newlife_round.py PLAYER RECEIPT round
```

For the [native probe](../../../qa/NewLifeChecks/Program.cs), use PowerShell with the .NET 10 SDK. The project uses the existing friend assembly name for internal game access.

```powershell
$player = (Resolve-Path PLAYER).Path
dotnet build game/qa/NewLifeChecks/NewLifeChecks.csproj -c Release --artifacts-path .local-check/life/obj -p:GameDir="$player" -p:TreatWarningsAsErrors=true -o .local-check/life/bin
dotnet .local-check/life/bin/BotNavigationChecks.dll "$player" .local-check/life/native.json
```
