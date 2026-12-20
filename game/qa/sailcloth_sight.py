"""Sailcloth. Compare the sail loft entry, seam fit and moving-rival masks."""
import argparse
import base64
import io
import math
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from bluewire_lamp import OPEN, ROOT, SOFTWARE, distinct, encode, prepare, read, store
from lampline_check import GAIT, query, write, load

HERE=ROOT/'sailcloth/sight'
SCRATCH=Path('.local-check/sailcloth-sight')
WORLD='cape-town'
CLOTH='cape-quay-sail-loft'
NEW='quay-sailmakers'
MODES=('360-off','360-on','canvas')
SCREEN=(360,204)
STOPS={
    'quay-foot':(-19,0,-24,0),'quay-rise':(-19,.8,-21,0),
    'quay-door':(-19,1.6,-17.20,0),'quay-in':(-19,1.6,-16.4,0),
    'market-foot':(-14.2,0,-8.9,-math.pi/2),'market-rise':(-16.6,.8,-8.9,-math.pi/2),
    'market-door':(-20.15,1.6,-10.6,math.pi),'market-turn':(-20.15,1.6,-12.1,math.pi/2),
    'market-look':(-20.15,1.6,-12.1,math.atan2(3.8,1.29)),
    'bench':(-17,1.6,-12.33,0),'step-back':(-17,1.6,-15.8,0),
    'west':(-20.15,1.6,-16.4,math.atan2(3.8,5.59)),
    'market-bend':(-19.85,1.6,-8.9,math.atan2(3.025,-1.045)),
    'market-centre':(-16.825,.875,-8.85,math.pi),
    'market-pass':(-15.59,(15.59-14.2)/3,-8.85,math.pi),
    'market-crest':(-18.06,(18.06-14.2)/3,-8.85,math.pi),
    'market-up':(-18.7,1.5,-8.9,-math.pi/2),
    'landing':(-20.15,1.6,-8.90,-math.pi/2),
    'east':(-15.48,1.6,-16.4,math.atan2(-.82,5.59)),
}
SAVE=('quay-rise','quay-in','market-rise','market-turn','market-centre','market-bend','bench','step-back')
SCENE="""async ([loft,art])=>{
    const s=view.scene, loftMesh=s.meshes.find(m=>m.id===loft);
    const sha=async obj=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',
       new TextEncoder().encode(JSON.stringify(obj))))).map(x=>x.toString(16).padStart(2,'0')).join('');
    const patch=loftMesh.faces.findIndex(f=>f.material==='loft-tab');
    if(patch<0)throw Error('missing patch');
    const old=loftMesh.faces.slice(patch,patch+29).map(f=>[f.material,...f.indices.map(i=>loftMesh.vertices[i])]);
    return {original:await sha([s.meshes.filter(m=>m.id!==art),s.instances.filter(m=>m.mesh!==art)]),
            stitch:old, added:s.meshes.find(m=>m.id===art)??null, transform:s.instances.filter(m=>m.mesh===art)};
}"""
FRAME="""({camera,actors,timeMs,soft})=>{
  const gpu=view.depot;
  try{
    if(soft)view.depot=null;
    view.movement.reset();view.exploreMagnified=false;
    gpu.lastView=null;gpu.stillReady=false;
    view.render(camera,actors,camera.yaw,timeMs,false);
    if(gpu.gl.getError()||soft&&!view.software)throw Error('renderer');
    return view.canvas.toDataURL().split(',')[1];
  }finally{view.depot=gpu}
}"""
VERIFY="""poses=>poses.map(([x,y,z])=>{
    const h=view.layout.walkSurfaces.filter(s=>Math.abs(x-s.x)<=s.width/2+1e-8&&Math.abs(z-s.z)<=s.depth/2+1e-8)
    .map(s=>s.startY+(s.endY-s.startY)*(.5+(s.axis==='x'?(x-s.x)/s.width:(z-s.z)/s.depth)));
    return Math.abs(Math.max(...h,0)-y)<.0001&&
      !view.layout.blocks.some(b=>Math.abs(x-b.x)<.45+b.w/2-1e-6&&Math.abs(z-b.z)<.45+b.d/2-1e-6);
})"""


def player(who,p,low=False):
    x,y,z,yaw=p
    return dict(id=who,team='cyan' if who=='c1' else 'amber',x=x,y=y,z=z,yaw=yaw,grounded=True,
                crouching=low,isMoving=False,modelId='fitter',model='fitter',activeSlot=19,
                activeSkinId='m4a4-base',pulseSequence=0,wallContactSequence=0,spawnSequence=1)


