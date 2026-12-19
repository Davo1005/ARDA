# Waxwing · The letter at gate 07

[Carry the letter offline](index.html) · [See the paper move](index.html#paper) · [Compare the two runners](index.html#sight) · [Repeat the checks](../../../../context/TECHNICAL.md#waxwing-checks)

In **Coil Market → Explore world → Carry mail**, help the umbrella makers receive an unopened letter. Read the number above the courier van, follow the gold V to the left locker, then turn the box to compare the winged slot with the AI sorter’s eye. Three umbrella stamps on the receipt tell you where to go.

![The perforated receipt for gate 07](art/webgl-receipt-2x.jpg)

## Follow the courier

The direct route is **07 → Down → Left → Wings → Post → Umbrellas**. Try **Eye** to see the sorter’s gripping teeth. **Turn** brings the letter back to the winged side. **Return to start** restores your original view. This story lives in Explore and leaves the guided walk, match controls and player profile alone.

- [Keyboard and emulated touch](story/waxwing.json) covered 43 visits each across 13 scenes and all 26 choices, including mistakes, retry, replay, leaving with the envelope visible, zoom and reduced motion. See the [van](story/gate-320.jpg), [handoff](story/safe-1120.jpg) and [acknowledgement](story/sent-320.jpg).
- [The story comparison](tours.json) checked both approaches to all 24 sectors. The 22 previous stories retain their views and choices. Rosevault remains the only sector without an interactive story.
- [The 68 photo pairs](art/waxwing.json) cover 34 views in WebGL and Canvas. In each renderer, 25 ordinary views including a match have zero changed pixels. The existing street faces, glass and shadows survive. The new paper appears only on the hand side during the delivery. The [gallery test](gallery.json) loads the steps, pairs and 40 player views at each width.
- [Market walk](walk/walk.json), [portrait controls](walk/portrait/walk.json), [journal](journal/receipt.json), [locker row](panels/locker-row.json) and [sorting tray](panels/sorting-tray.json) retain their returns. [Sound](audio.json) starts with ambience and footsteps muted and honours separate saved settings.

## Inside the hand slot

The envelope tilts toward the opening and travels past the metal lip. Each fold and the wax seal are clipped at that lip. At 1.1 seconds the receipt starts feeding over the old stub and at 2.02 seconds the full strip is visible. Reduced motion displays it immediately after posting. [133 sampled frames](tours.json) verify position, direction, clipping and suppression from behind the slot or during play.

[The five camera views](views.json) use 761 draw submissions, 1,690 ranges and 2,244,201 vertices in each build. [The High replay](art-replay.json) used a [16-seat recording](tokyo.json.gz) with 15 bots. The median and p95 frame times were 0.80 and 5.64 ms in both builds. The 12 sampled frames had identical colours and actor masks. [Multi-draw comparisons](performance.json) cover all three quality levels. These are desktop timings from a local replay. Physical phones and network latency remain untested.

## What the locker hides

[The route ledger](waxwing-navigation.json) covers 23,746 positions and 128 team assignments. On 79 assignments the sightline opens more than once. Stopping the first runner at the destination changes 14 assignments. Of 53,673 torso shots per policy, 45,277 are clear while moving and 44,809 while holding. All 468 additional blocked shots hit the umbrella post.

| Cyan 2 / Amber 2 | Moving, open ticks | Held, open ticks |
| --- | --- | --- |
| A / B | 37–119, 236–260, 303–340, 371–484 | 37–119, 236–255, 305–338, 372–484 |
| B / A | 37–119, 236–484 | 37–119, 236–256, 304–338, 372–484 |

**Known gap at tick 36.** In both builds, 4 of the 1,940 segments in the [triangle comparison](motion/waxwing-sight.json) cross locker 107 without touching its visible steel. All four are the same instant with assignments and movement policies swapped. The line crosses 63.2252 mm of cover at 1.21 m. Foot 112 reaches only 0.94 m. Tick 37 is open by 8.841 mm. The [next task](../../../../tasks/engineering/city-exploration.md#next-in-line) preserves all 1,094 clear lines.

Both releases match across 20,568 visibility comparisons, 128 native walks, 11,912 foot samples and 53,414 floor grid locations. All 10,614 in-frame rivals with clear shots remained visible. In 453 travel views the camera faced away from the rival. The 72 photo pairs were byte-identical and share one file per pair.

## Routes and live play

The market checks cover 320 story approaches, 256 protected start pairs, 416 doorway returns, 96 shelter returns, 240 routes, 20 cover visits, 16 crossings and 160 bot legs completed on one plan each. All 92,160 moving sight samples agree. In four local 90-second rooms per release all 12 bots moved and registered hits. Fender recorded 6,548 states and 67 bot impacts. Waxwing recorded 6,741 states and 70 bot impacts. Match counts vary between runs.

Across the game, [navigation](nav.json), [balance](balance.json), [crossings](crossings.json) and [cover](retained/cover.json) passed. Ten opening suites preserved 3,456 results, including [dispatch](dispatch-races.json). [286 paths](paths.json) match over 196,788 camera frames and [22 guided walks](walks.json) retain 76 stops and 9,002 frames. [Desktop](tour-1120.json) and [portrait](tour-320.json) checks cover all 24 sectors.
