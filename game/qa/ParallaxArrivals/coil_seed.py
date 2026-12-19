"""Trace the first openings and held deck controls around Coil Market's courier post."""
import argparse
from pathlib import Path

from arrival_seed import write_seed
from run import horizontal_edge


def margins(frames, row, blocks, stopped=False):
    windows = (row["stopped"] if stopped else row)["cyanToAmber"]
    pair = row["cyan"], row["amber"]
    if pair == (2, 2):
        # This line returns to the west edge several times when Amber holds the first step.
        edges = [(107, "west"), (109, "east")] + [(109, "west")] * (2 * len(windows) - 3)
    else:
        edges = {
            (3, 3): [(105, "east")] * 3 + [(109, "east"), (109, "west")],
            (4, 6): [(109, "west")],
            (7, 2): [(108, "east")],
            (7, 8): [(105, "west")],
            (8, 8): [(111, "west"), (109, "east"), (109, "west")],
        }[pair]
    changes = [t for lo, hi in windows for t in (lo, hi + 1) if t < len(frames)]
    return [horizontal_edge(frames[t], blocks[i], i, side)
            for (i, side), tick in zip(edges, changes, strict=True) for t in (tick - 1, tick)]


def write(output, publication):
    # Both marks tie for all seats. The reference ledger stores the highest tied pair.
    write_seed(output, publication, slug="coil", key="tokyo", title="Coil Market",
               archive_folder="spokeline", examples=((2, 2), (3, 3), (4, 6), (7, 2), (7, 8), (8, 8)),
               expected_split=(0, 8, 8), margins=margins)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("publication", type=Path)
    args = parser.parse_args()
    write(args.output, args.publication)
