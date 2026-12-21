"""Compare the yard, the return and the print on the same desktop renderer."""
from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json

from airwave_views import ROOT, WORLD, cameras
import quilltip_cost as timing


def verify():
    data = json.loads((ROOT/'timing.json').read_bytes())
    archive = (ROOT/'timing.json.gz').read_bytes()
    assert sha256(archive).hexdigest()==data['blocksSha256']
    versions = json.loads((ROOT/'atlas.json').read_bytes())['sectors'][WORLD]
    assert data['versions']==dict(before=versions['before'],control=versions['before'],after=versions['after'])
    blocks = json.loads(gzip.decompress(archive))
    for mode,size in timing.MODES.items():
        result = timing.report(blocks[mode])
        assert data['modes'][mode]==dict(size=list(size),**result)
        print(mode,result['summary']['game']['pairedBlockMedianDelta'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=('capture','verify'))
    parser.add_argument('--before')
    parser.add_argument('--after')
    args=parser.parse_args()
    timing.WORLD=WORLD
    timing.MESH='cinder-endpaper-marbling'
    timing.BASE_FACES=15426
    poses=cameras()
    timing.VIEWS={name:{k:poses[name][k] for k in ('x','y','z','yaw')} for name in ('leaf','stairs','far')}
    if args.task=='capture':
        urls=dict(before=args.before,after=args.after,control=args.before)
        timing.run(urls,ROOT,after_faces=15822)
    verify()
