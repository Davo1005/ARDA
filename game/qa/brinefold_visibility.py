"""Compare Salt Archive from both ends of the drawer shelf and during a first-arrival hold.

Run ParallaxArrivals --world salt before capturing each edition.
"""
from wildleaf_visibility import Survey, main

PHOTOS = {
    "c5-a3-ab": (235, 236, 263, 264, 375, 376, 488, 489, 501, 502),
    "c5-a3-ba": (412, 413, 517, 518, 554, 555),
    "c5-a2-ab": (310, 311, 313, 314),
    "c5-a2-ba": (11, 12, 267, 268, 313, 314),
    "c4-a2-ba": (253, 257),
}


def sample_ticks(assignment, name, first):
    final = len(assignment["samples"]) - 1
    hold = {first + dt for dt in range(-3, 13)} | {final - 1, final}
    ticks = set(hold)
    for side in ("cyanWindows", "amberWindows"):
        for start, end in assignment[side]:
            for edge in (start, end + 1):
                if edge <= final:
                    pad = 4 if name.startswith("c5-") else 2
                    ticks.update(range(edge - pad, edge + pad + 1))
    if name == "c5-a3-ab":
        ticks.update(range(231, 270))
    if name.startswith("c4-a2"):
        ticks.update(range(249, 263))
    if name.startswith("c5-a2"):
        ticks.update(range(262 if name.endswith("ba") else 306, 321))
    if name.startswith(("c4-a2", "c5-a2", "c5-a3")):
        hold.update(ticks)
    return sorted(ticks), sorted(hold)


def photo(label):
    name, t, kind = label["assignment"], label["tick"], label["site"]
    if kind == "aim":
        return t in PHOTOS.get(name, ())
    if kind == "parked":
        return "-a2-" in name and t > 239 and t in PHOTOS.get(name, ())
    return kind == "travel" and (name, t) in {("c5-a3-ab", 236), ("c5-a2-ba", 268)}


BRINEFOLD = Survey(
    "salt-archive", "salt", "Brinefold", ("brinefold-cues",), sample_ticks, photo,
    (3812, 2838, 850),
    "Test the east and west edges of the paired drawers from both directions in 10 cm bands. "
    "Use 25 cm bands at the east edge of the north shelf, the deck and the north end of the mural. "
    "Every crossing includes both teams in all standing and crouched combinations. "
    "For C4/A2, C5/A2 and C5/A3, include the same moving and held ticks around the sight changes. "
    "A2 stops at tick 239. C5/A2 BA is sampled every tick from 262 through 320. "
    "When hiding the cue faces leaves a difference, also restore the original two red bindings "
    "from the baseline publication before checking the full new rendering again.",
    native_scenario="salt-brinefold", changed_holds=4,
    original_meshes=("frontline-screen-1", "frontline-screen-4"),
)


if __name__ == "__main__":
    main(BRINEFOLD, __doc__)
