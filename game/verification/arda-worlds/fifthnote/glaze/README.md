# Glaze Circuit · paper hall to kiln yard

The [eight standing views](cameras.json) follow the existing Kiln walk and its intermediate waypoints. Glaze Circuit has the same map revision as Rimshift. These photos establish the starting point for the next artwork.

Start in the [paper hall](paper.webp) and turn at the [outside corner](corner.webp). At this distance the outer face below the drying rack is a broad, empty surface. The [studio doorway](entry.webp) frames the kiln, pots and shelf. At the second stop the [kiln](kiln.webp) still holds two clay pieces. The [ceramics shelf](shelf.webp) displays a white jar, a green vase and a blue-rimmed bowl.

The third stop faces a [potter's wheel](plinth.webp) on one side and [drying bowls](rack.webp) on the other. From the [courtyard](yard.webp) the player sees the indigo curtains and a bare interior wall between the rack and kiln.

## Work to try

1. Place a small hand-painted repair mark on the lane side of the rack. From the corner it should point to the open doorway without obscuring the bowls.
2. Repeat the blue diamond from [Mend the bowl](../../goldleaf/README.md) on a set of glaze samples near the shelf. Keep the white jar silhouette and all existing samples legible. Leave the quest items in their original places.
3. Use the south wall visible through the curtains to show how a potter rescues pieces rejected by the sorter. Preserve the kiln stamp, existing return path, doorway and opposing silhouettes.

Repeat from a running checkout with Python, Chrome, Playwright and Pillow.

```sh
python -B game/qa/fifthnote_scout.py http://127.0.0.1:5081 .local-check/replay/glaze
```
