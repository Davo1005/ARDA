"""Locate changed Battery feed pixels in a replay of the paired Breakwater tours."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

from sailframe_checks import serve
import tuglight_checks as tour


# Store lossless pixels for the battery camera only. Keep all original tour checks.
STAMP = tour.STAMP.replace('return {width,height,rgba}', """return {width,height,rgba,
  proof:Math.abs(window.visit.x-5)<.001 ? canvas.toDataURL('image/png').split(',')[1] : null}""")
# Viewport, magnification and action, followed by pixel count and inclusive canvas bounds.
EXPECTED = {
    (360, 1, 'Battery feed'): (13, 140, 177, 143, 184),
    (360, 1, 'Tank glass'): (13, 140, 155, 143, 162),
    (360, 2, 'Battery feed'): (31, 116, 331, 122, 345),
    (360, 2, 'Tank glass'): (13, 117, 309, 121, 312),
    (1920, 1, 'Battery feed'): (108, 568, 442, 580, 472),
    (1920, 1, 'Tank glass'): (108, 568, 442, 580, 472),
    (1920, 2, 'Battery feed'): (0,),
    (1920, 2, 'Tank glass'): (0,),
}


def capture(folder, root, tag, port, original):
    with serve(folder, root, port) as url, sync_playwright() as pw, patch.object(tour, 'STAMP', STAMP):
        with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
            for width, height in [(360, 740), (1920, 1200)]:
                replay = tour.tour(chrome, url, width, height)
                for row in replay['records']:
                    proof = row.pop('proof')
                    if (width, row['zoom'], row['action']) in EXPECTED:
                        assert proof
                        path = root / f"{tag}-{width}-{row['action']}-{row['zoom']}.png"
                        path.write_bytes(b64decode(proof))
                assert replay == next(r for r in original if r['width'] == width)


def compare(root, records):
    for (width, zoom, action), expected in EXPECTED.items():
        images = []
        for tag, entries in records.items():
            camera = next(r for r in entries if r['width'] == width)
            shot = next(r for r in camera['records'] if r['action'] == action and r['zoom'] == zoom)
            with Image.open(root / f'{tag}-{width}-{action}-{zoom}.png') as image:
                raw = np.array(image.convert('RGBA'))
            assert sha256(raw.tobytes()).hexdigest() == shot['rgba']
            images.append(raw)
        y, x = np.where((images[0] != images[1]).any(axis=2))
        result = (len(x), x.min(), y.min(), x.max(), y.max()) if len(x) else (0,)
        assert result == expected, (width, zoom, action, result)
        print(width, zoom, action, *result)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    root = args.scratch.resolve()
    records = {tag: json.loads((root / (tag + '-explore.json')).read_bytes()) for tag in tour.BOTH}
    if not args.verify_only:
        for i, tag in enumerate(tour.BOTH):
            capture(getattr(args, tag).resolve(), root, tag, 7288 + i, records[tag])
    compare(root, records)
