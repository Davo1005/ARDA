# Five modes on the internal server · 21 December 2026

[Results](results.json) · [Server manifest](../../dispatchcheck/package/verification.json) · [Runner](../../../../qa/lastseat_modes.py)

The runner unpacks the private server ZIP into a temporary directory, starts the game on an OS-assigned loopback port and verifies the installation hashes after shutdown. All profiles and verification mail stay local. The report contains scores and checks with no player identifiers.

| Web mode | Clients | Observed result |
|---|---|---|
| Ranked | Ten independent Chrome sessions, five per team | All ten seats agreed on 3–0, 0–3 and 3–0. Cyan won 2–1. After leaving and reloading, every player retained the correct rating (1020 Cyan, 980 Amber) and 25 pass XP. |
| Casual | Two players | Amber won 3–0 with nine shots. |
| Gun Game | Two players | Cyan advanced through slots 19, 18 and 33 and won 3–0 in ten shots. |
| Zone Control | Two players on Opal Viaduct and Cinder Library | Both received both opening shots. The zone stayed empty and the score stayed 0–0. |
| Relay Run | Two players on Opal Viaduct | Both received both opening shots. The beacon stayed free and the score stayed 0–0. |

Chrome drove two active players with keyboard input for Ranked, Casual and Gun Game. The remaining eight Ranked seats observed through browser WebSockets. Zone Control and Relay Run used browser WebSockets for the opening checks.

The [native objective checker](../../../../qa/RoundtripModes/Program.cs) used the extracted DLL and world files to finish 12 rounds with a controlled room clock. It checked timeout draws, a two-second contested zone, 10-point wins, nine deliveries across both teams and fresh ammunition and cooldowns on restart. Every recorded move count, score and timing matched the [earlier reference](../../roundtrip/distribution/modes.json). External hosting, WSS and real mail remain untested here.

From the repository root use Python 3.10+ to check the recorded results offline.

~~~powershell
python -I -B game/qa/lastseat_modes.py
~~~

For a fresh rehearsal, use the .NET 10 SDK, Chrome and Python Playwright. Point the runner at the folder with the ZIP and its original verification.json. The report must match the offline check before the runner writes it.

~~~powershell
python -B game/qa/lastseat_modes.py --archive ../ARDA-Verified-6a44cd7/internal-server --report .local-check/modes/results.json
~~~
