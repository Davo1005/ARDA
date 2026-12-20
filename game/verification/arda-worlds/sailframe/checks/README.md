# Sailframe · gameplay and camera checks

[Paired results](regression.json) compare Freewheel with Sailframe. Each published server ran on loopback with separate temporary player and social databases. The [Freewheel report](../../freewheel/checks/regression.json) supplies the reference hashes for fixed destinations, pursuits, opening races, moving sight and camera frames.

## What players see

All 24 arena responses match after removing the revision field. Eleven worlds include the shared renderer in their revision calculation. The other thirteen retain their archived renderer input. Across 3,097 files in each web package, only `world-renderer.js` and its Brotli and gzip versions changed. All 144 atlas images and the WebGL renderer file retained their hashes.

The three station cameras in each world are at the crew, cover and machine positions. Both publications produced the same 144 static frame hashes. The WebGL depth check compares five opposing character configurations per world at six settings, with a clear-depth control for every sample. All 720 visible masks and 720 control masks matched. The colour check adds a rival to a second render of each machine view. The 48 Canvas frames and the 48 WebGL frames matched the corresponding originals, including the visible contribution of the rival.

In separate WebGL checks, 480 static views matched the reference renderer. The checks covered 139,152 floor samples and 48 lighting headings. These are image and geometry comparisons. Browser frame timings are recorded separately.

## Spindle Quay

Both teams completed the standing and crouched circuits. The checks covered 136 routes, 24 room entries, 224 door returns and 70 bot legs. The largest doorway return error was 2 mm. On both approaches the workshop floor and the two ramps reached the expected 1.6 m height. The 40 sight checks included 16 clear and 24 blocked lines. All 256 spawn protection checks held. The quay also retained all 128 fixed visits and 16 pursuits with zero contacts, plus 160 loft visits at five movement rates.

The Harbour walk went from Market ramp to Stitched sail to Quay landing with a keyboard and with touch. The tests left the loft on a scenic detour, restored its exact checkpoint and completed the walk after resuming. Both builds also passed reload, replay and journal return.

## All 24 worlds

| Check | Result per build |
|---|---|
| Team starts and cover | All 384 seats, 150 cover positions, both ramps and ground routes |
| Fixed visits | 2,368 arrivals with one plan each and no wall contacts |
| Pursuits | 384 arrivals, the same six existing contacts as Freewheel |
| Opening races | 3,072 results matched across both team assignments |
| Moving sight | 276,480 positions, 2,211,840 decisions and 596,852 clear samples |
| Walks | 22 guides, 76 stops, 9,002 camera frames and 98 saved states |
| Route comparisons | 286 paths with 196,788 matching frames |
| Story exits | All 24 returned to the original view |

The live room suite ran 31 rooms per build. Event counts can vary with scheduling. Chrome started with ambience and footsteps silent. The tests exercised independent footsteps, turning in place, saved choices, mute, hiding the page and closing the waiting-room preview.

## Reproduce

Use Python 3.10+ with Playwright and Pillow, Chrome, Node 22+ and the .NET 10 SDK. From the repository root, supply the two publication directories and a fresh scratch folder. The runner starts its own QA servers on 7256 and 7259. The historical comparisons require the Freewheel build and the browser used for the reference images.

```powershell
python -B game/qa/sailframe_checks.py .local-check/freewheel-live .local-check/sailframe-live .local-check/sailframe-repeat
```

The [driver](../../../../qa/sailframe_checks.py) writes `verified/regression.json` in the scratch folder. The two stages can be run separately with `--stage before` and `--stage after`. To recheck completed captures and live responses without rerunning gameplay or opening Chrome, add `--suite verify`.
