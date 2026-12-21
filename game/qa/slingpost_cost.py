"""Time the idle pulleys, suspended parcel and moving rope."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json

from slingpost_views import ROOT, WORLD, cameras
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
    timing.MESH='handline-lintel'
    timing.BASE_FACES=62
    poses=cameras()
    timing.VIEWS=dict(idle=poses['idle'],hold=poses['half'],travel=dict(poses['idle'],pull=True))
    # Time the real interpolation and mesh updates. Quillmark has no moving parcel.
    timing.RENDER=timing.RENDER.replace('const start = performance.now();',"""
      const start = performance.now();
      if(pose.pull&&view.scene.clinicLoad)
        actor.clinicLoad=view.scene.clinicLoad({destination:{haul:'half'},started:0,clinicFrom:0},
          Math.max(0,(i+1)*640/36),false);
    """)
    if args.task=='capture':
        urls=dict(before=args.before,after=args.after,control=args.before)
        timing.run(urls,ROOT,after_faces=62)
    verify()
