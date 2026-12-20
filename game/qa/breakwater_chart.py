"""Make the offline Armenian viewer data from both signed irregular turn paths."""
import argparse
import json

from breakwater_views import BLOCKS, OUT, VIEWS, clearance, path_data, source

def payload():
    readings=json.loads((OUT/'comparison.json').read_bytes())
    data={'seat':{},'cases':{}}
    for key,r in readings['rows'].items():
        seat,wall,tick=[r[c] for c in ('seat','wall','tick')]
        assert (tick,wall)==VIEWS[key][:2]
        # Crop the same 3× cutout around the feet across both renderers and both releases.
        boxes=[r[side][engine]['boundsLTRB'] for side in ('before','after') for engine in ('webgl','canvas')]
        x=(min(b[0] for b in boxes)+max(b[2] for b in boxes))/2
        y=min(300,max(b[3] for b in boxes)-46)
        focus=[round((3*c-size/2)*50/size,4) for c,size in [(x,640),(y,360)]]
        data['cases'][key]=dict(wall=wall,tick=tick,dt=r['dt'],ms=r['ms'],focus=focus,
            gaps=[round(r[s]['clearanceMm'],2) for s in ('before','after')])
    for side in ('before','after'):
        traces,meta=path_data(source(side))
        assert all(readings['editions'][side][k]==v for k,v in meta.items())
        for name,run in traces.items():
            sample=data['seat'].setdefault(name,{})
            f=run['frames']
            start=VIEWS[name+'-rail'][0]-9
            end=VIEWS[name+'-wall'][0]+8
            if side=='before':
                sample['start']=start
                sample['time']=[r['ms']+r['dt'] for r in f[start:end+1]]
            path=[]
            for i in range(start,end+1):
                r=f[i]
                assert r['ms']+r['dt']==sample['time'][i-start]
                x,z=r['x'],r['z']
                assert 20.25<x<24.0 and 14.1<z<17.5,(i,x,z)
                path.append([round(x,5),round(z,5),*[round(clearance(r,b),2) for b in BLOCKS.values()]])
            sample[side]=path
            for label,idx in (('rail',2),('wall',3)):
                case=data['cases'][name+'-'+label]
                assert path[case['tick']-start][idx]==case['gaps'][int(side=='after')]
    return 'const passage = '+json.dumps(data,separators=(',',':'))+';\n'


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--verify',action='store_true')
    dest=OUT.parent/'passage.js'
    out=payload().encode()
    if ap.parse_args().verify:
        assert out==dest.read_bytes()
    else:
        dest.write_bytes(out)
    print('Four matched scenes, both paths verified.')
