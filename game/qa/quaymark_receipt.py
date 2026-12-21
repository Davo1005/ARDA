"""Check the three market receipt handles at both player zooms."""
from argparse import ArgumentParser
from base64 import b64decode
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from shutil import copyfile
from urllib.request import urlopen
from PIL import Image, ImageChops
from waystitch_story import digest, read, write

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quaymark/receipt'
SCRATCH=Path('.local-check/quaymark-receipt')
MODULE='assets/worlds/tokyo/waxwing.js'


class Reader:
    """Observe the existing driver's camera and actual drawing buffer."""
    def __init__(self,browser):
        self.browser=browser
        self.samples={}

    def new_page(self,**options):
        self.page=self.browser.new_page(**options)
        return self

    def __getattr__(self,name):
        return getattr(self.page,name)

    def evaluate(self,script,*args,**kwargs):
        result=self.page.evaluate(script,*args,**kwargs)
        if script=='visit':
            frame=self.page.evaluate("""()=>{
              const c=document.getElementById('inspect-view');
              return {w:c.width,h:c.height,stage:mail?.stage,revision:arena.mapRevision};
            }""")
            self.revision=frame['revision']
            if frame.get('stage') in ('send','receipt'):
                key=frame['stage']+'-'+('2' if result['zoom'] else '1')
                self.samples[key]=dict(w=frame['w'],h=frame['h'],pose=result)
        return result


def public(url,folder):
    from playwright.sync_api import sync_playwright
    from waxwing_tour_check import check
    folder.mkdir(exist_ok=True,parents=True)
    tours=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for touch in (True,False):
            recorder=Reader(browser)
            tour=check(recorder,url,folder,touch)
            tour.update(revision=recorder.revision,samples=recorder.samples)
            tours.append(tour)
            print(tour['width'],tour['samples'],flush=True)
    write(folder/'public.json',tours)


STEM='rect(ink,.006,x-.005,.172,.01,.102);'
HOOK="""rect(ink,.006,x-.029,.27,.027,.01);
      rect(ink,.006,x-.031,.255,.01,.022);"""
WIDER="""rect(ink,.006,x-.048,.248,.016,.020);
      patch(ink,.006,[[x-.048,.268],[x-.032,.268],[x-.027,.272],[x-.036,.288]]);
      rect(ink,.006,x-.027,.272,.014,.016);
      patch(ink,.006,[[x-.036,.288],[x-.027,.272],[x-.027,.288]]);
      patch(ink,.006,[[x-.013,.272],[x-.008,.268],[x+.008,.268],[x-.004,.288]]);
      patch(ink,.006,[[x-.013,.272],[x-.004,.288],[x-.013,.288]]);"""


def override(source,trial,index):
    assert source.count(STEM)==1 and source.count(HOOK)==1
    if trial:
        source=source.replace(STEM,'rect(ink,.006,x-.008,.172,.016,.096);')
    hook=WIDER if trial else HOOK
    if index is not None:
        hook='if(x!=='+['-.14','0','.14'][index]+'){'+hook+'}'
    return source.replace(HOOK,hook)


def mask(image,other):
    difference=ImageChops.difference(image.convert('L'),other.convert('L'))
    box=difference.getbbox()
    if not box:
        return []
    x0,y0,x1,y1=box
    assert x1-x0<image.width*.12 and y1-y0<image.height*.18,box
    pix=difference.load()
    return [[x,y,pix[x,y]] for y in range(y0,y1) for x in range(x0,x1) if pix[x,y]]


def measure(url,folder):
    from playwright.sync_api import sync_playwright
    from airwave_views import OPEN,LOAD_800,SNAP
    tours=read(folder/'public.json')
    code=urlopen(url+'/'+MODULE).read()
    source=code.decode().replace('\r\n','\n')
    masks,photos={},{}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for label in ('installed','test'):
            frames={}
            for index in (None,0,1,2,None):
                page=browser.new_page()
                if label=='test' or index is not None:
                    body=override(source,label=='test',index)
                    page.route('**/waxwing.js*',lambda r:r.fulfill(status=200,content_type='text/javascript',body=body))
                page.goto(url+'/health')
                page.evaluate(OPEN)
                revision=page.evaluate(LOAD_800,'tokyo')
                for tour in tours:
                    assert tour['revision']==revision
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
                            if index is not None:
                                masks[key][label].append(mask(frames[key],frame))
                            elif key in frames:
                                assert frames[key].tobytes()==frame.tobytes(),key
                            else:
                                frames[key]=frame
                                masks.setdefault(key,{})[label]=[]
                                if key in ('320-webgl-send-1','320-webgl-send-2'):
                                    dst=folder/f'{label}-{z}.webp'
                                    frame.save(dst,lossless=True)
                                    photos[dst.name]=digest(dst)
                page.close()
                print(label,index,flush=True)
    for name in ('sent-320.jpg','kite-320.jpg','check-320.jpg','delivered-320.jpg'):
        photos[name]=digest(folder/name)
    write(folder/'results.json',dict(tours=tours,photos=photos,source=sha256(code).hexdigest(),masks=masks))


