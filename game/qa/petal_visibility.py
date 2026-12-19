"""Compare both Cloudbell approaches to the pressure meters and the upper walk.

Run ParallaxArrivals --world cloudbell for each publication first.
"""
import hashlib
import json

from wildleaf_visibility import Survey, main


AIM_TICKS = {
    "c6-a6-ab": (940, 941, 949, 950, 953, 954),
    "c6-a6-ba": (940, 941, 949, 950, 953, 954),
    "c6-a4-ab": (952, 953, 954),
    "c6-a4-ba": (952, 953, 954),
    "c6-a7-ab": (*range(279, 287), 1005, 1006),
    "c6-a7-ba": (279, 280, 285, 286, 1005, 1006),
    "c1-a1-ab": (51, 52, 66, 67),
}


def sample_ticks(assignment, name, first):
    final = len(assignment["samples"]) - 1
    hold = {*range(first - 3, min(first + 13, final + 1)), final - 1, final}
    if name.startswith("c6-a6"):
        hold.update(range(882, 961))
    elif name.startswith("c6-a4"):
        hold.update(range(938, 966))
    moving = set(hold)
    if name.startswith("c6-a7"):
        moving.update(range(275, 291))
        moving.update(range(1000, 1013))
    for side in ("cyanWindows", "amberWindows"):
        for start, end in assignment[side]:
            for edge in (start, end + 1):
                if edge <= final:
                    moving.update(range(max(0, edge - 2), min(edge + 3, final + 1)))
    return sorted(moving), sorted(hold)


def photo(label):
    name, tick, view = label["assignment"], label["tick"], label["site"]
    if tick not in AIM_TICKS.get(name, ()):
        return False
    if view == "parked":
        return name.startswith(("c6-a4", "c6-a6"))
    if view == "travel":
        return (name, tick) in {("c6-a6-ab", 950), ("c6-a6-ba", 941), ("c6-a7-ab", 280)}
    return view == "aim"


def floor_grid(page, revision):
    # Include both corners, the exterior pressure cabinet and both ramp seams.
    bounds = [(-15, -10, 5, 12), (10, 18, 3, 12), (-11, 1, 18, 22)]
    points = [[x, z] for a, b, c, d in bounds
              for x in range(10 * a, 10 * b + 1) for z in range(10 * c, 10 * d + 1)]
    rows = page.evaluate("""points => points.map(([u, v]) => {
        const x = u / 10, z = v / 10;
        return [u, v, view.floorAt(x, z), view.floorAt.heightAt(x, z)];
    })""", points)
    raw = json.dumps(rows, separators=(",", ":"), allow_nan=False).encode()
    return dict(revision=revision, boundsMetres=bounds, positions=len(rows),
                sha256=hashlib.sha256(raw).hexdigest(),
                method="Visit each [xMin, xMax, zMin, zMax] in order. Step x then z in decimetres, "
                       "inclusive. Hash compact JSON rows [x dm, z dm, floorAt, heightAt].")


PETAL = Survey(
    "cloudbell-conservatory", "cloudbell", "Petal", ("petal-cues",), sample_ticks, photo,
    (2208, 2964, 732),
    "Track the two northern corners in 10 cm bands. Sample the four jambs, the meter cabinet from "
    "all four sides and the inner cabinet in 25 cm bands. Use both teams, all four posture combinations "
    "and both directions. Compare moving and held C6/A6 at every tick 882–960 and C6/A4 at 938–965 "
    "with exchanged marks. Follow C6/A7 continuously at 275–290 and 1000–1012.",
    floor_grid=floor_grid, changed_holds=4,
)


if __name__ == "__main__":
    main(PETAL, __doc__)
