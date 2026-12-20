# Underleaf · the nursery corner

On the opening step at 360 × 204, A7 can already damage C6 at [tick 11](after/a7-forward-blend-11.webp). In the 20 Hz presentation, the first change is [a single shadow pixel at 14](after/a7-forward-blend-14.webp). The first body pixels appear [at 15](after/a7-forward-blend-15.webp), four simulation ticks after damage becomes possible. The first 2 × 2 patch of strong contrast appears [at 17](after/a7-forward-blend-17.webp).

![Four stages of the opening from A7 above and C6 below](detail.webp)

These are 6× nearest-neighbour enlargements of the same 32 × 28 centre crop. From left to right, each row shows the first hit, the first RGB change, the first body sample and the first 2 × 2 contrast patch. The top row is A7 at ticks 11, 14, 15, 17. The bottom row is C6 at ticks 13, 14, 15, 17.

## Reading the two directions

Both actors are Fitters carrying the same slot 19 weapon. A7 stands and C6 crouches. They move together, 50 mm per tick in the same world direction. The forward step opens the lane and the backward step closes it. A7 uses heading 101 and C6 uses the mirrored offset. The two rays pass different points on the corner. They do not represent the same ray fired backwards.

Each cell below gives **360 × 204 / 800 × 450** when the two WebGL sizes differ. Opening rows give the **first** qualifying tick. Closing rows give the **last**. In all eight sequences the first or last visible body pixel coincides with a colour change inside the body mask.

| Viewer | Step | Target pose | Room hit | Any RGB | Body | 2 × 2 patch |
|---|---|---|---:|---:|---:|---:|
| A7 | Opening | Native | 11 | 12 | 13 | 14 |
| A7 | Opening | 20 Hz | 11 | 14 / 13 | 15 | 17 / 16 |
| C6 | Opening | Native | 13 | 13 | 14 | 15 / 14 |
| C6 | Opening | 20 Hz | 13 | 14 | 15 | 17 / 15 |
| A7 | Closing | Native | 11 | 10 | 9 | 8 |
| A7 | Closing | 20 Hz | 11 | 11 / 12 | 11 | 9 / 10 |
| C6 | Closing | Native | 9 | 9 | 8 | 7 / 8 |
| C6 | Closing | 20 Hz | 9 | 10 | 9 / 10 | 8 / 9 |

At [tick 10 on the closing step](after/c6-back-blend-10.webp) the server has already blocked C6's shot. At 360 pixels wide there is still one shadow pixel. At 800 there are four weak body pixels. The local first-person weapon made no difference to the counts of changed pixels in these views.

**Human recognition remains unmeasured.** A single nonzero sample can be faint, and shadows can appear before any body surface. The 2 × 2 test records four adjacent body pixels where removing the actor changes at least one RGB channel by 32 levels. This is a repeatable contrast measurement. The captures use desktop Chrome at two viewport sizes, without a physical phone or a player recognition study.

## Evidence

- [sight.json](sight.json) contains inclusive first and last ticks under `windows`, and per-tick results under `before.rows` and `after.rows`. Names follow `viewer-step-policy-tick`. Both archives contain 184 active-game WebP captures at 360 × 204. The 800 × 450 controls store RGBA digests and counts.
- [Native samples](../rooms/poses.json.gz) supply the 16 seats, look angles, stance, equipment, hit and recipient. Each tick is an independent probe. The observer stays at the recorded position. `native` uses the target's recorded position, while `blend` substitutes only the target's presentation from the game's 20 Hz tracker. Movement pre-roll starts at tick −6. Each sequence uses the same stride animation and time, with 4,500 ms at tick 11.
- The untouched gameplay renderer must reproduce every sampled RGBA digest. The photographs retain the viewer's weapon. During measurement, other players and the world keep their depth. A colour clear before drawing the target isolates its samples. `full` includes equipment, `body` excludes the target's held prop triangles. Both exclude boot shadows.
- `rgb` counts screen changes when the target disappears, including shadows. `onBody` counts only changes on the body-only mask. `strong` counts pixels meeting the stated contrast threshold. `square` reports whether they contain a complete 2 × 2 patch. The 360 masks use top-left offsets, 360 × y + x. For any colour-only sample with no equipped geometry, `noBootRgb` repeats the comparison after hiding only that actor's boot shadow. All seven such cases at 360 and eight at 800 resolve to zero.
- The two builds agree on all 368 size-and-pose samples. A7's opening body and equipped counts also agree with all 92 corresponding [Sunshower controls](../../sunshower/motion/sunshower-samples.json.gz). Twelve damaging views per size have no visible body. The same room probe contributes to both presentation policies.

## Reproduce

Use Playwright with Chrome and Pillow from the repository root. The last command verifies the archive offline.

```powershell
python game/qa/underleaf_sight.py before --url http://127.0.0.1:5081
python game/qa/underleaf_sight.py after --url http://127.0.0.1:6942
python game/qa/underleaf_sight.py archive
python game/qa/underleaf_sight.py verify
```

To replay fresh native ledgers, add `--nav .local-check/underleaf-rooms` to each command. The capture folders must then contain `before/poses.json` and `after/poses.json`.
