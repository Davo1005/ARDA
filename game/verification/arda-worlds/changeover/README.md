# Changeover · 22 December 2026, Yerevan

[Compare sign-in, M4A4 frames and timings](index.html) · [Player ZIP](player.json) · [Internal server ZIP](internal-server.json) · [Release plan](../../../../tasks/engineering/release-dec24.md)

Game commit [c35b855981c6](https://github.com/Davo1005/ARDA/commit/c35b855981c6e0620e3309ce32505bf1408a6156) changes `client.js`. The [file inventory](release.json) and [media check](media.json) retain the previous map revisions, weapon art, rules, audio and 24 stories. The build machine holds both ZIPs in `../ARDA-Verified-c35b855/`. [Repeat builds](reproduced.json) matched byte for byte.

## An account check fails while a seat is held

Both players joined a local Harbor room in Chrome, fired and lost their sockets in turn. The browser returned HTTP 503 once for the acting player's identity request. The peer stayed connected and watched the empty seat. We also injected a 503 during each player's first Join as a control.

| Observation | [Halfturn](retry-start/summary.json) | [Changeover](retry-end/summary.json) |
|---|---|---|
| First Join succeeded on retry | 2/2 | 2/2 |
| Return tried the account service again on the next click | 0/2 | 2/2 |
| Players who needed a refresh to reclaim the seat | 2 | 0 |
| Loaded rounds before firing, after firing, on return, after firing again | 12, 11, 11, 10 | 12, 11, 11, 10 |

The old client left an attempt pending even though the button was enabled. Failures before the socket opens now use the same cleanup as a connection failure. A cancelled or superseded attempt cannot take that path. Each successful return rotated the seat proof. Each observer heard two shots. Leaving explicitly cleared the return option. In a [longer outage](retry-outage/summary.json), three additional consecutive failures per seat also allowed a retry from the same tab.

## The server restarts with a different map revision

We replaced a closed Pivot installation twice on a disposable loopback address. The first experiment moved to [Halfturn](tabs-start/summary.json), the second to [Changeover](tabs-end/summary.json). Each used two temporary accounts, a shared room, the Depot map and the M4A4 Cable Crossing finish. We kept browser storage and the account files during each upgrade.

* Cyan kept the old document open. Both trials needed two extra actions to switch from registration to sign-in and return from the profile. Refresh an older page once to load the fix.
* Amber refreshed after the restart. The previous version also needed both actions. The new version opened sign-in and restored the lobby draft automatically after successful authentication.
* The previous room was gone. Both players joined a fresh room, fired and confirmed the same ammo and shot sequence. The new map revision matched the welcome, live state and rendered scene. All 239 sampled frames across the two experiments showed the expected hand. The saved finish matched its reference pixels on both teams.
* The sign-in captures show blank forms with input areas masked. The play captures use the game canvas. No player credentials or seat proofs are included.

[Ranked recovery](recovery.json) separately compared Halfturn and Changeover using ten temporary profiles, two series and three snapshot restores. Preferences persisted across those restarts. Weather and footsteps start off.

## Timing comparison of the preceding two packages

The rendering work landed in [Halfturn](../halfturn/README.md). The following measurements pair **Pivot f020eda** with **Halfturn fc2404a** on desktop Chrome 159. They isolate the prior rendering changes from this client fix. We ran the browser trials serially before the candidate regression suite. The [3× AWP](serial/scene/order.json) and [M4A4 reload](serial/reload/order.json) orders were A, B, B, A. The [interrupted reload](serial/interrupt/order.json) and [frame interval](serial/gaps/order.json) orders were B, A. Both teams took part.

| Median time in milliseconds | Pivot | Halfturn |
|---|---:|---:|
| M4A4 first rotation during reload, full arena | 53.15 | 6.65 |
| Foreground weapon in the same four turns per build | 45.00 | 0.10 |
| 3× AWP WebGL return, full arena | 6.10 | 4.40 |
| Interval following that WebGL draw | 17.20 | 17.40 |
| 3× AWP software return, full arena | 15.25 | 13.15 |

A separate test held the reload pose fixed while the browser clock ran normally. It recorded 96 trials per build across both motion settings and four preparation conditions. The table uses the median time between callback entries for 12 standard-motion trials per row. [Pivot samples](serial/gaps/1/summary.json) and [Halfturn samples](serial/gaps/0/summary.json) also contain fixed-size controls, browser timestamps, reduced motion and draw times.

| First size change | Pivot, ms | Halfturn, ms |
|---|---:|---:|
| Both sizes resident | 54.75 | 17.70 |
| Second size missing | 80.50 | 78.85 |
| Worker blocked | 39.10 | 33.75 |
| Simulated 2 GiB | 47.00 | 49.55 |

The largest gain required a ready image. Uncached sizes still stalled and the low-memory simulation ran slightly slower. These samples cannot establish physical phone latency or a general frame rate.

## Candidate checks

[Worlds](worlds.json) covers 384 starts on 24 maps, both teams, 3,072 races, 384 bot pursuits, 150 cover checks and 2,211,840 visibility samples. No starting seat was exposed. Six pursuit contacts remained. The longest room contact lasted 0.45 s. First-second travel from rest measured 5.40 m walking, 7.22 m sprinting, 2.85 m crouched and 8.52 m sprinting with the knife.

[17 firearm rooms](rooms.json) produced 1,332 shots and 102 reloads. [68 authenticated returns](handoff.json), [equipment](equipment.json), [finishes](skins.json), [reloading](reload-end/summary.json), [interruption](interrupt-end/summary.json), [local HTTPS](https.json) and [local WSS](wss.json) are tied to the new archives. An initial parallel reload run missed the required animation sampling window. We repeated the check with less contention and kept the same acceptance thresholds.

Public release still needs founder-provided hosting, address, access, persistent storage, production mail, distribution permission and external client checks. Real phones remain untested.

## Recheck

Run from the repository root with Python 3.10 or newer. Supply a port only for a running copy of the matching player package.

```text
python -I -B game/qa/changeover_check.py
python -I -B game/qa/changeover_check.py --port 5081
```

For new captures use Windows, .NET 10, Chrome, Playwright and fresh output directories. PLAYER arguments below are unpacked player installations. ZIP_DIR arguments contain a verified player ZIP and its verification.json. Use the matching player.json for each RECEIPT. Run the serial comparison by itself.

```text
python -B game/qa/changeover_pair.py PIVOT_PLAYER HALFTURN_PLAYER SERIAL scene reload interrupt gaps
python -B game/qa/changeover_retry.py HALFTURN_PLAYER HALF_RECEIPT BEFORE
python -B game/qa/changeover_retry.py PLAYER RECEIPT AFTER
python -B game/qa/changeover_retry.py PLAYER RECEIPT LONGER --repeat
python -B game/qa/changeover_tabs.py PIVOT_ZIP_DIR HALFTURN_ZIP_DIR FIRST
python -B game/qa/changeover_tabs.py PIVOT_ZIP_DIR CURRENT_ZIP_DIR SECOND
```
