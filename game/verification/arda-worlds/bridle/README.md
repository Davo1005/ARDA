# Bridle · December 22, 2026 in Yerevan

[Compare eight poses](index.html) · [MP5-SD in Switchyard](room/repeat/cyan-mp5-sd-travel.webp) · [UMP-45 in Switchyard](room/repeat/amber-ump-45-travel.webp) · [Earlier 3D viewer](../remainder/index.html#24)

The player and the private server use [9f188f0a080e](https://github.com/Davo1005/ARDA/commit/9f188f0a080ece96378adc9382298d8c437c1220). The previous game build was [Anchor](../anchor/README.md). This is a local candidate. Public hosting, domain, email, storage, access and distribution clearance are still open.

## In the game

Refresh the [local player](http://127.0.0.1:5081/) with Ctrl+F5. Pick the MP5-SD or UMP-45, fire, then press **R**. The support hand moves with the magazine while the other hand stays on the grip. The two models have different grips and paths. Switch away during the movement and return to see the original ammunition count. A completed reload takes 1,100 ms or 1,160 ms respectively. Reduced motion keeps the pose still.

![MP5-SD during the magazine change](room/repeat/cyan-mp5-sd-travel.webp)

The six [changed client modules](media.json) reuse the existing meshes. Marking the faces and edges of the magazine lets the renderer move them independently. A longer cuff covers the wrist through the movement. The worker loads the requested model and finish on demand. The foreground renderer takes over on a failed import. No server rules, maps, illustrations or audio files changed. Background sound and footsteps start off. Existing sound choices persist.

## Evidence

* [Pose sheets](poses/bridle/summary.json) cover 22 variants, both teams, two scales and eight points per run. All 704 worker frames matched the foreground path. All 704 reduced-motion samples remained at rest. At 31% the magazine is visible in transit. By 44% it has cleared the frame. Completion and interruption recover the initial pose.
* [Worker faults](worker.json) compare normal and failed imports against the same sequence of weapon changes. [Framing](edges/checks.json) and [the previous run](edges-before/checks.json) each cover 1,122 poses for 17 firearms without cuts. Only the two selected slots changed in the [entry](entry.json), [draw](matrix.json), [preload](preload.json) and [210 finish](skins.json) checks. Portraits stayed identical.
* [Live pair](room/isolated/summary.json) checks the local player's draws, the server's count and the observer's count through a canceled reload, a completed one and a fresh shot. [Room trials](rooms.json) and [reconnect trials](handoff.json) each recorded 1,332 shots across 17 firearms. The latter included 68 seat returns. [Six 8v8 sessions](wss.json) each accepted 576 shots. [HTTPS](https.json) used local mail.
* [24 maps](worlds.json) matched the prior gameplay results on both teams. There were 384 starts, 2,368 fixed bot visits without wall contacts and six contacts across 384 chases, matching the baseline. [Cover](cover.json), the five modes, 21 equipment slots, the AWP sight, automatic fire, touch controls and audio were retested. Touch tests used Chrome emulation. Physical phones still need a pass.

## Timing

The entries below measure time between consecutive browser samples within each reload. The last column measures the weapon draw call alone. All values are milliseconds.

| Run | Median | 95th percentile | Longest gap | Draw 95th percentile |
|---|---:|---:|---:|---:|
| [Anchor](room/before/summary.json) | 18 | 19 | 22 | 0.1 |
| [Bridle, concurrent tests](room/after/summary.json) | 18 | 20 | 100 | 0.1 |
| [Concurrent repeat](room/repeat/summary.json) | 18 | 21 | 152 | 0.1 |
| [Isolated repeat](room/isolated/summary.json) | 18 | 21 | 22 | 0.1 |

The isolated run did not reproduce the two long gaps. Profile both builds under equivalent load before drawing a conclusion about the cause. These figures do not establish sustained 60 FPS.

## Recheck from the repository root

The first command checks the stored evidence, module hashes and both receipts without a browser. The second also checks the running player, including all 64 pinned files.

```powershell
python -I -B game/qa/bridle_check.py
python -I -B game/qa/bridle_check.py --port 5081
python -I -B game/qa/verify_web_package.py --commit 9f188f0a080ece96378adc9382298d8c437c1220 --checkpoint bridle
```

On the build machine the [player](player.json) and [internal server](internal-server.json) archives are under `../ARDA-Verified-9f188f0/`. Keep the internal package private. The live directory is a separate copy. The previous player remains in `.local-check/anchor-final/live` for rollback. Stop only an idle loopback instance before switching directories. Leave the profile in place and verify the selected version against its own checkout.

To collect a new sample, use a clean player extraction with its SHA256SUMS, Python Playwright and Chrome. Write to an unused local directory.

```powershell
$game = ".local-check/bridle-final/player"
$proof = "game/verification/arda-worlds/bridle/player.json"
python -B game/qa/bridle_room.py $game .local-check/recheck-room --receipt $proof --travel
python -B game/qa/bridle_pose.py $game .local-check/recheck-poses --receipt $proof --compare game/verification/arda-worlds/bridle/poses/anchor/summary.json
python -B game/qa/bridle_worker.py $game .local-check/recheck-worker.json --receipt $proof
```
