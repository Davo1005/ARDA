# Echofoil · release checks

[Results](regression.json) compare Turnleaf with Echofoil. All 24 map revisions changed when the shared sky artwork and its new file entered the version manifest. Each native server read each asset package independently. These four combinations produced four distinct revisions per sector and identical collision walls, starting coordinates and headings for every team slot. The served layouts and combat meshes also matched.

## What changed on screen

Of 12 Breakwater views, the normal zoom at Water tug from the quay and Transfer hose changed colour for both teams. Loading only the earlier sky module on the new client recovered the 32 earlier colour hashes from those views. All 72 depth masks matched in the actual builds, standing and crouched. WebGL and Canvas both distinguished occupied from empty views.

The new [material check](../../../../qa/echofoil_draw.py) waited for image callbacks in a focused page. Both Rosevault sweeps saw all eight materials and recorded 657 submissions, 1,860 ranges and 3,069,420 vertices. Across 24 sectors the two renderer implementations matched on 480 frames with the same scene inputs. We also checked 139,152 floor samples and 48 lighting views. The static comparison isolates geometry and culling. The separate actor test includes the sky.

## Routes and controls

- Each publication passed 31 live rooms. The 384 starts, 150 cover positions, 3,072 opening races and 2,368 fixed bot visits matched. All 384 pursuits arrived with six existing contacts. Of 2,211,840 sight samples, 596,772 were clear.
- Each renderer completed 288 initial moves with no blocked entrances. The 144 bridge traversals matched over 20,530 steps. The 286 directed paths matched over 196,788 frames. Twenty-two guided walks retained 76 stops and 98 saved states.
- Breakwater retained 120 routes and 64 controlled room windows. All 37 player fields matched across 53,260 observations. Room checks included 120,336 shot trials, 7,808 moving shots and 122 additional direct shots. Real-time room sample counts vary.
- On emulated touch screens we checked 10 atlas journeys and 12 crew-log cases per release, including delayed and failed requests, revision resets and a return after 11 choices. Both tug zooms kept a 288 × 211 frame on a 320 × 568 screen. Pins survived reopening and their exports retained the original bytes.
- Ambience and footsteps started silent. All four saved combinations worked, alongside mute, hidden-page cutoff and the silent return to the waiting room.

## Package and timings

We compared 3,109 web assets, including 22 updated atlas images. The final stylesheet adjusted the tried-choice mark on small touch screens. Only the stylesheet and its compressed copies changed in the web package between R2 and R3. The server binaries matched byte for byte. We kept the R2 recordings, refreshed the served catalog and repeated the Salt Archive history journey in both renderers on R3.

Four alternating pairs of fresh native processes replayed all 2,368 fixed visits. Median elapsed time went from 1,797.19 to 1,766.31 ms. Median CPU time went from 1,906.25 to 1,867.19 ms. Breakwater elapsed time went from 111.25 to 109.59 ms. These are local simulation timings. They exclude browser rendering and network costs.

## Repeat

Serve the two publications independently. The [driver](../../../../qa/echofoil_checks.py) uses .NET 10 SDK, Node 22+, Python, Playwright, Pillow and Chrome. Run it from the repository root with a new scratch folder. It writes `verified/regression.json` there.

```powershell
python -B game/qa/echofoil_checks.py .local-check/turnleaf-r3 .local-check/echofoil-r3 .local-check/echofoil-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7333
```
