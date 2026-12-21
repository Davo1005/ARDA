# Filament · December 22 in Yerevan

[Compare the reload frames](index.html) · [Tec-9 in motion](input-after/cyan-tec-9.webp) · [Six weapons](pose-after/cyan.webp) · [Previous version](../pendulum/README.md)

The [player](player.json) and [private server](internal-server.json) are built from [0922bdae7987](https://github.com/Davo1005/ARDA/commit/0922bdae7987442c4b7b20e9e2531f8862c0a0f9). Both are local. The public host, address, persistent storage, production mail, access and distribution approvals are pending.

## Check the surface in play

Refresh the [local game](http://127.0.0.1:5081/) with Ctrl+F5. Equip the Tec-9, fire once and press **R**. Watch the metal near the rear sight and the glove seam as the left hand moves. In the [comparison](index.html), select **31%** and switch between the error map and the game colors. The orange pixels mark differences against a full-camera render at the same pose. The counter covers the full frame. The viewer shows a crop, with linked 3× magnification.

The renderer separates the receiver, supporting hand and magazine during a reload. Previously the material pass took its coordinates from the corner of each cropped layer. A crop could reassign the entire noise pattern, including at the instant the layers separated. Each crop now carries its position in the full camera into that pass. Rasterization, depth probes, geometry, buffer sizes, timings, projectiles and audio settings stay the same.

| Test | Pendulum | Filament |
|---|---:|---:|
| Cropped layers differing from a full render out of 792 | 352 | 0 |
| RGB differences counted by pixel across those layers | 15,687,569 | 0 |
| Pixels differing across 96 moving composites | 785,444 | 0 |
| Tec-9 at 3.01%, cyan, 720 | 49,134 | 0 |
| Tec-9 at 31%, cyan, 720 | 100,043 | 0 |

* [Before](layers-before.json) and [after](layers-after.json) include AK-47, M4A4, MP5-SD, UMP-45, Galil AR and Tec-9. Each has its base finish and ten paints at two scales for both teams. The reference renders the same faces across the full camera and crops after shading.
* The independent Chrome check replays each actual transform with that reference. [Before](grain-before/summary.json) and [after](grain-after/summary.json) agree on every reference digest. At 2.99%, before separation, both builds have a one-level difference in one color channel of one Tec-9 pixel per team at 720. This is the same on both builds when replaying the Canvas transform as one matrix. The unchanged outside controls include 48 samples.
* [2,904 poses](pose-after/summary.json) retained opacity masks, origins and transforms. Color changed in 968 moving poses. A magazine can be out of view, so some moving frames remain identical. All 1,584 unsplit samples stayed identical. Worker, foreground and reduced motion paths were exercised. [The cache](cache.json) and [worker recovery](fault.json) also passed. All [210 finish previews](skins.json) stayed identical.

## Controls and release checks

[Before](input-before/summary.json) and [after](input-after/summary.json) each cover 12 weapon switches on two clients during continuous crouched strafing. Six holds and six taps yielded 18 target shots plus four setup shots. Four deliberate presses during cooldown produced no shot. The first command after equip took 2.9 to 9.5 ms in the candidate harness. These loopback measurements include automation overhead. They do not measure end-to-end player latency.

![A two-player capture while moving in the depot](input-after/cyan-mp5-sd.webp)

* [Two paired reload tests](room-after/summary.json) and [two more](compact-reload/summary.json) matched actor and observer, cancellations and retries. [Seat returns](rejoin.json) preserved ammunition and cues. Only the expected magazine digest changed, matching the independent 720 layer for each rifle and team.
* [17 firearm rooms](rooms.json), [68 authenticated returns](handoff.json), [six full 8v8 exercises](wss.json) with 576 accepted shots each and [private HTTPS and test mail](https.json) passed on loopback. Five modes, AWP, touch, focus, hold and release, and [saved sound choices](sound/summary.json) were retested. Physical hardware and production network tests remain open.
* [24 maps](worlds.json) retained the same movement, cover, sight and route results on both teams. From rest the first second covered 2.85 m crouched, 5.40 m walking, 7.224 m sprinting and 8.524 m sprinting with a knife. There were zero wall contacts on 2,368 fixed bot visits and six contacts across 384 chases.
* Both [independent rebuilds](reproduced.json) matched byte for byte. [Rollback](recovery.json) ran three restorations on disposable copies with ten Ranked profiles. Ratings, XP and audio survived. The active profile stayed unchanged.
* **Open visual issue.** [The movement sweep](edges/summary.json) found [the same sleeve edges](edges/contact.png) on Five-SeveN and P250 in both versions. During a sprint with lateral movement, the sleeve meets the image edge in 16 of 1,068 poses. There were 150 affected border pixels in total. A separate wrist adjustment is under review. The four scope comparisons remained identical.

## Reproduce

Both ports serve `.local-check/filament-final/live` on the build machine. The previous installation is `.local-check/pendulum-final/live`. Keep the current profile when switching between idle installations. The ZIPs are under `../ARDA-Verified-0922bda/`. Keep the server ZIP private.

Run the first command from the repository root for the offline check. Add the port to verify all 64 served files. The final command rebuilds the player from the pinned game revision.

```powershell
python -I -B game/qa/filament_check.py
python -I -B game/qa/filament_check.py --port 5081
python -I -B game/qa/verify_web_package.py --commit 0922bdae7987442c4b7b20e9e2531f8862c0a0f9 --checkpoint filament
```

To repeat the captures, use a verified extraction, Node, Chrome and Python Playwright. Choose an unused output directory.

```powershell
$player = ".local-check/filament-final/player"
$proof = "game/verification/arda-worlds/filament"
$out = ".local-check/filament-replay"
New-Item -ItemType Directory -Path $out
node game/qa/pendulum_layers.mjs $player "$proof/player.json" "$out/layers.json" --all
python -B game/qa/filament_grain.py $player "$proof/player.json" "$out/grain"
python -B game/qa/filament_pose.py $player "$out/pose" --receipt "$proof/player.json" --compare "$proof/pose-before/summary.json"
python -B game/qa/filament_edges.py $player "$out/edges" --receipt "$proof/player.json" --compare "$proof/edges-before"
python -B game/qa/filament_input.py $player "$out/input" --receipt "$proof/player.json"
```
