"""Record Opal Viaduct corner measurements from two full native arrival runs."""
import argparse
from pathlib import Path

from arrival_seed import write_seed
from run import horizontal_edge


def margins(frames, row, blocks, stopped=False):
    windows = (row["stopped"] if stopped else row)["cyanToAmber"]
    times = [t for lo, hi in windows for t in (lo, hi + 1) if t < len(frames)]
    # Consecutive single-tick windows take separate measurements at both sides.
    pair = row["cyan"], row["amber"]
    if pair in ((8, 1), (8, 8), (8, 3)):
        first = {1: 29, 8: 28, 3: 26}[row["amber"]]
        edges = [(first, "east"), (30, "west"), (30, "east"), (1, "west"), (27, "east")]
    elif pair == (6, 7):
        edges = [(23, "east"), (25, "west"), (26, "east"), (30, "west"), (3, "east")]
    else:
        edges = [(27, "east")]
    return [horizontal_edge(frames[t], blocks[i], i, side)
            for (i, side), tick in zip(edges, times, strict=True) for t in (tick - 1, tick)]


def write(output, publication):
    write_seed(output, publication, slug="opal", key="opal-viaduct", title="Opal Viaduct",
               archive_folder="vellum", examples=((8, 1), (8, 3), (8, 8), (6, 7), (7, 6), (4, 6)),
               expected_split=(12, 4, 6), margins=margins)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("publication", type=Path)
    args = parser.parse_args()
    write(args.output, args.publication)
