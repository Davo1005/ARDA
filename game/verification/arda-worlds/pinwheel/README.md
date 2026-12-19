# Pinwheel · Coil Market

[Compare the photographs offline](index.html) · [Play locally](http://127.0.0.1:5081/?world=tokyo) · [Set up another computer](../../../../context/START-HERE.md)

Select **Skip → Explore world → Visit front line → Visit crossing → Cover view**. Follow **Paper crane → Pinwheel → Wing scan → Missing blade**. At 2× the camera lowers to the printed drawer. The courier folds a rejected waybill into a four-bladed toy. On the far side three registration marks replace one blade. The scanner has taken the gold piece above the handle.

[West end on a narrow screen](visit-west-320.jpg) · [East end on desktop](visit-east-1120.jpg)

**Locker bank** loops back to the lockers. **Back to route** restores the saved crossing, zoom and clue. Choose **Other side** at the crossing to reverse the circuit. The [camera and postcard test](panels.json) covers 20 stops with keyboard input and emulated touch. Each camera allowed a full metre of forward travel. The [three circuits](tours.json) also test the existing controls in Rosevault and Rime Ferry. The album compares the same positions in Carbonleaf (`845ac011`) and Pinwheel, including WebGL and Canvas views. Its last 24 entries link to both approaches.

## Cover at the northwest edge

The striped lip is 4.6 mm wide, 30 mm deep and 900 mm high. Its visible mesh and height-aware server cover use the same bounds. The earlier 44 mm rack guard stays in place. The new edge intercepts the +350 mm shot from Amber 1 and Amber 8 toward crouching Cyan 8, for both standing and crouching shooters. [All four shots](hidden.json) previously struck an unseen target in both occupied and isolated tests across three models and five display settings.

| Stationary test | Carbonleaf damaging shots | Pinwheel damaging shots |
|---|---:|---:|
| All Wayfinder | 724 | 720 |
| All Fitter | 721 | 717 |
| Mixed models | 1,224 | 1,188 |
| Isolated pairs | 136 | 132 |

The [server comparison](damage.json) tested 137,776 shots per release. No new recipient or damaging angle appeared in the sample. The [focused comparison](coil-index.json) repeated 5,668 commands per release. It retained all 28 visible Amber 1 controls and all four +440 mm Amber 2 shots. The [visibility measurements](coil-masks.json) cover 1,312 paired target masks across desktop, small landscape and portrait views, with smoothing on and off on small screens. No tested mask changed. The first west seal hid the last pixels of two targets. The final shallow print restores [two pixels in the occupied room and one in the duel](coil-controls.json) at 800 × 450.

**Still open** — 54 sampled Amber 8 shots can damage Cyan 8 without a visible target in the occupied room. The [locker](coil-locker.jpg) accounts for 31 cases in isolated duels. [Amber 1](coil-bystander.jpg) obscures the other 23. The [remaining shot list](remaining.json) records each stance, sweep and offset. Of the 31 locker angles, 17 strike a crouching target and 14 strike a standing target. Hiding geometry or a teammate in the diagnostic view leaves the server simulation untouched. A few visible pixels do not establish that a player can identify a target.

## Movement, sound and rendering

- The [placement trial](locker-fit.json) checked 32 deck tracks and eight west-aisle walks at x = −0.780 m. The spare width there is **0.4 mm**. The [final routes](coil-return.json) match the [earlier routes](coil-earlier.json) on four team and stance circuits of 60 legs each and both 13-leg bot patrols. [Four bot rooms](coil-rooms.json) recorded hits between bots in both modes.
- All 286 [archived walks](paths.json) matched across 196,788 frames. Across the 24 worlds, 3,456 opening comparisons retained both sides’ arrival results. The [moving sight check](sight.json) found no visibility or position change in 92,160 samples. [Cover and approaches](coil-sight.json) include each stance pair.
- Both [desktop](tour-1120.json) and [touch](tour-320.json) tours returned from 72 detours each. [Sound checks](audio.json) confirm that ambience and steps start silent and the player’s choices persist.
- At five fixed [tour cameras](views.json) the number of draw calls stayed at 761 for Coil Market. The vertex count rose from 2,200,905 to 2,209,929. [Static checks](static.json) compared render paths over 480 frames. [Lighting](lighting.json) and [Canvas fallback](fallback.json) cover all 24 worlds. The [replay](performance.json) compares multi-draw with individual calls in the same build. Browser timings reflect this computer. Physical handset performance and recognition remain untested.

[Reproduce the checks](../../../../context/TECHNICAL.md#pinwheel-checks) · [Next task](../../../../tasks/engineering/city-exploration.md#next-in-line) · [Carbonleaf](../carbonleaf/README.md)