def connected(points,diagonal):
    remaining=set(points)
    stack=[remaining.pop()]
    while stack:
        x,y=stack.pop()
        for i in (-1,0,1):
            for j in (-1,0,1):
                if i*j and not diagonal:
                    continue
                if (x+i,y+j) in remaining:
                    remaining.remove((x+i,y+j))
                    stack.append((x+i,y+j))
    return not remaining


def report(tours,masks):
    rows={}
    for tour in tours:
        for shot,sample in tour['samples'].items():
            w,h=sample['w'],sample['h']
            for engine in ('webgl','canvas'):
                key=f"{tour['width']}-{engine}-{shot}"
                row={}
                for variant in ('installed','test'):
                    curls=[]
                    for values in masks[key][variant]:
                        assert all(0<=x<w and 0<=y<h and 0<d<=255 for x,y,d in values)
                        points={(x,y) for x,y,d in values if d>=32}
                        assert points
                        xs,ys=zip(*points)
                        curls.append(dict(strong=len(points),box=[min(xs),min(ys),max(xs)+1,max(ys)+1],
                                          edgeConnected=connected(points,False),
                                          diagonalConnected=connected(points,True)))
                    assert len(curls)==3
                    assert all(a['box'][2]<b['box'][0] for a,b in zip(curls,curls[1:]))
                    row[variant]=curls
                assert all(b['strong']>a['strong'] and b['diagonalConnected']
                           for a,b in zip(row['installed'],row['test']))
                rows[key]=row
    assert len(rows)==16 and rows.keys()==masks.keys()
    return rows


def clean(tour):
    return {**tour,'visits':[{k:v for k,v in row.items() if k!='file'} for row in tour['visits']]}


def seal(folder):
    ROOT.mkdir(exist_ok=True,parents=True)
    data=read(folder/'results.json')
    masks=data.pop('masks')
    data['tours']=[clean(tour) for tour in data['tours']]
    data['measurements']=report(data['tours'],masks)
    for name in data['photos']:
        copyfile(folder/name,ROOT/name)
    path=ROOT/'masks.json.gz'
    path.write_bytes(gzip.compress(json.dumps(masks,separators=(',',':')).encode(),mtime=0))
    data['masks']=digest(path)
    write(ROOT/'results.json',data)


def verify():
    data=read(ROOT/'results.json')
    src=ROOT.parents[3]/'work/full-game/PrismYard.Server/wwwroot'/MODULE
    assert digest(src)==data['source']
    assert len(data['photos'])==8 and all(digest(ROOT/name)==sha for name,sha in data['photos'].items())
    archive=ROOT/'masks.json.gz'
    assert digest(archive)==data['masks']
    masks=json.loads(gzip.decompress(archive.read_bytes()))
    reference=read(ROOT.parents[1]/'quilltip/story/tour.json')['loops']
    assert [t['width'] for t in data['tours']]==[320,1120]
    for tour,loop in zip(data['tours'],reference,strict=True):
        assert len(tour['visits'])==43 and not tour['errors']
        assert tour['visits']==clean(loop)['visits']
        assert set(tour['samples'])=={'send-1','send-2','receipt-1','receipt-2'}
        for key,sample in tour['samples'].items():
            stage,z=key.split('-')
            assert any(v.get('stage')==stage and v['camera']==sample['pose']
                       for v in tour['visits'])
            assert sample['pose']['zoom']==(z=='2')
    rows=report(data['tours'],masks)
    assert rows==data['measurements']
    for key in ('320-webgl-send-1','320-canvas-receipt-1'):
        print(key,{tag:[c['strong'] for c in curls] for tag,curls in rows[key].items()})
    print('86 visits match Quilltip. All 48 hooks gained pixels in the browser trial.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify'))
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    if args.action=='capture':
        public(args.url.rstrip('/'),args.folder)
        measure(args.url.rstrip('/'),args.folder)
    else:
        if args.action=='seal':
            seal(args.folder)
        verify()
