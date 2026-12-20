"""Build local viewer data from photographed frames and recorded movement."""
from argparse import ArgumentParser
from itertools import groupby
import json
from math import hypot
from pathlib import Path
from urllib.request import urlopen

from PIL import Image, ImageChops


ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/chalkline'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def runs(row):
    with Image.open(ROOT/row['before']['path']) as left, Image.open(ROOT/row['after']['path']) as right:
        assert left.size == right.size == (row['width'], row['height'])
        delta = ImageChops.difference(left.convert('RGB'), right.convert('RGB'))
    red, green, blue = delta.split()
    diff = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    hist = diff.histogram()
    assert sum(hist[1:]) == row['changed'] and sum(hist[32:]) == row['strong']
    x0, y0, x1, y1 = diff.getbbox()
    pixels = diff.load()
    spans = []
    for x in range(x0, x1):
        for marked, ys in groupby(range(y0, y1), lambda y: pixels[x, y] >= 32):
            if marked:
                start = next(ys)
                spans.extend((x, start, 1 + sum(1 for _ in ys)))
    assert sum(spans[2::3]) == row['strong']
    return spans


def generate():
    street = read('street/comparison')
    frames = {mode: [] for mode in ('canvas', 'webgl')}
    for mode, rows in frames.items():
        for pose in street['poses']:
            name = f'{pose}-{mode}.webp'
            rows.append(dict(pose=pose, before=dict(path='street/before/'+name),
                             after=dict(path='street/after/'+name), width=960, height=540,
                             **street['photos'][name]))
    spans = {}
    for group in [frames, read('lamp/comparison')['frames']]:
        for rows in group.values():
            for row in rows:
                spans[row['after']['path']] = runs(row)
    tracks = {}
    for name, route in read('salt/timeline').items():
        assert [r[0] for r in route] == list(range(589))
        tracks[name] = [[*[round(v, 4) for v in r[2:6]], round(hypot(r[2]-r[4], r[3]-r[5]), 3),
                         r[8]] for r in route]
    assert tracks['side'][404][4] == .397
    assert [next(i for i, row in enumerate(tracks[k]) if row[5]) for k in ('original', 'side')] == [546, 588]
    walls = read('floor')
    assert walls['revision'] == read('atlas')['sectors']['salt-archive']['after']
    data = dict(street=frames, spans=spans, tracks=tracks, walls=walls['blocks'])
    return ('const records = '+json.dumps(data, separators=(',', ':'))+';\n').encode()


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--capture', help='Server URL for the two aisle drawings')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if args.capture:
        url = args.capture.rstrip('/')+'/api/arena?world=salt-archive'
        arena = json.load(urlopen(url, timeout=10))
        blocks = [[b[k] for k in ('x','z','w','d')] for b in arena['blocks']
                  if abs(b['x']-24) < 12+b['w']/2 and abs(b['z']-5) < 12+b['d']/2]
        (ROOT/'floor.json').write_bytes((json.dumps(dict(revision=arena['mapRevision'], blocks=blocks),
                                                   indent=2)+'\n').encode())
    js = ROOT/'records.js'
    data = generate()
    if args.write:
        js.write_bytes(data)
    assert data == js.read_bytes()
    print('Matched the paint in 66 pairs and both 589-step records.')
