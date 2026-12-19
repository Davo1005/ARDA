"""Test the Opal Viaduct detour at the archways and on both sides of post 30.

Run ParallaxArrivals --world opal before capturing each publication.
"""
from wildleaf_visibility import Survey, main

# Preserve the flanking blocked ticks as well as the single-tick openings.
PHOTO_TICKS = {
    "c8-a3-ab": (104, 105, 106, 111, 112, 113, 433, 434),
    "c8-a3-ba": (104, 105, 106, 111, 112, 113),
    "c8-a8-ab": (42, 43, 44),
    "c8-a8-ba": (42, 43, 44),
    "c6-a7-ab": (388, 389, 390),
    "c6-a7-ba": (388, 389, 390),
    "c8-a1-ab": (3, 4, 92, 93),
    "c7-a6-ab": (25, 26),
    "c4-a6-ab": (289, 290),
}


def sample_ticks(assignment, name, first):
    final = len(assignment["samples"]) - 1
    hold = {*range(first - 3, min(first + 13, final + 1)), final - 1, final}
    ticks = set(hold)
    for side in ("cyanWindows", "amberWindows"):
        for start, end in assignment[side]:
            for edge in (start, end + 1):
                if edge <= final:
                    ticks.update(range(max(0, edge - 3), min(edge + 4, final + 1)))
    if name.startswith("c8-a3-"):
        ticks.update(range(96, 121))
    if name.startswith("c8-a8-"):
        ticks.update(range(37, 51))
    if name.startswith("c6-a7-"):
        ticks.update(range(381, 398))
    return sorted(ticks), sorted(hold)


def photo(label):
    name, tick, view = label["assignment"], label["tick"], label["site"]
    if view == "aim":
        return tick in PHOTO_TICKS.get(name, ())
    if view == "parked":
        return (name, tick) in {("c8-a3-ab", 984), ("c8-a3-ba", 1001)}
    return view == "travel" and name == "c8-a3-ab" and tick in (105, 112)


WAYPOST = Survey(
    "opal-viaduct", "opal", "Waypost", ("waypost-cues",), sample_ticks, photo,
    (2388, 3120, 396),
    "Cross post 30 from all four faces, sampling native foot positions in 10 cm bands. "
    "Walk both ways across the outer posts, both edges of the two doors and the eastern screen "
    "in 25 cm bands. Test both teams and all four standing and crouching combinations. "
    "Measure each tick from 96 through 120 on C8/A3, 37 through 50 on C8/A8, and 381 through 397 "
    "on C6/A7, swapping destinations. Held samples end at the second arrival if earlier.",
    native_scenario="opal-waypost",
)


if __name__ == "__main__":
    main(WAYPOST, __doc__)
