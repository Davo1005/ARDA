"""Eyelet. Sailcloth's 14 cameras, original palette and moving-rival controls."""
import argparse
from hashlib import sha256
import io
import base64
import json
from pathlib import Path
from collections import Counter
from urllib.request import urlopen

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from sailcloth_views import capture, cameras, WORLD, W, H
from sailcloth_sight import (ROOT, MODES, SCREEN, poses, VERIFY, OPEN, FRAME,
                             distinct, prepare, read, store, encode)
from tideguard_sight import cases, SOFT


OUT=ROOT/'eyelet/views'
WORK=Path('.local-check/eyelet-views')
STAGES=('before','after')
ENGINES=('webgl','canvas')
SOURCE='/assets/worlds/cape-town/repair-loft.js'
EXAMPLES=('quay-SS-c1-64','market-SS-c1-48','quay-CC-a1-52','gallery-SS-c1-32','uphill-SS-a1-64')
UNPACK="""async()=>{
    await Promise.all(Object.values(view.scene.materials)
      .map(m=>m.surface?.tileUrl).filter(Boolean).map(async url=>{
       const img=new Image();img.src=url;await img.decode()}));
    await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
}"""


def digest(obj):
    return sha256(encode(obj)).hexdigest()


ASSETS=('arena.js','world-surfaces.js','assets/frontline-art.js','assets/sector-profiles.js',
        'assets/worlds/cape-town/scene.js','assets/worlds/cape-town/environment.js',
        'assets/worlds/cape-town/harbour-skyline.webp','assets/worlds/cape-town/harbour-surfaces.webp')


def lighting(fetch):
    hashes={}
    for name in ASSETS:
        payload=fetch(name)
        hashes[name]=sha256(payload).hexdigest()
        if name=='assets/sector-profiles.js':
            colours=next(line.strip() for line in payload.decode().splitlines() if '"cape-town":sector(' in line)
            assert '"rain","397e8f","376479","ffcdaa","a7ffcf"' in colours
    return dict(files=hashes,profile=colours)


def photograph(browser,url,folder):
    doc,audit=capture(browser,url,folder,cameras())
    source=sha256(urlopen(url+SOURCE).read()).hexdigest()
    store(folder/'record.json.gz',dict(doc,source=source,chrome=browser.version,audit=audit))
    store(folder/'lighting.json.gz',lighting(lambda name:urlopen(url+'/'+name).read()))


def actors(browser,url,folder):
    record=read(folder/'record.json.gz')
    page=browser.new_page(viewport={'width':360,'height':204})
    page.goto(url+'/health')
    rev=page.evaluate(OPEN.replace('gyumri',WORLD))
    assert rev==record['mapRevision'] and record['chrome']==browser.version
    page.evaluate(UNPACK)
    walk=poses(page)
    all_shots,labels=cases()
    still={k:v for k,v in all_shots.items() if labels[k]['open'] or labels[k]['room']}
    assert len(walk)==736 and len(still)==160
    batch=still
    assert len(batch)==160
    points=[[p[k] for k in ('x','y','z')] for q in batch.values() for p in (q['camera'],q['actors'][0])]
    assert all(page.evaluate(VERIFY,points))
    doc=dict(mapRevision=rev,chrome=browser.version,poses=digest(batch),modes={},examples={})
    for mode in MODES:
        soft=mode=='canvas'
        prepare(page,'360-off' if soft else mode)
        if mode!='360-on':
            for key in EXAMPLES:
                raw=page.evaluate(FRAME,dict(walk[key],soft=soft))
                img=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB')
                assert img.size==SCREEN
                name=key+'-'+('canvas' if soft else 'webgl')+'.webp'
                img.save(folder/name,lossless=True,method=1)
                assert Image.open(folder/name).convert('RGB').tobytes()==img.tobytes()
                doc['examples'][name]=sha256((folder/name).read_bytes()).hexdigest()
        if soft:
            page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",SOFT)
        rows=doc['modes'][mode]=distinct(page,batch)
        store(folder/'actors.json.gz',doc)
        print(mode,len(rows),'visible',sum(v['body']>0 for v in rows.values()),flush=True)
    page.close()


def run(tag,url,only):
    folder=WORK/tag
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        if only!='actors':
            photograph(browser,url,folder)
        if only!='photos':
            actors(browser,url,folder)


def polygons(mesh):
    return [(f['material'],tuple(tuple(mesh['vertices'][k]) for k in f['indices'])) for f in mesh['faces']]


def area(points):
    return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))/2


def borders(a,b):
    old,new=polygons(a),polygons(b)
    retained=list(new)
    report={}
    for tag,start in [('eye',63),('boat',94),('drop',119)]:
        layers=report[tag]=[]
        for i in range(start,start+3):
            ink,outline=old[i]
            where=i+3*(3*len(report)-3+i-start)
            ring=new[where:where+4]
            assert len(outline)==8 and all(mat==ink and len(verts)==5 for mat,verts in ring)
            # Each outer edge must appear once, with unchanged winding. Seams
            # between the four pieces must be paired in opposite directions.
            edges=Counter()
            for _,polygon in ring:
                assert all(p[2]==outline[0][2] for p in polygon)
                assert area(polygon)>0
                for edge in zip(polygon,polygon[1:]+polygon[:1]):
                    if edges[edge[::-1]]:
                        edges[edge[::-1]]-=1
                    else:
                        edges[edge]+=1
            for edge in zip(outline,outline[1:]+outline[:1]):
                assert edges[edge]==1
                edges[edge]-=1
            hole=tuple(verts[0] for _,verts in ring)
            assert +edges==Counter(zip(hole,hole[1:]+hole[:1])) and len(set(hole))==4
            before=area(outline)
            after=sum(area(poly) for _,poly in ring)
            assert abs(before-after+area(hole))<1e-9 and after<before
            layers.append(dict(ink=ink,originalFace=i,firstFace=where,
                               beforeM2=round(before,8),afterM2=round(after,8)))
            for item in ring:
                retained.remove(item)
    unchanged=[pair for i,pair in enumerate(old) if not any(start<=i<start+3 for start in (63,94,119))]
    assert retained==unchanged and len(retained)==164
    return report


