"""Read both sides of the Opal crew's twin marker from unchanged published games."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import gzip
import json
from playwright.sync_api import sync_playwright
from kitewire_marks import OPEN, INSTALL, MODES, summary
from sealwake_yaw import cameras, PHONE

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds'
HOME=ROOT/'twinfoil/posts'
KEEP=('post-north','post-south','ab-a8-aim-42','ab-c8-aim-42','ab-a8-aim-44')
# Store each small-angle sample at its original resolution, ordered by key.
STRIP="""coords=>{
  const strip=document.createElement('canvas'), keys=Object.keys(coords);
  strip.width=17*17;strip.height=13*(keys.length/17);
  const ctx=strip.getContext('2d');
  keys.forEach((key,i)=>{
    const image=framesForProof[key],pos=coords[key]['30'];
    ctx.drawImage(image,Math.floor(pos.cx)-8,Math.floor(pos.cy)-6,17,13,i%17*17,Math.floor(i/17)*13,17,13);
  });
  return strip.toDataURL().split(',')[1];
}"""


def load(path):
    raw=path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix=='.gz' else raw)


def digest(raw):
    return sha256(raw).hexdigest()


def capture(browser,url,tag,group,poses,out):
    page=browser.new_page(viewport=dict(width=1280,height=720))
    page.goto(url.rstrip('/')+'/health')
    revision=page.evaluate(OPEN.replace('gyumri','opal-viaduct'))
    art=page.evaluate(INSTALL,poses)
    board=page.evaluate("view.scene.meshes.find(m=>m.id==='waypost-cues')")
    photos,records={},{}
    def save(name,payload):
        data=b64decode(payload)
        path=out/f'{tag}-{name}.png'
        path.write_bytes(data)
        photos[path.name]=digest(data)
    for mode in (MODES if group=='fixed' else PHONE):
        frames=records[mode]=page.evaluate('s=>measure(s)',MODES[mode])
        if group=='fixed':
            for key in KEEP:
                save(f'{mode}-{key}',page.evaluate("k=>framesForProof[k].toDataURL().split(',')[1]",key))
        else:
            save(mode+'-turn',page.evaluate(STRIP,frames))
        print(tag,group,mode,len(frames),flush=True)
    page.close()
    return dict(revision=revision,art=art,records=records,photos=photos,board=board)


def run(old,new,out):
    out.mkdir(exist_ok=True,parents=True)
    fixed=load(ROOT/'kitewire/marks/marks.json')['poses']
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        data=dict(browser=browser.version)
        for tag,url in [('before',old),('after',new)]:
            book=data[tag]={}
            for group,poses in [('fixed',fixed),('turn',cameras())]:
                part=book[group]=capture(browser,url,tag,group,poses,out)
                board=part.pop('board')
                assert book.setdefault('board',board)==board
                payload=json.dumps(data,separators=(',',':')).encode()
                (out/'frames.json.gz').write_bytes(gzip.compress(payload,mtime=0))


def verify(out,write=False):
    from twinfoil_shape import inspect
    path=out/'frames.json.gz'
    data=load(path)
    report=dict(sha256=digest(path.read_bytes()),geometry=inspect(data),builds={})
    for tag in ('before','after'):
        fixed,turn=[data[tag][k] for k in ('fixed','turn')]
        assert fixed['revision']==turn['revision']
        assert fixed['art']==turn['art']
        assert fixed['art']['counts']=={'28-minus':1,'28-plus':1,'29-minus':1,'30-minus':2,'30-plus':2}
        photos={**fixed['photos'],**turn['photos']}
        assert len(photos)==33
        for name,h in photos.items():
            assert digest((out/name).read_bytes())==h
        report['builds'][tag]=dict(revision=fixed['revision'],art=fixed['art'],photos=photos,
            stats={k:summary(v) for k,v in fixed['records'].items()})
    assert report['builds']['before']['revision']!=report['builds']['after']['revision']
    for group in ('fixed','turn'):
        left,right=[data[tag][group]['records'] for tag in ('before','after')]
        for mode in left:
            assert len(left[mode])==(18 if group=='fixed' else 204)
            assert list(left[mode])==list(right[mode])
            for key,frame in left[mode].items():
                for post,prior in frame.items():
                    now=right[mode][key][post]
                    assert prior['punchPixels']==now['punchPixels']
                    if post!='30':
                        assert prior==now
                    assert not (prior['split'] and not now['split']),'lost '+key
    report['turns']={}
    for mode in PHONE:
        result=report['turns'][mode]={}
        for seat in ['a8','c8']:
            before,after=[data[tag]['turn']['records'][mode] for tag in ('before','after')]
            keys=[k for k in before if '-'+seat+'-' in k]
            def count(frames):
                return sum(bool(frames[k]['30']['split']) for k in keys)
            def warm(frames):
                return sum(frames[k]['30']['chroma']>.1 and
                           ('28' not in frames[k] or frames[k]['28']['chroma']<-.1) for k in keys)
            losses=sum(bool(before[k]['30']['split']) and not after[k]['30']['split'] for k in keys)
            assert all(before[k]['30']['width']==after[k]['30']['width'] for k in keys)
            result[seat]=dict(samples=len(keys),before=count(before),after=count(after),lost=losses,
                gained=count(after)-count(before)+losses,warmBefore=warm(before),warmAfter=warm(after),
                holeChanges=sum(before[k]['30']['punchPixels']!=after[k]['30']['punchPixels'] for k in keys))
    for v in report['builds']['after']['stats'].values():
        assert v['a8']['opposite']==v['a8']['split']==v['c8']['split']==6
    rows=[s for mode in report['turns'].values() for s in mode.values()]
    assert sum(s['gained'] for s in rows)==88
    assert all(s['warmAfter']==s['samples']==102 and s['lost']==s['holeChanges']==0 for s in rows)
    pilot=load(ROOT/'sealwake/post/yaw.json.gz')
    assert pilot['original']['records']==data['before']['turn']['records']
    report['recovered']=[k for k,f in pilot['original']['records']['webgl-360'].items()
                         if f['30']['split'] and not pilot['proposed']['records']['webgl-360'][k]['30']['split']]
    assert len(report['recovered'])==4
    if write:
        (out/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    assert report==load(out/'comparison.json')
    print('Verified seven punches, 108 fixed views, 612 turns and 66 captures.')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('action',choices=('capture','seal','verify'))
    ap.add_argument('--before')
    ap.add_argument('--after')
    ap.add_argument('--out',type=Path,default=HOME)
    args=ap.parse_args()
    if args.action=='capture':
        run(args.before,args.after,args.out)
    verify(args.out,args.action!='verify')
