"""Record the short openings between the two Rain Gardens screens."""
import argparse
from pathlib import Path

from arrival_seed import write_seed
from run import check, horizontal_edge, horizontal_gap


def margins(frames, row, blocks, stopped=False):
    windows = (row["stopped"] if stopped else row)["cyanToAmber"]
    measured = []
    for start, end in windows:
        for tick, blocked in ((start, start - 1), (end + 1, end + 1)):
            if tick == len(frames):
                continue
            check(0 < tick < len(frames), "Rain transition outside trace")
            faces = frames[blocked]["cyanToAmber"]["centreHit"]["faces"]
            check(len(faces) == 1 and faces[0]["index"] in (16, 17), "Rain screen identity")
            index = faces[0]["index"]
            block = blocks[index]
            # The same screen can appear on different sides of successive clear windows.
            clear = frames[tick if tick == start else tick - 1]
            side = max(("east", "west"), key=lambda edge: horizontal_gap(clear, block, edge))
            measured.extend(horizontal_edge(frames[t], block, index, side) for t in (tick - 1, tick))
    return measured


def write(output, publication):
    write_seed(output, publication, slug="rain", key="rain-gardens", title="Rain Gardens",
               archive_folder="brinefold", examples=((8, 7), (8, 2), (8, 8), (2, 3), (5, 3), (7, 7)),
               expected_split=(154, 8, 7), margins=margins)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("publication", type=Path)
    args = parser.parse_args()
    write(args.output, args.publication)
