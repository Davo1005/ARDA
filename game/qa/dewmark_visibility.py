"""Compare Rain Gardens' nursery cases, doors, scanner and Seed Exchange in both directions.

Run ParallaxArrivals --world rain before capturing either publication.
"""
import hashlib
import json

from wildleaf_visibility import Survey, main


PHOTO_TICKS = {
    "c8-a7-ab": (*range(423, 429), *range(441, 444), *range(466, 469), *range(561, 564)),
    "c8-a7-ba": (269, 270, 271),
    "c2-a3-ab": (213, 214, 215),
    "c2-a3-ba": (213, 214, 215),
    "c5-a3-ab": (489, 490, 491),
    "c5-a3-ba": (489, 490, 491),
    "c8-a8-ab": (50, 51),
    "c8-a8-ba": (82, 84),
}


def sample_ticks(assignment, name, first):
    final = len(assignment["samples"]) - 1
    hold = {*range(first - 3, min(first + 13, final + 1)), final - 1, final}
    ticks = hold.union(PHOTO_TICKS.get(name, ()))
    for side in ("cyanWindows", "amberWindows"):
        for start, end in assignment[side]:
            for edge in (start, end + 1):
                if edge <= final:
                    ticks.update(range(max(0, edge - 2), min(edge + 3, final + 1)))
    if name == "c8-a7-ab":
        ticks.update(range(421, 471))
    return sorted(ticks), sorted(hold)


def photo(label):
    name, tick, view = label["assignment"], label["tick"], label["site"]
    if view == "aim":
        return tick in PHOTO_TICKS.get(name, ())
    if view == "parked":
        return (name, tick) in {("c8-a7-ab", 730), ("c8-a7-ba", 613)}
    return view == "travel" and name == "c8-a7-ab" and tick in (424, 442)


def stone_floor(page, revision):
    """Check the five painted stepping stones, including the rim of the last basin."""
    points = [[x, z] for x in range(-21000, -18999, 50) for z in range(3200, 16001, 50)]
    rows = page.evaluate("""points => points.map(([u, v]) => {
        const x = u / 1000, z = v / 1000;
        return [u, v, view.floorAt(x, z), view.floorAt.heightAt(x, z)];
    })""", points)
    raw = json.dumps(rows, separators=(",", ":"), allow_nan=False).encode()
    return dict(revision=revision, positions=len(rows), sha256=hashlib.sha256(raw).hexdigest(),
                method="Sample x -21000..-19000 then z 3200..16000 in 50 mm steps, inclusive. "
                       "Hash compact JSON rows [x mm, z mm, floorAt, heightAt].")


DEWMARK = Survey(
    "rain-gardens", "rain", "Dewmark", ("dewmark-cues",), sample_ticks, photo,
    (3856, 2886, 432),
    "Check both edges of post 17 in 10 cm bands. Walk past both ends of the post, three nursery cases, "
    "the scanner, the entrances, the interior partition, the Seed Exchange cabinet and the stepping "
    "stones in 25 cm bands. Compare both teams in all four posture combinations and both directions. "
    "Test the continuous 421–470 C8/A7 AB interval and compare C2/A3 and C5/A3 in both assignments. "
    "If hiding the artwork leaves any difference, restore the original paving before comparing again.",
    floor_grid=stone_floor, original_meshes=("gardens-rain-court",),
)


if __name__ == "__main__":
    main(DEWMARK, __doc__)
