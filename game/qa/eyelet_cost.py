"""Eyelet. Interleave two independent Runout controls with the published print candidate."""
from collections import Counter
from itertools import permutations
from pathlib import Path
from statistics import median
import argparse
import gzip
import hashlib
import json
import math
import time

HERE = Path(__file__).resolve().parents[1]/'verification/arda-worlds/eyelet/cost'
NAMES = ('boat','quay','door','bench','market','landing','boat')
ARMS = ('A','B','C')
PERMUTATIONS = tuple(permutations(ARMS))
PRINT = 'quay-sailmakers'


def check(condition,description):
    if not condition:
        raise ValueError(description)


def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def shape(snapshot):
    marks = snapshot['print']
    faces = marks['faces'][marks['groups']['bench']:marks['groups']['market']]
    def area(f):
        p = [marks['vertices'][k] for k in f['indices']]
        return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1])))/2
    # Each back layer spans a substantial piece of the print. Small stitches
    # and illustrations are outside the three selected depths or widths.
    under = []
    for face in faces:
        vertices = [marks['vertices'][i] for i in face['indices']]
        x = [p[0] for p in vertices]
        z = [p[2] for p in vertices]
        if max(z)<=-9.986+2*.00065+1e-8 and max(x)-min(x)>.055:
            under.append(face)
    return dict(mesh=snapshot['found'][PRINT],faces=len(marks['faces']),marketFaces=len(faces),
                otherMeshes=digest({k:v for k,v in snapshot['found'].items() if k!=PRINT}),
                marketAreaM2=round(sum(map(area,faces)),7),backAreaM2=round(sum(map(area,under)),7),
                backFaces=len(under))


def sequence(pilot,reverse):
    names = ['boat'] if pilot else list(NAMES)
    return names[::-1] if reverse else names


