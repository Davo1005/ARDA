"""Measure the two sides of the market corner and the raised crossing at Frostwheel."""
import argparse
from pathlib import Path

from arrival_seed import write_seed
from run import check, horizontal_edge, horizontal_gap


def margins(frames, row, blocks, stopped=False):
    first = (row["stopped"] if stopped else row)["first"]
    # The east wall projects 15 mm past the south wall. The limiting end depends on the ray angle.
    east_first = (row["cyan"], row["amber"], row["cyanMark"]) == (7, 2, "B")
    index, other = (27, 29) if east_first else (29, 27)
    edges = []
    for tick in (first - 1, first):
        frame = frames[tick]
        edge = horizontal_edge(frame, blocks[index], index, "east")
        gap = horizontal_gap(frame, blocks[other], "east")
        faces = [[v["index"] for v in (frame[d]["centreHit"] or {}).get("faces", [])]
                 for d in ("cyanToAmber", "amberToCyan")]
        if tick == first:
            check(gap > 0 and not any(faces), "both market walls cleared")
        else:
            check(faces == [[index], [other if gap <= 0 else index]], "market faces in each direction")
        edge.update(otherBlock=other, otherSide="east", otherClearanceMm=round(1000 * gap, 4),
                    cyanFaces=faces[0], amberFaces=faces[1])
        edges.append(edge)
    return edges


def write(output, publication):
    write_seed(output, publication, slug="frostwheel", key="montreal", title="Frostwheel",
               archive_folder="dewmark", examples=((7, 2), (7, 8), (7, 3), (2, 8), (8, 2), (5, 5)),
               expected_split=(169, 7, 2), margins=margins, include_crossing=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("publication", type=Path)
    args = parser.parse_args()
    write(args.output, args.publication)
