# ARDA on a new computer · December 22

[Compare Lisbon and both Yerevan players](index.html) · [Start on a new computer](../../../../context/START-HERE.md) · [Release queue](../../../../tasks/engineering/release-dec24.md)

## What changed

The source launcher now keeps Ranked and moderation data with the selected `--data-dir` profile. On [the previous revision](https://github.com/Davo1005/ARDA/commit/00e37e54464e3fd0a16195aba994be5abb2fabeb), two temporary paths supplied by the test shell both received databases outside that directory. With [the launcher fix](https://github.com/Davo1005/ARDA/commit/c24d9afc73b2be02102bdc1adea7ec557461949f), neither path received a file. The same isolated runs ignored a test owner, restricted mailbox, alternate loopback endpoint and missing pricing override. They used the normal local mailbox. Ordinary starts retain their previous settings. The user's OS profile and SDK caches are still available to the child process.

## Clean GitHub checkout

| Files at `c24d9afc73b2` | Count | Uncompressed file bytes |
|---|---:|---:|
| Complete tree | 102,970 | 12,467,291,989 |
| Game, context, finance, launcher and Git's parent files | 1,398 | 77,497,592 |

The [sizes](size.json) describe tracked contents before building. Pack files, local build outputs and network traffic are excluded. We compared the full Git tree with entries present in the sparse index and their actual sizes. The trial used a fresh clone from GitHub under a path containing a space on the same Windows machine. A second computer and Linux remain untested in this run.

## What the trial covered

* Four real local launches used temporary ports and a disposable OS profile. Default startup and both regular launches returned the player build's 24 map revisions. In the house preview only Lisbon changed. Explore opened and closed on each Lisbon visit. A fixed camera above the square captured the two balcony designs. The first and last pictures were byte-identical. The checked-out scene, prices and Git status stayed unchanged.
* The [room report](transfer.json) covers two browser contexts and two local registrations in Yerevan. Each client reloaded and reclaimed its seat. Both started with ambient sound and footsteps off. One kept ambient sound at 40% with steps off. The other kept footsteps at 70% with ambient sound off. Each walked, fired once with the M4A4 and saw 12 rounds become 11. Both clients received one cue for each shot. Chrome was muted for the trial. Speaker output still needs a listening check.
* The [fresh run](worlds.json) used the verified player archive at `fefb406afd9c`. Both teams across 24 maps matched the prior movement, pace and visibility results. Checks covered 384 starts, 3,072 races, 150 cover cases, 2,211,840 visibility samples, 2,368 fixed bot visits and 384 pursuits. No starting seat was exposed. The same six pursuit contacts remained.

## Repeat

From a **full** checkout, run the offline verifier with Python 3.10 or later. Add `--port 5081` to compare to the running local copy.

```text
python -I -B game/qa/transit_check.py
```

To rerun the live transfer test in PowerShell, use Git, the .NET 10 SDK, Python with psutil and Playwright, and installed Chrome. Choose unused directories. This creates temporary accounts only on the child servers. It requires no external account or mail service.

```powershell
git clone --filter=blob:none --sparse --branch main --single-branch https://github.com/Davo1005/ARDA.git ".local-check/New PC/ARDA"
git -C ".local-check/New PC/ARDA" sparse-checkout set tools context finance game/work/full-game/PrismYard.Server
git -C ".local-check/New PC/ARDA" switch --detach c24d9afc73b2be02102bdc1adea7ec557461949f
python -I -B ".local-check/New PC/ARDA/tools/run_local.py" --check-drafts
python -B game/qa/transit_launch.py ".local-check/New PC/ARDA" .local-check/transfer-results
```

CO accepted the source transfer for local play. QA verified the launcher and room. Ops still needs to check both packaged launchers with inherited settings before the freeze. The two verified archives and the running game are unchanged. Publication still depends on hosting, mail, permissions and external testing.
