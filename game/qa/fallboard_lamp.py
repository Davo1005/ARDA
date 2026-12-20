"""Isolate the Cerulean Lift return strip on one Fallboard publication."""
import argparse
import base64
from collections import Counter
import gzip
from hashlib import sha256
import io
import json
import math
from pathlib import Path
from statistics import median
import struct
import time

from eyelet_cost import ARMS, PERMUTATIONS, block, check, digest, stats

ARCH=Path(__file__).resolve().parents[1]/'verification/arda-worlds'
OUT=ARCH/'fallboard/lamp'
NAMES=('return','northbound','westbound')
STRIP=b'box(frame,blue,x,1.21,z+.21,.408,.008,.006);'
FRAME='fanlight-frame'
MODES=('webgl','canvas')
BACKEND="""()=>{
    const gl=view.depot.gl, ext=gl.getExtension('WEBGL_debug_renderer_info');
    const name=ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'';
    return {version:gl.getParameter(gl.VERSION),multiDraw:!!view.depot.multiDraw,
        backend:/SwiftShader/.test(name)?'SwiftShader':/Direct3D11/.test(name)?'Direct3D11':
                /Vulkan/.test(name)?'Vulkan':'other'};
}"""
PLACED="""poses=>poses.every(p=>
    Math.abs((view.floorAt.heightAt.supportAt(p.x,p.z)??0)-p.y)<.0001 &&
    !view.layout.blocks.some(b=>Math.abs(p.x-b.x)<.45+b.w/2 &&
    Math.abs(p.z-b.z)<.45+b.d/2 && b.h>p.y))"""


