# Coil Market · Goldfold repair wall

[Paired measurements](timing.json) · [Samples](samples.json.gz) · [Repeat and verify](../../../../qa/loomshade_mural.py)

The courier, umbrella and scanner cost **0.900 ms** together in the close view. Each of four runs was positive (+1.100, +0.900, +1.350 and +0.300 ms). Against the rebuilt no-op they cost 0.850 ms overall, also positive in every run. At the gate the corresponding medians were 0.000 and 0.075 ms. The envelope alone showed no reliable penalty. Keep the figures. Removing them would erase 158,842 pixels of the story.

The no-op itself varied from −0.625 to +0.500 ms across wall runs. The measurements include submission and a GPU wait. They apply to this desktop and do not predict player frame rates. Different omissions can change overdraw, so the rows do not add up.

| Temporary omission | Triangles | Repair wall, ms | Gate, ms | Wall pixels | Gate pixels |
|---|---:|---:|---:|---:|---:|
| No-op | 0 | +0.025 | -0.050 | 0 | 0 |
| Counter and lantern signs | 317 | +0.200 | -0.175 | 0 | 0 |
| Skyline and rain | 214 | +0.525 | -0.575 | 173,942 | 40,719 |
| Courier, umbrella and scanner | 326 | +0.900 | 0.000 | 158,842 | 6,160 |
| Left seal | 52 | +0.150 | +0.250 | 0 | 877 |
| Right seal | 52 | -0.100 | +0.150 | 0 | 11,604 |
| Envelope | 35 | +0.050 | -0.025 | 10,837 | 409 |
| All three emblems | 139 | 0.000 | -0.900 | 10,837 | 12,890 |
| Whole mural | 679 | +0.750 | +0.175 | 341,600 | 58,437 |
| Fish gate print | 440 | +0.250 | -0.050 | 0 | 2,926 |

The first row is a no-op. The two images below are the untouched Loomshade publication on this desktop. Pixel counts compare one fixed frame at the centre bearing. Timings use a small yaw sweep. An object can remain in the draw buffer outside the picture.

| Repair wall | Gate |
|---|---|
| ![Repair yard mural](shelter.webp) | ![Gate control](gate.webp) |

## Method

The [original wall test](../../shutterfin/README.md) measured an isolated mural. This repeat uses the same standing camera, 1× at 800 × 450, high detail and synchronous WebGL readback on an Intel UHD 770. The Gate camera looks west along the yard. Full lighting and the solid wall stay in place. The game, artwork and player settings on disk are unchanged.

One tab loads the actual game without interception. A second marks face ranges and rebuilds the same scene without removing any faces. Each remaining tab privately omits one group, keeping the original baked shadows. The two main runs repeat the old groups in opposite creation orders. Two more runs in opposite orders isolate each winged seal and the envelope. All four runs include the figures, the entire mural and a separate fish gate print control.

Each camera uses 16 matched six-frame blocks per launch. Each of eight tabs leads once in each drawing direction. This gives 6,144 timed frames, excluding warmups and still pictures. Each table entry is the median of the paired differences between six-frame medians. Positive values mean the published game took longer. The report repeats the comparison using the rebuilt tab as reference. Its `full` label identifies the rebuilt no-op and `published` identifies the untouched game.

An initial forward run overlapped another job and was repeated after the other three runs. The table uses the quiet repeat. The counter and lantern signs now have 317 triangles together, up from 289 in the earlier profile. The mural still has 679.

## Next check

The head-on view cuts off both winged seals. Only the small dark chevron on the envelope connects it to the two gold seals seen along the yard. Try a brighter wax centre with the same dark chevron. Check the connection from both bearings at phone width while keeping the courier, eye and umbrella intact.

## Repeat

Use the Loomshade publication on its own port with Chrome, Python 3.10+, Playwright and Pillow. From the repository root run

```powershell
python -B game/qa/loomshade_mural.py capture http://127.0.0.1:7255 .local-check/mural-repeat
python -B game/qa/loomshade_mural.py seal .local-check/mural-repeat .local-check/mural-repeat/report
python -B game/qa/loomshade_mural.py verify game/verification/arda-worlds/loomshade/mural
```

The final command runs offline. It checks both published images and the samples against their digests, checks the load orders and counts, and recomputes every timing summary.
