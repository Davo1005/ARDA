# Counterfoil · Salt Archive

[Open the comparison album](index.html) locally after cloning the repository. The arrow keys move the divider. Each of 22 viewpoints has normal and enlarged frames in both WebGL and Canvas. The [cabinet corner](webgl-corner-1.jpg) shows both bindings together. Walk up to the [sealed slip](webgl-seal-1.jpg) and circle the cabinet to find the [rejected punch](canvas-punch-1.jpg).

The paper hidden in the five-bay case has a duplicate in the six-bay cabinet. The clerk stamps it with the twin salt peaks. The scanner rejects the third position, the same gap the roof receiver reports. Two cream stripes mark the ends of both red bindings. The old handles, label centres and sighting point stay put.

## Why the wider end matters

Selvage at `a34de242` is the baseline. [Dimensions and movement](placement.json) document the geometry trial. The signed game has two changes to the shared cover list. The five-bay case extends 212 mm east to x = 32.287. The second extends 34 mm east to x = 28.434. West faces, heights and depth stay fixed.

1. The [81 mm pilot](rejected-81mm.json) closed both forward angles but still let Amber 8 hit Cyan 8 on 100 reverse shots. On 71, the target was invisible at both sizes. [Removing just the binding](rejected-reverse-control.json) restored the earlier view.
2. At 211 mm, the outer reverse shot still landed. The adopted end sits just beyond the most extreme tested chord. Both strips are fully drawn, including their end faces. [Actor controls](counterfoil.json) match the prior artwork plus only those two solid extensions on 144 tier comparisons.
3. [Restoring the old dimensions](rollback.json) reproduces the prior results on all 55,808 dense shots. The weapons, movement and bot rules stay the same.

## What the tests cover

| Check | Result |
|---|---|
| [Native damage](damage.json) | 124,696 shots per build. Each uniform roster drops from 752 to 448 hits. Across C8 to A8, C5 to A8 and A8 to C8, the nine model pairs drop from 2,736 to zero hits in 11,772 trials. Duels drop from 304 to zero in 1,308 trials. No fresh damaging angle or transfer. |
| [Recipient masks](edges.json) | All 448 remaining dense hits show the recipient at 360 and 800 pixels across three tiers. The minimum is only two pixels at 360 and nine at 800. Visibility here means a nonempty image mask. Recognition during play still needs human judgement. |
| [Lost angles](visibility-cost.json) | Of 304 removed dense hits, 86 were hidden at both sizes, 30 visible only at 800 and 188 visible at both. The wider case sacrifices some visible edge shots to close the reverse opening. |
| [24-world survey](survey.json) | 208,896 occupied shots per build. Only Salt Archive changed, losing 44 of its 112 legacy hits. The 17-heading survey is coarser than the 109-heading cabinet test. Other sectors still have exposures and interceptions. |
| [Travel](salt-return.json) and [baseline](earlier-return.json) | Both 49-leg patrols, 32 door routes, signed visitor positions and protected-start matrices match. The four long circuits add 0.446 m each, or 84 standing ticks and 169 crouched ticks at 60 Hz. The drawer face is measured about 49.5 mm sooner. |
| [Moving sight](sight.json) | Of 92,160 samples, 756 are newly screened. No new exposures or moved samples. |
| [Route checks](routes.json) and [archived walks](paths.json) | Both sides of 24 maps, 148 cover positions, both ramps and ground bypasses. All 196,788 frames of 286 walks match. |
| [Opening races](sightlines-races.json) and [rooms](salt-rooms.json) | 2,560 races per build across seven suites. Salt Archive retains 59 Cyan first entries and 68 Amber first entries in 128 races. Median first contact shifts from 2.242 to 2.275 seconds. Two 90-second samples each of Classic and Gun Game all recorded bot impacts and device use. |
| [Audio](audio.json) | The initial ambient bed and steps are off. Saved settings, opt-in sound, indoor transitions and hidden-page cutoff passed. |

## Rendering and handoff

At the [matched archive pose](views.json), draw calls and ranges stayed at 137 and 276. Submitted vertices rose from 379,374 to 382,290. The [fixed-path comparison](static.json) matches 20 frames on each of 24 maps. [Full-room replay](performance.json) compares multi-draw off and on within Counterfoil. Its [recording](salt-archive.json.gz) has 15 bots and one player at 800 × 450. With multi-draw on, the 95th-percentile frame times were 2.16, 1.73 and 2.19 ms on High, Balanced and Low on the local Intel UHD 770. These are local measurements. The [Canvas repeats](counterfoil-repeat.json) have greater timing variation.

Both [320](tour-320.json) and [1120](tour-1120.json) browser widths passed. A clean export of the Git index ran the launcher with a separate profile, verified 43 draft files, served all 24 matching arenas and returned from all 48 scenic visits. This exercises the other-computer workflow on the same host. For a new computer see [START-HERE](../../../../context/START-HERE.md) and [reproduction commands](../../../../context/TECHNICAL.md).

## Related checks

- [Rain Gardens](dial.json) has a wider fixed QA view of all 13 gauge marks, both taps and the handwheel. The original standing close view remains a control. [The public walk](explore-dial-2x.png) restored the exact route and zoom. [Current meter checks](current-dial.json) use the same actor masks. Player shortcuts are unchanged.
- [Breakwater](breakwater.json) remains a placement study. The [trial foot](breakwater.jpg) sits 2 mm inside the quay. Only one direction has a full visual control.
- [Cinder Library](next.json) is next. Thirty hidden hits reproduce in occupied rooms and duels. The cabinet at (4, −19) and the fixture at (6.9, −20.9) affect different branches. Their geometry remains unchanged in this release.
