"""Embed exact selected native motion samples in the offline Icebound viewer."""
import argparse
import json

from icebound_views import OUT, VIEWS, ENGINES, path_data, source


def payload():
    readings=json.loads((OUT/'comparison.json').read_bytes())
    data={}
    sides=('before','after')
    for key,(name,tick,index,*_) in VIEWS.items():
        r=readings['rows'][key]
        assert (name,tick,index)==(r['name'],r['tick'],r['surface'])
        boxes=[r[side][mode]['boundsLTRB'] for side in sides for mode in ENGINES]
        x=(min(b[0] for b in boxes)+max(b[2] for b in boxes))/2
        y=min(300,max(b[3] for b in boxes)-40)
        focus=[round((3*c-size/2)*50/size,4) for c,size in [(x,640),(y,360)]]
        data[key]=dict(seat=name.split('/')[0].upper(),surface=index,tick=tick,focus=focus,
                       steps=[readings['editions'][s]['byRoute'][name] for s in sides],
                       clip=[round(r[s]['clippedMm'],3) for s in sides])
    for side in sides:
        book,meta=path_data(source(side))
        assert all(readings['editions'][side][k]==v for k,v in meta.items())
        for key,(name,tick,index,*_) in VIEWS.items():
            f=book['traces'][name]['frames']
            samples=f[tick-18:tick+19]
            assert len(samples)==37
            s=book['surfaces'][index]
            lip=s['x']+s['width']*(-.5 if index==5 else .5)
            data[key][side]=[[round((r['x']-lip)*1000,3),round((8.2-r['z'])*1000,3),
                             round((r['detail']['desiredZ']-r['z'])*1000,3) if r.get('detail') else 0] for r in samples]
            assert all(-2100<x<2100 and -200<z<850 for x,z,_ in data[key][side])
            assert data[key][side][18][1]==round(readings['rows'][key][side]['zGapMm'],3)
    return 'const replay = '+json.dumps(data,separators=(',',':'))+';\n'

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--verify',action='store_true')
    dest=OUT.parent/'steps.js'
    out=payload().encode()
    if ap.parse_args().verify:
        assert out==dest.read_bytes()
    else:
        dest.write_bytes(out)
    print('Five paired scenes, both 37-step paths verified.')