def poses(page):
    output={}
    for route,watch,start,end in [('quay','quay-in',(-19.9,-12.4),(-15.5,-12.4)),
                                   ('market','market-door',(-19.9,-15.2),(-15.5,-15.2)),
                                   ('uphill','quay-in',(-19,-23.90),(-19,-19.50)),
                                   ('gallery','landing',(-14.3,-8.9),(-18.70,-8.9))]:
        for stance in ('SS','SC','CS','CC'):
            fixed=player('c1',STOPS[watch],stance[0]=='C')
            trail=[]
            for i in range(89):
                x,z=[a+(b-a)*i/88 for a,b in zip(start,end)]
                y=1.6
                if route=='uphill': y=(z+24)*1.6/6
                if route=='gallery': y=(-14.2-x)/3
                yaw=math.atan2(end[0]-start[0],end[1]-start[1])
                rider=player('a1',(x,y,z,yaw),stance[1]=='C')
                trail.append(dict(tick=i,actor={**rider,'isMoving':True}))
            gait=page.evaluate(GAIT,trail)
            for i in range(0,89,4):
                for reverse in [False,True]:
                    cam,rival=(trail[i]['actor'],fixed) if reverse else (fixed,gait[i])
                    yaw=math.atan2(rival['x']-cam['x'],rival['z']-cam['z'])
                    name=f"{route}-{stance}-{cam['id']}-{i}"
                    output[name]=query({**cam,'yaw':yaw},rival,i)
    return output


def keep(key):
    return ((key.endswith('-S') and key[:-2] in SAVE) or '-SS-' in key or
            key in ('quay-t80','market-t90','quay-t220','market-t240'))


def capture(phase,url):
    folder=HERE/phase
    folder.mkdir(parents=True,exist_ok=True)
    raw=SCRATCH/phase
    raw.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p=browser.new_page(viewport=dict(width=360,height=204))
        p.goto(url+'/health')
        revision=p.evaluate(OPEN.replace('gyumri',WORLD))
        p.evaluate("""async()=>{await Promise.all(Object.values(view.scene.materials)
          .map(m=>m.surface?.tileUrl).filter(Boolean).map(async url=>{
           const img=new Image();img.src=url;await img.decode()}));
          await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))) }""")
        doc=dict(revision=revision,chrome=browser.version,geometry=p.evaluate(SCENE,[CLOTH,NEW]),modes={})
        old=doc['geometry']['stitch']
        assert all(t[0]=='loft-tab' for t in old[:9]) and all(t[0]=='loft-light' for t in old[9:])
        test=poses(p)
        doc['poses']=sha256(encode(test)).hexdigest()
        spots={**STOPS,**{k:[q['camera'][c] for c in ('x','y','z')] for k,q in test.items()}}
        blocked=[k for k,ok in zip(spots,p.evaluate(VERIFY,list(spots.values()))) if not ok]
        assert not blocked,blocked[:12]
        print(phase,revision,'new artwork',bool(doc['geometry']['added']),flush=True)
        walks=load(HERE/'approach.json')
        frames={key+'-'+s:dict(camera=player('c1',pose,s=='C'),actors=[],timeMs=4500)
                for key,pose in STOPS.items() for s in 'SC'}
        for k,(t,*point) in walks.items():
            frames[k]=dict(camera=player('c1',point),actors=[],timeMs=4500+1000*t/60)
        for k in ('quay-SS-c1-64','market-SS-c1-48','quay-CC-a1-52','gallery-SS-c1-32','uphill-SS-a1-64'):
            frames[k]=test[k]
        for mode in MODES:
            soft=mode=='canvas'
            prepare(p,'360-off' if soft else mode)
            rows={}
            if mode!='360-on':
                for key,q in frames.items():
                    im=p.evaluate(FRAME,dict(**q,soft=soft))
                    image=Image.open(io.BytesIO(base64.b64decode(im))).convert('RGB')
                    assert image.size==SCREEN
                    rows[key]=sha256(image.tobytes()).hexdigest()
                    image.save(raw/(mode+'-'+key+'.png'))
                    if keep(key):
                        image.save(folder/(mode+'-'+key+'.webp'),lossless=True,method=1)
            if soft:
                p.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",
                           SOFTWARE.replace('640','360').replace('h!==360','h!==204'))
            masks=distinct(p,test)
            doc['modes'][mode]=dict(masks=masks,images=rows)
            store(folder/'readings.json.gz',doc)
            print(mode,len(masks),sum(m['body']>0 for m in masks.values()),flush=True)



