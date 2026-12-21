# Selvedge sidearms · December 22 in Yerevan

[Replay the two pistols](index.html) · [Inspect the sleeves at 5×](edges/comparison.png) · [See the shot in a room](room-after/cyan-five-seven-shot.webp) · [Previous game](../../filament/README.md)

The [local player](../player.json) and [private server](../internal-server.json) use [3cf1d6c85b82](https://github.com/Davo1005/ARDA/commit/3cf1d6c85b820766c80926b10e90af75eefb2168). The four build manifests sit beside the original [Spindle Quay archive](../index.html). This directory contains the sidearm evidence. The public host, address, storage, production email, access and permission to distribute assets remain open.

## What changed

Fire once with Five-SeveN or P250. Press **R** while strafing and hold **Shift** as you move into a sprint. Near the middle of the reload, the right sleeve used to end abruptly above the bottom edge. Lowering the wrist rotation from 0.29 to 0.245 radians keeps the cut end outside the frame. The Tec-9 retains its independent 0.29 rotation. The change touches one presentation file. Server rules, ammo, recoil, sounds, art, model buffers and maps are unchanged.

![The previous sleeve and corrected sleeve at the same screen coordinates](edges/comparison.png)

The [offline viewer](index.html) shows 65 captured positions per weapon, team and build. It opens on the cyan pair at 44%. Scrub the timeline or play at full, half or quarter speed. A fixed Gyumri background makes the hand movement easier to compare. The three images below the controls come from a separate two-player match in the depot.

## Results

The checks overlap. Each row counts its own samples.

| Check | Before | Now |
|---|---:|---:|
| [Movement across 21 slots](edges/summary.json), visible cuts in 1,068 poses | 16 | 0 |
| [Two pistols walking and sprinting](edges-before/summary.json), 1,560 samples | 90 | 0 |
| [Six display sizes](film-after/summary.json), 1,560 projected positions | 248 | 0 |
| [Base model and ten paints per pistol](pose-after/summary.json), 176 sprint samples at 40% and 44% | 176 | 0 |
| [All 17 firearms](transitions-after.json), 19,206 samples during jumps, landings, crouching and running | 126 | 0 |

* The edge test transforms opaque source borders into viewport coordinates and flags penetration over two pixels. The closest border in the six-display replay stayed at least 3.345 pixels outside. The 960×540 frame hashes at all eight shared checkpoints agree with the independent movement test. The other five sizes use the actual submitted drawing matrices. The paint test separately measures any exposed edge at two scales.
* The smallest visible pistol silhouette during the walking and sprinting test decreased from 9,385 to 9,102 pixels. The minimum clearance from the sight stayed at 61.72 pixels. Other slots, the four scoped views and all 792 non-reload images in the pistol paint test remained identical. Reduced motion used static poses. The [paint sheet](pose-after/cyan.webp) shows the animated movement. [All 792 split layers](layers.json) and [their composites](composites.json) match Filament.
* [Before](room-before/summary.json) and [after](room-after/summary.json) each used two authenticated Chrome clients and recorded eight shots, four cancellations by switching to the knife, four successful retries and matching ammunition and cues. The combined wrist and sprint angle changed from −425 to −380 milliradians. [Six other weapons](moving/summary.json) passed moving taps and held shots, including four intentional presses during cooldown.
* [17 firearm rooms](rooms.json), [68 authenticated returns](handoff.json), [six 8v8 sessions](wss.json) with 576 accepted shots each, five modes, scope, touch and [saved sound preferences](sound/summary.json) passed. The [private HTTPS](https.json) check used local mail. The browser exercises do not establish physical handset, speaker or public network behavior.
* [All 24 maps](worlds.json) retained both teams' routes, cover, sight and speed measurements. From rest, first-second travel was 2.85 m crouched, 5.40 m walking, 7.224 m sprinting and 8.524 m sprinting with a knife. Fixed bot visits recorded zero wall contacts in 2,368 visits. The same six contacts remain in 384 pursuits.
* [Both rebuilds](reproduced.json) matched byte for byte. [Three isolated restorations](recovery.json) verified ten Ranked profiles, XP, ratings and audio. The active profile stayed intact.

## Reproduce

The first command checks tracked evidence offline. The second checks the local player and 64 served files. The build machine keeps both ZIPs in `../ARDA-Verified-3cf1d6c/` and serves `.local-check/selvedge-final/live` on ports 5081 and 5080. The previous installation is `.local-check/filament-final/live`. Keep the current profile when switching idle installations and keep the server ZIP private.

```powershell
python -I -B game/qa/selvedge_check.py
python -I -B game/qa/selvedge_check.py --port 5081
python -I -B game/qa/verify_web_package.py --commit 3cf1d6c85b820766c80926b10e90af75eefb2168 --checkpoint selvedge
```

To capture again, use a verified extraction, Python Playwright, Chrome and an unused output path.

```powershell
$game = ".local-check/selvedge-final/player"
$proof = "game/verification/arda-worlds/selvedge"
$out = ".local-check/sidearm-replay"
New-Item -ItemType Directory -Path $out
python -B game/qa/selvedge_edges.py $game "$out/edges" --receipt "$proof/player.json" --compare "$proof/sidearms/edges-before"
python -B game/qa/selvedge_pose.py $game "$out/pose" --receipt "$proof/player.json" --compare "$proof/sidearms/pose-before/summary.json"
python -B game/qa/selvedge_room.py $game "$out/room" --receipt "$proof/player.json"
python -B game/qa/selvedge_film.py $game "$proof/player.json" "$out/film"
python -B game/qa/selvedge_transitions.py $game "$proof/player.json" "$out/transitions.json"
```
