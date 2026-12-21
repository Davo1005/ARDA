# Continuity · decisive Ranked series

Each build used ten isolated local profiles for three 5v5 matches in one Switchyard room. The same sequence ran on Roundtrip R2 and Continuity R2. Two Playwright-controlled Chrome windows used the normal game controls. Eight other signed-in browser profiles stayed connected through the game's WebSocket and did not move. No bot, clock adjustment or administrative score command was used. This covers the local competitive rules and reward flow. Public network conditions and the cost of rendering ten simultaneous game windows are outside this test.

| Match | Rounds won in order | Series | Rating after match, Cyan / Amber | Pass XP per player |
| --- | --- | --- | --- | --- |
| Split | Cyan, Amber, Cyan | Cyan 2–1 | 1020 / 980 | 25 |
| One-win margin | Amber, draw, draw | Amber 1–0 | 1000 / 1000 | 50 |
| Sweep | Amber, Amber | Amber 2–0 | 980 / 1020 | 75 |

All 17 checkpoints matched between builds for scores, ratings, rewards, round history and action labels. All players started at 1000. Each deciding round gave every player one rating change and one pass award. No intermediate round granted either. The split match reached 1–1 with **Next round** still focused. In the second match the last round drew 0–0, but Amber won the series. Both result cards announced the series winner and showed the personal rating change. An early 2–0 ended the third match without a third round.

The two active players crouched and sidestepped into the center opening. Winning a round took three points, each earned with three accepted shots. The 54 shots per build, scores, slots and ammo agreed at the phase boundaries on all ten feeds. Every new round restored the 12-round primary. A new match cleared the series history. After starting the fourth match, the clients left, refreshed and checked the last result and pass from the server. All ten kept their final values.

## A returning player

A separate ranked room ran on Continuity R3, whose server DLL and client script matched R2 byte for byte. Amber led 1–0 when its scoring player refreshed the page. The host saw nine active seats and one reservation. Pressing Enter on **Waiting for return** sent no restart.

A third player then sent an ordinary restart over its own live WebSocket. Both observers stayed on the same finished round. Amber reconnected to the same seat. A second restart from that same socket opened round 2 with the original lead and history. The returning player scored three more points, won 2–0 and received the correct 1020 rating. All ten profiles received 25 pass XP apiece.

## Evidence

`report.json` lists the three results, both timeout ranges, package component digests and photo SHA-256 values. `seats.json.gz` and `baseline.json.gz` each contain 17 phase checkpoints, ten sets of normalized WebSocket transitions and ten post-reload profile checks. `return.json` records the independent reconnect test. Match and round identities are replaced with shared ordinals. The photos show both teams at 1–1 and all three final screens on Continuity. Room labels and display names are temporary aliases on loopback.

| Checkpoint | Cyan | Amber |
| --- | --- | --- |
| Tied at 1–1 | [View](split2-cyan.jpg) | [View](split2-amber.jpg) |
| Split series decided | [View](split3-cyan.jpg) | [View](split3-amber.jpg) |
| Draw ends a series on Roundtrip | [View](before-margin3-cyan.jpg) | [View](before-margin3-amber.jpg) |
| Draw ends a series on Continuity | [View](margin3-cyan.jpg) | [View](margin3-amber.jpg) |
| Sweep ends early | [View](sweep2-cyan.jpg) | [View](sweep2-amber.jpg) |

## Reproduce

From the repository root, use the standard Python 3.10+ verifier for the archived results.

```powershell
python -I -B game/qa/continuity_ranked_verify.py
```

For a fresh run, use a trusted local Windows package, Chrome and Playwright for Python. Allow about ten minutes for all three runs. The capture creates disposable local profiles, temporary databases and a separate loopback server. If Playwright is installed under `../browser-tools`, add that directory to Python’s search path. The commands below keep new results under `.local-check`.

```powershell
$dir = '.local-check/continuity-final/ranked'
python -B game/qa/continuity_ranked.py .local-check/roundtrip-r2 --out "$dir/before"
python -B game/qa/continuity_ranked.py .local-check/continuity-r2 --out "$dir/after"
python -B game/qa/continuity_ranked_return.py .local-check/continuity-r3
python -I -B game/qa/continuity_ranked_verify.py pack --archive .local-check/continuity-final/ranked/replay
```
