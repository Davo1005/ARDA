"""Follow the lane sightline at 61 equal intervals from the trail to the seal."""
from argparse import ArgumentParser
import json
from pathlib import Path

from PIL import ImageChops
from playwright.sync_api import sync_playwright
from goldtrace_views import LOAD, OPEN, EYES, OUT, photo, probe, MODES


def mark(route,lit):
    response=route.fetch()
    body=response.text()
    # Isolate the rack's three triangles, the middle letter and just its red wax.
    changes={
        'const enamel={':'const enamel={'+','.join(
            f'gt{i}:{{color:"{color if lit else "#000000"}"}}'
            for i,color in enumerate(('#ff0000','#00ff00','#0000ff')))+',',
        'tile("slGold",1,':'tile("gt0",1,',
        'function letter(p){':'function letter(p,rack=false){',
        '.368+d*.005]),-1));':'.368+d*.005]),-1),true);',
        'p.disk("slWax",':'p.disk(rack?"gt2":"slWax",',
        'p.patch("slFlap",':'p.patch(rack?"gt1":"slFlap",'
    }
    for key,value in changes.items():
        assert body.count(key)==1,key
        body=body.replace(key,value)
    route.fulfill(response=response,body=body)


def filter_for(callback,lit):
    return lambda route:callback(route,lit)


def poses(zoom):
    a,b=EYES['lane'+str(zoom)],EYES['wax'+str(zoom)]
    for step in range(61):
        t=step/60
        yield dict(a,**{k:(1-t)*a[k]+t*b[k] for k in ('x','z','yaw')})


def capture(browser,url,out):
    pages=[]
    for callback,lit in ((mark,False),(mark,True),(probe,False),(probe,True)):
        page=browser.new_page()
        page.route('**/observatory/sunletter.js*',filter_for(callback,lit))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        rev=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'observatory')
        assert page.evaluate('view.scene.materials.gt0.color')==('#ff0000' if lit else '#000000')
        pages.append(page)
    record=dict(revision=rev,modes={})
    for mode in MODES:
        for zoom in (1,2):
            key=f'{mode}-{zoom}'
            rows=[]
            for pose in poses(zoom):
                # The lit snow tints the three channels differently. Count
                # each triangle in its original channel on a second pass.
                base,lit,blank,rgb=[photo(page,mode,pose) for page in pages]
                _,flap,wax=ImageChops.subtract(lit,base).split()
                signs=ImageChops.subtract(rgb,blank).split()
                rows.append([sum(ch.histogram()[48:]) for ch in (*signs,flap,wax)])
            record['modes'][key]=rows
            print(key,rows[0],rows[-1],flush=True)
    for page in pages:
        page.close()
    (out/'sweep.json').write_bytes((json.dumps(record,separators=(',',':'))+'\n').encode())


def verify(out):
    report=json.loads((out/'sweep.json').read_bytes())
    views=json.loads((out/'capture.json').read_bytes())
    assert report['revision']==views['versions']['after']
    for mode in MODES:
        for zoom in (1,2):
            rows=report['modes'][f'{mode}-{zoom}']
            assert len(rows)==61
            for index,key in [(0,'lane'),(60,'wax')]:
                counts=views['views'][f'{mode}-{key}{zoom}']['markers']
                assert rows[index][:3]==counts,(mode,zoom,key,counts,rows[index])
            assert all(sum(row[:3])>0 for row in rows)
            assert rows[0][4] and rows[-1][4] and any(r[3:]==[0,0] for r in rows)
            print(mode,zoom,'minimum per feature',list(map(min,zip(*rows))),
                  'wax visible',sum(r[4]>0 for r in rows),'of',len(rows))


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    ap.add_argument('--out',type=Path,default=OUT)
    args=ap.parse_args()
    if args.url:
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            capture(browser,args.url,args.out)
    verify(args.out)
