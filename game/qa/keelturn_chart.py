"""Export measured clearance around the paired room photos for the offline page."""
import argparse
import json
from functools import lru_cache
from pathlib import Path

from keelturn_views import BLOCKS, OUT, WORLD, clearance, ledger_path, read_book

FOLDER = OUT.parent


@lru_cache
def book(world, side):
    return read_book(ledger_path(world, side))[0]


def build():
    photos = json.loads((OUT/'comparison.json').read_bytes())
    data = {}
    for tag, row in photos['rows'].items():
        world, seat, wall, tick = (row[k] for k in ('world', 'seat', 'wall', 'tick'))
        block = dict(zip(('x','z','w','d'), BLOCKS[world,wall]))
        paths = {side:book(world,side)['traces'][seat] for side in ('before','after')}
        assert [s['cells'] for s in paths['before']['plans']] == [s['cells'] for s in paths['after']['plans']]
        minima = [row[side]['nearest']['tick'] for side in paths]
        start = max(0, min(tick-15, *minima))
        end = min(max(tick+28, *minima), min(len(path['frames'])-1 for path in paths.values()))
        assert start <= min(minima) <= max(minima) <= end and start <= tick <= end
        entry = dict(seat=seat.upper(), wall=wall, tick=tick, start=start)
        for side, path in paths.items():
            frames = path['frames'][start:end+1]
            assert [p['tick'] for p in frames] == list(range(start,end+1))
            gaps = [clearance(p,block) for p in frames]
            assert gaps[tick-start] == row[side]['clearanceMm']
            assert min(gaps) == row[side]['nearest']['clearanceMm']
            entry[side] = [round(gap,3) for gap in gaps]
        data[tag] = entry
    assert len(data) == 11
    return 'const turns = '+json.dumps(data,indent=1)+';\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',action='store_true')
    output = FOLDER/'measurements.js'
    payload = build().encode()
    if parser.parse_args().verify:
        assert output.read_bytes() == payload
    else:
        output.write_bytes(payload)
    print('11 matched turn measurements')
