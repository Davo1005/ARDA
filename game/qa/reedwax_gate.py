"""Measure the gatehouse signs at 1x in the same complete scene."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
import gzip
from playwright.sync_api import sync_playwright
from shutterfin_mural import OPEN, LOAD_800, TIME, PREPARE, paired

HERE=Path(__file__).resolve().parents[1]/'verification/arda-worlds/reedwax/gate'
REF=json.loads((HERE.parent.parent/'sunplume/views/visibility.json').read_bytes())['editions']['after']['shots']
CAMERAS=['turn','retrace','corridor','deck']
MODES=['game','sham','yard','ramp','both']
# Hold the directional light and shadow texture fixed. No sign touches the wall's collision surface.
REMOVE=PREPARE[:PREPARE.index('  const rest')]+"""
  const rest=view.scene.meshes.map(m=>{
    const omitted=['yard','ramp'].some(side=>m.id==='thread-'+side&&(variant===side||variant==='both'));
    return omitted?{...m,faces:[]}:m;
  });
"""+PREPARE[PREPARE.index('  sun.bake='):]


def trial(browser,url,reverse):
    pages,info,frames,checks={},{},{},{}
    for name in (MODES[::-1] if reverse else MODES):
        p=pages[name]=browser.new_page()
        p.goto(url.rstrip('/')+'/health')
        p.evaluate(OPEN)
        rev=p.evaluate(LOAD_800,'gyumri')
        assert info.setdefault('revision',rev)==rev
        info[name]=p.evaluate(REMOVE,name) if name!='game' else dict(removed=0)
    for camera in CAMERAS:
        pose=REF[camera+'-s-1x']
        options=dict(pose={k:pose[k] for k in ('x','y','z','yaw')},zoom=1,tier=1,swing=False)
        rows=frames[camera]=[]
        for page in pages.values():
            page.evaluate(TIME,dict(options,first=-6,count=6))
        for i in range(10):
            k=i%5
            order=MODES[k:]+MODES[:k]
            if (i>=5)!=reverse:
                order=order[::-1]
            rows.append({case:pages[case].evaluate(TIME,dict(options,first=i*6,count=6)) for case in order})
        checks[camera]={k:p.evaluate(TIME,dict(options,first=0,count=1,hash=True))for k,p in pages.items()}
        print(reverse,camera,flush=True)
    return dict(info=info,frames=frames,hashes=checks)


def analyze(path):
    raw=path.read_bytes()
    runs=json.loads(gzip.decompress(raw))
    assert len(runs)==2
    infos=[r['info'] for r in runs]
    assert infos[0]==infos[1]
    info=infos[0]
    assert info['sham']['removed']==0 and info['yard']['removed']>0 and info['ramp']['removed']>0
    assert info['both']['removed']==info['yard']['removed']+info['ramp']['removed']
    comparisons={}
    for camera in CAMERAS:
        h=runs[0]['hashes'][camera]
        assert runs[1]['hashes'][camera]==h and h['game']==h['sham']
        rows=[v['frames'][camera] for v in runs]
        for order in rows:
            assert len(order)==10 and all(set(r)==set(MODES) for r in order)
            assert all(sum(list(r)[i]==name for r in order)==2 for i in range(5) for name in MODES)
        data=comparisons[camera]={}
        for name in MODES[1:]:
            def delta(series):
                return paired([dict(before=row[name],after=row['game']) for row in series])
            data[name]=dict(pixelsChanged=h[name]!=h['game'],
                byOrder=[delta(run)['pairedBlockMedianDelta']for run in rows],total=delta(rows[0]+rows[1]))
    return dict(sha256=sha256(raw).hexdigest(),revision=info['revision'],removed={k:info[k]['removed'] for k in MODES},
                comparisons=comparisons,frames=2*len(CAMERAS)*10*len(MODES)*6)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    ap.add_argument('--out',type=Path,default=HERE)
    args=ap.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    path=args.out/'blocks.json.gz'
    out=args.out/'report.json'
    if args.url:
        runs=[]
        with sync_playwright() as pw:
            for reverse in (False,True):
                with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                    runs.append(dict(browser=browser.version,**trial(browser,args.url,reverse)))
        path.write_bytes(gzip.compress(json.dumps(runs,separators=(',',':')).encode(),mtime=0))
        out.write_bytes((json.dumps(analyze(path),indent=2)+'\n').encode())
    report=analyze(path)
    assert report==json.loads(out.read_bytes())
    for k,v in report['comparisons'].items():
        print(k,{name:(d['pixelsChanged'],d['byOrder'])for name,d in v.items()})
