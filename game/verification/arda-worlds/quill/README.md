# Quill · Dyer’s Cut

[Compare the photographs](index.html) or [replay the first second](step.html#sight) from a local checkout. Both viewers work offline. In the game open **Dyer’s Cut → Skip trailer → Explore world → Find the forgery**. The story starts at 2×. Select the next location to travel. Changing zoom carries through to the next view. **Return to start** restores your previous camera and magnification.

## One feather, three water jars

| Stop | Look for | Keyboard | Touch |
|---|---|---|---|
| Heron seal | A notch cut into the feather on the water cart | [Cart](story/quill-1120-seal.jpg) | [Cart](story/quill-320-seal.jpg) |
| Hidden jars | Indigo wrapped over one of the three seals | [Jars](story/quill-1120-jars.jpg) | [Jars](story/quill-320-jars.jpg) |
| Dyed screens | A woven mark above the nine diamonds | [Cloth](story/quill-1120-cloth.jpg) | [Cloth](story/quill-320-cloth.jpg) |
| Water census | A die held between two combs | [Die](story/quill-1120-meter.jpg) | [Die](story/quill-320-meter.jpg) |
| Census lens | The machine’s tally and two choices | [Puzzle](story/quill-1120-lens.jpg) | [Puzzle](story/quill-320-lens.jpg) |

<details><summary>Compare the two answers</summary>

Choosing **Notched** brings the [hand carving](story/quill-1120-original.jpg) into view. **Check seal** returns to the cart and **Try again** returns to the question. **Smooth** reveals the [machine copy](story/quill-1120-copy.jpg). Use **See original** and **Compare copy** to alternate between the two close-ups. The jar lens sits 57 cm above the ground at 2×. Walking, collision and match cameras stay unchanged.

</details>

The [branching tour](story/quill.json) is separate from [Dyers’ walk](walk/walk.json). All four on-foot stops and the [touch return](walk/portrait/walk.json) remain available. [All 20 walks](walks.json) matched Watchglass on 68 stops and 8,338 camera frames. The [journal](journal/receipt.json) uses the existing stamps. The [Breakwater story](breakwater/sand.json) also passed both controls after the shared toolbar change. [Audio tests](audio.json) cover quiet defaults and saved choices.

## Seeing a player before landing a hit

* Cyan 6 and Amber 6 are visible to one another at tick 0 when looking directly at each other. The first mutual hit arrives at tick 11, after they clear the screen. The line closes at tick 35.
* With Cyan 5 on mark A and Amber 5 on B, the terrace blocks the first shot until tick 23. The central building closes the line at tick 37. Swap their marks and they hit on ticks 47–60. The 24-tick delay is 0.4 seconds. Compare [both assignments](after-dyer-contact.json) and [the two clearance plots](step.html#sight).
* [7,808 independent shots](comparison.json) matched the previous release. The 488 duel attempts and 488 full-room attempts each gave 152 intended hits and 336 misses. No bystander intercepted a hit. [124,696 occupied start samples](damage.json) per release showed no newly damaging shot.
* [11,862 visual comparisons](quill-sight.json) retained every body mask. The actual recipient showed natural colour in all 456 full-room damaging observations. With small-screen smoothing on, six observations lost one colour pixel each at tick 20 or 40. Another 120 changed intensity only. The desktop and unsmoothed samples matched. [169 paired motion and equipment records and ten guide pairs](photos.json) cover the transitions. [Viewer checks](step-checks.json) cover both widths.

## Routes and rendering

The [native replay](after-dyer.json) matched 28,402 positions along 32 deck paths. Cyan arrived first 63 times and Amber 65. The two teams completed [32 standing and crouched returns through nine doors](dyer-return.json) and two 43-leg patrols. [92,160 sightline samples](sight.json) and [286 routes](paths.json) matched. The [24-world survey](first-arrivals.json) covers 3,072 distinct starts in 3,456 comparisons.

[Art checks](art/art-check.json) cover both renderers, 40 photo pairs, 120 new material checks, 108 actor masks and 228 previous checks. [Seven cameras](quill-views.json) were captured at 1× and 2×. Across [20 fixed views](cost.json) multi-draw held at 479 calls and submitted 1.30% more vertices. Single-draw rose from 650 to 658 calls and submitted 1.45% fewer vertices. Compare [trial one](inspection-first.json), [two](inspection-second.json) and [three](inspection-third.json), each with 336 frames per release. The paired medians stayed equal at 3.9, 4.0 and 3.5 ms respectively. The [room replay](performance.json) compares rendering modes within the new build. Measurements used desktop Chrome and touch emulation. Physical handset timing remains open.

[Reproduction commands](../../../../context/TECHNICAL.md#quill-checks) · [Previous release](../watchglass/README.md)