def zipped(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def save(path,record):
    path.parent.mkdir(parents=True,exist_ok=True)
    data=json.dumps(record,separators=(',',':')).encode()
    path.write_bytes(gzip.compress(data,mtime=0))


def open_arm(browser,url,arm,size,errors):
    from bluewire_views import LOAD, OPEN, WORLD, SHAPES
    w,h=size
    page=browser.new_page(viewport=dict(width=w,height=h),service_workers='block')
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    sources=[]
    def module(route):
        original=route.fetch().body()
        check(original.count(STRIP)==1,'expected one northern strip declaration')
        body=original.replace(STRIP,b'') if arm=='C' else original
        sources.append(dict(original=sha256(original).hexdigest(),loaded=sha256(body).hexdigest()))
        route.fulfill(status=200,content_type='text/javascript',body=body)
    page.route('**/assets/worlds/lisbon/fanlight.js*',module)
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    setup=LOAD.replace('view.art.skyline','view.art?.skyline').replace(
        '640px;height:360px',f'{w}px;height:{h}px')
    revision=page.evaluate(setup,WORLD)
    check(len(sources)==1,'expected the controlled fanlight module once')
    audit=page.evaluate(SHAPES)
    mesh=page.evaluate("""()=>{const m=view.scene.meshes.find(m=>m.id==='fanlight-frame');
                              return {vertices:m.vertices,faces:m.faces}}""")
    triangles,raw=audit['found'].pop(FRAME)
    meta=dict(revision=revision,renderer=page.evaluate(BACKEND),module=sources[0],
              mesh=raw,geometry=digest(mesh),others=digest(audit['found']),otherCount=len(audit['found']),
              bounds=audit['bounds'],triangles=triangles,faces=audit['faces'])
    return page,meta,mesh


def verify_arms(arms):
    a,b,c=(arms[k] for k in ARMS)
    check(a==b,'controls differ')
    for k in ('revision','renderer','bounds','others','otherCount'):
        check(a[k]==c[k],k)
    check(a['module']['original']==a['module']['loaded']==c['module']['original']!=c['module']['loaded'],
          'unexpected module override')
    check((a['triangles'],a['faces'],c['triangles'],c['faces'])==(592,304,580,298),'triangle budget')
    check(a['mesh']!=c['mesh'] and a['geometry']!=c['geometry'],'identical frames')


def schedule(reverse):
    for i,name in enumerate(NAMES[::-1] if reverse else NAMES):
        for group in range(6):
            for k in range(6):
                order=PERMUTATIONS[(i+group+k)%6]
                yield dict(view=name,tier=(1,.5,0)[group//2],zoom=1+group%2,first=k*6,
                           order=list(order[::-1] if reverse else order),reverse=reverse)


def timing(browser,url,reverse):
    from northreed_cost import TIME, VANTAGES
    poses={key:VANTAGES[key] for key in NAMES}
    pages,arms,meshes,errors={},{},{},[]
    for arm in (ARMS[::-1] if reverse else ARMS):
        page,meta,mesh=open_arm(browser,url,arm,(800,450),errors)
        check(page.evaluate(PLACED,list(poses.values())),'invalid camera')
        pages[arm]=page
        arms[arm]=meta
        meshes[arm]=mesh
    verify_arms(arms)
    check(meshes['A']==meshes.pop('B'),'control mesh differs')
    rows=[]
    for row in schedule(reverse):
        args=dict(pose=poses[row['view']],zoom=row['zoom'],tier=row['tier'],swing=False)
        if row['first']==0:
            for page in pages.values():
                page.evaluate(TIME,dict(args,first=-4,count=4))
        for arm in row['order']:
            row[arm]=pages[arm].evaluate(TIME,dict(args,first=row['first'],count=6))
        rows.append(row)
        if len(rows)%36==0:
            print('reverse',reverse,row['view'],len(rows),'blocks',flush=True)
    check(not errors,str(errors))
    return dict(browser=browser.version,arms=arms,poses=poses,meshes=meshes,size=[800,450]),rows


def run(url,out):
    from playwright.sync_api import sync_playwright
    start=time.perf_counter()
    samples=[]
    with sync_playwright() as pw:
        for reverse in (False,True):
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                info,rows=timing(browser,url,reverse)
            if samples:
                check(info==original,'second process differs')
            else:
                original=info
            samples.extend(rows)
    data=dict(**info,samples=samples,seconds=round(time.perf_counter()-start,2))
    save(out/'draws.json.gz',data)
    print('timing',data['seconds'],'s',stats(samples),flush=True)


WITNESS=(6,30)


def motion(url,out):
    from northreed_return import pose, measure, DRAW
    from playwright.sync_api import sync_playwright
    from PIL import Image
    info=zipped(out/'draws.json.gz')
    frames=[pose(t) for t in range(61)]
    size=(360,204)
    errors=[]
    ledger=dict(size=size,poses=frames,arms={},modes={},witnesses={})
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        check(browser.version==info['browser'],'browser changed')
        pages={}
        for arm in ARMS:
            page,meta,mesh=open_arm(browser,url,arm,size,errors)
            check(meta==info['arms'][arm] and mesh==info['meshes']['A' if arm=='B' else arm],
                  'motion arm differs from timing')
            pages[arm]=page
            ledger['arms'][arm]=meta
        for mode in MODES:
            rows=ledger['modes'][mode]=[]
            for t,p in enumerate(frames):
                sample={}
                for arm,page in pages.items():
                    data=page.evaluate(DRAW,dict(p=p,mode=mode))
                    image=Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB')
                    check(image.size==size,'motion resolution')
                    sample[arm]=image
                    if t in WITNESS and arm!='B':
                        path=out/f'{mode}-{t}-{arm}.webp'
                        image.save(path,lossless=True,method=1)
                        check(Image.open(path).convert('RGB').tobytes()==image.tobytes(),'image encoding')
                        ledger['witnesses'][path.name]=sha256(path.read_bytes()).hexdigest()
                check(sample['A'].tobytes()==sample['B'].tobytes(),'duplicate controls disagree')
                hashes={arm:sha256(img.tobytes()).hexdigest() for arm,img in sample.items()}
                rows.append(dict(hashes=hashes,delta=measure(sample['C'],sample['A'])))
            print(mode,min(row['delta']['strong'] for row in rows),'minimum strong',flush=True)
    check(not errors,str(errors))
    save(out/'motion.json.gz',ledger)


def geometry(data):
    def pairs(mesh):
        return [(f['material'],[mesh['vertices'][i] for i in f['indices']]) for f in mesh['faces']]
    a,c=(data['meshes'][arm] for arm in ('A','C'))
    for arm,mesh in (('A',a),('C',c)):
        info=data['arms'][arm]
        check(digest(mesh)==info['geometry'],'archived mesh')
        check(len(mesh['faces'])==info['faces'],'face count')
        check(sum(len(f['indices'])-2 for f in mesh['faces'])==info['triangles'],'triangle count')
    present,absent=pairs(a),pairs(c)
    check(present[:286]+present[292:]==absent,'another face changed')
    north=present[286:292]
    check(all(k=='hoistGlaze' and len(quad)==4 for k,quad in north),'enamel quads')
    vertices=set(tuple(p) for _,quad in north for p in quad)
    box=[[min(values),max(values)] for values in zip(*vertices)]
    check(len(vertices)==8 and all(all(x in span for x,span in zip(v,box)) for v in vertices),'strip bounds')
    for i in range(3):
        for x in box[i]:
            check(sum(all(v[i]==x for v in q) for _,q in north)==1,'strip closing faces')
    packed=[[struct.unpack('<f',struct.pack('<f',x))[0] for x in span] for span in box]
    return box,packed


def entry(p,q,box):
    lo,hi=0.,1.
    for start,end,(a,b) in zip(p,q,box):
        if start==end:
            if not a<=start<=b:
                return None
        else:
            left,right=sorted(((a-start)/(end-start),(b-start)/(end-start)))
            lo=max(lo,left)
            hi=min(hi,right)
            if lo>hi:
                return None
    return [start+(end-start)*lo for start,end in zip(p,q)]


def sub(a,b):
    return a[0]-b[0],a[1]-b[1],a[2]-b[2]


def cross(a,b):
    return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]


def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def triangles(mesh):
    for i,f in enumerate(mesh['faces']):
        a,*rest=(mesh['vertices'][k] for k in f['indices'])
        for b,c in zip(rest,rest[1:]):
            yield i,a,sub(b,a),sub(c,a)


def intersects(p,q,draw):
    # Two-sided segment/triangle test on the render mesh.
    d=sub(q,p)
    hits=set()
    for face,a,u,v in draw:
        n=cross(d,v)
        det=dot(u,n)
        if abs(det)<1e-12:
            continue
        tv=sub(p,a)
        s=dot(tv,n)/det
        if not 0<=s<=1:
            continue
        m=cross(tv,u)
        t=dot(d,m)/det
        if 0<=t<=1-s and 0<=dot(v,m)/det<=1:
            hits.add(face)
    return hits


def contacts(boxes,meshes):
    ref=ARCH/'northreed/routes'
    previous=zipped(ref/'precision.json.gz')['after']
    report=json.loads((ref/'comparison.json').read_bytes())['frame']
    expected={(k,t) for k,ranges in report['newlyMarked'].items() for a,b in ranges for t in range(a,b+1)}
    paths=zipped(ARCH/'wickglass/native/after-cerulean-tracks.json.gz')['paths']
    tracks={r['name']:r['samples'] for r in paths}
    records={(r['label'],r['t']):r for r in previous['rows'] if r['name']=='north'}
    check(len(expected)==82 and len(records)==166 and expected<=records.keys(),'reference contacts')
    check(list(boxes)==previous['bands']['north'],'strip moved')
    ledgers=[list(triangles(meshes[key])) for key in ('A','C')]
    repeat={}
    count=0
    minimum=dict(source=math.inf,packed=math.inf)
    segments=zipped(ARCH/'filigree/routes/lines.json.gz')['contacts78']
    check(len(segments)==2376,'contact set size')
    for label,t,*_ in segments:
        ids,assignment=label.split()
        ends=[]
        for who,mark in zip(ids.split('/'),assignment):
            path=tracks[who.lower()+'-'+mark]
            _,x,y,z=path[min(t,len(path)-1)][:4]
            ends.append((x,y+1.21,z))
        key=label,t
        record=records.get(key)
        for name,box in zip(('source','packed'),boxes):
            for i in range(2):
                hit=entry(ends[i],ends[1-i],box)
                check(bool(hit)==bool(record),'changed intersection')
                if hit:
                    check(math.dist(hit,record[name][i]['at'])<1e-9,'changed contact point')
                    if key in expected:
                        margin=sorted(min(x-a,b-x)*1000 for x,(a,b) in zip(hit,box))[1]
                        minimum[name]=min(minimum[name],margin)
        if not record:
            continue
        count+=1
        if key not in expected:
            continue
        for i in range(2):
            hits,other=(intersects(ends[i],ends[1-i],draw) for draw in ledgers)
            check(bool(hits.intersection(range(286,292))),'northern frame absent')
            check({j if j<286 else j-6 for j in hits if j<286 or j>=292}==other,'other frame changed')
            if other:
                if i==0:
                    repeat.setdefault(label,[]).append(t)
                else:
                    check(t in repeat[label],'reverse overlap')
            elif i:
                check(t not in repeat.get(label,[]),'reverse overlap')
    check(count==len(records),'missing contact')
    check(repeat=={'C6/A8 '+m:[398,403,433] for m in ('AB','BA')},'south contacts')
    return dict(reference=report['newlyMarked'],segments=len(segments),stripCrossings=count,packedAndSource=True,
                minEntryMarginMm=minimum,shared=repeat,unique=len(expected)-sum(map(len,repeat.values())))


def result(rows):
    summary=stats(rows)
    summary['stripMs']=round(-summary['vsControlMeanMs'],4) or 0.0
    summary['medianAbsControlGapMs']=round(median(abs(block(r,'A')-block(r,'B')) for r in rows),4)
    return summary


def slices(rows):
    return dict(total=result(rows),orders=[result([r for r in rows if r['reverse']==v]) for v in (False,True)],
                detail=[result([r for r in rows if r['tier']==v]) for v in (1,.5,0)],
                zoom=[result([r for r in rows if r['zoom']==v]) for v in (1,2)],
                drawOrder=[result([r for r in rows if r['order'].index('C')==v]) for v in (0,1,2)])


def verify_motion(data,ledger,out):
    from PIL import Image, ImageChops
    check(data['arms']==ledger['arms'] and ledger['size']==[360,204],'motion controls')
    text=(ARCH/'northreed/return/frames.js').read_text(encoding='utf8')
    ref=json.loads(text.split(' = ',1)[1].rstrip(';\r\n'))
    check(ledger['poses']==ref['cameras'] and len(ledger['poses'])==61,'motion poses')
    summary={}
    files={}
    for mode in MODES:
        rows=ledger['modes'][mode]
        old=ref['modes'][mode]['samples']
        check(len(rows)==len(old)==61,'complete motion sequence')
        for i,row in enumerate(rows):
            a,b,c=(row['hashes'][k] for k in ARMS)
            check(a==b and (a!=c)==bool(row['delta']['pixels']),'motion hashes')
            if i in WITNESS:
                pictures=[]
                for arm in ('A','C'):
                    path=out/f'{mode}-{i}-{arm}.webp'
                    files[path.name]=sha256(path.read_bytes()).hexdigest()
                    image=Image.open(path).convert('RGB')
                    check(image.size==(360,204) and sha256(image.tobytes()).hexdigest()==row['hashes'][arm],
                          'retained frame')
                    pictures.append(image)
                red,green,blue=ImageChops.difference(*pictures).split()
                delta=ImageChops.lighter(red,ImageChops.lighter(green,blue))
                check(list(delta.getbbox())==row['delta']['box'] and
                      sum(delta.histogram()[17:])==row['delta']['strong'],'witness contrast')
        values=[r['delta']['strong'] for r in rows]
        check(min(values)>0,'strip disappears')
        summary[mode]=dict(poses=len(values),minimum=min(values),median=median(values),maximum=max(values),
                           minimumAt=[i for i,x in enumerate(values) if x==min(values)],
                           equalCounts=sum(r==s['strong'] for r,s in zip(values,old)),
                           equalReadings=sum(r['delta']==s for r,s in zip(rows,old)))
    check(files==ledger['witnesses'],'witnesses')
    return summary


def summarize(out):
    data=zipped(out/'draws.json.gz')
    ledger=zipped(out/'motion.json.gz')
    rows=data['samples']
    verify_arms(data['arms'])
    boxes=geometry(data)
    check(data['size']==[800,450] and set(data['poses'])==set(NAMES),'timed views')
    expected=[s for rev in (False,True) for s in schedule(rev)]
    for row,meta in zip(rows,expected,strict=True):
        check({k:v for k,v in row.items() if k not in ARMS}==meta,'frame order')
        for arm in ARMS:
            q=row[arm]
            check(q['idle']>=0 and len(q['out'])==6 and all(0<=a<=b and math.isfinite(b)
                  for a,b in q['out']),'draw times')
    counts=Counter((r['view'],r['tier'],r['zoom'],r['reverse'],tuple(r['order'])) for r in rows)
    check(len(counts)==216 and set(counts.values())=={1},'unbalanced order')
    return dict(browser=data['browser'],seconds=data['seconds'],arms=data['arms'],size=data['size'],
                poses=data['poses'],draws=digest(data),movement=digest(ledger),
                boxes=boxes,contacts=contacts(boxes,data['meshes']),visibility=verify_motion(data,ledger,out),
                all=slices(rows),views={k:slices([r for r in rows if r['view']==k]) for k in NAMES})


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('stage',choices=('time','motion','capture','compare','verify'))
    cli.add_argument('--url',default='http://127.0.0.1:7243')
    cli.add_argument('--out',type=Path,default=OUT)
    args=cli.parse_args()
    if args.stage in ('time','capture'):
        run(args.url,args.out)
    if args.stage in ('motion','capture'):
        motion(args.url,args.out)
    if args.stage in ('compare','capture','verify'):
        report=summarize(args.out)
        path=args.out/'comparison.json'
        if args.stage=='verify':
            check(json.loads(path.read_bytes())==json.loads(json.dumps(report)),'archive differs')
        else:
            path.write_bytes((json.dumps(report,indent=2)+'\n').encode())
        print('strip ms',report['all']['total']['stripMs'],report['visibility'],flush=True)


if __name__=='__main__':
    main()
