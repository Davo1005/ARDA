# Pendulum · December 22 in Yerevan

[Replay both reloads](index.html) · [Tec-9 in a room](room-after/cyan-tec-9.webp) · [Galil AR in a room](room-after/cyan-galil-ar-travel.webp) · [Six moving magazines](edges/comparison.webp)

The local [player](player.json) and [private server](internal-server.json) use [abfeb47bd2e5](https://github.com/Davo1005/ARDA/commit/abfeb47bd2e57c5097a661cb8fb83c59d18b08a5). The reference is [Escapement](../escapement/README.md). These are local builds. Public hosting, address, mail, persistent storage, access and distribution approvals remain open.

## What changed

Refresh the [game](http://127.0.0.1:5081/) with Ctrl+F5, select Tec-9 or Galil AR, fire and press **R**. The Tec-9 keeps its short camera as the left hand pulls the magazine down and across. The Galil tilts up and its magazine travels below the frame. The rim and recessed top emerge with each magazine. The right hand stays on the grip.

Switch to the knife during a reload, wait and switch back. The interrupted action leaves the ammunition count alone. A full reload takes 1,030 ms on Tec-9 or 1,350 ms on Galil AR. Reduced motion keeps the pose static. No change to server rules, sounds, default silence or saved sound choices.

![Tec-9 during a real two-player reload](room-after/cyan-tec-9.webp)

The offline replay has 65 positions per weapon, build and team. It uses captured game frames with seven poses per sequence matched against the [old](pose-before/summary.json) and [new](pose-after/summary.json) raw renderer hashes before WebP encoding. Use the slider to inspect a frame or play at quarter speed. The photo underneath comes from the actual Switchyard room. The replay opens from a checkout without a web server.

## What the tests found

* The ordinary 1,122 views on the earlier version missed a cut at the edge of the Tec-9 image. The [moving test](edges-before/checks.json) found it in 48 sprint frames. [The candidate](edges/checks.json) passed all 1,122 standard views and all 1,560 moving samples with zero cuts. The new test includes both teams at three sizes and follows 65 instants per path.
* The [two client trial](room-after/summary.json) and [repeat](repeat-after/summary.json) each cover four cancellations, four completed retries and eight shots. Both players saw the same state transitions and cues as in [the reference](room-before/summary.json). Across the consecutive [old](repeat-before/summary.json) and new runs, the 95th percentile between reload samples was 21 ms with a 24 ms maximum in each. Earlier parallel checks found longer gaps. These results do not establish a sustained frame rate on physical phones.
* All 187 catalogue portraits and muzzle tips matched the reference. The two weapons and twenty paints produced 704 matching worker and foreground poses plus 704 static reduced-motion poses. The Tec-9 idle image is identical. On Galil AR a longer offscreen cuff changes the buffer. Its visible bounds and aim clearance stayed the same, with one fewer pixel above the alpha threshold at scale 720.
* [Failed module tests](queue.json) exercised both new finish imports and six weapons in quick succession. The foreground fallback drew the same images. [Eight live switches](swap-after/summary.json) used the expected worker results. All 21 slots, 210 finishes and the [160 prepared surfaces](palette.json) were checked.
* [The first 17-room series](rooms.json) and [the repeat with 68 seat returns](handoff.json) passed. Six [8v8 sessions](wss.json) accepted 576 shots each. [Private HTTPS](https.json) used local verification mail. Five modes, touch controls, hold and release, automatic fire, the AWP sight and audio were retested.
* [24 maps](worlds.json) retained the same cover, visibility, routes and speed results for both teams. The player ran 384 spawn starts and 2,368 fixed bot visits without a wall contact on those visits. Six contacts remain across 384 chases.

## Layer size and color

[264 separate images](geometry.json) were rendered again against a full viewport in Node. The cropped canvases have the same occupied pixels, including the moving glove. Each row below measures the three RGBA buffers for one weapon, team and finish, before browser and GPU overhead.

| Weapon | Scale | Earlier allocation in the prototype | In this build |
|---|---:|---:|---:|
| Tec-9 | 512 | 4,041,536 bytes | 2,913,344 bytes |
| Tec-9 | 720 | 7,990,664 bytes | 5,759,744 bytes |
| Galil AR | 512 | 3,396,608 bytes | 3,396,608 bytes |
| Galil AR | 720 | 6,711,616 bytes | 6,711,616 bytes |

The Tec-9 saves about 28% of the prototype layer memory. The shader samples grain in local canvas coordinates. The largest mean absolute RGB difference between a cropped layer and an independently shaded full-canvas reference was 6.56 levels out of 255. Check texture alignment at the first and last moving frames before further artwork changes. Cropped worker and foreground results agree.

## Reproduce

From the repository root the first command checks stored evidence. The second also verifies all 64 pinned files against the local player. The build machine keeps the ZIPs under `../ARDA-Verified-abfeb47/`. Keep the internal ZIP private. The old player remains under `.local-check/escapement-final/live` for rollback. Retain the profile when switching idle instances.

```powershell
python -I -B game/qa/pendulum_check.py
python -I -B game/qa/pendulum_check.py --port 5081
python -I -B game/qa/verify_web_package.py --commit abfeb47bd2e57c5097a661cb8fb83c59d18b08a5 --checkpoint pendulum
```

To record new proof, use a verified extraction, Playwright, Chrome, Node and an unused destination. The supplied reference captures belong to the previous game.

```powershell
$player = ".local-check/pendulum-final/player"
$proof = "game/verification/arda-worlds/pendulum"
$out = ".local-check/pendulum-replay"
python -B game/qa/pendulum_room.py $player "$out/room" --receipt "$proof/player.json"
python -B game/qa/pendulum_pose.py $player "$out/poses" --receipt "$proof/player.json" --compare "$proof/pose-before/summary.json"
python -B game/qa/pendulum_film.py $player "$proof/player.json" "$out/poses/summary.json" "$out/film"
python -B game/qa/breech_views.py $player "$out/edges" --pendulum --compare "$proof/edges-before"
python -B game/qa/bridle_worker.py $player "$out/queue.json" --receipt "$proof/player.json" --pendulum
node game/qa/pendulum_layers.mjs $player "$proof/player.json" "$out/geometry.json"
```
