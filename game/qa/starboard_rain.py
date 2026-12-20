"""Replay the Sailframe rain checks while comparing Starboard with Filigree."""
from argparse import ArgumentParser
from gzip import compress
import json
from pathlib import Path

import sailframe_views as views
from sailframe_checks import serve


def run(control, after, scratch):
    scratch.mkdir(exist_ok=True, parents=True)
    views.WORK = scratch
    with serve(control.resolve(), scratch.resolve(), 7266) as before:
        for tag, url in [('before',before), ('after',after)]:
            views.capture(tag,url)
            views.motion(tag,url)
    def load(tag,kind):
        return json.loads((scratch/tag/(kind+'.json')).read_bytes())
    a,b = [load(tag,'run') for tag in views.STAGES]
    assert a['mapRevision'] != b['mapRevision']
    for key in ('shots','chrome','scripts'):
        assert a[key] == b[key], key
    assert len(a['rows']) == len(b['rows']) == 28
    for tag,row in a['rows'].items():
        other = b['rows'][tag]
        assert row == other, (tag, [k for k in row if row[k]!=other[k]])
    motion = load('before','motion')
    assert motion == load('after','motion')
    out = dict(before=a.pop('mapRevision'),after=b['mapRevision'],shared=a,motion=motion)
    target = views.ROOT/'starboard/weather.json.gz'
    target.write_bytes(compress(json.dumps(out,separators=(',',':')).encode(),mtime=0))
    print('Matched 28 stills and',len(motion),'motion frames')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('control',type=Path)
    parser.add_argument('after')
    parser.add_argument('scratch',type=Path)
    options=parser.parse_args()
    run(options.control,options.after,options.scratch)
