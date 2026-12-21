# Roundtrip R2 · ranked draw

Ten independent disposable profiles started a 5v5 ranked match on Switchyard. Cyan and Amber each had one full game window in Chrome, with eight additional Chrome profiles connected through the game's WebSocket. There were no bots. All checks ran on a local Windows package with temporary storage. No game clock, score, rating or incoming message was overridden.

| Draw | Duration across ten clients | Action | Pass XP per player |
| --- | --- | --- | --- |
| 1 | 90,000–90,052 ms | Next round | 0 |
| 2 | 90,037–90,038 ms | Next round | 0 |
| 3 | 90,122–90,134 ms | Play again | 25 |

Both main windows showed the same result and focused the correct restart action. Both result cards and live announcements said **Series drawn**. The server completed the match at the third 0–0 draw, even with no series winner. All ten rating responses recorded a draw at 1000 with delta 0. All ten agreed on the match and round transitions. Pressing Enter started a different ranked match at round 1 with a clear history. Two players then joined a Casual 1v1, with the series and rating display hidden, score at zero and slot 18 available to Amber. Earlier draw results and pass XP persisted.

`summary.json` summarizes the seven checkpoints. `report.json` retains observed HUD labels, per-seat state without identifiers and screenshot digests. Shots are 1280 × 800 Chrome views of local demonstration rooms.

The server DLL SHA-256 was `06350a1b40ca07c448261bcd4b9b147811da65362765bf1c88418bef43d056ff`. The browser client SHA-256 was `bfc2183e26ed6ae6ead2bb5b3687b613275ddd209601858277d09d5be638262b`.

Run from the repository root. The offline verifier uses only standard Python. A fresh capture needs Python Playwright, Chrome and a trusted local Windows build. It takes approximately five minutes and replaces scratch evidence.

```powershell
$dir = '.local-check/roundtrip-final/ranked'
python -I -B game/qa/roundtrip_ranked_verify.py
python -B game/qa/roundtrip_ranked.py .local-check/roundtrip-r2
python -I -B game/qa/roundtrip_ranked_verify.py $dir
```

This run checks the local all-draw path. A split series with a nonzero win margin, external hosting and network interruption require separate checks.
