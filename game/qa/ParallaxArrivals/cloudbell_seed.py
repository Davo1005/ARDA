"""Record the early screen gaps and late deck contacts in Cloudbell Conservatory."""
import argparse
from pathlib import Path

from arrival_seed import write_seed
from run import horizontal_edge


def margins(frames, row, blocks, stopped=False):
    windows = (row["stopped"] if stopped else row)["cyanToAmber"]
    pair = row["cyan"], row["amber"]
    edges = [(5, "west")]
    if pair == (1, 1):
        edges = [(19, "west"), (18, "east"), *edges]
    elif pair in ((2, 4), (6, 7)):
        edges = [(18, "west"), (3, "east"), *edges]
    changes = [t for lo, hi in windows for t in (lo, hi + 1) if t < len(frames)]
    return [horizontal_edge(frames[t], blocks[i], i, side)
            for (i, side), tick in zip(edges, changes, strict=True) for t in (tick - 1, tick)]


def write(output, publication):
    write_seed(output, publication, slug="cloudbell", key="cloudbell-conservatory", title="Cloudbell Conservatory",
               archive_folder="waypost", examples=((6, 6), (6, 4), (6, 7), (7, 6), (1, 1), (2, 4)),
               expected_split=(9, 6, 6), margins=margins)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("publication", type=Path)
    args = parser.parse_args()
    write(args.output, args.publication)
