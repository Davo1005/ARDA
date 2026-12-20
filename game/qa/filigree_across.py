"""Look across the lamp and along the clinic wall at handheld resolution."""
from argparse import ArgumentParser
from math import atan2
from pathlib import Path

from bluewake_trial import paths
from filigree_trial import trial


def view(x, z):
    x, z = round(x, 4), round(z, 4)
    return dict(x=x, z=z, y=0, zoom=1, yaw=atan2(6.55-x, -20.1-z))


def alternate():
    paths.clear()
    paths['across'] = [view(5.95 + i*.02, -22.32) for i in range(61)]
    paths['wall'] = [view(6.72, -16.5 - i*.043) for i in range(61)]


if __name__ == '__main__':
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('before')
    ap.add_argument('output', type=Path)
    ap.add_argument('--widths', nargs='+', type=int, default=[12, 14])
    args = ap.parse_args()
    alternate()
    trial(args.before, args.output, args.widths)
