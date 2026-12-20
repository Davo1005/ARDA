# Sealwake · Tideglass Works

[Հայերեն դիտիչ](index.html) · [Starting elsewhere](#starting-elsewhere) · [Published files](release.json) · [Whole-game checks](checks/README.md)

The machines have severed the tow rope. Two crew boats carry water across the pool, guided by the three gold drops on the working gate. Once the player chooses **Check seals**, light catches the third drop on the flask waiting under the gate. The boats can arrive and wait without giving that confirmation early.

| Before | After |
|---|---|
| ![Middle drop in shadow](glass/before-1120-2.png) | ![All three gold drops](glass/after-1120-2.png) |

[Open the enlarged comparison](index.html) from a local checkout. Drag across the centre of the float. The first tab compares the same successful stop at two zooms on three screens. The second shows both mistakes and the full route. The third compares four private steering rules in Salt Archive.

## Starting elsewhere

For a new computer start with [the project handoff](../../../../context/START-HERE.md). Install Git, Python 3.10+ and the .NET 10 SDK. From the repository root on a clean main branch run the following in PowerShell.

```powershell
git pull --ff-only origin main
python tools/run_local.py --port 5081
```

Open [Tideglass Works](http://127.0.0.1:5081/?world=tideglass-works). Follow **Explore world → Send water → Find loop → Read gauge → Track rope → Tow line → Three drops → Send pair**. Wait for both boats to arrive. Choose **Check seals**, save a postcard and try **Replay**. In a second terminal run the [standard-library check](../../../qa/sealwake_smoke.py).

```powershell
python -B game/qa/sealwake_smoke.py --url http://127.0.0.1:5081
```

Omit the URL for a file-only check. These checks describe Sealwake. When a newer release is in use, follow its entry at the top of the handoff.

## What ships

[Explore](../../../work/full-game/PrismYard.Server/wwwroot/client.js) passes the confirmation on the current ferry pose. [The water carriers](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/tideglass-works/water-run.js) add two faces behind the net on the bank side of the gate. The original die, brass collar and rope stay in place. Reduced motion puts the boats at the gate immediately. The seal still waits for the player's check.

- [Six paired views and twelve postcards](glass/README.md) cover the dark and bright seal. Sixty-one sampled progress values retain the two wakes, both hulls and the towlines. Each [keyboard and touch run](tour/tour.json) covered 28 visits including the jam, the closed gate, rewind, replay and a new run. [Raw observations](tour/steps.json.gz) include camera and route details.
- [Two 8v8 rooms](routes/README.md) tested the direct transition from checking the seals to combat. Both builds retained the same recipients on 1,168 shots and agreed on 3,360 visibility measurements. The existing median gap of 1.625 s between the teams' arrival times remains. The [close-up](routes/detail.webp) and [rear view](routes/rear.webp) use cameras outside the playable boundary.
- [All 24 worlds](checks/regression.json) retained their static geometry, 384 starts, 150 cover objects, 2,368 movement visits, 384 chases, 22 walks and audio choices. Ambient sound and steps start muted. All [144 atlas files](atlas.json) are unchanged. [Three fresh views](plates.json) matched exactly. The [rail and loft controls](controls.json) matched on both releases.
- The [clean startup](portable.json) used 1,319 staged files and separate test data. The game serves the same 1,145 checked assets out of 1,237 uncompressed web files on each local port. The [live replay](live.json) exercised keyboard and touch after the switch.

## Rendering cost

[Runner](../../../qa/sealwake_cost.py) · [Summary](timing.json) · [Blocks](timing.json.gz)

The local Chrome test alternated two copies of Tuglight with Sealwake. Each copy rendered 864 measured frames per surface across the moving, docked and checked views. Both zooms, detail levels and load orders were included. Values are milliseconds to synchronized completion. The last two columns show the median of paired block differences.

| Surface | Earlier median / p95 | Current median / p95 | Paired change | Checked view change |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 2.0 / 3.2 | 2.0 / 3.2 | 0.00 | −0.05 |
| WebGL 360 × 204 | 1.0 / 1.4 | 1.0 / 1.4 | 0.00 | 0.00 |
| Canvas 640 × 360 | 6.3 / 7.2 | 6.3 / 7.0 | 0.00 | −0.05 |

At the smallest 1× view the change covers eight pixels. The viewer offers a 5× enlargement. Actual recognition and timing on a physical handset remain unmeasured.

## Next investigations

[Opal Viaduct](post/README.md) tests a stronger divider between the two foil strips. [Salt Archive](salt/README.md) tests the ally's latest command with a 1.20 m threshold. This removed 34 closer passes on the recent sweep at the cost of 85 earlier arrivals per order. An older A6 pass still reaches 121 mm. Both studies remain in QA.
