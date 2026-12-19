# Sightglass · Coil Market

[Compare the photographs offline](index.html) · [Play locally](http://127.0.0.1:5081/?world=tokyo) · [Start on another computer](../../../../context/START-HERE.md) · [Repeat the checks](../../../../context/TECHNICAL.md#sightglass-checks)

Select **Skip → Explore world → Visit front line → Visit crossing → Cover view**. Follow **Paper crane** to **Pinwheel** and zoom to 2×. Two brass wheels frame the courier’s key. Across the locker, **Wing scan** leads to **Missing blade**. The automatic reader has a red pupil and two interrupted columns of light. **Back to route** restores the crossing.

[Courier side at 320 px](visit-west-320.jpg) · [Scanner at 1120 px](visit-east-1120.jpg) · [Camera positions and postcards](panels.json)

Only Coil Market changed between Catkin (`bfb359e1`, map `d814ef81`) and Sightglass (map `45f38580`). The original seals, letter, low lip, rack guard and server cover remain in place. The album includes eight paired views of this locker and both approaches to all 24 crossings. Its controls and image decoding passed at 320 and 1120 px. The keyboard test first reached the account screen during a parallel run. A fresh run passed all 20 stops, four postcards and four saved returns. Touch was emulated in Chrome. A physical phone remains untested.

## What still hides the target

All **54 sampled Amber 8 shots can still hit unseen Cyan 8** in the full room. The [room comparison](coil-comparison.json) found no change to damage recipients or misses across 172,656 stationary commands. [Three model rosters](coil-native.json) reproduced the 54 hits in the occupied room, in a duel and with Amber 1 omitted. The 28 Amber 1 controls and four +440 mm Amber 2 controls per model retained their intended recipients.

- [Teammate](coil-bystander.jpg) · Omitting Amber 1 reveals a trace of the target in 23 poses on at least one display. The nearby teammate blocks the view and takes no damage from this shot.
- [Rear locker](coil-locker.jpg) · The remaining 31 poses stay hidden even in a duel. Removing just the lettering, removing just the low lip or replacing the cabinet with a full opaque box restores none. A diagnostic view without the locker shows the target at all 31 angles on all five displays. [Fourteen ray paths](coil-paths.json) explain how the server can still register the hits.

The [duel experiment](corner.json) changes one part of the earlier scene at a time. The counts below show how many of the 31 poses produced at least one pixel. The last column suppresses the character’s foot shadows. The rubber base stays in the game. Cutting a hole under the cabinet would expose space that the server still treats as solid.

| Display | Smoothing | Actual locker | Base removed | Base removed, shadows excluded |
|---|---|---:|---:|---:|
| 800 × 450 | Off | 0 | 31 | 24 |
| 360 × 204 | Off | 0 | 0 | 0 |
| 360 × 204 | On | 0 | 26 | 14 |
| 334 × 585 | Off | 0 | 15 | 0 |
| 334 × 585 | On | 0 | 14 | 14 |

The first west rails erased four faint samples in the +410 mm standing-to-crouched duel at 360 × 204 with smoothing on. Pressing them to 30% relief above the aluminium [restored the exact four values](coil-three-way.json). Only two colour pixels changed by one level when the target was drawn in the [duel](coil-colour-duel.jpg). None changed in the [occupied room](coil-colour-occupied.jpg). This is too little evidence to claim a recognisable target. The final [2,275 comparisons](coil-after-index.json) matched Catkin in location and opacity, including 108 additional controls. The [focused native replay](coil-after-room.json) matched on 5,668 commands.

## Routes and cost

- [Standing and crouched trips](coil-return.json) and both 13-turn bot patrols match [Catkin](coil-earlier.json). The [eight west walks](close-walks.json) at x = −0.780 m kept 0.4 mm clearance and had no wall contact. Each direction took 75 standing ticks or 145 crouched ticks. The largest return error was 1.937 mm. All [16 shelter checks](cover-approaches.json) and [92,160 moving sight samples](sight.json) kept their prior results.
- [Four independent 90-second rooms](encounters.json) included three bots each in classic and gun-game modes. Every room recorded bot-to-bot impacts. Individual events varied from the [earlier rooms](encounters-earlier.json). Across 24 worlds the [286 walks](paths.json) matched for 196,788 frames and all 3,456 opening races kept their outcomes. The historical `--coil-timing` fixture expected four earlier contacts and reported zero. The [current seat matrices](dispatch-races.json) match on all 128 Coil Market contact times.
- The [paired renderer counts](views.json) retained 761 draws and 1,682 ranges across the sampled Coil Market views. Submitted vertices rose from 2,209,929 to 2,213,769. In a [direct comparison](locker-times.json) of the two magnified views, 360 frames per build gave a median of 0.5 ms on both releases and a 95th percentile of 1.2 ms on Catkin and 1.3 ms on Sightglass.
- A separate [16-seat replay](performance.json) compared multi-draw off and on within Sightglass. High detail had the same 0.8 ms median, with 95th percentiles of 2.9 and 4.4 ms respectively. This local sample does not establish a speedup. The fixed views matched at all settings. [Audio checks](audio.json) retained silent initial ambience and footsteps, saved preferences and mute behaviour. No audio or graphics defaults changed.
