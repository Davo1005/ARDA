"""Explain the rail decision from the unrounded positions in the native replays."""
from argparse import ArgumentParser
import gzip
import json
from math import hypot, isclose
from pathlib import Path


BASE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/fairlead/views'


def source():
    before, after = [json.loads(gzip.decompress((BASE/(label+'.json.gz')).read_bytes()))
                     for label in ('before','after')]
    rail = before['blocks'][40]
    face = rail['z'] - rail['d']/2 - before['radius']
    edge = rail['x'] + rail['w']/2 + before['radius']
    result = {}
    for old, new in zip(before['traces'],after['traces'],strict=True):
        assert old['frames'][:209] == new['frames'][:209]
        p, step = new['frames'][208:210]
        assert step['dt'] == 100 and p['cursor'] == 75
        corner = old['cells'][75]
        assert isclose(corner['x'],edge)
        pace = hypot(p['vx'],p['vz'])
        assert pace/60 < step['dt']/1000
        # Zero input brakes at 60 m/s². A stop takes pace/60 seconds
        # and travels at half the original velocity on average.
        x, z = (p[k] + p['v'+k]*pace/120 for k in ('x','z'))
        assert abs(x-step['x']) < 1e-10 and abs(z-step['z']) < 1e-10
        assert not step['contacts'] and step['vx'] == step['vz'] == 0
        radius = hypot(x-corner['x'],z-corner['z'])
        assert radius < .075
        left = face - p['z']
        axis = p['vz']**2 / 60
        joint = p['vz']*pace/60 + .003
        assert axis > corner['z'] - p['z'] and joint > left
        assert (axis <= left) == bool(old['frames'][209]['contacts'])
        if axis <= left:
            assert isclose(old['frames'][209]['z'],face)
        row = dict(left=left,axis=axis,joint=joint,stop=radius,margin=left-axis)
        result[old['spec'][4]] = dict(arrival=new['ms'],**{k:round(v*1000,4) for k,v in row.items()})
    return ('const railForecasts = ' + json.dumps(result,separators=(',',':')) + ';\n').encode()


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    body = source()
    path = BASE/'turn.js'
    if args.write:
        path.write_bytes(body)
    assert path.read_bytes() == body
    print('Four measured stops match the two-axis braking calculation.')