def schedule(pilot,reverse):
    for pos,name in enumerate(sequence(pilot,reverse)):
        for group in range(6):
            for block in range(4):
                order = PERMUTATIONS[(pos+group+block)%6]
                yield dict(view=name,slot=pos,tier=(1,.5,0)[group//2],zoom=1+group%2,
                           reverse=reverse,first=6*block,order=list(order[::-1] if reverse else order))


def run_browser(browser,urls,reverse,pilot):
    from sailcloth_cost import WORLD, VANTAGES, TIME, OPEN, LOAD
    from sailcloth_views import AUDIT
    setup = LOAD.replace('view.art.skyline','view.art?.skyline').replace(
        '640px;height:360px','800px;height:450px')
    poses = {k:VANTAGES[k] for k in sequence(pilot,reverse)}
    pages,info,rows,errors = {},{},[],[]
    for arm in (ARMS[::-1] if reverse else ARMS):
        page = pages[arm] = browser.new_page()
        page.on('pageerror',lambda exc:errors.append(str(exc)))
        page.goto(urls[arm].rstrip('/')+'/health')
        page.evaluate(OPEN)
        rev = page.evaluate(setup,WORLD)
        audit = page.evaluate(AUDIT)
        engine = page.evaluate("""()=>{
          const gl=view.depot.gl, ext=gl.getExtension('WEBGL_debug_renderer_info');
          const renderer=ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'';
          return {version:gl.getParameter(gl.VERSION),multiDraw:!!view.depot.multiDraw,
            backend:/SwiftShader/.test(renderer)?'SwiftShader':/Direct3D11/.test(renderer)?'Direct3D11':
                    /Vulkan/.test(renderer)?'Vulkan':'other'};
        }""")
        info[arm] = dict(revision=rev,geometry=shape(audit),renderer=engine)
        check(page.evaluate("""poses=>poses.every(p=>
            Math.abs((view.floorAt.heightAt.supportAt(p.x,p.z)??0)-p.y)<.0001 &&
            !view.layout.blocks.some(b=>Math.abs(p.x-b.x)<.45+b.w/2 &&
            Math.abs(p.z-b.z)<.45+b.d/2 && b.h>p.y))""",list(poses.values())), 'camera placement')
    check(info['A']==info['B'],'control builds differ')
    check(info['A']['geometry']['otherMeshes']==info['C']['geometry']['otherMeshes'], 'another mesh changed')
    check(info['A']['revision']!=info['C']['revision'], 'same release')
    for row in schedule(pilot,reverse):
        args = dict(pose=poses[row['view']],zoom=row['zoom'],tier=row['tier'],swing=False)
        if row['first']==0:
            for page in pages.values():
                page.evaluate(TIME,dict(args,first=-4,count=4))
        for arm in row['order']:
            row[arm] = pages[arm].evaluate(TIME,dict(args,first=row['first'],count=6))
        rows.append(row)
        if len(rows)%24==0:
            print('order',reverse,'pose',row['view'],'blocks',len(rows),flush=True)
    check(not errors,str(errors))
    return dict(browser=browser.version,arms=info,poses=poses),rows


def capture(before,after,pilot):
    from playwright.sync_api import sync_playwright
    start = time.perf_counter()
    samples = []
    with sync_playwright() as pw:
        for reverse in (False,True):
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                info,rows = run_browser(browser,dict(A=before,B=before,C=after),reverse,pilot)
                if samples:
                    check(info==original,'second process changed')
                else:
                    original = info
                samples.extend(rows)
    return dict(**info,samples=samples,pilot=pilot,size=[800,450],seconds=round(time.perf_counter()-start,2))


def times(series):
    values = sorted(series)
    return dict(n=len(values),median=round(median(values),4),p95=values[math.ceil(.95*len(values))-1])


def block(row,key):
    return median(frame[1] for frame in row[key]['out'])


def stats(rows):
    arms = {}
    for key in ARMS:
        samples = [v for r in rows for v in r[key]['out']]
        arms[key] = dict(finish=times(v[1] for v in samples),submit=times(v[0] for v in samples),
                         idle=times(r[key]['idle'] for r in rows))
    deltas = {}
    for a,b in [('A','B'),('A','C'),('B','C')]:
        diff = [block(r,b)-block(r,a) for r in rows]
        deltas[b+'-'+a] = round(median(diff),4)
    shift = [block(r,'C')-(block(r,'A')+block(r,'B'))/2 for r in rows]
    return dict(blocks=len(rows),arms=arms,pairedMs=deltas,vsControlMeanMs=round(median(shift),4),
                faster=sum(s< -1e-9 for s in shift),slower=sum(s>1e-9 for s in shift))


def summarize(data):
    rows = data['samples']
    pilot = data['pilot']
    expected = [q for rev in (False,True) for q in schedule(pilot,rev)]
    check(data['size']==[800,450] and set(data['poses'])=={r['view']for r in expected},'positions')
    info = data['arms']
    check(info['A']==info['B'] and info['A']['revision']!=info['C']['revision'], 'control')
    check(len({i['geometry']['otherMeshes'] for i in info.values()})==1, 'unrelated mesh change')
    check(info['A']['renderer']==info['C']['renderer'], 'backend')
    for row,meta in zip(rows,expected,strict=True):
        check({k:v for k,v in row.items() if k not in ARMS}==meta, 'frame order')
        for arm in ARMS:
            q = row[arm]
            check(q['idle']>=0 and len(q['out'])==6 and all(0<=a<=b and math.isfinite(b)
                          for a,b in q['out']), 'draw time')
    details = {}
    for name in data['poses']:
        group = [r for r in rows if r['view']==name]
        counts = Counter(tuple(r['order'])for r in group)
        check(len(counts)==6 and len(set(counts.values()))==1,'unbalanced order')
        details[name] = dict(total=stats(group),orders=[stats([r for r in group if r['reverse']==rev])
                                                        for rev in (False,True)])
    boat = [r for r in rows if r['view']=='boat']
    lead = [stats([r for r in boat if r['order'].index('C')==n]) for n in range(3)]
    zoom = [stats([r for r in boat if r['zoom']==n]) for n in (1,2)]
    tier = [stats([r for r in boat if r['tier']==n]) for n in (1,.5,0)]
    balanced = [r for r in rows if r['slot']!=6]
    check(all(sum(r['view']==k for r in balanced)==48 for k in details),'six-view balance')
    return dict(sha256=digest(data),arms=info,browser=data['browser'],seconds=data['seconds'],
                positions=data['poses'],allDraws=stats(rows),standard=stats(balanced),
                boat=details['boat']['total'],boatCandidateSlot=lead,boatZoom=zoom,boatDetail=tier,
                boatPasses=[stats([r for r in boat if r['slot']==k])for k in ((0,)if pilot else (0,6))],
                views=details)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before',nargs='?')
    parser.add_argument('after',nargs='?')
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('--verify',action='store_true')
    parser.add_argument('--out',type=Path,default=HERE)
    options = parser.parse_args()
    dest = options.out
    if options.verify:
        data = json.loads(gzip.decompress((dest/'draws.json.gz').read_bytes()))
        report = summarize(data)
        check(report==json.loads((dest/'comparison.json').read_bytes()),'changed timings')
    else:
        check(options.before and options.after, 'two loopback publications needed')
        data = capture(options.before,options.after,options.pilot)
        dest.mkdir(parents=True,exist_ok=True)
        (dest/'draws.json.gz').write_bytes(gzip.compress(
            json.dumps(data,separators=(',',':')).encode(),compresslevel=6,mtime=0))
        report = summarize(data)
        (dest/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['boat'],flush=True)


if __name__=='__main__':
    main()
