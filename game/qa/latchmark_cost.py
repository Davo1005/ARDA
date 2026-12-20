"""Compare moving Rime Ferry cameras on three render surfaces in both page orders."""
from argparse import ArgumentParser
import gzip
from pathlib import Path
from hashlib import sha256
import json

from playwright.sync_api import sync_playwright

from glasswing_cost import ORDERS, summarize
from latchmark_views import fixture, SIZES, CAMERAS, ARCHIVE, write


TIME = """({sequence,webgl,w,h,detail})=>{
  const gpu=view.depot;
  const out=[], gl=gpu?.gl, buf=new Uint8Array(4);
  const x=w/2, y=h/2;
  const sync=()=>{
    if(!webgl) view.ctx.getImageData(x,y,1,1);
    else {gl.finish();gl.readPixels(x,y,1,1,gl.RGBA,gl.UNSIGNED_BYTE,buf)}
  };
  view.environmentDetail=detail;
  for (const pose of sequence) {
    if (gpu) {gpu.lastView=null;gpu.stillReady=false}
    const start=performance.now();
    draw(pose);
    const submitted=performance.now();
    sync();
    out.push([+(submitted-start).toFixed(3),+(performance.now()-start).toFixed(3)]);
  }
  const t=performance.now(); sync();
  return {out,idle:+(performance.now()-t).toFixed(3)};
}"""


def sequences():
    all_poses = json.loads(gzip.decompress((ARCHIVE.parent/'routes/poses.json.gz').read_bytes()))
    for seat in ('a8','c7'):
        for route in ('aim','parked'):
            name=f'ab-{seat}-{route}'
            yield name, [all_poses[f'{name}-{step}'] for step in range(316,328)]
    for name in ('west-corner','east-corner'):
        q = CAMERAS[name]
        yield name, [dict(q, camera=dict(q['camera'],yaw=q['camera']['yaw']+(i-5.5)*.004),
                          timeMs=q['timeMs']+i*1000/60) for i in range(12)]


def measure(browser,urls,mode,reverse):
    pages, versions, rows = {}, {}, []
    w,h = SIZES[mode]
    for tag in ORDERS[-1 if reverse else 0]:
        page, revision, model = fixture(browser,urls[tag],mode,CAMERAS)
        assert model['faces'] == (325 if tag=='after' else 265)
        pages[tag]=page
        versions[tag]=revision
        page.evaluate('gl=>setPass(gl)',mode!='canvas')
    assert versions['before']==versions['control']!=versions['after']
    for index,(camera,poses) in enumerate(sequences()):
        for detail in (1,0):
            settings=dict(webgl=mode!='canvas',w=w,h=h,detail=detail)
            for page in pages.values():
                page.evaluate(TIME,dict(settings,sequence=poses[:6]))
            for trial in range(6):
                order=ORDERS[(trial+detail+index)%6]
                if reverse:
                    order=order[::-1]
                first=6*(trial%2)
                row=dict(camera=camera,detail=detail,first=first,order=order,reverse=reverse)
                for tag in order:
                    row[tag]=pages[tag].evaluate(TIME,dict(settings,sequence=poses[first:first+6]))
                rows.append(row)
    for page in pages.values():
        page.close()
    return versions,rows


def report(rows):
    assert len(rows)==144
    assert all(len(row[tag]['out'])==6 for tag in ('before','after','control') for row in rows)
    for reverse in (False,True):
        for camera,_ in sequences():
            for detail in (0,1):
                subset=[r for r in rows if r['reverse']==reverse and r['camera']==camera and r['detail']==detail]
                assert len(subset)==6 and {tuple(r['order']) for r in subset}==set(ORDERS)
    return dict(summary=summarize(rows),byRoute={key:summarize([r for r in rows if r['camera']==key])
                                              for key,_ in sequences()})


def run(urls,out):
    out.mkdir(parents=True,exist_ok=True)
    data, blocks = {}, {}
    with sync_playwright() as pw:
        for mode,size in SIZES.items():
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
            write(out/'timing.json',data)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=('capture','verify'))
    ap.add_argument('--before')
    ap.add_argument('--after')
    ap.add_argument('--out',type=Path,default=ARCHIVE.parent)
    args=ap.parse_args()
    if args.action=='capture':
        run(dict(before=args.before,after=args.after,control=args.before),args.out)
    data=json.loads((args.out/'timing.json').read_bytes())
    raw=(args.out/'timing.json.gz').read_bytes()
    assert sha256(raw).hexdigest()==data['blocksSha256']
    blocks=json.loads(gzip.decompress(raw))
    for key,size in SIZES.items():
        assert data['modes'][key]==dict(size=list(size),**report(blocks[key]))
        print(key,data['modes'][key]['summary']['game']['pairedBlockMedianDelta'])
