# Sill · 18 December 2026

At **Switchyard**, the evacuation crew has repurposed a tram power cabinet. From the workshop you can still see the scanner glow. From the ramp you can see the tape across its lens and the severed cables. Crouch behind it to break sight across the track, then move past its end to see the rail again.

[Open the offline atlas](index.html#1) in a local checkout. Choose **Other side → Latest changes** for the new cabinet. The Rosevault and Salt Archive approaches are visual controls. Each pair should look identical. The default pairs compare the game before Frontlines (`568ef29`) with Sill. The six **Latest changes** pairs compare [Transfer](../transfer/README.md) (`75efc82`) with Sill. On the server use **Explore world → Visit front line → Visit crossing → Other side**.

[Workshop approach](switchyard-workshop.jpg) · [Rail view](switchyard-rail.jpg) · [Ramp view](switchyard-ramp.jpg) · [Test commands](../../../../context/TECHNICAL.md#sill-checks)

![The ramp before and after installation of the tram power cabinet](switchyard-ramp.jpg)

## Switchyard

The [2.4 m cabinet](../../../work/full-game/PrismYard.Server/wwwroot/assets/relay-yard.js) abuts the west tram side. Its 0.75 × 2.4 m footprint and 1.85 m height follow the [shared collision layout](../../../work/full-game/PrismYard.Server/wwwroot/assets/frontlines.json). The equipment is static. Only this sector's collision layout changed. The shared file gives every sector a new revision.

- **Sight from the rail.** The [depth test](cabinet.json) rendered a player in three positions at High, Balanced and Low detail. For the crouched player, 6,559 visible pixels fell to zero out of 7,095 possible pixels. At the end of the cabinet a standing player showed 2,902 pixels, down from 5,330. Farther from the cabinet, 4,640 pixels stayed visible. Each tier agreed. [Run the check](../../../qa/switchyard_cover_check.py).
- **Opening races.** In [128 trials per build](races.json), every one of the 64 opposing seat pairs ran twice with the deck marks exchanged. First sight required a torso ray and an aimed server pulse. Contact was later in 37 trials and unchanged in 91. Median first sight across the whole set moved from 1.767 to 1.892 s. Median first deck entry moved from 3.683 to 3.700 s. Cyan and Amber each reached the deck first 64 times. Kestrel Cableway and Spindle Quay kept the same race summaries.
- **Why the rail stays open.** The [layout study](nav.json) compared 66 placements off the centre line. A centre panel screened all four exposed starting pairs but stopped a recorded walk. A longer cabinet delayed deck access by 0.267 s. The selected position retained all 65,809 movement frames on 34 rail trips. Four pairs of starting positions still have sight straight along the track. These are controlled tests. Human match outcomes remain unmeasured.

## Rosevault and Salt Archive

**Rosevault** groups solid boxes into one-metre cells on the ground plane. A face can only be inside a solid that contains its first corner. The [mesh builder](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/yerevan/station-meshes.js) tests just those nearby candidates, then checks every corner using the existing inset. The [geometry comparison](rose.json) verified all 35 ordered models, 72 static views, the shadow texture and 144 images from a 16-seat recording. The [first approach](approach-rosevault-first.jpg) and the [return view](approach-rosevault-return.jpg) keep the cleared platform from Transfer.

| Local median, six fresh browser contexts per build | Transfer | Sill |
|---|---:|---:|
| Seven mesh preparation calls | 93.90 ms | 25.15 ms |
| Carriage alone | 42.55 ms | 7.05 ms |
| Other six combined | 61.00 ms | 18.35 ms |
| Scene load through the first frame | 2,231.55 ms | 1,776.50 ms |

The [startup run](startup.json) alternated builds. Each row is a separate median. Timing starts after the generic view and map data are ready and ends at the first 800 × 450 pixel readback. [An earlier run with other rendering work active](loaded.json) also reduced mesh time (96.8 → 40.2 ms), but first frame rose from 2,161.5 to 2,221.15 ms. First-frame timings vary substantially. Only the mesh reduction was consistent in both runs.

**Salt Archive** omits a buried tower roof and draws the southern elevator at the start of the static buffer. The [comparison](salt.json) measured 3,102 fewer submitted vertices in 20 renders at the same 129 calls. With multi-draw disabled, the same views took 164 calls instead of 180 but submitted 16,098 more vertices. The north collector keeps its place in the drawing order. A rejected change altered eight pixels at its skyline edge. The final build matched both [southern](approach-salt-archive-first.jpg) and [northern](approach-salt-archive-return.jpg) approaches, 60 static samples on each WebGL path, 45 full-size WebGL images and 45 software images.

## Checks across 24 sectors

[Both teams](routes.json) reached cover, ramps and ground bypasses. The approach checks covered all 384 starting positions. The 24 sectors have 129 cover pieces. [Sightlines at spawn](balance.json) still include 13 visible pairs out of 1,536, with 17 sectors fully screened. The [server report](races.json) covers 2,368 bot trips, 31 rooms, 96 deck rays and 22 pulse checks. All three bots in the sampled Switchyard match used a device.

[All 286 authored paths](paths.json) on 22 maps matched 196,022 movement frames. The independent guide check covered 19 walks and 63 stops. [Door and rail returns](pier.json) and [Canopy returns](access.json) passed. We walked, ran and crouched on both approaches in all 24 sectors for 144 crossing trips. [Desktop](tour-1120.json) and [phone](tour-320.json) visited 72 stops each and preserved the selected side, camera and zoom. [Audio](audio.json) starts with steps and ambience off and respects the player's saved settings.

The [crossings](crossings.json) and [district views](districts.json) below use 800 × 450 captures. The last two columns compare [20 renders per sector](views.json) against Transfer at fixed cameras. All 480 [static reference checks](static.json) passed. [Software rendering](fallback.json) and [lighting](lighting.json) passed on all 24 maps. The total cost across 480 renders was 7,861 calls on both releases, with 25,361,442 → 25,386,213 submitted vertices. The extra geometry is concentrated in the new playable cover.

| Sector | First side | Other side | District | Δ calls | Δ vertices | Latest changes |
|---|---|---|---:|---:|---:|---|
| [Switchyard](index.html#1) | [Keep the red carriage on your left. The signal box is straight ahead.](crossing-01.jpg) | [The tram crew taped over the scanner on your right. Follow the ramp to the signal box.](return-01.jpg) | [View](district-switchyard.jpg) | 0 | +27,873 | [first](approach-switchyard-first.jpg) · [return](approach-switchyard-return.jpg) |
| [Parallax](index.html#2) | [The patched aerial stands beyond the blue shelter. Keep the dish on your right.](crossing-02.jpg) | [Follow the snow fence toward the split in the ridge.](return-02.jpg) | [View](district-parallax.jpg) | 0 | 0 | — |
| [Breakwater](index.html#3) | [The tug feeds the tank past the mooring posts. Look for the hose over the water.](crossing-03.jpg) | [The striped lighthouse marks the far side of the pilot landing.](return-03.jpg) | [View](district-breakwater.jpg) | 0 | 0 | — |
| [Kiln Arcade](index.html#4) | [Head toward the tall brick stack. The rescue screens are beside the red paving.](crossing-04.jpg) | [Keep the casting shed on your left and follow the red paving back.](return-04.jpg) | [View](district-kiln-arcade.jpg) | 0 | 0 | — |
| [Rain Gardens](index.html#5) | [Look for the three seed cases beside the nursery. The collector is above them.](crossing-05.jpg) | [The row of pruned trees marks the outside of the wet garden.](return-05.jpg) | [View](district-rain-gardens.jpg) | 0 | 0 | — |
| [Salt Archive](index.html#6) | [Follow the sloping conveyor to the three salt bins. Watch the level strips.](crossing-06.jpg) | [The middle collector has lost half its panels. The crew salvaged them for the radio.](return-06.jpg) | [View](district-salt-archive.jpg) | 0 | -3,102 | [first](approach-salt-archive-first.jpg) · [return](approach-salt-archive-return.jpg) |
| [Tideglass Works](index.html#7) | [Look for the flag over the two sluice gates. One gate is jammed halfway up.](crossing-07.jpg) | [Follow the rusted plates back past the pump shed.](return-07.jpg) | [View](district-tideglass-works.jpg) | 0 | 0 | — |
| [Reedline Conservatory](index.html#8) | [Keep the low growing shed on your right. The nursery carts are across the yard.](crossing-08.jpg) | [Three glass fans mark the seed house beyond the reeds.](return-08.jpg) | [View](district-reedline-conservatory.jpg) | 0 | 0 | — |
| [Opal Viaduct](index.html#9) | [Find the stranded rail car above the arches. A cable hangs from the broken span.](crossing-09.jpg) | [Use the tunnel mouth below the suspension cables to line up the return.](return-09.jpg) | [View](district-opal-viaduct.jpg) | 0 | 0 | — |
| [Cinder Library](index.html#10) | [The patched mast leans over the copper dome of the manuscript vault.](crossing-10.jpg) | [The wheel over the bindery door marks the other end of the court.](return-10.jpg) | [View](district-cinder-library.jpg) | 0 | 0 | — |
| [Saffron Tideworks](index.html#11) | [Aim for the gap between the loading cranes. A cabin still hangs from the line.](crossing-11.jpg) | [The brine wheel stands beside the clinic. The old channel still feeds it.](return-11.jpg) | [View](district-saffron-tideworks.jpg) | 0 | 0 | — |
| [Cloudbell Conservatory](index.html#12) | [Look above the ridge. One of the three wind turbines is missing a blade.](crossing-12.jpg) | [Keep the long greenhouse on your right and head back toward the garden.](return-12.jpg) | [View](district-cloudbell-conservatory.jpg) | 0 | 0 | — |
| [Kestrel Cableway](index.html#13) | [Follow the overhead cable toward the station and its dark gate.](crossing-13.jpg) | [The cable rises between the pines to the old rock face.](return-13.jpg) | [View](district-kestrel-cableway.jpg) | 0 | 0 | — |
| [Spindle Quay](index.html#14) | [The timber ramp faces the sail loft. The water crew left the passage open.](crossing-14.jpg) | [The patrol hull is still in its repair cradle. Look for the red light on the mast.](return-14.jpg) | [View](district-spindle-quay.jpg) | 0 | 0 | — |
| [Coalclay](index.html#15) | [The loading door at the end of the brick lane faces the truck yard.](crossing-15.jpg) | [Three kilns are still hot beyond the lane. Follow the line of glowing doors.](return-15.jpg) | [View](district-coalclay.jpg) | 0 | 0 | — |
| [Cerulean Lift](index.html#16) | [The tiled edge of the market leads out toward the water.](crossing-16.jpg) | [Follow the diamond pattern into the lane beneath the clock tower.](return-16.jpg) | [View](district-cerulean-lift.jpg) | 0 | 0 | — |
| [Dyer’s Cut](index.html#17) | [The heron marks the dyers’ hidden water supply.](crossing-17.jpg) | [The water meter faces the old pottery. Machines control both tanks.](return-17.jpg) | [View](district-dyer’s-cut.jpg) | 0 | 0 | — |
| [Ink Junction](index.html#18) | [Follow the brick cutting to the two amber chevrons.](crossing-18.jpg) | [The clock above the brick wall marks the return to the tram stop.](return-18.jpg) | [View](district-ink-junction.jpg) | 0 | 0 | — |
| [Frostwheel](index.html#19) | [Keep the high brick wall on your left. The loading shed closes off the far end.](crossing-19.jpg) | [The covered market and its wheel mark the end of the brick lane.](return-19.jpg) | [View](district-frostwheel.jpg) | 0 | 0 | — |
| [Resonance](index.html#20) | [The charge bank stands between the palm trees. The clinic is beyond it.](crossing-20.jpg) | [Follow the railing past the benches toward the machine tower.](return-20.jpg) | [View](district-resonance.jpg) | 0 | 0 | — |
| [Glaze Circuit](index.html#21) | [Look for the three tiers of glowing kiln windows beyond the end of the wall.](crossing-21.jpg) | [Head back along the cream wall, with the dark hillside ahead.](return-21.jpg) | [View](district-glaze-circuit.jpg) | 0 | 0 | — |
| [Rime Ferry](index.html#22) | [Walk toward the striped post. The timber landing follows the water.](crossing-22.jpg) | [Look for the gap between the two waterfront storehouses.](return-22.jpg) | [View](district-rime-ferry.jpg) | 0 | 0 | — |
| [Coil Market](index.html#23) | [The vending machine stands beside the support for the overhead rail.](crossing-23.jpg) | [Follow the underside of the track toward the two machines beside the market.](return-23.jpg) | [View](district-coil-market.jpg) | 0 | 0 | — |
| [Rosevault](index.html#24) | [Walk under the clock. The luggage is stacked by the arches beside the ramp.](crossing-24.jpg) | [The porter’s cart is beside the entrance. Keep the arches on your right.](return-24.jpg) | [View](district-rosevault.jpg) | 0 | 0 | [first](approach-rosevault-first.jpg) · [return](approach-rosevault-return.jpg) |

## Switchyard replay

[One host and 15 bots](performance.json) shared one recording. The two paths use ordinary WebGL calls or multi-draw on the same Sill build. Two rounds at 800 × 450 timed wall time through WebGL completion. Sampled actor masks, actor identities and scene pixels matched. In this sample multi-draw reduced High p95 by 2.1 ms. Balanced and Low p95 increased by 1.3 and 0.4 ms. Both modes use the new cabinet. Timings describe this machine and exclude network time.

| Detail | Ordinary p50 / p95 (ms) | Multi-draw p50 / p95 (ms) |
|---|---:|---:|
| High | 1.0 / 5.5 | 1.0 / 3.4 |
| Balanced | 1.1 / 4.1 | 1.2 / 5.4 |
| Low | 0.9 / 3.1 | 1.0 / 3.5 |
