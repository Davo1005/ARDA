# Rime Ferry · the turn after the chart table

At the end of Ferry walk, leave the [chart table](table.webp) and look at the [island arrow](arrow.webp). The [opening beside the chest](gap.webp) looks passable. It is only 0.74 m wide. The camera is 0.90 m across. Both standing and crouched attempts stop there from either direction.

The first arrow is correct. Take the [3.07 m opening](exit.webp) on its left, between the two posts. Once outside, turn right along the [quay](turn.webp). From that point the little [printing sign](bank.webp) is almost edge-on. The [outside face](post.webp) of the island arrow only helps if the player turns back to look at the post.

The [Explore replay](turn.json) covers 21.68 m from the table through the quay entrance, past the printing bench and out the bridge door. All four combinations of stance and direction passed with 1,310 updates. These are prescribed camera movements. No Rime Ferry gameplay or scenery changed in this release.

## Next art pass

Use the island outline and a printer’s mark on the return wall to keep the wide opening and the right turn visible from the path. Give a hand-printed nursery route a reason to exist beside the automated lock. Keep the older island arrows and the inscription over the door. Use the [doorway](door.webp), [paired plates](print.webp) and [bridge exit](bridge.webp) as controls. Check the [ticket press](ticket.webp), [porch](porch.webp) and [pavilion](pavilion.webp) on the way in.

## Reproduce

Run from the repository root with the game running and the output folder created. The [14 cameras](cameras.json) have fixed positions and image hashes. Compare the resulting route against the same published files.

```sh
python -B game/qa/kilnmark_scout.py http://127.0.0.1:5081 .local-check/ferry
node game/qa/kilnmark_ferry.mjs .local-check/kilnmark-run .local-check/ferry/turn.json
```
