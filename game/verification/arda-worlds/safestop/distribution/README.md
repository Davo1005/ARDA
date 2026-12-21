# Safestop · Windows local preview

[Game commit](https://github.com/Davo1005/ARDA/commit/004126bc74cd9cf065c782a6dec182c9cc11d514) · [Build record](verification.json) · [Account rehearsal](upgrade.json) · [Archive game tests](archive-play.json)

The tested internal package is `ARDA-local-web-004126bc74cd.zip` (84,116,963 bytes). Its SHA-256 is `c09d3c1370932cdd362d06a24ba4eef4be089c9a90855c966e27168c295c2dfa`. Keep this exact ZIP with its verification record. Builds from the same source can differ at the byte level.

Extract the entire ZIP into a new folder on Windows. Install ASP.NET Core Runtime 10 if needed, open **Start-ARDA.cmd**, leave the console open and use [the local lobby](http://127.0.0.1:5083/). A new PC has its own profile store. Use the local mailbox for registration. Sign in again when changing versions.

Back up `%LOCALAPPDATA%/ARDA/portable-web` with the launcher stopped. To restore, first keep the new profile data separately. Then restore the complete earlier backup and start its corresponding installation. Progress since the backup stays with the newer copy. Keep personal data out of Git.

## Checks

* Clean export from Git, SDK 10.0.302, 3,123 package files, 936 gzip/Brotli pairs and 1,243 original assets compared to the source and fetched over loopback. All 24 map versions, five mode listings and the ARDA lobby matched. The SDK reported a workload verification notice. Restore, build and execution succeeded. This project uses separate gameplay checks. The server project contains no conventional unit tests.
* A disposable verified profile survived the upgrade from Continuity, two reconnects and restoration of the previous account data. Both installations and the backup remained unchanged.
* The Git export produced a different server binary digest from the development build. We repeated the [input tests](archive-input.json) on the exact archived DLL. Both teams on 24 maps passed the cutoff, hold and restart checks. Two Chrome profiles used the extracted game to replay delayed movement, jumping and fire. The 100 ms control and both one-second interruptions passed.
* The extracted server ran two 8v8 rooms, one after the other. Each recorded 104 shots and four mid-reload returns. The 16 clients agreed after all eight returns across both games. These are local connection checks. [Separate checks](../rooms/README.md) used two simultaneous rooms in the development build. The archive tests exercise reconnect on one room at a time. External WSS, sustained host capacity and non-Windows operation remain open.
* A separate [discarded build](no-film.json) passed without the three trailer videos, their script and stylesheet. Registration, reload and all 20 removed URLs were checked. The private preview still includes the films. Keep it off public hosts until the [release evidence](../../roundtrip/distribution/permissions.md) and actual destination are settled.

## Reproduce

With the .NET 10 SDK and Python 3.10 or newer, use a checkout containing the QA scripts. For the archive replay, point to the verification record next to its original ZIP. Install Chrome, Playwright, psutil and websockets 15.0.1 for the browser and room trials.

```text
python -I -B game/qa/verify_web_package.py --commit 004126bc74cd9cf065c782a6dec182c9cc11d514 --checkpoint safestop
python -B game/qa/safestop_archive.py PATH/verification.json archive-input.json
python -B game/qa/continuity_archive.py PATH/verification.json archive-play.json
python -B game/qa/trigger_upgrade.py CONTINUITY/verification.json SAFESTOP/verification.json upgrade.json
python -B game/qa/roundtrip_no_film.py 004126bc74cd9cf065c782a6dec182c9cc11d514 no-film.json
```
