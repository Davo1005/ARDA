"""Replay both Kestrel readback orders with two browser channels and two adapters."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import gzip
import json
from pathlib import Path

from bowline_colour import ALL, CASES, DRAW, PREP, REF, MODES, SIZE, original, steady

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quillmark/colour'
ADAPTERS={'integrated':'UHD Graphics 770','discrete':'RTX 4070'}
BROWSERS=('chrome','msedge')
ORDER=('implicit','explicit','explicit','implicit','short')


def read(path):
    return json.loads(path.read_bytes())


def write(path,obj):
    path.write_bytes((json.dumps(obj,indent=2)+'\n').encode())


def capture(pw,url,browser,adapter,kind,probe=None):
    import shutter_checks as source
    flags=['--mute-audio']
    if adapter=='discrete':
        flags.append('--force-high-performance-gpu')
    with pw.chromium.launch(channel=browser,args=flags)as browser_session:
        info=browser_session.new_browser_cdp_session().send('SystemInfo.getInfo')['gpu']
        errors=[]
        page=browser_session.new_page()
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url.rstrip('/')+'/health')
        opened=source.view.OPEN
        opts={'warm':True}
        if kind=='explicit':
            opts['target']=False
            opened=opened.replace('window.view=new','('+PREP+')([canvas,'+json.dumps(opts)+']);window.view=new')
        page.evaluate(opened)
        page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
        page.evaluate(source.MESH,source.WORLD)
        scene=page.evaluate(source.CAMERAS,source.WORLD)
        assert scene['revision']==REF
        page.wait_for_function('!!view.skyline')
        state=page.evaluate(DRAW,[opts,None])
        rows={}
        order={'lowFront':ALL['lowFront'],**CASES} if kind=='short' else ALL
        if probe is not None:
            order=dict(list(ALL.items())[:19])
        for key,item in order.items():
            zoom=item['zoom']
            page.evaluate('z=>{view.exploreMagnified=z===2;view.depot.stillReady=false;view.depot.lastView=null;view.movement.reset()}',zoom)
            masks=page.evaluate(source.view.DEPTH.replace('337.5,',f'{337.5*zoom},'),item['pose'])['samples']
            colours=page.evaluate(source.view.RAW,item['pose'])
            for mode in MODES:
                for frame,expected in zip(colours['samples'][mode],colours['frames'][mode],strict=True):
                    content=b64decode(frame)
                    assert len(content)==SIZE and sha256(content).hexdigest()==expected
            if probe is not None and key=='lowFront':
                (probe/(browser+'-'+kind+'.rgba')).write_bytes(b64decode(colours['samples']['WebGL'][0]))
            rows[key]=dict(mask=source.digest(masks),samples=masks,hashes=colours['frames'])
        state['post']=page.evaluate('skyhash()')
        renderer=page.evaluate("""()=>{
            const gl=view.depot.gl,d=gl.getExtension('WEBGL_debug_renderer_info');
            return gl.getParameter(d.UNMASKED_RENDERER_WEBGL);
        }""")
        assert not errors and ADAPTERS[adapter] in renderer, (errors,renderer)
        return dict(kind=kind,adapter=adapter,channel=browser,flags=flags,backend=renderer,
                    canvas=info['featureStatus']['2d_canvas'],version=browser_session.version,state=state,
                    revision=scene['revision'],rows=rows)


def files():
    for channel in BROWSERS:
        for adapter in ADAPTERS:
            for i,kind in enumerate(ORDER):
                yield (channel,adapter,kind),f'{channel}-{adapter}-{i}.json'


def run(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw:
        for args,name in files():
            if not (folder/name).exists():
                entry=capture(pw,url,*args)
                write(folder/name,entry)
                print(name,entry['backend'],flush=True)

def different(a,b):
    return [i for i,(x,y) in enumerate(
        ((x,y) for k in ALL if k in a and k in b for m in MODES
         for x,y in zip(a[k]['hashes'][m],b[k]['hashes'][m],strict=True)),1) if x!=y]


def evaluate(raw):
    runs=json.loads(gzip.decompress(raw))
    assert len(runs)==len(list(files()))
    cases={}
    masks=frames=0
    for (channel,adapter,kind),name in files():
        run=runs[name]
        assert (channel,adapter,kind)==(run['channel'],run['adapter'],run['kind'])
        assert run['revision']==REF and ADAPTERS[adapter] in run['backend']
        assert run['state']['w']==4096 and run['state']['h']==512
        rows=run['rows']
        assert list(rows)==(['lowFront',*CASES] if kind=='short' else list(ALL))
        for row in rows.values():
            payload=json.dumps(row['samples'],separators=(',',':'),sort_keys=True).encode()
            assert sha256(payload).hexdigest()==row['mask']
            assert len(row['samples'])==6
            assert all(len(row['hashes'][m])==2 for m in MODES)
            masks+=6
            frames+=4
        cases.setdefault(channel+'-'+adapter,[]).append(run)
    results={}
    for key,batch in cases.items():
        first,locked,again,last,short=[r['rows'] for r in batch]
        assert first==last and locked==again
        assert all(row['mask']==first[k]['mask'] for r in batch for k,row in r['rows'].items())
        implicit=different(first,locked)
        fromShort=different(short,locked)
        adapter=batch[0]['adapter']
        assert fromShort==([1] if adapter=='discrete' else [])
        assert implicit==([73] if adapter=='discrete' else [])+list(range(102,129))
        if adapter=='integrated':
            for k in ALL:
                assert first[k]['hashes']==original(k) and locked[k]['hashes']==steady(k)
                assert first[k]['mask']==ALL[k]['maskSha256']
        results[key]=dict(version=batch[0]['version'],renderer=batch[0]['backend'],
            fullFrames=128,shortFrames=32,repeatsExact=True,shortAgainstExplicit=fromShort,
            implicitAgainstExplicit=implicit,changedMasks=0)
    between={}
    for adapter in ADAPTERS:
        pair=[cases[ch+'-'+adapter]for ch in BROWSERS]
        between[adapter]=dict(zip(ORDER[:2],[len(different(a['rows'],b['rows']))
            for a,b in zip(pair[0][:2],pair[1][:2],strict=True)]))
    a,b=[cases['chrome-'+k][1]['rows']for k in ADAPTERS]
    counts={}
    for field in ['visible','silhouette']:
        d=[abs(x[field]-y[field]) for k in ALL for x,y in zip(a[k]['samples'],b[k]['samples'],strict=True)]
        counts[field]=dict(maximum=max(d),changed=sum(bool(x)for x in d),samples=len(d))
    return dict(revision=REF,captures=len(runs),hashes=frames,maskPairs=masks,
                results=results,browserDifferences=between,adapterCoverage=counts,
                archive=sha256(raw).hexdigest())


def seal(folder):
    runs={name:read(folder/name)for _,name in files()}
    payload=gzip.compress(json.dumps(runs,separators=(',',':')).encode(),mtime=0)
    report=evaluate(payload)
    ROOT.mkdir(exist_ok=True,parents=True)
    (ROOT/'runs.json.gz').write_bytes(payload)
    write(ROOT/'report.json',report)



def probe(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as pw:
        for browser in BROWSERS:
            for kind in ('implicit','explicit'):
                result=capture(pw,url,browser,'discrete',kind,probe=folder)
                assert result['revision']==REF
    for kind in ('implicit','explicit'):
        a,b=[(folder/(ch+'-'+kind+'.rgba')).read_bytes()for ch in BROWSERS]
        assert a==b
    frames=[(folder/('chrome-'+kind+'.rgba')).read_bytes()for kind in ('implicit','explicit')]
    blob=gzip.compress(b''.join(frames),mtime=0)
    report=compare_probe(blob)
    (ROOT/'low-front.rgba.gz').write_bytes(blob)
    write(ROOT/'low-front.json',report)
    print(report)


def compare_probe(blob):
    data=gzip.decompress(blob)
    assert len(data)==SIZE*2
    frames=[data[:SIZE],data[SIZE:]]
    hashes=[sha256(frame).hexdigest()for frame in frames]
    trials=json.loads(gzip.decompress((ROOT/'runs.json.gz').read_bytes()))
    for channel in BROWSERS:
        for i,digest in enumerate(hashes):
            record=trials[f'{channel}-discrete-{i}.json']
            assert record['rows']['lowFront']['hashes']['WebGL'][0]==digest
    first,second=frames
    diff=[(i//4,max(abs(a-b) for a,b in zip(first[i:i+4],second[i:i+4])))
          for i in range(0,SIZE,4) if first[i:i+4]!=second[i:i+4]]
    changed=[i for i,_ in diff]
    assert first[3::4]==second[3::4] and changed
    return dict(pose='lowFront',sample=73,engine='WebGL',actor=False,dimensions=[480,270],
        hashes=hashes,changedPixels=len(diff),maximumChannelChange=max(v for _,v in diff),
        firstChanged=[changed[0]%480,changed[0]//480],sameAlpha=True,archive=sha256(blob).hexdigest())


def verify():
    assert compare_probe((ROOT/'low-front.rgba.gz').read_bytes())==read(ROOT/'low-front.json')
    data=evaluate((ROOT/'runs.json.gz').read_bytes())
    assert data==read(ROOT/'report.json')
    print(data['captures'],data['hashes'],data['maskPairs'],data['browserDifferences'],data['adapterCoverage'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('verify','capture','seal','probe'))
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='probe':
        probe(args.url,args.folder)
    elif args.action=='capture':
        run(args.url,args.folder)
    else:
        if args.action=='seal':
            seal(args.folder)
        else:
            verify()
