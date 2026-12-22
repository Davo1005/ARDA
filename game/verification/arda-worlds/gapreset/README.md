# ARDA · Recovery after delayed updates

December 22, 2026 in Yerevan. [View both teams and all 36 game captures](index.html). This check uses the [Map retry player](../mapretry/player.json) built from [fefb406afd9c](https://github.com/Davo1005/ARDA/commit/fefb406afd9c8c851a7f50d53cf88542a7260e94). The player and internal server archives are unchanged.

## What happened

Twelve tests in local multiplayer rooms used two browser clients on separate human seats. Only the acting player's incoming state updates were delayed. The other client, server and clocks kept running. The browser held 245 updates across the tests and dispatched the original messages in order. Each team took each role.

| Control | What the second client saw | After delivery resumed |
|---|---|---|
| [Shift + D, stick sprint and crouched movement](drive/summary.json) | Movement stopped during the gap. The active client sent a neutral input 491–509 ms after interception began. | Repeating D or moving the original finger across the stick did nothing. A new press moved the player farther along the same lane. |
| [Knife sprint](drive/summary.json) | Even with animation callbacks paused, the server stopped sprinting. The first neutral snapshot was 651 or 653 ms past the input's server timestamp. | From a complete stop, the player could sprint again with the knife after releasing and pressing the keys. |
| [M4A4 automatic fire](fire/summary.json) | Two shots reduced the magazine from 12 to 10. Both clients registered each shot once. | Holding the trigger through recovery for another 710 or 715 ms did not fire. The next tap took the magazine to 9. Reserve stayed at 24. |
| [AWP at 3× while crouching](scope/summary.json) | The player stood up. Scope and crouch controls cleared after 505 or 497 ms. The paused local snapshot still showed the prior crouch until delivery. | Pressing Fire during the stall, holding it through recovery and releasing it used no ammunition. A new aim and tap took the magazine from 5 to 4. Each client received one shot cue. |

The client pauses stale controls after 500 ms without a state. The server expires movement using the 650 ms input lifetime. Both thresholds use timestamps that precede the start of the simulated delay. [Source digests](sources.json) identify the code tested. For movement, crossing the open lane allowed a new press to carry the player beyond the stop. An earlier forward run reached cover and could not by itself demonstrate a motion timeout.

## Scope of verification

A [fresh native sweep](worlds.json) matched the preceding 24 maps on both teams, including 384 starts, 3,072 races, 150 cover cases, 2,211,840 visibility samples, 2,368 fixed bot visits and 384 pursuits. No spawn was exposed. Six pursuit contacts remained. Travel in the first second was 5.40 m walking, 7.22 m sprinting, 2.85 m crouched and 8.52 m sprinting with the knife.

Background and footsteps stayed off by default. [Saved audio settings and restore](../mapretry/recovery.json) were checked on this same package. The browser tests use Chrome with emulated touch on Windows and inspect game cues. They do not measure speaker output or a public network. Physical phone testing, independent external clients, artwork clearance, production mail and hosting are pending. The earlier [intermittent timeouts](../exitclock/README.md) still need a repeat on the frozen candidate.

## Repeat

Run from the repository root with Python 3.10 or newer. The offline check includes the previous package and exit checks. The optional port compares the local service with the saved package.

```text
python -I -B game/qa/gapreset_check.py
python -I -B game/qa/gapreset_check.py --port 5081
```

Fresh browser runs require .NET 10, Playwright and Chrome. Replace PLAYER with the extracted local player and RECEIPT with its matching player.json. Use a new output directory for each run. Only gameplay canvases and test measurements are included here.

```text
python -B game/qa/gapreset_drive.py PLAYER RECEIPT drive
python -B game/qa/gapreset_scope.py PLAYER RECEIPT scope
python -B game/qa/gapreset_fire.py PLAYER RECEIPT fire
```