def extra(phase,url):
    folder=HERE/phase
    states=read(folder/'readings.json.gz')
    cases={}
    shots=load(HERE/'starts.json')
    for site,(a,b) in shots.items():
        for obs,(src,dst) in enumerate(((a,b),(b,a))):
            for st in ('SS','SC','CS','CC'):
                yaw=math.atan2(dst[0]-src[0],dst[2]-src[2])
                eye=player('c1' if not obs else 'a1',(*src,yaw),st[0]=='C')
                other=player('a1' if not obs else 'c1',(*dst,yaw+math.pi),st[1]=='C')
                cases[f'{site}-{obs}-{st}']=query(eye,other,0)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=360,height=204))
        page.goto(url+'/health')
        assert page.evaluate(OPEN.replace('gyumri',WORLD))==states['revision']
        assert all(page.evaluate(VERIFY,[xyz for pts in shots.values() for xyz in pts]))
        for mode in MODES:
            soft=mode=='canvas'
            prepare(page,'360-off' if soft else mode)
            captures={}
            if mode!='360-on':
                for key,q in cases.items():
                    if not key.endswith('SS'): continue
                    raw=page.evaluate(FRAME,dict(**q,soft=soft))
                    image=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB')
                    captures[key]=sha256(image.tobytes()).hexdigest()
                    image.save(folder/(mode+'-'+key+'.webp'),lossless=True,method=1)
            if soft:
                page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",
                              SOFTWARE.replace('640','360').replace('h!==360','h!==204'))
            readings=distinct(page,cases)
            states['modes'][mode]['windows']=readings
            states['modes'][mode]['windowRgb']=captures
            print(mode,'windows',{k:v['body'] for k,v in readings.items() if k.endswith('SS')})
    store(folder/'readings.json.gz',states)


def fit(mesh,stitches):
    # For each piece require one supporting triangle with all vertices in it.
    triangles=[(a,b,c) for _,p,q,r,s in stitches[:9] for a,b,c in [(p,q,r),(p,r,s)]]
    def side(a,b,p):
        return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
    def inside(vertices,a,b,c):
        area=side(a,b,c)
        gaps=[]
        for v in vertices:
            u,w=side(c,a,v)/area,side(a,b,v)/area
            if min(u,w,1-u-w)<-1e-9:
                return None
            gaps.append(1000*((1-u-w)*a[2]+u*b[2]+w*c[2]-v[2]))
        return gaps
    def cross(first,second):
        for polygon in (first,second):
            for a,b in zip(polygon,polygon[1:]+polygon[:1]):
                p=[side(a,b,v) for v in first]
                q=[side(a,b,v) for v in second]
                if max(p)<=min(q)+1e-12 or max(q)<=min(p)+1e-12:return False
        return True
    lifts=[]
    overlaps=[]
    for j,f in enumerate(mesh['faces'][:mesh['groups']['patch']]):
        verts=[mesh['vertices'][i] for i in f['indices']]
        gap=next((g for t in triangles if (g:=inside(verts,*t))),None)
        assert gap and min(gap)>0 and max(gap)-min(gap)<.00001,j
        lifts.append(round(min(gap),5))
        for i,line in enumerate(stitches[9:]):
            if cross(verts,line[1:]):overlaps.append([j,i])
    return dict(depthMm=lifts,perimeterOverlaps=overlaps)


def verify_routes():
    routes=HERE.parent/'routes'
    walk=read(routes/'local.json.gz')['walk']
    for name,sample in load(HERE/'approach.json').items():
        tag,t=name.split('-t')
        track=next(r for r in walk if r['team']=='cyan' and not r['crouch'] and r['from']==tag)
        assert track['samples'][int(t)]==sample
    starts=load(HERE/'starts.json')
    cases={}
    for row in read(routes/'rays.json.gz')['rays']:
        name=row['name']
        if name not in starts: continue
        rev=int(row['reverse'])
        x,y,z=starts[name][rev]
        assert math.dist([x,y+(.83 if row['low'] else 1.21),z],row['start'])<1e-9
        assert row['roomTest'] and row['recipient'] is None and not row['visible']
        assert row['faces']==[71 if name=='quay-rail' else 64]
        stance=''.join('C' if row[k] else 'S' for k in ('low','otherLow'))
        cases[f'{name}-{rev}-{stance}']=dict(block=row['faces'][0],height=row['impactY'])
    assert len(cases)==16
    return cases


