# ARDA · Lastseat · 21 December 2026

[Six annotated captures](index.html) · [Return and audio](browser/README.md) · [Five modes](modes/README.md) · [Player trace](rooms/player.json) · [Server trace](rooms/server.json)

The [two verified ZIPs](../dispatchcheck/README.md) and game code remain unchanged. Use the private player build for local play. No public host, SMTP provider, external WSS connection, hardware audio device or physical mobile device was part of these checks.

## Two full rooms per ZIP

Each installation ran 32 simultaneous clients in Rosevault and Coil Market. Four more verified disposable profiles waited to fill openings. All registrations used isolated local mail and respected the one-minute registration window. Starting with the first state, each listener checked the world revision, its own team, active and reserved headcounts and every marker's source against the visible roster. Each room had 14 clients that negotiated deflate and two plain clients at the start.

| Archive and room | Updates checked | Updates with team markers | Four reconnect groups, ms | Expiry observed, ms |
|---|---:|---:|---|---:|
| Player · Rosevault | 16,809 | 7,138 | 125, 86, 79, 76 | 30,063 |
| Player · Coil Market | 16,814 | 7,101 | 107, 86, 81, 103 | 30,040 |
| Server · Rosevault | 16,824 | 7,109 | 127, 104, 114, 93 | 30,036 |
| Server · Coil Market | 16,864 | 7,105 | 105, 107, 96, 113 | 30,064 |

The four timings include the deliberate observation period, extra seat request, marker and shot while players are away, reconnection and roster convergence. They are wall-clock measurements on loopback. Real network latency and packet loss remain open.

* Two players per team disconnected together during a reload. Alternating transport loss and tab close covered all 16 original seats in each room. An extra profile could not occupy a held seat. Each teammate saw the correct marks, the departing players' marks cleared, and the returning players saw only their team's current marks. The marks expired without a new command.
* Every held return preserved the seat, team, match, round and ammunition. No interrupted reload completed in the background. An explicit reload and shot were accepted and seen on all 16 sockets. Each room confirmed 112 shots across the three series. The test waits for the server's ready flag before each volley.
* A deliberate exit released two places immediately. Two new profiles joined a fresh series. Later two participants closed their tabs for the full 30-second window. The others kept receiving updates. The late players rejoined their former teams with new seat IDs in a fresh series.
* Across the four rooms 67,311 received state frames included 28,453 with marks. No opposing mark or stale sender appeared. These totals count per-recipient frames.

## Firearms and presentation

The native checker matched the [original combat matrix](../trigger/combat/README.md) on each extracted assembly for all 17 firearms, four knives and 441 switch pairs. Both installations retained their hashes. Chrome verified 34 paired states on each build with 17 active firearm slots, plus 18 paired states on each with two slots and 100 ms of added browser delivery delay on the shooter only. Both peers agreed on eight accepted shots without the added delay and seven with it. These are separate input traces. The delay does not simulate packet loss. The [player recording](fire/player.json.gz) and [internal recording](fire/server.json.gz) include the state transitions, timings, native results and screenshot hashes.

## Repeat

Check the saved results on a checkout with Python 3.10 or newer. The verifier also rechecks the previous 24-map comparison and the package manifests.

~~~powershell
python -I -B game/qa/lastseat_verify.py
~~~

For fresh measurements use Windows, .NET SDK 10, Chrome, a Python environment with Playwright, websockets 15 and psutil, and the two trusted [package folders](../dispatchcheck/README.md). Use a new output path. Each script unpacks the game independently on loopback. The two room runs take several minutes due to the real registration and return windows.

~~~powershell
$player = '../ARDA-Verified-6a44cd7/player'
$server = '../ARDA-Verified-6a44cd7/internal-server'
$out = '.local-check/lastseat-rehearsal'
python -B game/qa/lastseat_rooms.py player $player "$out/rooms/player.json"
python -B game/qa/lastseat_rooms.py server $server "$out/rooms/server.json"
python -I -B game/qa/lastseat_verify.py --rooms "$out/rooms"
python -B game/qa/lastseat_fire.py --player $player --server $server --out "$out/fire"
python -B game/qa/lastseat_modes.py --archive $server --report "$out/modes.json"
python -B game/qa/lastseat_browser.py --server $server --out "$out/browser"
~~~

The optional rooms argument replaces only the two room traces for offline verification. The other three live runners check their own new results. Keep the archived manifests and original recordings intact until freeze. Rebuild the candidate from reviewed Git inputs on December 23 and record new digests separately.
