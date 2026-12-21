"""Time the north inlay on its own, then both racks against Boundleaf."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json

from boundleaf_views import WORLD, cameras as old_cameras
from pathlib import Path
import quilltip_cost as timing

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/stitchrail'
GROUPS = {
    'inlay': ('rack','back','entry'),
    'north': ('rack','back','entry'),
    'west': ('west','turn','passage'),
}


def run(args,key):
    if key=='west':
        from stitchrail_views import cameras
        poses=cameras()
    else:
        poses=old_cameras()
    folder=ROOT/key
    timing.VIEWS={name:poses[name] for name in GROUPS[key]}
    timing.BASE_FACES=16300
    timing.WORLD=WORLD
    timing.MESH='cinder-endpaper-marbling'
    modes=timing.MODES
    # Compare the isolated inlay against the slowest renderer first.
    if key=='inlay':
        timing.MODES={'canvas':modes['canvas']}
    try:
        if args.task=='capture':
            urls=dict(before=args.before,after=args.after,control=args.before)
            timing.run(urls,folder,after_faces=16040 if key=='inlay' else 16206)
        data=json.loads((folder/'timing.json').read_bytes())
        archive=(folder/'timing.json.gz').read_bytes()
        assert sha256(archive).hexdigest()==data['blocksSha256']
        assert data['versions']['before']==data['versions']['control']
        if args.task=='verify':
            build=json.loads((ROOT/'fit.json').read_bytes())['versions']
            assert data['versions']['before']==build['before']
            assert data['versions']['after']==build['inlay' if key=='inlay' else 'after']
        blocks=json.loads(gzip.decompress(archive))
        assert blocks.keys()==timing.MODES.keys()==data['modes'].keys()
        for mode,size in timing.MODES.items():
            report=timing.report(blocks[mode])
            assert data['modes'][mode]==dict(size=list(size),**report)
            print(key,mode,report['summary']['game']['pairedBlockMedianDelta'])
    finally:
        timing.MODES=modes


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=('capture','verify'))
    parser.add_argument('--group',choices=GROUPS.keys())
    parser.add_argument('--before')
    parser.add_argument('--after')
    args=parser.parse_args()
    if args.task=='capture' and not (args.group and args.before and args.after):
        parser.error('Supply --group, --before and --after for a fresh measurement.')
    for key in [args.group] if args.group else GROUPS:
        run(args,key)
