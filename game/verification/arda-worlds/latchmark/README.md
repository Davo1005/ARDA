# Latchmark · The locked channel

Open the [Armenian viewer](index.html) from a local checkout. Drag the divider across the rail or select the enlarged view. Switch seats and compare step 320 with 321. To see the later opening, choose the waiting route. The third tab shows why the largest seal was rejected. The fourth tab covers two private studies at Salt Archive.

## Released at Rime Ferry

Amber 8 approaches the automated sluice almost parallel to the stone bank. Its padlock disappears at that angle. The [new clamps](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/stockholm/icewire.js) repeat the lock on both sides of the southern crossing, 2.52 m from the centre. The original gold pairs remain. The scene gains 60 decorative faces. Collision, bullets, bot logic, the tour and player audio settings remain unchanged.

- [Five placements](views/README.md) were compared on the original bank and player cameras. On narrow WebGL the ten Amber 8 views went from zero visible shackle pixels to 14–23. The selected clamp leaves the opposing figure visible.
- [Native movement and visibility](routes/README.md) match at 12,526 positions and on all 10,020 player-mask comparisons. The first clear shot stays at 321 while moving and 322 when Cyan 7 waits. Three WebGL views at steps 399–401 have small contrast differences. No silhouette or visible pixel count changes.
- [All 24 worlds](checks/README.md) keep 384 starts, 150 cover points, 22 walks and 2,368 fixed visits with no wall contacts. The six existing contacts in 384 pursuits remain. At Rime Ferry all 80 fixed visits and 16 pursuits stayed clear. Both teams arrived first 64 times each. New sessions start with ambience and footsteps silent. Saved preferences still apply.
- [All 144 atlas images](atlas.json) match. The [three present-day views](plates.json) are identical before compression. The [release](release.json) changes only Rime Ferry. See the [fresh checkout](portable.json), [keyboard and emulated touch walks](live.json) and [viewer checks](viewer.json). Physical phone testing remains open.

## Local rendering

Each page drew 864 measured frames per mode in 144 six-frame blocks. The three pages used both load orders and every drawing order. The second Chalkline page provides a control. Four moving or waiting sequences replay steps 316–327. Two other cameras sweep the southern corners. Times include synchronous readback on this machine. Part of the test overlapped local verification work.

| Renderer | Median ms before → after | 95th percentile ms | Paired median change ms | Control change ms |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 2.9 → 2.9 | 4.7 → 5.0 | +0.05 | 0.00 |
| WebGL 360 × 204 | 1.4 → 1.4 | 2.4 → 2.3 | 0.00 | 0.00 |
| Canvas 640 × 360 | 19.3 → 19.05 | 23.3 → 23.4 | 0.00 | 0.00 |

[Summary](timing.json) · [Recorded blocks](timing.json.gz) · [Timing driver](../../../qa/latchmark_cost.py)

## Private studies

[Salt Archive movements](salt/README.md) cover 725 schedules in each planning order. The steering pilot lengthened seven close passes per order. The viewer plots both flagged encounters and gives the minimum separation and total duration below 90 cm. [The missing record](slip/README.md) explores the blank cabinet end near these encounters. Both studies remain outside the released game.

## Starting elsewhere

Install Git, the .NET 10 SDK and Python 3.10 or newer. From the repository root on this revision run the following.

```powershell
python -B game/qa/latchmark_smoke.py
python tools/run_local.py --port 5081
```

In another terminal run `python -B game/qa/latchmark_smoke.py --url http://127.0.0.1:5081`. This checks the running map catalog and rail module. [Visit Rime Ferry](http://127.0.0.1:5081/?world=stockholm).

For the optional evidence checks install Pillow and Playwright with Chrome available.

```powershell
python -B -X utf8 game/qa/latchmark_views.py verify
python -B -X utf8 game/qa/latchmark_routes.py verify
python -B -X utf8 game/qa/latchmark_salt.py verify
python -B -X utf8 game/qa/latchmark_cost.py verify
python -B -X utf8 game/qa/latchmark_slip.py
python -B -X utf8 game/qa/latchmark_records.py
python -B -X utf8 game/qa/latchmark_viewer.py
```

To record timings again, serve separate Release builds of Chalkline (`84955bc8`) and Latchmark, for example on 5081 and 7249 during the comparison. Run `python -B game/qa/latchmark_cost.py capture --before http://127.0.0.1:5081 --after http://127.0.0.1:7249 --out .local-check/latchmark-cost-repeat`. The deployed local game uses 5081 and 5080 for the same Latchmark version.
