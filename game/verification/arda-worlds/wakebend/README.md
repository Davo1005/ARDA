# Wakebend · Breakwater

**A bot rounding the lighthouse no longer flicks its shoulders through a right angle in one step.** The server turns the visible body and weapon gradually while a bot walks without a target. It shows the real aim as soon as the bot acquires an opponent. Human controls, movement, firing and cover retain their original behavior.

Open the [Armenian viewer](index.html) from the checkout. Use **Մինչև** and **Հետո** at step 149, then step forward to 164. Drag the divider to compare, or enlarge the view. The other tabs show cover and the water tug. All 168 pictures load offline. [Viewer tests](viewer.json) cover widths of 320, 390, 760 and 1280 pixels.

| Evidence | What to look for |
| --- | --- |
| [Walking poses](turns/README.md) | The largest visible step between 4 and 8 m fell from 88.56° to 6° at 60 Hz. Five steps above 45° disappeared. |
| [Actual room snapshots](checks/README.md) | At intervals up to 55 ms the largest continuous walking turn fell from 180° to 19.8°. Aim was exact on 163 acquisitions. Network delivery can introduce longer gaps. |
| [Races and shots](control/README.md) | All 384 races and all 249,920 timed samples matched. A private shortcut changed two finishes and transferred 2,305 hits. It stays out of the game. A6 still loses 67 ticks to C6 between 4 and 8 m. |
| [Barricades](cover/README.md) | Compare C2 aiming at A3 on ticks 12 and 15. More visible pixels can coincide with a blocked centre shot. |
| [Tug story](story/README.md) | Both screen sizes retained the 19 visits, both mistakes, recovery and replay. |

All 24 map revisions, 144 atlas images and the three [harbour views](plates.json) match Claylight. The fixed Breakwater loop used 109.375 ms of CPU in each run. Elapsed time rose from 111.94 to 123.06 ms in this single pair. No frame rate conclusion follows. Fresh profiles start with silent ambience and footsteps. Saved choices survive. Tests used automated rooms, Chrome and emulated touch. Physical devices, human matches and uneven network delivery remain open.

## Starting elsewhere

Follow [the Armenian handoff](../../../../context/START-HERE.md) for cloning or pulling main. With Python 3.10+ run the first command at the repository root to verify the checkout offline. Install the .NET 10 SDK for the second command.

```powershell
python -I -B game/qa/wakebend_smoke.py
python tools/run_local.py --port 5081
```

Open [Breakwater](http://127.0.0.1:5081/?world=harbor). In a second terminal run `python -I -B game/qa/wakebend_smoke.py --url http://127.0.0.1:5081`. Start a fresh server from this checkout because HTTP map identifiers are shared with Claylight. The check hashes the local server sources and tests the running server's health, map revisions and client samples. It cannot identify the executable via HTTP.

The [clean launch](portable.json) used 1,319 tracked inputs, including 1,237 client files. The [local release](release.json) recorded the server binary and 1,145 static files checked per port. The [two player endpoints](live.json) were checked again after switching builds. Local accounts, databases, tools and scheduled runs stay on the original machine.
