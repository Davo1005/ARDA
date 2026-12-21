"""Measure Rime Ferry frame marks, moving trays and retries at the actual bow cameras."""
from argparse import ArgumentParser
from base64 import b64decode
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.request import urlopen

from PIL import Image, ImageChops
from seedrise_ferry import WORLD, MODULE, FRAME, HELD, count, read, write, digest

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quaymark'
BASE=ROOT.parent/'seedrise/ferry'
OUT=ROOT/'marks'
TAG='for(const d of s===1?[0]:[-.19,.19])p.rect(snow,tag+d,2.301,.14,.16,.282);'
STRIP='for(const u of flower?[0]:[-.207,.207])plate(foam,x+u,y+.113,-41.421,flower?.145:.13,.154);'


def cases():
    for t in read(BASE/'study.json')['tours']:
        width=t['width']
        steps={r['step']:r['cargo'] for r in t['visits']}
        sequence=[('first',-1),('sunPick',-1),('firPick',-1)]
        if width==320:
            for side in ('sun','fir'):
                for stage in ('Pick','Miss','Full','Last','Both'):
                    sequence.append((side+stage,188))
                for at in (0,188,440,680,879,880):
                    sequence.append((side+'Set',at))
            sequence.extend(('done',at) for at in (0,229,230,459,460))
        for z in (1,2):
            for mode in ('webgl','canvas'):
                for stage,instant in sequence:
                    data=t['shots'].get(stage,t['shots']['first'])[str(z)]
                    actor=dict(data['pose'],id='reader',crouching=data['pose']['crouch'])
                    actor['nurseryLoad']=data['load'] if instant==-1 else dict(steps[stage],elapsed=instant,still=False)
                    options=dict(w=data['w'],h=data['h'],actor=actor,zoom=z,
                                 mode='smooth' if width==320 and mode=='webgl' else mode)
                    key=f'{width}-{mode}-{stage}-{z}'+('' if instant==-1 else f'-{instant}')
                    yield key, options


def archive(key):
    return key.count('-')==3 or key.startswith('320-webgl-') and key.endswith('-2-188')


def mask(one,two):
    delta=ImageChops.difference(one.convert('L'),two.convert('L'))
    left,top,right,bottom=delta.getbbox() or (0,0,0,0)
    px=delta.load()
    return [[x,y,px[x,y]] for x in range(left,right) for y in range(top,bottom) if px[x,y]]


def capture(browser,url,tag,folder):
    from airwave_views import LOAD_800, OPEN, SNAP
    names=('catkin.js','nursery-load.js')
    sources={n:urlopen(url.rstrip('/')+'/'+MODULE+n,timeout=15).read() for n in names}
    data={},{}
    masks,photos=data
    originals={}
    for kind in ('intact','frame','tray','repeat'):
        page=browser.new_page()
        if kind in ('frame','tray'):
            n=names[int(kind=='tray')]
            line=({'frame':FRAME,'tray':HELD} if tag=='before' else {'frame':TAG,'tray':STRIP})[kind]
            code=sources[n].decode()
            assert code.count(line)==1
            body=code.replace(line,'')
            page.route('**/'+n+'*',lambda route:route.fulfill(status=200,content_type='text/javascript',body=body))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        rev=page.evaluate(LOAD_800,WORLD)
        for key,settings in cases():
            frame=Image.open(BytesIO(b64decode(page.evaluate(SNAP,settings)))).convert('RGB')
            if kind=='intact':
                originals[key]=frame
                masks[key]={}
                if archive(key):
                    file=folder/f'{tag}-{key}.webp'
                    frame.save(file,lossless=True,method=3)
                    photos[key]=digest(file)
            elif kind=='repeat':
                assert frame.tobytes()==originals[key].tobytes(),key
            else:
                masks[key][kind]=mask(originals[key],frame)
        page.close()
        print(tag,kind,len(masks),flush=True)
    return dict(revision=rev,sources={n:sha256(s).hexdigest() for n,s in sources.items()},photos=photos),masks


def measure(masks):
    result={}
    for key,settings in cases():
        stage=key.split('-')[2]
        base='-'.join(key.split('-')[:2]+['first',key.split('-')[3]])
        record={}
        for tag in ('before','after'):
            values=masks[tag][key]
            record[tag]={k:count(values[k],settings['w']) for k in ('frame','tray')}
        result[key]=record
        before,after=record['before'],record['after']
        assert after['frame']==result[base]['after']['frame'],key
        assert all(m['strong'] for m in after['frame']) and after['frame'][1]['gap']>=1,key
        if stage in ('sunPick','firPick') and key.count('-')==3:
            i=int(stage=='firPick')
            assert not before['frame'][i]['strong']
            assert after['tray'][i]['strong']>before['tray'][i]['strong'],key
            if i:
                assert after['tray'][1]['gap']>=1,key
    return result


def verify(folder):
    data=read(folder/'report.json')
    assert digest(folder/'masks.json.gz')==data['masks']
    raw=json.loads(gzip.decompress((folder/'masks.json.gz').read_bytes()))
    assert measure(raw)==data['measurements']
    old=read(BASE/'study.json')
    for key,v in old['measurements'].items():
        assert data['measurements'][key]['before']=={k:v[k] for k in ('frame','tray')},key
    for tag in ('before','after'):
        build=data['builds'][tag]
        assert set(build['photos'])=={key for key,_ in cases() if archive(key)}
        for key,h in build['photos'].items():
            assert digest(folder/f'{tag}-{key}.webp')==h
    print(len(data['measurements']),'pairs and',len(data['builds']['after']['photos']),'photographed pairs')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('task',choices=('capture','verify'))
    ap.add_argument('--before',default='http://127.0.0.1:5081')
    ap.add_argument('--after',default='http://127.0.0.1:7291')
    ap.add_argument('--folder',type=Path,default=OUT)
    args=ap.parse_args()
    if args.task=='capture':
        from playwright.sync_api import sync_playwright
        args.folder.mkdir(exist_ok=True,parents=True)
        masks,builds={},{}
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            for tag in ('before','after'):
                builds[tag],masks[tag]=capture(browser,getattr(args,tag),tag,args.folder)
        path=args.folder/'masks.json.gz'
        path.write_bytes(gzip.compress(json.dumps(masks,separators=(',',':')).encode(),mtime=0))
        write(args.folder/'builds.json',builds)
        data=dict(builds=builds,masks=digest(path),measurements=measure(masks))
        write(args.folder/'report.json',data)
    verify(args.folder)
