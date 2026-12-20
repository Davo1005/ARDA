"""Bundle Spoke's signed per-step views into a small offline chart."""
import argparse
import json
import math

from spoke_views import OUT, TURNS, VIEWS, ENGINES, path_data, source, crossing, when, segment


SIDES=('before','after')


def payload():
    report=json.loads((OUT/'comparison.json').read_bytes())
    cases={}
    tracks={}
    for side in SIDES:
        runs,meta=path_data(source(side))
        assert all(report['editions'][side][k]==v for k,v in meta.items())
        for route,(seat,x,z,cursor) in TURNS.items():
            book=tracks.setdefault(route,dict(x=x,z=z,cursor=cursor))
            # Include the same absolute time window around both turns.
            stamps=[e['turns'][route]['tick'] for e in report['editions'].values()]
            ticks=[t for row in report['rows'].values() if row['route']==route
                   for t in [row['before']['tick'],row['after']['tick']]]
            start,end=min(stamps+ticks)-3,max(stamps+ticks)+4
            events=crossing(runs,route)
            assert events==report['editions'][side]['turns'][route]
            frames=runs[seat]['frames']
            end=min(end,len(frames)-1)
            path=[]
            for i in range(start,end+1):
                f=frames[i]
                assert f['detail']['x']==frames[i-1]['x'] and f['detail']['z']==frames[i-1]['z']
                previous,current=f['detail'],f
                coords=[round((p[k]-base)*1000,6) for p in (previous,current)
                        for k,base in [('x',x),('z',z)]]
                path.append(dict(t=i,ms=f['elapsedMs'],dt=f['dt'],points=coords,
                    speed=round(f['speed'],6),gap=segment(f,x,z),heading=round(math.degrees(f['yaw']),7),cursor=f['cursor']))
            book[side]=dict(start=start,steps=path,passage=events['tick'],exit=events['exit'],
                            turnMs=events['turnMs'],arrival=frames[-1]['elapsedMs'])
        for tag,(route,fixed,*_) in VIEWS.items():
            r=report['rows'][tag]
            assert r[side]['tick']==when(runs,tag)
            if side=='before':
                continue
            boxes=[r[who][e]['boundsLTRB'] for who in SIDES for e in ENGINES]
            x=(min(b[0] for b in boxes)+max(b[2] for b in boxes))/2
            y=(min(b[1] for b in boxes)+max(b[3] for b in boxes))/2
            focus=[round((3*c-size/2)*50/size,4) for c,size in [(x,640),(y,360)]]
            cases[tag]=dict(seat=r['seat'],route=route,focus=focus,
                ticks=[r[who]['tick'] for who in SIDES],
                files={e:[r[who][e]['file'] for who in SIDES] for e in ENGINES})
    return 'const data = '+json.dumps(dict(tracks=tracks,cases=cases),separators=(',',':'))+';\n'


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--verify',action='store_true')
    dest=OUT.parent/'route.js'
    out=payload().encode()
    if ap.parse_args().verify:
        assert out==dest.read_bytes()
    else:
        dest.write_bytes(out)
    print('Four synchronized waypoint windows verified.')
