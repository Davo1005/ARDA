# Pinroll · Resonance

The musicians have hidden their call in a brass drum on both faces of a field radio. Read the five ivory inlays from left to right, ending at the red crank. Across the square, the AI relay repeats four identical pulses. The empty fifth socket is the way through.

[Compare 280 pairs](index.html) · [Play the silent exercise](heads/index.html) · [Follow the story](story/README.md) · [Inspect the jar](jar/README.md) · [Check combat and routes](checks/README.md) · [Next investigation](bowl/README.md)

## Starting elsewhere

Install Git, the .NET 10 SDK and Python 3.10 or later. Use [START-HERE](../../../../context/START-HERE.md) to clone or update the project. From the checkout root, start the game. In a second terminal run the check.

```powershell
python tools/run_local.py --port 5081
python -B game/qa/pinroll_smoke.py --url http://127.0.0.1:5081
```

The check uses Python's standard library and the recorded Pinroll hashes. Omit the URL for an offline checkout. Open the local [gallery](index.html) in a browser to compare the front and back of the radio. Use **Հետևից** to see why the handle moved and **Մինչև** for the old view. The **Կուժը** tab covers Dyer’s Cut. In the [exercise](heads/index.html), each answer comes from the measured height of the next pin. The exercise has no sound or network dependency.

## Play

- In [Resonance](http://127.0.0.1:5081/?world=rio-de-janeiro) choose **Beat the loop → Radio lane → Speaker bank → Carrier loop → Centre strip → Send call**. Each time, compare the next mark with the one to its left. **Retry pin** preserves earlier choices. **Read pins** returns to the drum. **Play again** starts a new call. Both returns still restore the original view.
- In [Dyer’s Cut](http://127.0.0.1:5081/?world=marrakesh) choose **Find the forgery → Hidden jars → Dyed screens → Water census → Census lens → Smooth → See original**. Keep 2× and close the journal to see all the controls. Compare the gold ring with **Notched**. Opening **Field journal** can still make the outer panel scroll. The [journal experiment](jar/README.md#separate-open-journal-study) remains separate.
- Ambient sound and footsteps start silent. Each saved choice is respected independently. Touch tests used Chrome emulation. Device testing remains open.

## What changed

The new brass rails and dark seats frame the musicians' uneven rhythm. The radius of each head increased from 0.037 to 0.049 in panel coordinates. The [five measured heights](checks/regression.json) match on both faces. The rear handle parks upright, clearing the neighbouring plaque by 20.98 mm at the grip. At 288 × 136 and 1× the front heads contribute 15–16 strong pixels each, up from 6–8. The rear grip went from zero to 18. [All 16 settings](heads/README.md) improved. The red handle and the fifth pin remain separate.

Only the radio mesh changed, from 740 to 806 faces. The [scene comparison](views/comparison.json) covers 224 pairs. The 160 radio views changed. The 64 views at the receiver, bank and strip remained identical. Only **Five beats** changed among the [144 atlas images](atlas.json). The [raw comparison](plates.json) found 2,959 different pixels before WebP compression. The [new atlas entry](../../../work/full-game/PrismYard.Server/wwwroot/assets/sector-atlas/20-crew-now.webp) retains the original camera.

The [public tour comparison](story/tour.json) covers 140 visits per build across keyboard and touch in WebGL and Canvas. The speaker bank postcard matched exactly. At 1× some distant scenery also varies between repeats on the same build. The tight drum comparisons and 2× postcards avoid that ambiguity. On desktop the single-choice story footer can still need scrolling.

The [jar comparison](jar/tour.json) changed 11 of 152 poses. All ten previously overflowing desktop 2× WebGL views and the corresponding Canvas control now fit. The other 141 retained their controls and dimensions. The renderer and camera code are unchanged. Ten journal-open cases still need scrolling. At 1120 × 790 this amounts to 78 px.

## Verification

The [release](release.json) changes three production files. Only Resonance changed revision. The [clean launch](portable.json) used 1,319 tracked inputs and matched 1,237 package assets. Both player ports and the preview agreed on 1,145 HTTP files, all 24 arenas and the server assembly. The [radio replay](live.json) and [jar replay](jar/live.json) cover both player ports. On another computer 5081 alone is sufficient. Local databases, private profiles and schedules stay on their original computer.

Both teams retained cover, the 1.1 m deck and 104 routes. The two builds matched on 15,594 sampled positions, 129,056 fixed shots, 7,808 moving shots and 128 first contacts. Independently clocked room totals varied. All 64 matched schedules agreed. One existing Amber pursuit contact remains. See [the full report](checks/README.md).

## Local drawing times

[Recorded measurements](timing.json) cover the front, rear and original radio approach. Each mode uses 864 frames per build across 144 blocks. Values are finish times in milliseconds. Paired changes use block medians. The control repeats the older build. These measurements describe this local browser and machine.

| Renderer | Waystitch median / p95 | Pinroll median / p95 | Paired change | Control |
| --- | ---: | ---: | ---: | ---: |
| WebGL 800 × 450 | 4.90 / 7.90 | 4.90 / 8.10 | 0.000 | -0.025 |
| WebGL 360 × 204 | 2.70 / 5.00 | 2.65 / 4.70 | 0.000 | 0.000 |
| Canvas 640 × 360 | 210.35 / 413.40 | 210.60 / 410.00 | +0.150 | -0.250 |

Canvas showed long waits in both builds. The median call to render the scene took 19.8 ms before and 19.9 ms after. The test then calls `getImageData` to force the browser to return one pixel. The median wait after rendering Pinroll was 2.9 ms at the front, 306.15 ms at the rear and 294.05 ms on approach. The same views in the control took 2.9, 283.8 and 316.9 ms. The front ran first in both passes. Camera and run order may both contribute. Gallery checks overlapped part of the first pass. Long waits recurred in the second pass.

A [separate run](pacing.json) used one visible page in headless Chrome, one draw per `requestAnimationFrame` and no forced pixel reads. At 640 × 360 in Pinroll, 432 Canvas callbacks took 19.6 ms median to render. The median interval between callbacks was 19.8 ms and p95 was 21.2 ms. It used detail level 1 and both zoom levels at all three cameras, in forward and reversed order, after six warm-up frames per block. Run `python -B game/qa/pinroll_pacing.py capture` with Pinroll on port 5081 to repeat it without replacing the archive. This measures browser callbacks in a moving scene with no combatants. Actual device presentation and the cause of the long synchronous reads remain unverified.

## Repeat

With Pillow, Python Playwright and Chrome installed, run the following from the Pinroll checkout. The last two tests rebuild the gallery and the note coordinates from recorded evidence. The [comparison instructions](checks/README.md) explain how to run both game builds.

```powershell
python -B game/qa/pinroll_views.py verify
python -B game/qa/pinroll_cost.py verify
python -B game/qa/pinroll_pacing.py verify
python -B game/qa/pinroll_heads.py verify
python -B game/qa/pinroll_story.py verify
python -B game/qa/pinroll_jar.py verify
python -B game/qa/pinroll_bowl.py verify
python -B game/qa/pinroll_viewer.py
python -B game/qa/pinroll_quiz.py
```
