# Quaymark · Rime Ferry

The AI has closed the sluice. The ferry crew can still match the two nursery trays by touch and by sight. The white marks now sit on brass plates beside the guides, clear of the moving cargo. Dark strips on the trays repeat the code.

[Load the ferry offline and compare 86 pairs](index.html) · [Play the tour](story/README.md) · [Count the notches](marks/README.md) · [Check combat](checks/README.md) · [Inspect the bowl transition](glaze/README.md) · [Next stop](receipt/README.md)

## Starting elsewhere

Follow [START-HERE](../../../../context/START-HERE.md) to clone or update the project. Install Git, Python 3.10 or later and the .NET 10 SDK. In the checkout root run the first command. Run the second in another terminal. The smoke test needs only the standard library. Omit its URL to check the archived release offline.

```powershell
python tools/run_local.py --port 5081
python -I -B game/qa/quaymark_smoke.py --url http://127.0.0.1:5081
```

The local [Armenian exercise](index.html) uses ten stills rendered at 1440 × 705. Choose a tray and match the number of white lines. If you pick a full frame, the crane keeps the first load in place. Use **Նշաններ** to compare 36 pairs at the measured sizes, or **Խաղից** to compare 50 pairs from the public controls. The gold line divides the earlier view on the left from the current one on the right. [Offline checks](viewer.json) decoded all 182 pictures and exercised both loading orders at four widths.

## Play

Open [Rime Ferry](http://127.0.0.1:5081/?world=stockholm). Choose **Load ferry → Read seals → Find call → Trace call → Find lever → Check ferry → Use crane**. Sunflowers go to the left frame with one notch, spruces to the right frame with two. Try the wrong frame and the full frame. After the second landing, use **Signal crew** and watch the three lamps turn green. **Unload** lets you try the opposite order.

At [Glaze Circuit](http://127.0.0.1:5081/?world=seoul) choose **Mend the bowl**. Take the shard and gold in either order. **Check stamp → Fit leaves** shows the repaired bowl. **Sow seeds** restores the five shoots. The inspection now reuses prepared geometry and recalculates lighting on vertices exposed by removing the leaves. The game releases the temporary buffers on exit.

## Recorded results

The [seven files](release.json) include shared rendering code, so all 24 world revision identifiers changed. Only the distant ferry mesh changed in combat, from 892 to 918 faces. Its hull is 7.962 m beyond the playable boundary. All 144 [atlas files](atlas.json) retained their hashes. The three [Rime Ferry plates](plates.json) matched before and after compression.

- [Combat](checks/README.md) retained both teams’ cover and access, 56 routes, 76 bot legs, 128 first contacts and 213,640 shot outcomes. The local fixtures still include 2,028 interceptions. The two teams reached the deck first 64 times each across 128 starts. All 64 controlled room schedules matched. Uncontrolled room totals varied.
- [The crane](story/README.md) passed 256 paired visits, 32 retries, 24 immediate saves and 12 returns. [Both player ports](live.json) repeated the WebGL tour. [The other stories](returns.json) kept all 32 Glaze Circuit postcards over 108 paired visits, and 198 Cableway visits retained their controls and returns.
- [The bowl](glaze/README.md) matched all 144 switched pictures including recovery tests. Median first-frame time across 24 switches fell from 194.4 to 17.5 ms at WebGL 800 and from 193.2 to 27.1 ms on Canvas. Opening a new inspection still costs time. Cold WebGL entry rose from 239.1 to 268.0 ms in the recorded run. Closing and reopening rebuilds the buffers in roughly 200–230 ms. These timings were captured before the final ferry wording change. All 253 inputs to that comparison matched on the final publication.
- The [clean launch](portable.json) used 1,319 tracked inputs and matched 1,237 packaged files. Both local player ports matched the preview on 1,145 HTTP assets, 24 arenas and the server assembly. One player port is sufficient on another computer. Local accounts, sessions, databases and schedules stay on the original machine.

Ambient sound and footsteps start silent, with separate saved preferences. Touch tests used Chrome emulation. Real touch hardware remains untested. The [Coil Market study](receipt/README.md) identifies the next small-screen issue. Its broader umbrella handles are a browser experiment.

## Crane timing

[Moving samples](timing.json) use alternating foreground tabs and 24 blocks per renderer per build, with four warm-up callbacks before each 24-frame sample. The camera turns slightly as the trays descend and the three lights respond. Intervals measure browser callbacks in headless Chrome on this computer. The paired column compares block medians in milliseconds.

| Renderer | Seedrise median / p95 | Quaymark median / p95 | Paired change |
| --- | ---: | ---: | ---: |
| WebGL 360 × 204 | 17.70 / 18.30 | 17.70 / 18.30 | 0.000 |
| WebGL 800 × 450 | 17.75 / 18.40 | 17.80 / 18.30 | +0.050 |
| Canvas 640 × 360 | 17.60 / 18.10 | 17.60 / 18.10 | −0.025 |

## Reproduction

Use Python Playwright, Chrome and Pillow for the focused checks. See the [combat instructions](checks/README.md) for .NET and Node tests. The archived comparison uses Seedrise at `1e89f5da573edc4df898ac81218f66527fe3d18d` on port 5081 and Quaymark on 7291. Both player ports now run Quaymark. Use separate publications to measure a fresh comparison.

```powershell
python -B game/qa/quaymark_marks.py verify
python -B game/qa/quaymark_story.py verify
python -B game/qa/quaymark_glaze.py verify
python -B game/qa/quaymark_returns.py verify
python -B game/qa/quaymark_timing.py verify
python -B game/qa/quaymark_receipt.py verify
python -B game/qa/quaymark_viewer.py
```

For another timing run use `python -B game/qa/quaymark_timing.py capture --output timing-repeat.json`. The following sequence records the bowl and Cableway public controls with Quaymark on 5081. The last command replaces the local return report.

```powershell
python -B game/qa/quaymark_returns.py record
python -B game/qa/haulback_tour_check.py http://127.0.0.1:5081 .local-check/quaymark-returns/cableway
python -B game/qa/quaymark_returns.py seal
```
