"""Measure alternative foil dividers in browser copies of the same Opal Viaduct post."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import gzip
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from kitewire_marks import OPEN, INSTALL, MODES, COMPARE, summary

ARCHIVE=Path(__file__).resolve().parents[1]/'verification/arda-worlds'
SOURCE='assets/worlds/opal-viaduct/waypost.js'
GAPS=(78,92,104,116,120,124,128,132,140,148,164)
FAR='ab-a8-aim-42'


def replace(script,needle,trial):
    assert script.count(needle)==1
    return script.replace(needle,trial)


def modify(route,mm):
    response=route.fetch()
    assert response.ok
    # Shift the inner edge of the foil above and below the punches.
    # Leave the circular reel pattern, centre row, outline and depth alone.
    script=replace(response.text(),'p.rect("wpInk",0,y,d,.078,.385);',
        f"""const gap={mm/1000}, band=.195-gap/2, mid=.195-band/2;
  p.rect("wpInk",0,y,d,.078,.156);
  for(const k of [-1,1])p.rect("wpInk",0,y+k*.13525,d,gap,.1145);""")
    for material,offset,height in [('wpInk','.1845','.016'),('wpLight','.1545','.044'),('wpAmber','.10525','.0545')]:
        needle=f'p.rect("{material}",x,y+k*{offset},d,.156,{height});'
        script=replace(script,needle,needle.replace(',x,',',s*mid,').replace('.156,','band,'))
    route.fulfill(response=response,body=script)


def take(browser,url,poses,mm,modes,cache,out):
    page=browser.new_page(viewport=dict(width=1280,height=720))
    if mm!=78:
        page.route('**/'+SOURCE+'*',lambda route:modify(route,mm))
    page.goto(url.rstrip('/')+'/health')
    rev=page.evaluate(OPEN.replace('gyumri','opal-viaduct'))
    art=page.evaluate(INSTALL,poses)
    assert art['counts']=={'28-minus':1,'28-plus':1,'29-minus':1,'30-minus':2,'30-plus':2}
    records,photos={},{}
    for label in modes:
        frames=records[label]=page.evaluate('s=>measure(s)',MODES[label])
        if cache is None:
            continue
        for key in [FAR,'post-north']:
            if mm==78:
                cache[label,key]=page.evaluate('k=>framesForProof[k].toDataURL()',key)
            else:
                args=dict(prior=cache[label,key],key=key,title=f'{label} / {key}',windows=frames[key])
                files=page.evaluate(COMPARE.replace("'AFTER'","'TRIAL'"),args)
                for prefix,payload in files.items():
                    if prefix!='crop-30-':
                        continue
                    raw=b64decode(payload)
                    name=f'{label}-{key}.jpg'
                    (out/name).write_bytes(raw)
                    photos[name]=sha256(raw).hexdigest()
    page.close()
    return dict(revision=rev,art=art,records=records,photos=photos)


def study(url,out,chosen):
    poses=json.loads((ARCHIVE/'kitewire/marks/marks.json').read_bytes())['poses']
    data={}
    cache={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for gap in GAPS:
            full=gap in (78,chosen)
            modes=list(MODES)
            result=take(browser,url,poses,gap,modes,cache if full else None,out)
            data[str(gap)]=result
            print(gap,[(s['a8']['split'],s['a8']['opposite'],s['c8']['split']) for s in
                       map(summary,result['records'].values())],flush=True)
    return dict(chosen=chosen,trials=data)


def verify(data,out):
    trials=data['trials']
    base=trials['78']
    proof={}
    for gap,trial in trials.items():
        assert trial['revision']==base['revision']
        stats=proof[gap]={}
        lost=[]
        for mode,frames in trial['records'].items():
            stats[mode]=summary(frames)
            for key,row in frames.items():
                original=base['records'][mode][key]
                for post,test in row.items():
                    if test['punchPixels']!=original[post]['punchPixels']:
                        lost.append([mode,key,post,original[post]['punchPixels'],test['punchPixels']])
                    if post!='30':
                        assert test==original[post]
        stats['changedPunchCounts']=lost
        if lost:
            print(gap,len(lost),'punch counts changed')
        if int(gap)==data['chosen']:
            assert not lost and len(trial['photos'])==12
        for file,h in trial['photos'].items():
            assert sha256((out/file).read_bytes()).hexdigest()==h
    return proof


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    ap.add_argument('--gap',type=int,choices=GAPS[1:],default=124)
    ap.add_argument('--out',type=Path,default=ARCHIVE/'sealwake/post')
    a=ap.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    path=a.out/'frames.json.gz'
    if a.url:
        data=study(a.url,a.out,a.gap)
        path.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
    data=json.loads(gzip.decompress(path.read_bytes()))
    checks=dict(gap=data['chosen'],stats=verify(data,a.out),sha256=sha256(path.read_bytes()).hexdigest())
    if a.url:
        (a.out/'dividers.json').write_bytes((json.dumps(checks,indent=2)+'\n').encode())
    assert checks==json.loads((a.out/'dividers.json').read_bytes())
    print('Measured foil widths, hole coverage and control posts.')
