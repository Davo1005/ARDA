# ARDA · Local startup and rollback · 22 December 2026

[Compare both teams in Yerevan](index.html) · [Windows player receipt](player.json) · [Internal server receipt](internal-server.json) · [Setup](../../../../context/START-HERE.md)

## What players need

The new local build is [a60262055980](https://github.com/Davo1005/ARDA/commit/a60262055980e15e95ccb27607201f49debaffe0). The build machine keeps the player ZIP at `../ARDA-Verified-a602620/player/ARDA-local-web-a60262055980.zip` relative to this checkout's root. Its SHA-256 is `f4c5d3fc9fa451f8812bb007605346a83dcf5752a02b4f8c60c99ce72a50d6f7`.

Extract the whole ZIP into a new folder. With ASP.NET Core Runtime 10 installed, open **Start-ARDA.cmd** in Windows. It uses Windows PowerShell without loading a shell profile. Wait for the server, then open [the local game](http://127.0.0.1:5083/). Close it with Ctrl+C before switching versions. Keep the previous folder and a private backup of your closed profile.

The ZIP continues to use `%LOCALAPPDATA%\ARDA\portable-web`. A source checkout uses `ARDA/local-game` under the local application data folder. Returning to the same browser profile, host and port preserves sound preferences. The two existing development ports still serve the previous build. All 3,145 player web files, including compressed copies, match the new package [byte for byte](comparison.json).

## What failed and what changed

A simulated hosting configuration overrode the requested listener and restricted the local mailbox to a different recipient. Both the old Windows ZIP and an ordinary source launch reproduced the problem. The test used only loopback addresses and disposable profiles. The old player package was `fefb406afd9c`. The old source launcher was from `fcee87592b7c`.

The local launchers now pass the operating system and runtime settings needed for local play and provide their own server settings. Existing custom Ranked and moderation paths still work on an ordinary source launch. Choose an explicit `--data-dir` for a separate source profile. Live hosting requires its own configuration.

| Trial | Result |
|---|---|
| [Source and Windows launchers](launches.json) | Each bound only its intended loopback address. Both verified a new registration with the extra settings present. Both profiles survived restart and rollback to the old launcher with a clean environment. |
| [Yerevan comparison](index.html) | The older ZIP ran in a clean shell. The new one ran with the same settings that had blocked the earlier launch. Both players returned to their seats after a page reload. Both retained their sound choices and fired one M4A4 shot each. Ambient sound and steps started off. Chrome playback was muted. |
| [Linux simulation](linux.json) | Both the home directory and XDG data directory paths passed with a simulated SQLite library and .NET process. No Linux runtime was available for this trial. |
| [Build comparison](reproduced.json) and [recovery](recovery.json) | Independent builds of each archive were byte-identical. The two Ranked series agreed across ten verified players. Three isolated profile restores passed. |
| [Local HTTPS and WSS](wss.json) | Both full rooms had matching snapshots. The 5v5 room accepted 10 shots and the 8v8 room accepted 16. A local mail test service handled the internal server trials. |
| [Firearms](rooms.json) and [reconnections](handoff.json) | Seventeen weapon rooms on both teams recorded 1,332 shots, 102 reloads and 68 authenticated returns. |
| [Native gameplay](pair.json) | Each extracted archive passed 96 transition cases and 4,896 interrupted reload cases. The results matched the earlier game once the new server hash was accounted for. |
| [Previous maps](previous-worlds.json) and [new maps](worlds.json) | Both teams matched on 24 maps, 384 starts, 3,072 races, 150 cover cases, 2,211,840 visibility samples and 2,368 fixed bot visits. No exposed start. The same six pursuit contacts remained. |

We also pulled the new launcher into the sparse GitHub checkout. Default launch and separate profiles passed again. Lisbon returned to the same image after its saved house preview, and both Yerevan players reconnected with their sound settings intact.

## Repeat the checks

From the full checkout use `python -I -B game/qa/harborseal_check.py`. Add `--port 5081` to compare the available development server's maps and assets. To build the two packages from this commit, use new output folders.

```powershell
python -I -B game/qa/verify_web_package.py --commit a60262055980e15e95ccb27607201f49debaffe0 --checkpoint harborseal --out .local-check/build-player
python -B game/qa/dispatch_stage.py --commit a60262055980e15e95ccb27607201f49debaffe0 --checkpoint harborseal --out .local-check/build-internal
```

For the live Windows trial, install psutil and Playwright in the test environment, have Chrome and the .NET 10 SDK available, and keep port 5083 free. Use trusted extractions of the previous and current player archives, plus separate source checkouts at the revisions above. The test uses temporary data directories. It never contacts the two development game ports.

```powershell
python -B game/qa/harborseal_run.py OLD_PLAYER NEW_PLAYER OLD_SOURCE NEW_SOURCE .local-check/launch-trial
```

CO accepted the local launcher correction. QA retained the previous archives. Ops still needs the founder's hosting, domain and mail settings. Distribution permissions, off-site clients and physical handset and speaker tests remain open. The internal server archive stays private.
