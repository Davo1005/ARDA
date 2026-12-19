# Carbonleaf · Ink Junction

[Open the 32 comparisons](index.html) · [See the two end boards](carbonleaf-press.jpg) · [Inspect the player crops](ink-contrast.jpg)

## The print the machine took apart

Visit the street press beside the delivery lane. Crouch at the west end. The printers cut a fork into the gold fan leaf and marked three stops below the grip. Walk around the press to see how the scanner filed the missing wedges on the opposite end. The [camera positions](carbonleaf-poses.json) include both 1× and 2× views.

The [art check](carbonleaf-art.json) found the same footprint and the same nonzero pixels in 64 isolated views. Four grazing views changed partial coverage on 68 already-covered edge pixels. All 60 actor masks matched. Over 20 views the renderer submitted 0.325% more vertices with multi-draw, with the same number of draw calls. The cabinet, reader and crossing retain their original dimensions.

## Seeing past the upright edge

On a narrow landscape display, try **Settings → Smooth edges on small screens**. The choice starts off. At a logical 360 × 204, the Ink Junction world layer uses 828 × 408 samples when enabled. The camera, HUD and hit tests retain their original coordinates. Larger views, portrait Ink Junction, Canvas and the other 23 sectors keep their existing sampling rules.

The [server replay](damage.json) checked 115,976 shots per release. Damage recipients and aim indices matched Loomlight (`02b47701`). The visibility test isolates the actual recipient after rendering cover and other players. A positive count means at least one pixel survives at the tested pose.

| Occupied Wayfinder test at 360 × 204 with smoothing on | Loomlight | Carbonleaf |
|---|---:|---:|
| [Targets with a nonzero mask on High](ink-survey.json) | 1,021 / 1,032 | 1,032 / 1,032 |
| [Difficult poses with coverage on all three detail levels](ink-sightlines.json) | 14 / 25 | 25 / 25 |
| [Difficult poses with a measured change in ordinary actor colour](ink-contrast.json) | 14 / 25 | 25 / 25 |

Among all 1,032 poses, 1,018 have fewer nonzero pixels after filtering and 465 have lower summed opacity. The 36 former A6 → C6 shots blocked by the reader stayed hidden. The independent full-colour sweep also found all 1,032 recipients. In that run 587 had lower peak contrast and six had a peak difference of just 1/255. The exact levels vary slightly between browser runs. The setting remains optional.

The 25 include the [historical 23](../loomlight/ink-pilot.json), crouched C5 aiming at standing A5 at index 104, and both crouched at index 95. A [2×2 trial](ink-sampling-trials.json) lost the last pixel at index 95. A 2.5×2 trial returned a depth mask at index 14 without changing the final RGB image. The selected ratio kept a colour difference at all 25 poses. Four peak at just 1/255. Detectable differences this small may be hard to see during play.

### Full resolution comparison

At 360 × 204 with smoothing off, [334 × 585 in portrait](ink-portrait.jpg) and 800 × 450, all 1,068 recipient and blocked masks matched their Loomlight counterparts byte for byte. The [smoothed close-ups](ink-mobile.jpg) and [summary](ink-verdict.json) show what changed when the option was enabled. The [paired street views](ink-street.jpg) show the nearby press and delivery reader. The [full index](ink-index.json) records the [native outcomes](ink-native.json), [depth masks](ink-depth.json), [opacity](ink-opacity.json), [colour measurements](ink-color.json) and [blocked controls](ink-controls.json).

### Cost and controls

* On a desktop Intel UHD 770, [median High draw and resolve time](ink-timing.json) rose from 6.8 to 8.5 ms in Chrome. This comparison includes the new press decoration. Phone dimensions were emulated. Performance and recognition on a physical handset remain open.
* [Active play](ink-match.json) and [Explore](smoothing.json) switched sampling with screen orientation while keeping the saved preference. The [Saffron room](practice.json) kept vertical sampling. Fresh [audio settings](audio.json) leave ambience and footsteps off. Footsteps in the [settings photo](settings.png) were selected to test independence.
* A preliminary old-versus-new replay found six changed High scene pixels over its colour threshold after the press artwork changed, with unchanged actor masks. The [final replay](performance.json) compares the two draw paths within Carbonleaf. It checks camera, pixels, actor depth and submitted ranges independently of the artwork change.
* All [92,160 directional samples](ink-sight.json) matched. [Earlier](ink-earlier.json) and [current](ink-return.json) trips cover both teams standing and crouched, ground and deck approaches, the signal tower and the delivery lane. All four [90-second bot rooms](ink-rooms.json) recorded impacts in Classic or Gun Game. These are short movement checks.

## Across 24 sectors

A shared renderer edit updates every map revision. The 23 unaffected worlds retained default and smoothed hashes at the tested first tour views. Ten opening suites matched across 3,456 runs. The [286 archived walks](paths.json) matched through 196,788 frames. [Narrow](tour-320.json) and [desktop](tour-1120.json) tours each completed 72 returns with camera and zoom restored.

### Next investigation in Coil Market

A [separate replay](coil-damage.json) matched all 137,776 native outcomes per edition. In the [five-view study](coil-study.json), all 56 A8 → C8 hits stayed hidden with the full room present. At 360 × 204 and 800 × 450 without smoothing, 19 angles gained coverage in a duel. Adding portrait and smoothed views exposed four more. Removing A1 alone reproduced the same visible sets in each test. Start with the remaining 33 angles and identify the nearest obstruction before changing geometry.

[Two approaches to each crossing](crossings.json) · [Lighting](lighting.json) · [Static geometry](static.json) · [Canvas](fallback.json) · [Reproduction](../../../../context/TECHNICAL.md#carbonleaf-checks) · [Work queue](../../../../tasks/engineering/city-exploration.md#next-in-line)
