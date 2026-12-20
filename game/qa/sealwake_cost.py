"""Time the crossing, docking and inspection against two copies of Tuglight."""
from argparse import ArgumentParser
import gzip
from pathlib import Path
from hashlib import sha256
import json
from playwright.sync_api import sync_playwright
from chalkline_cost import LOAD, OPEN, ORDERS, MODES, MEASURE, summarize

ARCHIVE=Path(__file__).resolve().parents[1]/'verification/arda-worlds/sealwake'
VIEW=dict(x=3,z=-37,yaw=-3.0936294667127164)
VIEWS=dict(crossing=dict(VIEW,flaskTravel=.5),docked=dict(VIEW,flaskTravel=1),
           inspected=dict(VIEW,flaskTravel=1,checkedSeal=True))
RENDER=MEASURE.replace('crouching: zoom === 2','crouching: false, y: zoom===2 ? 1.21 : 0').replace('clinic-camera','ferry-camera')


def measure(browser, urls, name, reverse):
    width, height = MODES[name]
    load = LOAD.replace('view.art.skyline', 'view.art?.skyline').replace(
        '640px;height:360px', f'{width}px;height:{height}px')
    pages, revisions, samples = {}, {}, []
    for tag in ORDERS[-1 if reverse else 0]:
        page = pages[tag] = browser.new_page()
        page.goto(urls[tag].rstrip('/') + '/health')
        page.evaluate(OPEN)
        revisions[tag] = page.evaluate(load, "tideglass-works")
        assert page.evaluate("""() => {
          const signal = view.scene.viewFaces;
          const flag = {active:false,player:{flaskTravel:1,checkedSeal:true}};
          const dock = signal({z:-37},2.54,{active:false,player:{flaskTravel:1}});
          const faces = signal({z:-37},2.54,flag);
          if (signal({z:-37},2.54,{...flag,active:true})?.length) throw Error('active');
          return [faces.length-dock.length,faces.slice(dock.length).reduce((n,f)=>n+f.points.length-2,0)];
        }""")==([2,8] if tag=='after' else [0,0])
    assert revisions['before'] == revisions['control'] != revisions['after']
    for index, (view, pose) in enumerate(VIEWS.items()):
        for zoom in (1, 2):
            for tier in (0, 1):
                settings = dict(width=width, height=height, canvas=name == 'canvas',
                                pose=pose, zoom=zoom, tier=tier)
                for page in pages.values():
                    page.evaluate(RENDER, dict(settings, first=-6))
                for i in range(6):
                    order = ORDERS[(i + index + zoom + tier) % 6]
                    if reverse:
                        order = order[::-1]
                    row = dict(view=view, tier=tier, zoom=zoom, order=order, reverse=reverse, first=i*6)
                    for tag in order:
                        row[tag] = pages[tag].evaluate(RENDER, dict(settings, first=row['first']))
                    samples.append(row)
    for page in pages.values():
        page.close()
    return revisions, samples


def report(rows):
    assert len(rows)==144
    assert all(len(row[tag]['out'])==6 for tag in ('before','after','control') for row in rows)
    for reverse in (False,True):
        for camera in VIEWS:
            for detail in (0,1):
                for zoom in (1,2):
                    subset=[r for r in rows if r['reverse']==reverse and r['view']==camera
                            and r['tier']==detail and r['zoom']==zoom]
                    assert len(subset)==6 and {tuple(r['order']) for r in subset}==set(ORDERS)
    return dict(summary=summarize(rows),byRoute={key:summarize([r for r in rows if r['view']==key])
                                               for key in VIEWS})


def run(urls,out):
    out.mkdir(parents=True,exist_ok=True)
    data, blocks = {}, {}
    with sync_playwright() as pw:
        for mode,size in MODES.items():
            rows=[]
            for reverse in (False,True):
                with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                    versions, batch = measure(browser,urls,mode,reverse)
                    if 'versions' not in data:
                        data=dict(versions=versions,browser=browser.version,modes={})
                    assert versions==data['versions']
                    rows+=batch
                    print(mode,reverse,len(rows),flush=True)
            blocks[mode]=rows
            data['modes'][mode]=dict(size=size,**report(rows))
            raw=gzip.compress(json.dumps(blocks,separators=(',',':')).encode(),mtime=0)
            data['blocksSha256']=sha256(raw).hexdigest()
            (out/'timing.json.gz').write_bytes(raw)
            (out/'timing.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=('capture','verify'))
    ap.add_argument('--before')
    ap.add_argument('--after')
    ap.add_argument('--out',type=Path,default=ARCHIVE)
    args=ap.parse_args()
    if args.action=='capture':
        run(dict(before=args.before,after=args.after,control=args.before),args.out)
    data=json.loads((args.out/'timing.json').read_bytes())
    raw=(args.out/'timing.json.gz').read_bytes()
    assert sha256(raw).hexdigest()==data['blocksSha256']
    blocks=json.loads(gzip.decompress(raw))
    for key,size in MODES.items():
        assert data['modes'][key]==dict(size=list(size),**report(blocks[key]))
        print(key,data['modes'][key]['summary']['game']['pairedBlockMedianDelta'])
