# Pinion route and match checks

[Results and build identities](regression.json) compare Homewake against Pinion. The 23 map files, shared layout and 144 atlas images matched byte for byte. Switchyard uses a built-in map.

## Rosevault

Both teams visited the waiting room, clockmaker’s shop and jar yard standing and crouched. Every start kept its door and shelter returns, 416 and 96 in all. Each patrol covered 53 legs. The 32 approach tracks matched at all 12,354 samples. The 92,160 directional sight samples retained 45,664 visible results.

* First sight coincided with both teams’ first hits. In the platform lane this was tick 20 standing and tick 32 crouched. In the carriage lane the corresponding ticks were 17 and 24.
* The 1,952 moving shot tests sampled four room configurations. Of 488 full-room shots, 280 reached the intended opponent, 204 reached another opponent and four missed.
* The two builds agreed on all 32,976 stationary shots. The west approach passed with zero new hits or recipient transfers. The [strict check](../../fourfold/damage.json) still fails on the original 456 centre hits. C1 and C5 each aimed at A7 and hit A3 in 228 roster and pose combinations. The validator requires those exact results and records both verdicts.
* In four 90-second rooms per release, bots used their devices and landed 48 impacts on other bots in Homewake and 53 in Pinion. The activity totals vary with scheduling. Separate deterministic shots used the same timings and positions.

## Return sign and station

The new sign faces the market lane. At 480 × 270, 15 lines crossed the corner in both directions. Three quality levels and four observer and opponent stance combinations gave 360 actor comparisons. Both releases produced identical alpha planes under each condition, with world depth enabled and with depth cleared. Using the live standing and crouched eye heights (1.33 and 0.95 m above the ground), 66 samples were hidden, 237 had a reduced pixel count and 57 kept their full pixel count. Of those 57, 24 also kept every alpha value when depth was applied. The floor probes matched.

* The walk from Platform exit to Clockmaker’s bench and Potters’ lane passed with keyboard and emulated touch. Returning from a detour, replay and reload worked. Radio link and Sorter pause preserved close-ups and both exits.
* Call train kept all 30 choices and 50 visits per width at 320 and 1120 pixels. The Waymark window matched at 15 timestamps in each of WebGL and Canvas, including the reduced motion endpoint.
* The two renderers each retained 56 station views. The controls checked the relay, clock and cabinet at both zooms and three levels of detail. All 216 station actor masks matched.

## Other routes

* All six Salt Archive orchard paths retained their 240 states. The six Rain Gardens nursery runs preserved both seed orders and all 72 steps. The nine downloads on each build matched the corresponding live frames.
* The 24 maps kept 150 cover positions, 2,368 bot visits and 3,072 distinct opening assignments. The 286 directed paths matched over 196,788 camera frames. The 22 guided walks kept all 76 stops and 9,002 camera frames. Selected routes passed another 9,780 combinations of checkpoint and heading.
* The 144 station frames and 144 actor probes matched. Static renderers agreed on 480 frames. Both widths opened all 72 atlas pairs, travelled to their marked viewpoints and returned. Each of the 24 original story buttons restored the same starting view after a visit.
* Ambience and footsteps began off. Independent choices persisted. Mute and hidden-page controls stopped playback.

## Cost on desktop Chrome

[Inspections](inspection.json) used six fixed Rosevault cameras at 1× and 2×. Over 288 samples per build, the median moved from 11.9 to 12 ms and p95 from 16.7 to 16.8 ms.

[Match replay](replay.json) used [Waymark’s 16-seat recording](../../waymark/rosevault.json.gz) with [Waybill’s layout proof](../../waybill/performance.json). All 144 frames matched actor identities and all 12 image checkpoints matched actor coverage and static alpha. The sampled world and static images were byte-identical. Across 132 timed frames, using the median of three runs per frame, p50 was 2.2 ms in Homewake and 2.2 ms in Pinion. The p95 moved from 3.74 to 3.2 ms. Static GPU p95 moved from 2.9 to 2.75 ms.

Individual replay passes varied across the three runs. Whole-frame p95 ranged from 2.80 to 7.60 ms for Homewake and from 3.20 to 7.94 ms for Pinion. The small paired difference does not demonstrate a speedup.

Both tests ran at 800 × 450 on High. CPU wall time includes WebGL finish. The fixed views also read back one pixel. Static GPU time came from a separate pass. These measurements include scheduling noise and exclude the optional Explore animation, physical handset latency and screen scanout.

## Reproduce

Serve both builds locally with separate data folders. Use the .NET 10 SDK, Python with Playwright, Pillow and NumPy, Chrome and Node. Keep the GPU free for the last two measurements. The [market corner check](../../../../qa/pinion_regression_lane.py) uses the game’s camera height and compares the complete alpha plane for every actor. The [runner](../../../../qa/pinion_regression.ps1) serializes the independent checks. Run from the repository root.

```powershell
./game/qa/pinion_regression.ps1 -Before .local-check/homewake-quay -After .local-check/pinion-clock -Old http://127.0.0.1:5081 -New http://127.0.0.1:6962
```

The [validator](../../../../qa/pinion_regression.py) rechecks the saved samples and regenerates the three reports. Keep both package directories and the scratch captures available.

```powershell
$work = '.local-check/pinion-regression'
python -B game/qa/pinion_regression.py $work "$work/native/sealed" .local-check/homewake-quay .local-check/pinion-clock "$work/verified"
```