def compare(archived=False):
    old,new=[read(HERE/k/'readings.json.gz') for k in ('before','after')]
    builds=load(HERE.parent/'routes/comparison.json')['builds']
    assert old['revision']==builds['Northreed']['revision']
    assert new['revision']==builds['Sailcloth']['revision']
    assert old['revision']!=new['revision'] and old['poses']==new['poses']
    a,b=old['geometry'],new['geometry']
    assert a['original']==b['original'] and a['stitch']==b['stitch']
    assert not a['added']
    assert b['transform']==[dict(mesh=NEW,rotationY=0,scale=[1,1,1],position=[0,0,0])]
    art=b['added']
    cases=verify_routes()
    saved=load(HERE/'comparison.json') if archived else None
    report=dict(before=old['revision'],after=new['revision'],groups=art['groups'],
                triangles=sum(len(f['indices'])-2 for f in art['faces']),stops=STOPS,
                fit=fit(art,a['stitch']),controls={},photos={},shots=cases)
    assert not report['fit']['perimeterOverlaps']
    for mode in MODES:
        prior,current=[v['modes'][mode] for v in (old,new)]
        for setname in ('masks','windows'):
            left,right=prior[setname],current[setname]
            assert left.keys()==right.keys()
            changes=[k for k in left if left[k]['bodyHash']!=right[k]['bodyHash']]
            report['controls'].setdefault(mode,{})[setname]=dict(total=len(left),changed=changes,
                 visible=sum(r['body']>0 for r in right.values()),minimum=min(r['body'] for r in right.values()))
            assert not changes,(mode,setname,changes[:3])
            diff=[(v['onBody']-left[k]['onBody'],k) for k,v in right.items()]
            report['controls'][mode][setname].update(changedRGB=sum(bool(v) for v,k in diff),
                smallerRGB=sum(v<0 for v,k in diff),worstRGB=min(diff))
            if setname=='windows':
                assert cases.keys()==right.keys()
                for k,v in right.items(): cases[k][mode]=v['body']
            else:
                assert len(right)==736 and all(v['onBody']>0 for v in right.values())
        assert prior['images'].keys()==current['images'].keys()
        for key in prior['windowRgb']:
            for phase,table in [('before',prior),('after',current)]:
                pixels=Image.open(HERE/phase/(mode+'-'+key+'.webp')).convert('RGB')
                assert sha256(pixels.tobytes()).hexdigest()==table['windowRgb'][key]
        for key in prior['images']:
            pair=[]
            for phase,table in (('before',prior),('after',current)):
                path=mode+'-'+key
                photo=HERE/phase/(path+'.webp')
                assert photo.exists()==keep(key)
                if archived and not photo.exists(): continue
                frame=Image.open(photo if archived else SCRATCH/phase/(path+'.png')).convert('RGB')
                assert sha256(frame.tobytes()).hexdigest()==table['images'][key]
                if photo.exists():
                    assert Image.open(photo).convert('RGB').tobytes()==frame.tobytes()
                pair.append(frame)
            if archived and not pair:
                report['photos'].setdefault(mode,{})[key]=saved['photos'][mode][key]
                continue
            diff=ImageChops.difference(*pair)
            d=ImageChops.lighter(diff.getchannel(0),ImageChops.lighter(*diff.split()[1:]))
            hist=d.histogram()
            report['photos'].setdefault(mode,{})[key]=dict(pixels=sum(hist[1:]),strong=sum(hist[17:]),bbox=d.getbbox())
            if key in ('quay-t80','market-t90','market-centre-S','bench-S','step-back-S'):
                assert sum(hist[17:])>0
    if archived:
        assert encode(saved)==encode(report)
    else:
        write(HERE/'comparison.json',report)
    print(report['controls'],report['fit'],report['groups'],report['triangles'])


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('phase',choices=['before','after','compare','verify'])
    cli.add_argument('--url')
    args=cli.parse_args()
    if args.phase in ('compare','verify'): compare(args.phase=='verify')
    else:
        address=args.url or 'http://127.0.0.1:'+('5081' if args.phase=='before' else '7240')
        capture(args.phase,address)
        extra(args.phase,address)
