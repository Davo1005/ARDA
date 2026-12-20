# Starboard · Spindle Quay

[Հայերեն դիտիչ](index.html) · [Two-player replay](index.html#motion) · [Start on another computer](../../../../context/START-HERE.md)

From **Explore world → Harbour walk**, follow the twin sails up the market ramp. The water crew’s shield now sits 55 mm lower at the top. The lower edge stays in place. The gold lip still marks the protected side of the ramp. The prints on both sides move down 27.5 mm and keep their original size. The quay windbreaks and the window gauge are untouched.

In the [eleventh frame](index.html#motion) a standing player is looking down toward a crouching rival. At 2× in WebGL, the visible area rises from [1,008](sight/before/webgl-2-north-11-1-SC.webp) to [1,201 pixels](sight/after/webgl-2-north-11-1-SC.webp). At 1× it rises from 1,606 to 1,655. Use the slider to move another 10 cm up the ramp. The room now blocks the shot even though part of the head is visible.

## Choosing the height

* [Seven render trials](trial.json) include the 750 mm control. A 700 mm panel recovered 1,251 pixels across 112 clear 1× WebGL views. At 695 mm the gain was 1,374. Raising the lower edge with the same top gave no additional gain.
* [Twenty-four geometry trials](routes/README.md) found two room shots with no matching cover at 691 mm. At 695 mm the highest sample has 3.298 mm of sheet above it. All 120,456 stops and 2,368 openings on the fine grid remain marked or clear as appropriate. The 288 room shots kept the same 24 hits.
* [Visibility](sight/README.md) improved for 14 of the 36 previously reduced silhouettes in 1× WebGL and 12 in Canvas. One in each setting regained its entire earlier area. None of the 112 clear targets shrank at either zoom. On the reverse approach, eight previously hidden heads now peek above the edge at 1×. Select the last tab at 1× in the replay to see the small fragment at the top of the screen. All eight lines still stop shots.
* [Matched views](views/comparison.json) include 14 standing cameras and four detail cameras in WebGL and Canvas. The uphill detail camera is lowered to show the print. Only the market vertices of the guard changed height. The [offline viewer](viewer.json) checks all 36 scenery pairs, 68 walking pairs and 16 stationary pairs at widths of 320 and 1,260 pixels.

## Small Canvas playback

[Full frame history](cadence.json.gz) · [Summary](cadence.json) · [Original observation](../sailframe/README.md#long-intervals)

Chrome ran one visible page at a time at 360 × 204. Filigree, Starboard and a fresh Filigree page ran in both orders with the camera order reversed. Each view got ten warm-up frames and 108 measured frames per pass. The draw loop made no forced reads. The table shows median milliseconds inside the render call, median wait after it, and maximum wall time between callbacks. Each cell has 216 observations.

| Camera | Filigree | Unchanged control | Starboard |
|---|---|---|---|
| Threshold | 7.9 / 9.6 / 18.5 | 8.1 / 9.55 / 18.7 | 7.3 / 10.3 / 23.2 |
| Stairs | 7.1 / 10.55 / 18.9 | 8.8 / 8.85 / 21.3 | 8.6 / 9.1 / 36.6 |

None of the 1,296 intervals reached 200 ms. The longest callback gap occurred on the stairs and included a 36 ms draw. Variation between the two Filigree passes limits conclusions about smaller differences. The earlier pause remains unexplained.

* [Rendering controls](weather.json.gz) match in both builds across 28 stills and 67 motion frames. The tests cover player masks, doorway rain, the stair climb, depth, colour, stance and magnification. The [ray test](../../../qa/sailframe_rays.mjs) passed 792 central and offset samples.
* [WebGL timing](timing.json) used separate 800 × 450 pages, six views, two magnifications, three quality levels, two load orders and a readback. Across 1,728 draws per build, the median stayed at 4.1 ms and p95 moved from 5.9 to 5.8 ms. These local timings measure synchronized completion.

## Release and reproduction

[Gameplay checks](checks/README.md) cover both teams, all 24 sectors, the 22 walks and 98 saved states. The 160 workshop arrivals across five fixed rates were contact-free. All 384 pursuits across the whole game completed with six existing contacts. Ambience and footsteps start off. Players’ saved choices persisted. [Keyboard and touch](live.json) both completed Market ramp, Stitched sail and Quay landing, including resume and replay.

The [release](release.json) follows Filigree at `99fcfe490aa4`. Only [repair-loft.js](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/cape-town/repair-loft.js) changed in the player. The Spindle Quay revision is `11178f71309a`. All three current [atlas pictures](atlas.json) matched. A [clean source launch](portable.json) used 1,319 tracked input files and verified all 24 revisions. Both local player ports served the same 1,145 checked resources from 1,237 packaged assets.

The quick check uses Python 3.10 or later with the standard library. Start the game with `python tools/run_local.py --port 5081`. In a second terminal at the repository root run the following commands. Omit `--url` for the offline archive alone.

```powershell
python -B game/qa/starboard_smoke.py --url http://127.0.0.1:5081
python -B game/qa/starboard_cadence.py verify
python -B game/qa/starboard_routes.py verify
```

Fresh captures need Chrome, Playwright and Pillow. Use isolated local data for both publications. Supply a Filigree server at 5081 and Starboard at 7240 for the following example. The rain check also starts the published Filigree executable on loopback port 7266. Run timings without concurrent captures. Fresh measurements overwrite the corresponding timing reports.

```powershell
$before = 'http://127.0.0.1:5081'
$after = 'http://127.0.0.1:7240'
$out = 'game/verification/arda-worlds/starboard'
python -B game/qa/starboard_trial.py $before "$out/trial.json"
python -B game/qa/starboard_views.py $before $after "$out/views"
python -B game/qa/starboard_viewer.py
node game/qa/sailframe_rays.mjs
python -B game/qa/starboard_rain.py .local-check/filigree-sealed $after .local-check/starboard-weather
python -B game/qa/starboard_cost.py $before $after "$out/timing.json"
python -B game/qa/starboard_cadence.py capture --before $before --after $after
```
