"""Record Salt Archive corner measurements from two full native arrival runs."""
import argparse
from pathlib import Path

from arrival_seed import write_seed
from run import horizontal_edge


def margins(frames, row, blocks, stopped=False):
    windows = (row["stopped"] if stopped else row)["cyanToAmber"]
    if row["cyan"] == 4:
        edges = [(19, "east"), (14, "west"), (18, "east")]
    elif row["amber"] == 2:
        edges = [(20, "east"), (14, "west"), (18, "east")]
    elif row["cyan"] == 5 and row["cyanMark"] == "A":
        edges = [(14, "east"), (18, "west"), (18, "east")]
    else:
        edges = [(15 if row["cyan"] == 6 else 18, "east")]
    times = [windows[0][0]]
    if len(edges) == 3:
        times.extend((windows[0][1] + 1, windows[1][0]))
    measured = [horizontal_edge(frames[t], blocks[i], i, side)
                for (i, side), tick in zip(edges, times, strict=True) for t in (tick - 1, tick)]
    if (row["cyan"], row["amber"]) == (5, 2):
        # Just before this opening, distinct objects stop the rays from opposite ends.
        measured[2:2] = [horizontal_edge(frames[t], blocks[19], 19, "east", "amberToCyan")
                         for t in (times[0] - 1, times[0])]
    return measured


def write(output, publication):
    write_seed(output, publication, slug="salt", key="salt-archive", title="Salt Archive",
               archive_folder="wildleaf", examples=((5, 3), (5, 2), (7, 3), (4, 2), (6, 3)),
               expected_split=(177, 5, 3), margins=margins)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("publication", type=Path)
    args = parser.parse_args()
    write(args.output, args.publication)
