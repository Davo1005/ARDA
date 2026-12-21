# Roundtrip · Seeing and hearing a shot

At Rosevault’s north corner a shot into nearby cover filled much of the 3× sight. At 105 ms, the trace and impact together changed **47,068 pixels before and 1,764 after** on the 640 × 360 WebGL frame. The opponent behind cover took no damage. The smaller mark is still visible and gives no hit confirmation.

| View | Trigger | Roundtrip |
| --- | --- | --- |
| Rosevault · north corner, 3× | [Before](before-rosevault-scope.jpg) | [After](after-rosevault-scope.jpg) |
| Rosevault · north corner, 1× | [Before](before-rosevault-near.jpg) | [After](after-rosevault-near.jpg) |
| Rosevault · shelf, Canvas 3× | [Before](before-rosevault-shelf.jpg) | [After](after-rosevault-shelf.jpg) |
| Salt Archive · near cover | [Before](before-salt-cover.jpg) | [After](after-salt-cover.jpg) |
| Salt Archive · distant confirmed hit | [Before](before-salt-hit.jpg) | [After](after-salt-hit.jpg) |
| Salt Archive · witness | [Before](before-salt-witness.jpg) | [After](after-salt-witness.jpg) |
| Rosevault · struck player | [Before](before-rosevault-contact.jpg) | [After](after-rosevault-contact.jpg) |

## Sight and impact

The shooter had bypassed the existing screen-space limits on the beam and on missed impacts. A private impact-only trial hid the mark behind the thick beam. Applying both limits makes the beam legible and the contact visible. The limits refer to the radius of the cross-section, 6 px on the beam and 8 px on the impact. Perspective, slanted surfaces and antialiasing affect their final footprint.

| North corner at 3× | Trigger | Roundtrip |
| --- | ---: | ---: |
| WebGL, ring only | 13,669 px | 123 px |
| Canvas, ring only | 13,425 px | 99 px |
| Canvas, beam and ring | 46,807 px | 1,614 px |
| WebGL, reduced motion, beam and ring | 46,803 px | 1,440 px |

- The two server builds produced identical public player and impact data for 36 occupied 8v8 room shots. The 24 hits and 12 misses spanned horizontal distances from 1.097 to 20.814 world units. Each fixture fired once. Actor aliases and the impact round prefix are normalized.
- Across 68 matched views, launch anchors and endpoints stayed fixed. All 18 first-person misses kept a visible ring, at most 18 × 18 pixels here. Every local hit retained its central confirmation within 34 × 34 pixels. No miss gained one.
- All 16 remote views were pixel-identical between builds. The bystander and recipient cameras face the shooter from their occupied seats. An unobstructed observer saw the shot, while six behind-cover controls saw no trace. These are alternate player views, without a free camera.
- The browser replay keeps players at their sampled locations. Walk cases replay the sampled gait. It draws the complete frame first, then removes one effect at a time at the same instant for pixel counts. A final intact frame must match the first. The 2D composite uses a readback-friendly context to avoid switching Chrome backends between redraws. The world uses WebGL or the software fallback. JPEGs are for viewing. Counts use raw canvas pixels before encoding.

## Sound and timing

One accepted hit had produced both generic device effects and firearm effects. The client now plays one release and one firearm hit when the source, spawn, pulse, target, slot, device key, finish and outcome match. Other impact history remains available to the ordinary device path and character reactions.

- Each build replayed 96 listener cases through the published browser modules. All 72 hit cases across shooter, target and witness went from four callbacks to two. All 24 miss cases kept a single release. A repeated snapshot added no cues.
- Real Web Audio sources ran in a headless browser with muted output. The tests checked listener identity, volume, distance attenuation and panning at dispatch. The initial environment and footsteps were silent. Enabling footsteps produced a step, enabling the background started three sources, and muting stopped both. Muting and zero volume suppressed shot cues. A new audio instance read back the selected mix. No speaker or listening test was performed.
- A separate constructed packet included an older release alongside the latest hit. Another added an unrelated device. Both retained one ordinary release/contact pair. Changing just the finish, slot, device key or target preserved the separate effects. Synthetic consecutive shots 220 ms apart overlapped briefly and expired. A switch cleared the old confirmation and a new round produced no stale shot.
- The impact begins at 85 ms, the central mark ends at 175 ms, the beam ends at 220 ms and the contact ring ends at 230 ms. These are browser effect clocks. The test does not estimate transport delay or change surface materials.

## Replay

[Measurements and image digests](effects.json) list shot rows as shooter, recipient, slot and distance. Each view contains earlier and current measurements followed by the full-frame equality flag. Each measurement gives the ring pixel count, width and height, the combined beam and ring pixel count, and the marker pixel count, width and height.

Run the offline check with Python from the repository root. Collection also needs the existing Playwright and Pillow QA dependencies, Chrome, .NET 10 SDK and the two Windows package directories. The script builds a scratch copy of the Wickflash fixture, including the server’s own impact-history accessor. It opens disposable loopback servers and writes only under the specified work and output directories.

```sh
python -B game/qa/roundtrip_effects.py verify
python -B game/qa/roundtrip_effects.py --out .local-check/roundtrip-effects/check collect .local-check/trigger-r1 .local-check/roundtrip-r1
```
