# Reedtip · Coil Market corner

Both publications repeat the market, booth detour and print workshop, including standing, crouching, sprinting, both teams and 1,312 prescribed bot legs. Seven native ledgers per build are checked against existing archives with publication stamps restored. The 310 mm counter recess and the 72 old counter probes are unchanged. All 38 doorway and 508 direct or offset shot controls remain clear through first cylinder entry.

## What the brass resolves

Each sweep character is one finite segment to the target cylinder. `+` and `X` are native successes with no prior opaque triangle or with one, respectively. `#` and `-` are native stops with or without an earlier opaque triangle. The 832 states each have 109 headings. Of these, 3,948 carry native ray records. Another 85,404 use analytic reconstruction from saved offsets and native feet. The remaining 1,336 exact tangencies lack a reliable entry and carry `?`. Both server replays also include those tangencies.

The first mitre exposed 655 stopped rays including 33 recorded directions. All were off centre. The narrow 10 mm tabs left 238 exposed. Full-width brass covers all 655 and every measured classification matches Fanlight. All 30 pre-existing overlaps on successful shots remain on the return path. Results concern the finite rays to collision entry, independent of screen visibility.

For each team, three outfits and nine poses, we cast from standing and crouched eyes to the leading mantle vertex. The original jamb obscured all 108. The final straps obscure 26 standing and 20 crouched lines. This is one seam point per pose. Pixel coverage is measured separately. The ordinary mantle retains a 56.94 mm wall margin and the strongest normal reaction retains 18.54 mm. Pinwing's artificial beyond-limit stress test still has 18 contacts.

## Interception

The isolated trial starts in a full room and repeats with the banks exchanged. C8 advances into one wall contact over eight 20 Hz ticks. At 400 ms C8 steps either way, A1 backs up and A8 advances or brakes. Each sample resets the room and fires once. The first recipient is verified against health and armour change in 336 rooms per build.

With A8 advancing, the first transfer from A1 to A8 occurs at 750 ms on both 20 Hz sides. At 60 Hz after the common start, projected range differs by just 0.32 and −1.92 micrometres at 716.67 ms. Left transfers then, right at 733.33 ms. Braking prevents the transfer through 900 ms. Treat this as a near tie, with no reason to change team balance.

## Reproduction

From the repository root with Python, Node supporting module hooks and the project .NET SDK, use separate published folders for Fanlight and Reedtip. No running service is required. These PowerShell commands retain the two archived intermediate geometry trials.

```powershell
$qa = "game/qa/reedtip_routes"
$work = ".local-check/reedtip-nav"
foreach ($phase in "before","after") {
    $pub = if ($phase -eq "before") { ".local-check/fanlight-atlas-live" } else { ".local-check/reedtip-brass-live" }
    python -B "$qa.py" $phase $pub
    python -B "$qa.py" check $pub $phase
    python -B "$qa.py" side $pub $phase
    node "$qa.mjs" $pub "$work/$phase/verts.json"
}
python -B "$qa.py" seal "$work/replay"
```

Check the stored hashes, native references and conclusions offline with `python -B game/qa/reedtip_routes.py verify game/verification/arda-worlds/reedtip/routes`. The archived `mitre` and `hinge` captures are the discarded prototypes. If their original builds are available, rerun the Node step with each folder and write `mitre.json` and `hinge.json` directly under the scratch directory before sealing.
