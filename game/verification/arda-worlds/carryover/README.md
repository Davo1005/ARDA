# ARDA · Ranked persistence and sniper optics · 21 December 2026

[Compare the 20 frames](index.html) · [Player report](progress/player/results.json) · [Server report](progress/server/results.json) · [Interrupted writes](native/README.md) · [Scope](scope/README.md)

The [Dispatchcheck archives](../dispatchcheck/README.md) and the live game code stayed unchanged. Each ZIP ran independently on a Windows test machine. Ten isolated Chrome profiles joined 5v5 Ranked on Switchyard. Two players scored with keyboard input. The other eight clients observed through WebSockets. All registrations, verification messages, profile files and database copies stayed in disposable loopback test directories. No account identifier, sign-in data or database is required for the offline checks.

| Checkpoint | Cyan and Amber series score | Rating by team | XP per player | Saved match results |
|---|---|---|---:|---:|
| Initial | No result | 1000 and 1000 | 0 | 0 |
| A | 2–1 | 1020 and 980 | 25 | 1 |
| B | 0–2 | 1000 and 1000 | 50 | 2 |

All ten participants agreed on scores, team rosters and round history while playing. After A the process stopped and the whole test profile was copied offline. With the same files, a fresh process and ten new browser contexts, all players signed in and saw the A results before B began. The test preserved another closed copy after B. It restored A and then B to separate empty directories. All ten signed in at both points. This gives 30 fresh sign-ins per ZIP, excluding the initial registrations.

Each restored copy passed SQLite quick checks on economy, moderation and Ranked storage. The test compared every stored match result, per-seat rating change, delivered Pass event, current rating, last match and Pass state against the original sessions. Both snapshots, the more advanced profile and the extracted installation remained byte-for-byte intact through restoration. This verifies completed matches. Active rooms and detailed live round playback are outside that guarantee.

The [native check](native/README.md) also interrupted delivery between two commits, replayed the same event and retried free reward claims. The [optics test](scope/README.md) exercised 3× magnification, accepted shots, switching, interruption and return in WebGL and software rendering. Its two Chrome runs checked both motion preferences. External hosting, real delivery, physical GPU timing, audio hardware, mobile controls and public distribution permissions remain outstanding.

## Repeat

From the repository root, use Python 3.10 or newer with assertions enabled for offline verification. This includes the saved Lastseat and Dispatchcheck results.

~~~powershell
python -I -B game/qa/carryover_verify.py
~~~

For a fresh run install Chrome, .NET SDK 10 and Playwright, websockets 15 and psutil in the Python environment. Use the trusted ZIP directories with their original verification.json files. Set a fresh output folder. The live runners generate temporary profiles and use only OS-assigned loopback ports.

~~~powershell
$player = '../ARDA-Verified-6a44cd7/player'
$server = '../ARDA-Verified-6a44cd7/internal-server'
$run = '.local-check/carryover-rehearsal'
python -B game/qa/carryover_progress.py player $player "$run/player"
python -B game/qa/carryover_progress.py server $server "$run/server"
python -I -B game/qa/carryover_verify.py --progress $run
python -I -B game/qa/carryover_native.py --archive $server --report "$run/native.json"
python -B game/qa/carryover_scope.py --server $server --out "$run/webgl"
python -B game/qa/carryover_scope.py --server $server --out "$run/software" --software
~~~

The progress argument replaces the two browser recovery reports. The native and scope runners verify their fresh outputs separately. Keep snapshots offline and copy all stores from the same stopped process. For a host rollback use a new destination, validate the restored data before switching traffic and retain the current deployment and data for recovery. A host-specific run is still required.
