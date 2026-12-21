# ARDA · Repeated rotation while reloading and using the 3× scope

[Compare both teams and frame sequences](index.html) · [Previous package](../crossfade/README.md) · [Player receipt](player.json) · [Internal server receipt](internal-server.json)

The local game at [f020edaab717](https://github.com/Davo1005/ARDA/commit/f020edaab717d668e23e51bcbe6d239480a1c8b8) keeps the previous size of the equipped weapon available across a turn. The key includes the team, slot and finish. This also works while the scope hides the weapon. An outdated queued reload can be dropped immediately. The worker can finish its current task, but if its hand has been evicted the reply no longer allocates layer canvases. The two client modules in [the manifest](release.json) changed. Server rules, maps, models, audio settings and firing cadence stayed the same.

## What changed in Chrome

The comparisons used packaged Windows builds on loopback in desktop Chrome 159. The earlier build was [dbd8768a3e7d](https://github.com/Davo1005/ARDA/commit/dbd8768a3e7d4a1a680c10c1d3c8505e48d2c002). The four live two-player matches per build included both teams with and without rotation.

| Observation | Earlier | Current |
| --- | ---: | ---: |
| [M4A4](reload-start/summary.json) hand rebuilds on six returns to a previous size | 6 | [0](reload-end/summary.json) |
| Reload worker submissions in the two rotating M4A4 runs | 8 | 2 |
| Combined hand preparation and painting on the six return frames | 55.7–95.0 ms | ≤0.2 ms |
| [AWP](scope-start/summary.json) hand preparation on the two 720 returns during reload | 45.3 / 44.4 ms | [0 / 0.1 ms](scope-end/summary.json) |
| AWP hand preparation on the two final returns | 38.6 / 43.1 ms | 0 / 0 ms |
| [Obsolete queued reloads](cache-start/summary.json) sent in five controlled cases | 5 | [0](cache-end/summary.json) |
| Layer bytes allocated by evicted replies in that case | 10,108,224 | 0 |
| Maximum observed bytes in retained hand and reload canvases | 106,542,160 | 107,348,920 |

The first unseen size still took 70.4–85.0 ms of M4A4 hand work. Zero means below the browser timer's resolution. Other tests ran concurrently. Whole-scene M4A4 render times on the six returns were 59.8–100.7 ms before and 68.6–177.8 ms after. The longest AWP frame gap rose from 66 to 138 ms across all trials. These samples establish reuse and lower hand work. They cannot establish an overall frame rate improvement. The memory sample includes up to 21 resident hands and excludes browser heap, worker buffers and GPU memory. Physical devices remain untested.

* **M4A4** — Both clients agreed on 12 shots and four reloads. Four viewport changes fell within each split-magazine animation. The control changed width by six pixels without changing the hand size. Both teams returned from 10/24 to 12/22 and fired down to 11/22. A first loaded run missed the three-layer timing window and failed the check. The repeat used the same assertions.
* **AWP** — The checks covered 16 rotations, eight shots, four reloads and 24 visible hand hashes. The 3× sight stayed centered and hid the weapon. Both clients agreed on ammo and cues. The viewer shows the first visible frame on leaving zoom. The table measures preparation on the subsequent return to 720.
* **Cache** — Ten worker tests compared 38 sets of receiver, magazine and support images with independent renders. All matched. [Prior-size retention](memory-end/summary.json), [quick turns](turn-end/summary.json), [direct joins](direct-end/summary.json), [rejoins](return-end/summary.json) and [worker failure](fault.json) were also checked.

## Local release checks

[All 24 maps](worlds.json) matched the [baseline](baseline/worlds.json) on both teams, including 384 pursuits, 3,072 races, 2,368 bot visits and 2,211,840 moving visibility samples. The six existing pursuit contacts remain. No spawn seats were exposed and no fixed-route wall contacts appeared. The [364 cover views](cover.json) used WebGL and software rendering. [Movement](after/motion.json), [3,468 poses](edges-end/summary.json), [210 finishes](skins.json), [first frames](first-end/summary.json), [Gun Game](ladder-end/summary.json), [respawns](respawn/summary.json) and [delayed firing](delayed/summary.json) passed. Background sound and footsteps start off. Saved choices persist.

[Private rooms](rooms.json) covered 17 firearms and 1,332 shots. [Seat transfers](handoff.json), [HTTPS](https.json), [WSS](wss.json), [two builds of each ZIP](reproduced.json) and [ten-profile recovery](recovery.json) passed. The first recovery run failed the audio preference assertion after the final restore. The repeat used new disposable installations with the same checks. Keep an eye on preference restoration under load.

The archives stay on the build machine in `../ARDA-Verified-f020eda/`. Public delivery still requires the founder's hosting project, access, address, persistent storage, production mail, distribution clearance and external checks.

## Recheck

Run from the repository root. Omit the port for offline verification. To take new browser samples on Windows, use Chrome, Playwright, the extracted player ZIP and its corresponding receipt, with a different fresh output folder for each test and build.

```text
python -I -B game/qa/pivot_check.py
python -I -B game/qa/pivot_check.py --port 5081
python -B game/qa/pivot_reload.py PLAYER RECEIPT RELOAD
python -B game/qa/pivot_scope.py PLAYER RECEIPT SCOPE
python -B game/qa/pivot_cache.py PLAYER CACHE --receipt RECEIPT
```
