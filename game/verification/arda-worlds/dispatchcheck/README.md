# ARDA · Internal distribution rehearsal · 21 December 2026

[Seven browser captures](index.html) · [Repeat builds](package/repeat.json) · [Account rollback](package/profile-rebuild.json) · [Map results](package/routes.json)

Both packages are private. Keep the running game and the original [Safestop ZIP](../safestop/distribution/README.md) available. The public destination, storage, live delivery, [permissions](../roundtrip/distribution/permissions.md), HTTPS, external WSS and host rollback are outstanding. No site or mail provider was used.

| Package | Runtime source | Assets | ZIP SHA-256 |
|---|---|---:|---|
| [Player](package/portable.json) | 004126bc74cd9cf065c782a6dec182c9cc11d514 | 1,243 | 8d19a6963982b321de148d2e683bda48fdfbaa70f11901502cd40aad767902ea |
| [Internal server](package/verification.json) | 6a44cd707df5edf23458995833b22e9c463d7386 | 1,238 | 16e9091421d9f96b5278c60b1a08a86094b37ddfd7b9c70c24aa8216e3e6ac7b |

Two independent builds of each archive matched byte for byte here on Windows with SDK 10.0.302. Other platforms and toolchains need their own measurements. In both builds the publish step now sets each generated Last-Modified value to the Git commit time. Comparing each archive to its unstamped predecessor showed changes only in the asset endpoint manifest and SHA256SUMS. All 9,974 player and 9,948 server endpoint dates were checked. The player ZIP retains the opening and launchers. Use a new directory even though the player ZIP has the same filename as the older preview. Switching to the rebuilt player and back preserved a synthetic account and backup. Each installation required a new login.

The server variant filters three videos and two companion assets from a temporary Git export. It checks the reviewed lobby digest, every remaining asset, both compression formats, absent launcher files and 20 direct URL requests returning 404. The game source stays intact. A disposable in-memory SMTP listener on loopback accepted two messages and rejected a third. The rejected account stayed unverified. Link and code worked in independent Chrome sessions, as did a fresh login. The local mailbox endpoint returned 404. No real addresses or messages are recorded. The [second run](package/recheck.json) repeated the same checks from the saved ZIP.

Two players met in Rosevault. One crouched, fired a shot, reloaded to 12/23 and sprinted with the knife. The other observed the actions through server updates. Both [lobbies](package/lobby.json) passed at 390 and 1440 pixels. Native checks covered 24 maps, both teams, 384 starts, 3,840 jump cases, 1,920 ramp cases, 150 cover checks, 2,368 bot visits, 384 pursuits, 30 additional rounds, 98 saved states and 22 walks. Four brief contacts recurred. All pursuits completed and the longest contact lasted nine updates at 20 Hz. The five listed modes still need the full freeze run.

[State preparation and serialization](state/README.md) and [WebSocket frames](frames/README.md) were measured separately on Safestop R4. Keep the current encoding and 15-bit window. Sharing encoded roster data across two team messages increased allocations. Smaller windows offered no consistent benefit. The in-process timings exclude network conditions.

## Recheck from the repository root

Use Python 3.10+ with assertions enabled. The following commands check committed evidence offline. The historical Safestop and Relaybench archive options expect the original ZIP digest. Use dispatch_verify for the rebuilt ZIP.

~~~powershell
python -I -B game/qa/dispatch_checks.py
python -I -B game/qa/dispatch_verify.py
python -I -B game/qa/relaybench_release.py
~~~

For a new rehearsal use Git with both source revisions, .NET SDK 10, Chrome and a Python environment with Playwright, websockets and psutil. Use fresh local output directories. The packaging scripts come from this checkout. Only the game inputs come from the pinned commits.

~~~powershell
python -I -B game/qa/verify_web_package.py --commit 004126bc74cd9cf065c782a6dec182c9cc11d514 --checkpoint safestop --out .local-check/player-a
python -B game/qa/dispatch_stage.py --commit 6a44cd707df5edf23458995833b22e9c463d7386 --out .local-check/server-a
python -B game/qa/dispatch_stage.py --recheck .local-check/server-a --out .local-check/server-replay
$player = (Get-ChildItem .local-check/player-a -Directory -Filter 'ARDA-local-web-*').FullName
python -B game/qa/dispatch_lobby.py $player .local-check/server-a .local-check/lobby
python -I -B game/qa/dispatch_verify.py --portable-zip "$player/ARDA-local-web-004126bc74cd.zip" --server-zip .local-check/server-a/ARDA-internal-server-6a44cd707df5.zip
~~~

Repeat both builds in fresh folders and compare with Get-FileHash. For the player, extract to a new folder and run Start-ARDA.cmd with ASP.NET Core Runtime 10 installed. Open http://127.0.0.1:5083/ and leave the console open. Use one player installation at a time. Keep profiles and local artifacts out of Git.
