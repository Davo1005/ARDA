"""Isolate each printed hook on the actual Coil Market paper in both renderers."""
from argparse import ArgumentParser
from base64 import b64decode
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import urlopen

from PIL import Image
from quaymark_receipt import MODULE, HOOK, STEM, mask, report
from waystitch_story import digest, read, write

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/raincurl'
OUT=ROOT/'marks'
BASE=ROOT.parent/'quaymark/receipt'
PATTERN="""      rect(ink,.006,x-.051,.246,.018,.024);
      patch(ink,.006,[[x-.051,.27],[x+.009,.27],[x+.001,.29],[x-.043,.29]]);"""


def without(source,label,index):
    shape=HOOK if label=='before' else PATTERN
    assert source.count(shape)==1 and (STEM in source)==(label=='before')
    return source.replace(shape,'if(x!=='+['-.14','0','.14'][index]+'){'+shape+'}')


def capture(urls):
    from playwright.sync_api import sync_playwright
    from airwave_views import OPEN,LOAD_800,SNAP
    OUT.mkdir(parents=True,exist_ok=True)
    samples=read(BASE/'results.json')['tours']
    data=dict(photos={},versions={},modules={})
    masks={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for label,url in urls.items():
            frames={}
            code=urlopen(url.rstrip('/')+'/'+MODULE).read()
            data['modules'][label]=sha256(code).hexdigest()
            for index in (None,0,1,2,None):
                page=browser.new_page()
                if index is not None:
                    body=without(code.decode().replace('\r\n','\n'),label,index)
                    page.route('**/waxwing.js*',lambda r:r.fulfill(status=200,content_type='text/javascript',body=body))
                page.goto(url.rstrip('/')+'/health')
                page.evaluate(OPEN)
                version=page.evaluate(LOAD_800,'tokyo')
                assert data['versions'].setdefault(label,version)==version
                for tour in samples:
                    width=tour['width']
                    for pose,shot in tour['samples'].items():
                        stage,z=pose.split('-')
                        actor=dict(shot['pose'],id='courier',crouching=False,
                                   waxwing=dict(stage=stage,elapsed=2300,still=True))
                        for mode in ('webgl','canvas'):
                            key=f'{width}-{mode}-{pose}'
                            params=dict(actor=actor,w=shot['w'],h=shot['h'],zoom=int(z),
                                        mode='smooth' if mode=='webgl' and width==320 else mode)
                            frame=Image.open(BytesIO(b64decode(page.evaluate(SNAP,params)))).convert('RGB')
                            assert frame.size==(shot['w'],shot['h'])
                            if index is not None:
                                masks[key][label].append(mask(frames[key],frame))
                            elif key in frames:
                                assert frames[key].tobytes()==frame.tobytes(),key
                            else:
                                frames[key]=frame
                                masks.setdefault(key,{})[label]=[]
                                if width==320:
                                    dst=OUT/f'{label}-{key}.webp'
                                    frame.save(dst,lossless=True)
                                    data['photos'][dst.name]=digest(dst)
                page.close()
                print(label,index,flush=True)
    path=OUT/'masks.json.gz'
    path.write_bytes(gzip.compress(json.dumps(masks,separators=(',',':')).encode(),mtime=0))
    data['masks']=digest(path)
    data['measurements']=measure(masks)
    write(OUT/'results.json',data)


def measure(masks):
    # Reuse the exact 32-level luminance threshold and gap rule of the first test.
    reference=read(BASE/'results.json')
    pairs={k:dict(installed=v['before'],test=v['after']) for k,v in masks.items()}
    rows=report(reference['tours'],pairs)
    result={}
    for key,row in rows.items():
        assert row['installed']==reference['measurements'][key]['installed']
        assert all(a['edgeConnected'] and a['strong']>=5 for a in row['test'])
        result[key]=dict(before=row['installed'],after=row['test'])
    return result


def verify():
    data=read(OUT/'results.json')
    versions=read(ROOT/'atlas.json')['sectors']['tokyo']
    assert data['versions']=={k:versions[k] for k in ('before','after')}
    assert data['modules']['before']==read(BASE/'results.json')['source']
    assert data['modules']['after']==digest(ROOT.parents[2]/'work/full-game/PrismYard.Server/wwwroot'/MODULE)
    path=OUT/'masks.json.gz'
    assert data['masks']==digest(path)
    rows=measure(json.loads(gzip.decompress(path.read_bytes())))
    assert data['measurements']==rows
    assert len(data['photos'])==16 and all(digest(OUT/k)==v for k,v in data['photos'].items())
    for key in ('320-canvas-receipt-1','320-webgl-send-1'):
        print(key,{k:[x['strong'] for x in v] for k,v in rows[key].items()})
    print('All 48 handles have a larger edge-connected footprint.')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('task',choices=('capture','verify'))
    ap.add_argument('--before',default='http://127.0.0.1:5081')
    ap.add_argument('--after',default='http://127.0.0.1:7292')
    args=ap.parse_args()
    if args.task=='capture':
        capture(dict(before=args.before,after=args.after))
    verify()