def paired(left,right,name,size,verify):
    before,after=(OUT/name,OUT/name) if verify else (WORK/'before'/name,WORK/'after'/name)
    a,b=(Image.open(p).convert('RGB') for p in (before,after))
    assert a.size==b.size==size
    assert sha256(before.read_bytes()).hexdigest()==left[name]
    assert sha256(after.read_bytes()).hexdigest()==right[name]
    delta=ImageChops.difference(a,b)
    red,green,blue=delta.split()
    hist=ImageChops.lighter(red,ImageChops.lighter(green,blue)).histogram()
    assert not sum(hist[1:]),(name,delta.getbbox(),sum(hist[1:]))
    if not verify:
        (OUT/name).write_bytes(before.read_bytes())
    return dict(bounds=delta.getbbox(),pixels=sum(hist[1:]),contrast32=sum(hist[32:]),
                rgb=sha256(a.tobytes()).hexdigest())


def compare(verify):
    books,actors,sky={},{},{}
    for stage in STAGES:
        for info,source,suffix in ((books,'record',''),(actors,'actors','-actors'),(sky,'lighting','-lighting')):
            target=OUT/f'{stage}{suffix}.json.gz'
            if not verify:
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes((WORK/stage/(source+'.json.gz')).read_bytes())
            info[stage]=read(target)
        assert actors[stage]['mapRevision']==books[stage]['mapRevision']
        assert actors[stage]['chrome']==books[stage]['chrome']
    a,b=books.values()
    assert a['mapRevision']!=b['mapRevision'] and a['source']!=b['source'] and a['chrome']==b['chrome']
    before,after=actors.values()
    assert before['poses']==after['poses'] and before['modes']==after['modes']
    assert sky['before']==sky['after'] and set(sky['before']['files'])==set(ASSETS)
    prior=read(ROOT/'starboard/sight/after/data.json.gz')
    assert a['mapRevision']==prior['revision']
    tests,labels=cases()
    selected={k:q for k,q in tests.items() if labels[k]['open'] or labels[k]['room']}
    assert digest(selected)==before['poses']
    counts={}
    for mode in MODES:
        rows=before['modes'][mode]
        assert rows.keys()==selected.keys()
        assert all(prior['modes'][mode]['still'][k]['bodyHash']==r['bodyHash'] for k,r in rows.items())
        metrics=counts[mode]={}
        for name,check in (('clear',lambda r:r['open']),('roomHits',lambda r:bool(r['recipient'])),
                           ('roomBlocked',lambda r:r['room'] and not r['open'])):
            controls=[row for k,row in rows.items() if check(labels[k])]
            metrics[name]=dict(total=len(controls),visible=sum(r['body']>0 for r in controls),
                               colour=sum(r['onBody']>0 for r in controls))
        assert metrics['clear']==dict(total=112,visible=112,colour=112)
        assert metrics['roomHits']==dict(total=24,visible=24,colour=24)
        assert metrics['roomBlocked']==dict(total=48,visible=16,colour=16)
    ma,mb=[d['audit']['print'] for d in (a,b)]
    models=[d['audit']['found'] for d in (a,b)]
    shared=[{k:v for k,v in model.items() if k!='quay-sailmakers'} for model in models]
    assert shared[0]==shared[1] and ma['palette']==mb['palette']
    assert [m['quay-sailmakers'][0] for m in models]==[555,609]
    report=dict(poses=cameras(),chrome=a['chrome'],editions={},crops={},examples={},actors=counts,
                palette=ma['palette'],borders=borders(ma,mb),unchangedMeshes=len(shared[0]),
                lighting=sky['before'])
    for stage,book in books.items():
        report['editions'][stage]={k:book[k] for k in ('mapRevision','files','source')}
    assert set(a['files'])==set(b['files'])=={f'{name}-{engine}.webp' for name in cameras() for engine in ENGINES}
    assert set(before['examples'])==set(after['examples'])=={f'{name}-{engine}.webp' for name in EXAMPLES for engine in ENGINES}
    for name in a['files']:
        report['crops'][name]=paired(a['files'],b['files'],name,(W,H),verify)
    for name in before['examples']:
        report['examples'][name]=paired(before['examples'],after['examples'],name,SCREEN,verify)
    assert {p.name for p in OUT.glob('*.webp')}==a['files'].keys()|before['examples'].keys()
    target=OUT/'comparison.json'
    data=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode()
    if verify:
        assert json.loads(target.read_bytes())==json.loads(data)
    else:
        target.write_bytes(data)
    print(f"{len(report['crops'])} camera pairs, {len(report['examples'])} actor pairs, 480 masks unchanged")


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('stage',choices=['before','after','compare','verify'])
    cli.add_argument('--url')
    cli.add_argument('--only',choices=['actors','photos'])
    args=cli.parse_args()
    if args.stage in STAGES:
        run(args.stage,(args.url or 'http://127.0.0.1:'+('5081' if args.stage=='before' else '7241')).rstrip('/'),args.only)
    else:
        compare(args.stage=='verify')
