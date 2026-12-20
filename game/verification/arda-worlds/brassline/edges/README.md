# Brassline • Shots at the edge of cover

**Claywing and Brassline agree on all 23,544 occupied shots per build.** They also agree on every field in the 332 detailed traces, including movement, first solid contact and target distance. The two situations have different causes. These checks preserve the existing game rules.

## Rosevault · hitting an unseen opponent

Each of the ten previously blind directions stops a centre shot. Turning the shooter slightly lets the shot reach the edge of the rival’s 450 mm horizontal target radius. The 120 archived hits pass 270–450 mm from the centre. None crosses an authoritative solid before entering the target. All 120 show zero rival pixels on WebGL. Canvas has a single body depth sample at `fired/3/cyan/CC/0/98` across the entire set.

- **80 of 120** shot lines cross visible trim before entering the radius. These split into 40 at the clockmaker’s room and 40 at the pale pottery gate.
- **10 of 120** extended lines actually meet the posed torso. All ten meet trim first. For example, `relay/5/cyan/SS/0/13` crosses walnut at 1.662 m, enters the target radius at 5.675 m and reaches the hidden torso at 5.934 m.
- **40 of 120** clear the trim up to entry and then miss the posed rival entirely. Overall, 88 lines pass outside even the lateral span of the equipped model.

Moving the standing shooter left or right for 5, 10 or 16 ticks at 60 Hz gives 60 new positions. We retarget at each stop. Both renderers show the rival at 29 positions. Centre shots hit at 19. The middle accepted offset hits at 32, including three where the rival is still invisible. By tick 16 every direction offers at least one side with a visible hit. Compare [corner](photos/relay-edge-webgl.webp) and [sidestep](photos/relay-step-webgl.webp) or [gate](photos/gate-edge-canvas.webp) and [gate after moving](photos/gate-step-canvas.webp).

**Next test.** Recess the walnut on a trial copy at relay 5, then repeat the same shots. Retain `north/12/cyan` and `fired/7/amber` as controls. Even ignoring trim, no vertex of the standing rival clears the centre blocker’s footprint there. Wall art alone cannot resolve every case.

## Coil Market · seeing across the counter

At x 48.75, the [north view](photos/counter-north-ss-webgl.webp) and [south view](photos/counter-south-ss-webgl.webp) show 4,862 and 5,720 equipped rival pixels respectively in the separate WebGL masks. The rendered board reaches 1.0535 m at z −7. Standing eyes at 1.33 m and torsos at 1.25 m clear it. The legacy counter #90 stops pulses anywhere across its footprint, including above its 1 m block. The first stop is at 1.44 m from the north or 0.58 m from the south. The target starts at 2.59 m. All 9,156 counter shots stop, including sweeps from 12 shifted standing poses with visible opponents.

The standing world weapon tip clears the sampled surface by 339 mm. [Crouching on the south side](photos/counter-south-cc-canvas.webp) puts the tip 111 mm inside the footprint. The eye-to-tip segment meets the beam 84% along its length. This measures the third-person rig. Shots originate at the torso. Test a continuous raised rail to signal the protected boundary and a crouched weapon contact pose separately.

## Reproduce

Use both published folders and serve Claywing at the given URL. From the repository root with Chrome, .NET, Python, Playwright and Pillow installed, run

```powershell
python -B game/qa/brassline_edges.py .local-check/claywing-live http://127.0.0.1:7101 .local-check/brassline-live --out .local-check/brassline-edges/verified
```

[Receipt and frame hashes](receipt.json) · [Full traces](traces.json.gz) · [Room replay](../../../../qa/brassline_edges.cs) · [Triangle tests](../../../../qa/brassline_edges.js)

The 16-seat room moves only C1 and A1 into the fixtures. Each position gets 109 headings using Wayfinder and slot 19. Trace keys encode site, pair, target team, stances (shooter first), signed movement ticks and heading index. Index 8 is centre. In `sweeps`, a star means a hit and a dot means a miss. `entry` is the authoritative near edge. `first` extends the same shot two metres beyond the centre for diagnosis.

Claywing visuals isolate the rival at 4,500 ms. Each `visual` entry gives independent equipped, body and held-gear passes. `visible` records WebGL occupied pixels then Canvas depth samples at 480×270. Samples can share a pixel and passes overlap. The 24 lossless 640×360 photographs use ordinary first-person rendering with the local weapon. The four corner pairs in both renderers show zero changed RGB pixels when adding the hidden rival and a visible difference after stepping. These diagnostics do not measure human recognition.
