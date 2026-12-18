# Enamel · 18 December 2026

The human crews marked their supplies with local emblems after the machines took over distribution. Look for a mended pot on the truck at **Coalclay**, a gold bookmark by the **Cinder Library** radio and a stopped clock on the equipment at **Rosevault**.

Open the [offline field album](index.html#4) from a checkout. Drag the divider or use the arrow keys to compare Capstan (`acd7fdb`) and Enamel at 800 × 450. Each sector has three matched pairs. **Crew mark** shows the new plate. **First side** and **Other side** are control views from the ramps. A plate can be out of frame in the controls.

In Explore, use **Visit front line**. Twelve routes start at a human outpost. On the other twelve, continue with **Visit crossing → Visit outpost**. Choose **Crew mark**, then **2×**. The camera drops to a crouching view to frame the sign while you are at the stop. **Back to route** restores the previous camera, clue and zoom. [Switchyard on phone](crew-depot-320.png) · [Rosevault on desktop](crew-yerevan-1120.png) · [Reproduction steps](../../../../context/TECHNICAL.md#enamel-checks)

![The firing stacks on the first aid chest before and after the enamel pass](crew-04.jpg)

## Kiln Arcade visibility

On the [north side](kiln-contrast-north.jpg) of the casting trolley, pale refractory tiles raise the median difference in brightness between each foreground actor and its background by at least **4.0 levels out of 255**. On the [south side](kiln-contrast-south.jpg) the minimum gain is **18.5**. At the near edge the gains are at least 13.0 and 28.7. These are differences in rendered luma, measured over visible actor pixels. Human reaction times remain unmeasured.

[All 96 samples](contrast.json) cover two teams, standing and crouching, three detail levels, two approaches and four positions. Actor masks matched with and without depth testing. Crouched actors directly behind the trolley remain hidden. The original 1,072 triangles, bounds, local baked shadow and two sampled spawn images were preserved. The full shadow texture changed elsewhere in the scene.

## Layout decisions

- **Saffron Tideworks.** The [placement study](entry.json) sampled 15,058 alternative footprints. Of these, 498 improved the 60/68 first-entry split, kept the two starting rays screened and held the median centre gap to 0.050 s or less. Every one advanced at least one moving contact by 2.333 s or more. The crew kept the winch in place.
- **Breakwater.** A [ladder housing trial](quay.json) across the direct sightline also stopped both players on the landing walk. Beside the tug the housing left the line open. The stowed hatch is a study for a later scenery pass. No ladder or new blocking volume ships here.
- **Unchanged gameplay.** The [128 Saffron runs](races.json) and [512 Canopy runs](kiln-races.json) reproduced Capstan’s entry and first-sight data. Kiln Arcade retains the 65/63 split. Among [1,536 opposing pairs](balance.json), 11 retain a direct standing sightline at spawn across six sectors. Switchyard has four, Kiln Arcade and Coil Market two each, Breakwater, Opal Viaduct and Resonance one each.

## All 24 environments

The [new outpost cameras](crew.json) each passed a one-metre forward step. [Keyboard at 1120 px](tour-1120.json) and [emulated touch at 320 px](tour-320.json) each completed 24 crew visits, 48 cover visits and 72 district returns. Sampled postcards downloaded with the expected titles. [Audio](audio.json) starts with background and footsteps off and retains each preference.

[Both teams](routes.json) reach the 131 cover pieces, ramps and bypasses. [Recorded movement](paths.json) matched on 286 directed walks across 22 maps over 196,022 frames. The [crossing check](crossings.json) ran all 24 decks in both directions standing, sprinting and crouching. [Canopy](access.json) passed 128 returns and [Folio](pier.json) passed 176 entrance and 34 rail returns. The bot suite covered 2,368 navigation trips, 31 rooms, 96 deck rays and 22 pulse checks. The [lighting](lighting.json) and [Canvas fallback](fallback.json) runs covered every map.

[Twenty fixed views per map](views.json) submitted **25,378,857 vertices**, down from 25,420,503, with 7,861 draw calls in either build. Five sectors submitted more geometry. Coil Market has the largest increase. The [static renderer comparison](static.json) matched in all 480 frames. The counts below are totals across twenty poses and detail combinations per map.

| Sector | Human outpost | Crossing | Opposite approach | Vertex change |
|---|---|---|---|---:|
| [Switchyard](index.html#1) | [Last tram](crew-01.jpg) | [First](crossing-01.jpg) | [Return](return-01.jpg) | +4,035 |
| [Parallax](index.html#2) | [Listening dish](crew-02.jpg) | [First](crossing-02.jpg) | [Return](return-02.jpg) | -84 |
| [Breakwater](index.html#3) | [Water tug](crew-03.jpg) | [First](crossing-03.jpg) | [Return](return-03.jpg) | -3,456 |
| [Kiln Arcade](index.html#4) | [Night furnaces](crew-04.jpg) | [First](crossing-04.jpg) | [Return](return-04.jpg) | +3,843 |
| [Rain Gardens](index.html#5) | [Rain leaf](crew-05.jpg) | [First](crossing-05.jpg) | [Return](return-05.jpg) | -3,504 |
| [Salt Archive](index.html#6) | [Salt peaks](crew-06.jpg) | [First](crossing-06.jpg) | [Return](return-06.jpg) | +1,152 |
| [Tideglass Works](index.html#7) | [Half gate](crew-07.jpg) | [First](crossing-07.jpg) | [Return](return-07.jpg) | -1,008 |
| [Reedline Conservatory](index.html#8) | [Reed cuttings](crew-08.jpg) | [First](crossing-08.jpg) | [Return](return-08.jpg) | -1,140 |
| [Opal Viaduct](index.html#9) | [Broken span](crew-09.jpg) | [First](crossing-09.jpg) | [Return](return-09.jpg) | -2,832 |
| [Cinder Library](index.html#10) | [Binders’ stamp](crew-10.jpg) | [First](crossing-10.jpg) | [Return](return-10.jpg) | -2,712 |
| [Saffron Tideworks](index.html#11) | [Clinic case](crew-11.jpg) | [First](crossing-11.jpg) | [Return](return-11.jpg) | -3,264 |
| [Cloudbell Conservatory](index.html#12) | [Glass dome](crew-12.jpg) | [First](crossing-12.jpg) | [Return](return-12.jpg) | -600 |
| [Kestrel Cableway](index.html#13) | [Rescue gondola](crew-13.jpg) | [First](crossing-13.jpg) | [Return](return-13.jpg) | -2,112 |
| [Spindle Quay](index.html#14) | [Twin sails](crew-14.jpg) | [First](crossing-14.jpg) | [Return](return-14.jpg) | -648 |
| [Coalclay](index.html#15) | [Mended jar](crew-15.jpg) | [First](crossing-15.jpg) | [Return](return-15.jpg) | -6,576 |
| [Cerulean Lift](index.html#16) | [Lift steps](crew-16.jpg) | [First](crossing-16.jpg) | [Return](return-16.jpg) | -2,424 |
| [Dyer’s Cut](index.html#17) | [Heron seal](crew-17.jpg) | [First](crossing-17.jpg) | [Return](return-17.jpg) | +1,068 |
| [Ink Junction](index.html#18) | [Last edition](crew-18.jpg) | [First](crossing-18.jpg) | [Return](return-18.jpg) | -10,752 |
| [Frostwheel](index.html#19) | [Market wheel](crew-19.jpg) | [First](crossing-19.jpg) | [Return](return-19.jpg) | -3,024 |
| [Resonance](index.html#20) | [Five beats](crew-20.jpg) | [First](crossing-20.jpg) | [Return](return-20.jpg) | -7,128 |
| [Glaze Circuit](index.html#21) | [Sprouting bowl](crew-21.jpg) | [First](crossing-21.jpg) | [Return](return-21.jpg) | -4,248 |
| [Rime Ferry](index.html#22) | [Winter ferry](crew-22.jpg) | [First](crossing-22.jpg) | [Return](return-22.jpg) | -2,112 |
| [Coil Market](index.html#23) | [Sealed letter](crew-23.jpg) | [First](crossing-23.jpg) | [Return](return-23.jpg) | +7,488 |
| [Rosevault](index.html#24) | [Station clock](crew-24.jpg) | [First](crossing-24.jpg) | [Return](return-24.jpg) | -1,608 |

## Sixteen-seat replay

The [Kiln Arcade replay](performance.json) ran twice at each quality level with a local player and 15 bots. Both paths use the same Enamel recording at 800 × 450. Sampled scene pixels, actor IDs and depth masks matched. Wall time through WebGL completion varies by machine and workload.

| Detail | Ordinary p50 / p95 (ms) | Multi-draw p50 / p95 (ms) |
|---|---:|---:|
| High | 0.7 / 2.5 | 0.8 / 3.0 |
| Balanced | 0.6 / 2.6 | 0.6 / 2.4 |
| Low | 0.6 / 1.8 | 0.7 / 3.6 |
