"""Replay the Airwave tour and archive the Boundleaf pairs under their own release."""
from argparse import ArgumentParser
from pathlib import Path

import airwave_tour as tour

tour.OUTPUT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/boundleaf/story'
live = tour.live

if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('url', help='Server URL, or seal after recording both runs')
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    if args.url == 'seal':
        tour.seal(args.folder/'story-before', args.folder/'story-after')
    else:
        tour.record(args.url, args.folder, [(320,), (1120,False,True), (320,True), (1120,True), (1120,)])
