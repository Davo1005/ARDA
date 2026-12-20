"""Build Typebar's compact offline trajectories. All dimensions use world metres or mm."""
import argparse
import json
from math import hypot

from typebar_views import OUT, PRESS, VIEWS, ENGINES, path_data, source, clearance


SPANS={'a5':(57,130),'a3':(91,135),'c5':(361,414)}
SIDES=('before','after')


def payload():
    log=json.loads((OUT/'comparison.json').read_bytes())
    cases={}
    tracks={}
    for seat,(start,end) in SPANS.items():
        tracks[seat]=dict(start=start,last=[],contacts=[])
    for side in SIDES:
        traces,meta=path_data(source(side))
        assert all(log['editions'][side][k]==v for k,v in meta.items())
        for seat,(start,end) in SPANS.items():
            track=tracks[seat]
            pages=traces[seat]['frames']
            assert traces[seat]['goal']==dict(x=4,z=2)
            track['last'].append(pages[-1]['tick'])
            track['contacts'].append(pages[-1]['contacts'])
            samples=pages[start:end+1]
            track[side]=[]
            for f in samples:
                x,z=f['x'],f['z']
                top=2.5 if seat=='c5' else 17.5
                assert 1.12<=x<=7.15 and .45<=top-z<=4.5
                mm=hypot(x-4,z-2)*1000 if seat=='c5' else clearance(f,PRESS)
                track[side].append([round(v,6) for v in (x,z,f['y'],mm)])
            assert len(track[side])==end-start+1
    for key,(seat,tick,*_) in VIEWS.items():
        r=log['rows'][key]
        assert (seat,tick)==(r['seat'],r['tick'])
        boxes=[r[side][mode]['boundsLTRB'] for side in SIDES for mode in ENGINES]
        x=(min(b[0] for b in boxes)+max(b[2] for b in boxes))/2
        y=min(300,max(b[3] for b in boxes)-40)
        focus=[round((3*c-size/2)*50/size,4) for c,size in [(x,640),(y,360)]]
        pos=tick-tracks[seat]['start']
        if seat!='c5':
            assert all(tracks[seat][s][pos][3]==r[s]['gapMm'] for s in SIDES)
        cases[key]=dict(seat=seat,tick=tick,focus=focus,
                        files={m:[r[s][m]['file'] for s in SIDES] for m in ENGINES})
    return 'const data = '+json.dumps(dict(tracks=tracks,cases=cases),separators=(',',':'))+';\n'


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--verify',action='store_true')
    dest=OUT.parent/'traces.js'
    out=payload().encode()
    if ap.parse_args().verify:
        assert out==dest.read_bytes()
    else:
        dest.write_bytes(out)
    print('Six pairs and three trajectories verified.')
