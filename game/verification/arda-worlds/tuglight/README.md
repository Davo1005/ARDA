# Tuglight · Breakwater

[Հայերեն դիտիչ](index.html) · [Start on another computer](../../../../context/START-HERE.md) · [Release](release.json) · [24 worlds](checks/README.md)

The crew can now tell from the tug that their water arrived. Look at the pane just left of the yellow fish. Raising the correct flag reveals a turquoise drop and two waves. Lowering it clears the glass. The timer, the fish, the risk of diverting water to the AI and the player's choices are unchanged.

![The receipt on the wheelhouse after raising the flag](water/1120-water-2x.webp)

## Starting elsewhere

Use Git, Python 3.10+ and the .NET 10 SDK. From the repository root on a clean main branch, run the following in PowerShell. The [handoff](../../../../context/START-HERE.md) includes first clone instructions.

```powershell
git pull --ff-only origin main
python tools/run_local.py --port 5081
```

Open [Breakwater](http://127.0.0.1:5081/?world=harbor) and select **Explore world → Follow the sand → Signal tug → Fish → Tug glass → Raise flag**. Try 1×, 2× and **Save postcard**. Lower the flag and replay. In a second terminal run the [standard-library check](../../../qa/tuglight_smoke.py) for this release.

```powershell
python -B game/qa/tuglight_smoke.py --url http://127.0.0.1:5081
```

Without `--url` it checks the files directly. Later releases have their own check at the top of the handoff. The [offline viewer](index.html) opens from a checkout without a server. Its first tab compares matching delivered frames, its second covers both choices and both errors, and its last shows a separate steering experiment.

## What changed

[The Explore client](../../../work/full-game/PrismYard.Server/wwwroot/client.js) copies the harbor pose for this single story step. [The scene](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/harbor/scene.js) calls [the glass painter](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/harbor/sounding.js) at render time. The painter builds 20 opaque polygons once, reuses them, and skips active matches and rear views. The static meshes, cover, audio defaults, movement, weapons and server code are unchanged. Seven lines of the adjacent glaze handler now use LF with identical code.

- [Photographs and rain](water/README.md) compare three screen sizes at two zoom levels. The six postcards match the visible canvas. The [keyboard and touch runs](tour/tour.json) each follow 19 visits including retries. [Full observations](tour/steps.json.gz) include the camera and available walking space.
- [Shots and sight](routes/README.md) compare both teams, 440 shots and 3,192 actor masks. All 294 observed 8v8 frames after leaving the delivered view were clear. The earlier cabinet interception remains reproducible. Shots aimed at C2 can reach the edge of C1's collision disk while C1 is hidden.
- [Whole-game tests](checks/regression.json) cover 384 starts, 150 cover objects, 2,368 route visits, 384 pursuits, 22 walks and the sound preferences. The [three harbor views](plates.json) matched exactly. All [144 atlas files](atlas.json) retain their digests. The [rail and loft controls](controls.json) matched on both builds.
- [Clean startup](portable.json) used 1,319 staged files and separate test data. Both local ports served the same 1,145 checked assets out of 1,237 uncompressed web files. The [route replay](live.json) completed on each port after the switch.

## Performance

The [runner](../../../qa/tuglight_cost.py) alternated two Goldtrace sessions with Tuglight. Each session rendered 864 measured frames per surface over the hose, pump and delivery views. Both loading orders, both zooms and two detail levels were used. Rows show local render completion times in milliseconds, including synchronization. The paired delta is the median of differences over matched blocks. Chrome touch emulation gives no physical handset timing.

| Surface | Earlier median / p95 | Current median / p95 | Paired change | Delivered view change |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 3.1 / 5.1 | 3.1 / 5.0 | 0.00 | 0.00 |
| WebGL 360 × 204 | 1.3 / 1.8 | 1.3 / 1.8 | 0.00 | +0.05 |
| Canvas 640 × 360 | 14.7 / 20.8 | 14.6 / 20.6 | −0.05 | −0.05 |

[Summary](timing.json) · [Samples](timing.json.gz) · [Viewer checks](viewer.json)

## Still in QA

[Tideglass Works](ferry/README.md) already shows the two moving bottles. The completed tow and Check seals share the same image. [A private trial](seal/README.md) catches the light on the central gold seal only after inspection. The [Salt Archive veto](salt/README.md) still leaves 34 closer passes per order in the new sweep. Both experiments remain outside the player build.
