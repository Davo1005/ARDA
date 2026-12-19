"""Measure the market approach and the short shelter interruption at Spindle Quay."""
import argparse
from pathlib import Path

from arrival_seed import write_seed
from run import horizontal_edge


def margins(frames, row, blocks, stopped=False):
    windows = (row["stopped"] if stopped else row)["cyanToAmber"]
    pair = row["cyan"], row["amber"]
    if pair == (1, 6):
        # This line doubles back around the same edge instead of crossing the whole shelter.
        edges = [(6, "east"), (84, "west"), (84, "west")]
    elif pair in ((4, 3), (6, 3)):
        edges = [(84, "east")]
    else:
        edges = [(5, "east"), (84, "west"), (84, "east")]
    changes = [t for lo, hi in windows for t in (lo, hi + 1) if t < len(frames)]
    return [horizontal_edge(frames[t], blocks[i], i, side)
            for (i, side), tick in zip(edges, changes, strict=True) for t in (tick - 1, tick)]


def write(output, publication):
    # All 64 swaps tie on first sight. The shared ordering breaks ties using the highest seats.
    write_seed(output, publication, slug="spindle", key="cape-town", title="Spindle Quay",
               archive_folder="petal", examples=((1, 6), (4, 3), (5, 5), (6, 3), (7, 5), (8, 8)),
               expected_split=(0, 8, 8), margins=margins)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("publication", type=Path)
    args = parser.parse_args()
    write(args.output, args.publication)
