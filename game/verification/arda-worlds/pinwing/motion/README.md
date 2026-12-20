# Coil Market · the two doorway turns

Pinwing exposes the courier in **36 of 38** previously invisible successful views on both renderers. The two remaining cases are at the kitchen, looking at a crouched rival. At the umbrella yard the [same first-person angle before](before/return-hidden-webgl.webp) and [after](after/return-hidden-webgl.webp) goes from 0 to 124 changed RGB pixels. The [Canvas view](after/return-hidden-canvas.webp) has 121.

## Three measurements

1. **Room damage.** The room accepts the same 38 initial offsets in both builds. The target is a cylinder with a 450 mm radius. At the kitchen, heading 107 passes 449.99 mm off centre. The pulse enters the cylinder 4.299 m along the horizontal path. Its first opaque scene intersection is 5.279 m away.
2. **Mesh contact.** Continue each native ray beyond the first entry and intersect the actual posed body, including the outfit and excluding the carried weapon. Originally all 38 rays missed the triangles. Now 26 hit the dressed torso 81–199 mm beyond cylinder entry. Ten yard headings still miss the mesh despite having visible pixels. At the kitchen the nearest vertex remains 9.1 mm to one side of the ray. The standing eye line also meets a tile on the near wall. Neither posture exposes the courier at the original kitchen position.
3. **Pixels.** A visible sample can be away from the aim point. At 480 × 270, WebGL uses nonzero actor alpha after scene depth. Canvas uses a nearer depth than the empty scene. Separate rig passes measure body including hands and vest, hands alone and the weapon alone. These isolated masks overlap and should not be added. Every hand and weapon mask matched. Body coverage never shrank in the 656 recorded views.

## First appearance while moving

At 60 Hz the shooter steps sideways for 16 updates, then reverses input through update 51. Momentum and collisions determine when the player actually turns. Each frame starts from the same fresh 16-seat room and repeats the commands up to that tick before firing. The rival holds the original stance and heading. The table gives the first tick with any body pixel, or the first return after losing sight. S and C mean standing and crouched, shooter first. Values separated by a slash are WebGL and Canvas.

| View and input | First hit or reopening | Inkflight | Pinwing |
| --- | ---: | ---: | ---: |
| Kitchen SC, −1 | 0 | 6 | 3 / 4 |
| Kitchen CC, −1 | 0 | 6 | 3 |
| Kitchen SC, +1 then reverse | 32 | 34 | 33 |
| Kitchen CC, +1 then reverse | 41 | 44 | 42 |
| Yard SS, +1 | 0 | 7 | 0 |
| Yard CS, +1 | 0 | 7 / 8 | 0 |
| Yard SS, −1 then reverse | 30 | 34 | 29 |
| Yard CS, −1 then reverse | 32 | 39 / 40 | 31 |

The first [kitchen body view on the old route](before/lane-first-webgl.webp) at tick 6 grows from 7 to 89 RGB pixels [on the same frame](after/lane-first-webgl.webp). The held weapon first appears at tick 11 and hands at 16 on this track. The yard tracks expose no isolated hand or weapon pixels.

The [comparison](comparison.json) includes all 12 tracks and mask hashes in the matching compressed files. The 656 measurements per build comprise 624 frames on the six posture combinations at kitchen heading 107 and yard heading 103 in both directions, plus 32 other initial headings. Both tracks count their own start. Of 430 successful readings, invisible body counts fell from 149 to 14 on WebGL and from 153 to 15 on Canvas. All remaining examples are at the kitchen. A single sample does not establish recognition.

## Scope and replay

The [room ledger](room.json.gz) stores the identical outcomes of 90,688 shots per build. There are 832 movement and posture states with 109 headings each. At the selected headings 3,948 rows have a target entry. The remaining 212 trials at the exact 450 mm tangent have no entry and remain misses in the full sweeps. The original [400 direct and 108 offset controls](../../inkflight/edges/README.md) retain clear geometry to entry. The counter still ends at X = 51.465 m, leaving the same 310 mm opening.

The photographs are unmodified 640 × 360 frames with the held item and a single rival, using the published renderer at a fixed 4,500 ms. Their labels refer to baseline ticks. `hidden` is tick 0, `first` is the baseline mask onset and `open` is tick 12. RGB changes compare against a second frame without the rival. Bounds are left, top, right, bottom with the last two exclusive. Geometry and mask keys use site, fixture number, rival team, stance, initial input sign, tick and heading. Each mask record contains WebGL and Canvas counts followed by the corresponding full-frame mask hashes.

From the repository root, serve Inkflight on 5081 and Pinwing on 7200. Use .NET 10, Python with Playwright, Pillow, NumPy and Chrome. Run in order with the same scratch directory. The diagnostic rig exports and selective face omissions run only in measurement pages. The ordinary photographs use no browser overrides.

```powershell
$out = '.local-check/pinwing-motion/check'
python -B game/qa/pinwing_motion.py before --package .local-check/inkflight-live --url http://127.0.0.1:5081 --output $out
python -B game/qa/pinwing_motion.py after --package .local-check/pinwing-live --url http://127.0.0.1:7200 --output $out
```

Use `python -B game/qa/pinwing_motion.py seal --output $out` to recheck the captured data without opening a browser.
