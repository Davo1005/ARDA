# Dewpoint · Reedline Conservatory

[Open the local before/after album](index.html) · [Play Reedline](http://127.0.0.1:5081/?world=reedline-conservatory) · [Start on a second computer](../../../../context/START-HERE.md) · [Repeat the checks](../../../../context/TECHNICAL.md#dewpoint-checks)

The crew painted a lily at sunrise on the outside of Mist Gallery. Follow the copper drain towards the nursery. A leaf and a drop mark the crew side of the shutter. A humidity dial on the other side has four live cells and a fifth crossed out. The emergency light at the cuttings and the broken machine feed still tell the rest of the story.

Open `index.html` from a checkout to drag between the two releases. The album works offline. On GitHub, compare the [gallery](webgl-mural-1.jpg), [crew painting](webgl-leaf-1.jpg), [machine dial](webgl-valve-1.jpg) and [drain](webgl-sill-1.jpg). The [crossing](crossing-08.jpg) and [return](return-08.jpg) use the same approach as [Errata](../errata/README.md), commit `f777ddea`.

## What changed in play

Two new edges close firing angles through which players could damage someone hidden by the scene. The drain occupies 150 × 213 mm on the north face. A copper strip extends the nursery screen 20 mm west. The east post stays put. The art and the server collision use the same dimensions. No changes to weapons, movement, spawn points, bot logic or player settings.

| Check | Errata | Dewpoint |
|---|---:|---:|
| Wayfinder hits out of 55,808 occupied-room shots | 480 | 352 |
| Fitter hits out of 55,808 | 480 | 352 |
| Four directions with nine model pairings, 15,696 shots | 1,152 | 0 |
| Four directions in isolated duels, 1,744 shots | 128 | 0 |
| First deck entries by Cyan / Amber in 128 Reedline races | 62 / 66 | 62 / 66 |
| Median time to first contact in those races | 3.092 s | 3.100 s |
| Median time to the deck | 11.4 s | 11.4 s |

The [room test](damage.json) checks every player's health and armour. It fires at 109 offsets for each stance combination, including C4 ↔ A8 and A7 ↔ C6. Each release received 129,056 accepted shots in the four rows above. No shots gained a recipient or changed recipient. The [separate duel and roster controls](recipient-controls.json) use another sampling grid.

**Trade-off.** Of the 128 Wayfinder hits removed, [100 had no visible target at either width](visibility-cost.json), five showed a target only at 800 px and 23 showed one at both widths. The additional cover blocks those visible angles too. All [352 retained targets](index.json) had identical visible pixels at 360 and 800 px compared to the prior release at that same width, on all three quality tiers. One [C1 to A7 shot](one-pixel-witness.json) still has only one visible pixel at 360 px and five at 800 px. This is a measurement of visibility at fixed poses. It cannot establish how easily a moving player can spot the target. The [rollback](rollback.json) restored the prior outcome of every shot.

Across the [24-world survey](survey.json), 208,896 shots per release produced 20 fewer hits in Reedline, including 16 with completely hidden recipients. The other 23 worlds had the same outcomes. The new total was 1,731 hits on intended opponents and 100 on intervening opponents. That survey uses a coarser grid than the table above. Shared scene code updates the asset revisions of all 24 maps.

## Movement and balance

- [Placement trials](placement.json) rejected a longer wall that shortened the freight pocket by 20 cm and blocked 60 legitimate shots across the model tests. The chosen drain preserves the pocket. Direct contact at x = −9.55 stops 213 mm sooner. At x = −9.35 the previous stop remains. All 12 nearby circuits matched and all 20 deliberate contacts backed out.
- [Reedline returns](reedline-return.json) preserve 32 door tests, both 53-leg patrols and the scripted relay contacts. The screen-centred measurement points moved with the wider screen. This shortened each measurement circuit by about 96 mm. [All 286 archived walks](paths.json) matched over 196,788 frames.
- [Moving sight](sight.json) sampled 92,160 directions, with 254 newly screened and zero newly exposed. No sampled position changed. In [one race](exposed-approaches-races.json), Cyan 8 on mark B and Amber 6 first saw each other at tick 442 instead of 143. This delay of 4.98 s is the largest change. Check this turn in human play. All deck entries were preserved.
- Checked [148 cover positions across 24 maps](routes.json), [384 routes from spawn to deck](balance.json), 3,456 races across ten suites and 2,368 navigation trips. The ten reports are `races.json` and the nine `*-races.json` files. Four [90-second rooms](reedline-rooms.json) in Classic and Gun Game had 13–15 bot impacts per sample, with the first within 4.47 seconds. [Both team approaches](crossings.json) passed 144 routes. [Phone](tour-320.json) and [desktop](tour-1120.json) covered the scenic stops and their returns.

## Images, sound and frame cost

[96 paired images](dewpoint.json) cover 24 poses at two zoom levels with WebGL and Canvas. The tests checked 288 feature views, 144 actor masks and 72 additional views of the new emblems and pipe bands. 55 pairs changed. The others serve as controls. [All 24 stationary scenes](static.json) matched the reference rendering. [Lighting](lighting.json) and [Canvas fallback](fallback.json) also passed. [Audio](audio.json) starts with ambience and footsteps off, keeps the player's opt-ins and stops upon muting or leaving the page.

[At the same cameras](views.json), Reedline held at 175 draws and changed from 803,367 to 838,275 submitted vertices. The other 23 worlds matched. The [16-seat replay](performance.json) compares two rendering modes within Dewpoint with one [recording](reedline-conservatory.json.gz). Its frame times cannot establish a speedup over Errata. [Four alternating Canvas pairs](dewpoint-repeat.json) measured median decoded frames of 20.8 / 19.9 ms before and 22.15 / 20.05 ms after at 800 × 450. [A second run](isolated-canvas.json) showed substantial timing variation. These are desktop browser measurements with scheduling and readback costs. No physical phone was benchmarked.

## Follow-up

[Saffron Tideworks](next.json) has eight A4 to C3 shots that still hit a hidden player at both sizes in a duel and a full room. Inspect the east end of the locker and the reverse path.

[Three collision trials](saffron-pilots.json) used separate copies of Dewpoint. The 93 mm extension also blocked 32 previously visible Wayfinder shots. A 275 mm support behind the locker preserved those shots but forced all four guided circuits to replan. With the 240 mm rear fitting the same 32 door runs, four guided circuits and two bot patrols matched exactly. Each of three models lost only the eight A4 to C3 hits on the 17-offset sweep. Moving sight screened 242 of 92,160 samples with no new exposure or movement changes. These are candidates for the next map pass. The playable locker is unchanged. Check close approaches, the outer angle and final pixels before release.

The [Cinder Library phone study](cinder-phone.json) is experimental. The [native shots and coverage samples](cinder-coverage.json) include pixel counts for the original views and a scratch trial. Extra vertical samples recovered very faint pixels at the edge of the shelf and remain outside the player build. In the [desktop study](cinder-study.json), median draw and readback time rose by 0.95 to 2.05 ms. The faintest target changed a colour channel by 3 out of 255.
