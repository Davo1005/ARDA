"""Daypost. Field case seams in a private copy of the arena."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import math
import shutil
import subprocess
import sys

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from sailframe_checks import serve
import crestmail_routes as crest
from crestmail_views import cameras, court
import quilltip_cost as cost
from stitchrail_routes import summary
from tiller_views import read, store, digest

OUT=crest.ROOT/'daypost/edges'
W=crest.WORK=crest.WORK.parent/'daypost-edges'
CASE=Path('wwwroot/assets/worlds/observatory/aperture.js')
SCRIPT=Path(__file__).with_suffix('.js')
PRIVATE=W/'private'
load=crest.prior.load
check=crest.gold
check.OUT=crest.OUT
PORT=7284


def prepare(pub):
    W.mkdir(exist_ok=True)
    # This copy alone has new JS and encodings. No shared deployment path.
    shutil.copytree(pub,PRIVATE,dirs_exist_ok=True)
    source=(pub/CASE).read_bytes()
    assert sha256(source).hexdigest()==load(crest.OUT/'comparison.json')['builds']['after']['aperture']
    tag=b'function fieldRadio(m){'
    assert source.count(tag)==1
    (PRIVATE/CASE).write_bytes(SCRIPT.read_bytes()+source.replace(tag,tag+b'\n  cornerSeams(m);'))
    subprocess.run(['node','-e',"""
const fs=require('node:fs'),z=require('node:zlib'),p=process.argv[1],b=fs.readFileSync(p);
fs.writeFileSync(p+'.br',z.brotliCompressSync(b));fs.writeFileSync(p+'.gz',z.gzipSync(b));""",
        PRIVATE/CASE],check=True)
    for stage,folder in zip(('before','after'),(pub,PRIVATE)):
        crest.native(stage,folder)
        crest.geometry(stage,folder)
        subprocess.run([sys.executable,'-B',crest.NAV.HERE/'run.py',stage,folder,W,'Daypost'+stage,
                        '--world','parallax'],check=True)
        scene=load(W/stage/'art.json')
        print(stage,'faces',scene['faces'],'points',scene['points'],'triangle count',scene['count'],
              'intersections',sum(bool(x)for x in scene['shot']),flush=True)


def masks():
    with serve(PRIVATE,W,PORT) as url:
        for part in crest.PARTS:
            crest.capture('after',url,part)


NAMES={'front':'front','rear':'rear','open':'east/4/c1/SS','closed':'east/-80/c1/SS',
       'fragment':'north/-180/c1/SS','edge':'north/-4/a2/CC'}
SNAP=court.SNAP.replace('({actor,zoom','({actors,actor,zoom').replace('view.render(actor,[],','view.render(actor,actors,')


def photos(pub):
    OUT.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for stage,folder in (('before',pub),('after',PRIVATE)):
            room=load(W/stage/'room.json')
            with serve(folder,W,PORT+1) as url:
                page=browser.new_page()
                page.goto(url+'/health')
                page.evaluate(court.OPEN)
                assert page.evaluate(court.LOAD_800,'observatory')==room['mapRevision']
                page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
                probes=crest.cases(page,room)
                for label,key in NAMES.items():
                    if label==key:
                        q=dict(camera=dict(cameras()[key],id='operator',crouching=False),actors=[])
                    else:
                        q=probes[key]
                    for mode in (('webgl',) if label==key else ('narrow','canvas')):
                        w,h=court.MODES[mode]
                        data=page.evaluate(SNAP,dict(actor=q['camera'],actors=q['actors'],zoom=1,mode=mode,w=w,h=h))
                        frame=Image.open(BytesIO(b64decode(data))).convert('RGB')
                        frame.save(OUT/f'{stage}-{mode}-{label}.webp',lossless=True,method=3)
                page.close()
    print('Captured the two faces and four pairs of occupied room poses.')


def photo_report():
    data={}
    for label,key in NAMES.items():
        for mode in (('webgl',) if label==key else ('narrow','canvas')):
            files={}
            frames=[]
            for stage in ('before','after'):
                path=OUT/f'{stage}-{mode}-{label}.webp'
                files[stage]=sha256(path.read_bytes()).hexdigest()
                with Image.open(path) as image:
                    assert image.size==court.MODES[mode]
                    frames.append(image.convert('RGB'))
            r,g,b=ImageChops.difference(*frames).split()
            hist=ImageChops.lighter(b,ImageChops.lighter(r,g)).histogram()
            assert sum(hist[32:])>0
            data[mode+'-'+label]=dict(probe=key,pixels=sum(hist[1:]),strong=sum(hist[32:]),**files)
    return data


def timing(pub):
    runs={}
    with serve(pub,W,PORT+1) as original,serve(PRIVATE,W,PORT) as study,sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            for mode in ('narrow','canvas'):
                w,h=cost.MODES[mode]
                source=cost.LOAD.replace('view.art.skyline','view.art?.skyline').replace(
                    '640px;height:360px',f'{w}px;height:{h}px')
                pages={}
                rows=[]
                for arm in cost.ORDERS[0 if mode=='canvas' else -1]:
                    page=pages[arm]=browser.new_page()
                    changed=arm=='after'
                    page.goto((study if changed else original)+'/health')
                    page.evaluate(cost.OPEN)
                    rev=page.evaluate(source,'observatory')
                    assert rev==load(W/('after' if changed else 'before')/'room.json')['mapRevision']
                    assert page.evaluate('view.scene.meshes.find(m=>m.id==="frontline-salvage").faces.length')==(670 if changed else 616)
                for camera in ('front','rear'):
                    for zoom in (1,2):
                        params=dict(width=w,height=h,canvas=mode=='canvas',pose=cameras()[camera],zoom=zoom,tier=1)
                        for page in pages.values():
                            page.evaluate(cost.RENDER,dict(params,first=-6))
                        for i in range(6):
                            order=cost.ORDERS[(i+zoom+int(camera=='rear'))%6]
                            row=dict(view=camera,order=order,zoom=zoom,first=i*6)
                            for arm in order:
                                row[arm]=pages[arm].evaluate(cost.RENDER,dict(params,first=row['first']))
                            rows.append(row)
                for page in pages.values():
                    page.close()
                runs[mode]=rows
                print(mode,cost.summarize(rows),flush=True)
    store(OUT/'timing.json.gz',runs)


def timings():
    results={}
    runs=read(OUT/'timing.json.gz')
    assert set(runs)=={'canvas','narrow'}
    for mode,rows in runs.items():
        assert len(rows)==24
        for name in ('front','rear'):
            for zoom in (1,2):
                batch=[r for r in rows if r['view']==name and r['zoom']==zoom]
                assert {tuple(r['order'])for r in batch}==set(cost.ORDERS)
                assert all(len(r[k]['out'])==6 for r in batch for k in r['order'])
        results[mode]=cost.summarize(rows)
    return results


# The 54 room shots are discrete. Sweep every 1 mm cell centre through
# opposite faces of this case to find thin untested openings.
SECTION="""const profiles={};
for(const [stance,y] of [['S',1.21],['C',.83]]){
  for(const axis of ['x','z']){
    const across=axis==='x',n=across?2100:950;
    const intervals=[];
    let left=-1;
    for(let i=0;i<n;i++){
      const offset=(i+.5-n/2)/1000;
      const pos=sign=>across?[b.x+offset,y,b.z+sign*2.2]:[b.x+sign*2.5,y,b.z+offset];
      const open=!cast(pos(-1),pos(1)).some(h=>h[0]===model.id);
      if(left<0 && open)left=i;
      if(left>=0 && (!open||i===n-1)){
        intervals.push([left-n/2,(open?i+1:i)-n/2]);
        left=-1;
      }
    }
    profiles[axis+stance]={cells:n,empty:intervals.reduce((s,[x,y])=>s+y-x,0),intervals};
  }
}
const oblique=[];
for(const y of [.83,1.21])for(let angle=10;angle<180;angle+=10){
  if(angle===90)continue;
  const radians=angle*Math.PI/180,s=Math.sin(radians),c=Math.cos(radians);
  const extent=Math.abs(c)*b.w/2+Math.abs(s)*b.d/2;
  let inside=0,unmarked=0,misses=0,deepest=0;
  for(let step=-Math.ceil(extent*1000)-2;step<Math.ceil(extent*1000)+2;step++){
    const u=(step+.5)/1000;
    const point=d=>[b.x+c*u+s*d,y,b.z-s*u+c*d];
    const seen=cast(point(-3),point(3)).some(h=>h[0]===model.id);
    if(Math.abs(u)<extent){
      inside++;
      if(!seen){ unmarked++;deepest=Math.max(deepest,1000*(extent-Math.abs(u))); }
    }else if(seen)misses++;
  }
  oblique.push({y,angle,inside,unmarked,misses,deepest:+deepest.toFixed(3)});
}
writeFileSync(dest,JSON.stringify({profiles,oblique}));"""


def sections(pub):
    for stage,folder in (('before',pub),('after',PRIVATE)):
        d=W/stage
        text=(d/'case.mjs').read_text()
        text=text[:text.index('const position=a=>')]+SECTION
        (d/'section.mjs').write_bytes(text.encode())
        subprocess.run(['node',d/'section.mjs',folder,d/'room.json',d/'section.json'],check=True)
        print(stage,load(d/'section.json'))


def mask_pair(part):
    # Recover the original masks already measured on this exact Parallax revision.
    check.OUT=crest.OUT
    baseline=check.load_pass('after',part)
    delta=read(OUT/f'{part}.json.gz')
    assert digest(baseline)==delta['base']
    full={mode:{k:dict(v,**delta['rows'][mode].get(k,{}))for k,v in rows.items()}
          for mode,rows in baseline['masks'].items()}
    candidate=dict(baseline,revision=delta['revision'],masks=full)
    assert digest(candidate)==delta['full']
    return baseline,candidate


def pack():
    OUT.mkdir(exist_ok=True,parents=True)
    room=read(crest.OUT/'before.json.gz')['room']
    for stage in ('before','after'):
        raw=load(W/stage/'room.json')
        assert raw==dict(room,server=raw['server'],mapRevision=raw['mapRevision'])
        art=load(W/stage/'art.json')
        if stage=='before':
            assert art==read(crest.OUT/'after.json.gz')['art']
        store(OUT/f'{stage}.json.gz',dict(server=raw['server'],revision=raw['mapRevision'],room=digest(raw),
              section=load(W/stage/'section.json'),art=art if stage=='after' else digest(art)))
        store(OUT/f'{stage}-paths.json.gz',load(W/f'sealed/{stage}-parallax.json'))
    check.OUT=crest.OUT
    for part in crest.PARTS:
        first=check.load_pass('after',part)
        last=read(W/'after'/f'{part}.json.gz')
        assert all(first[k]==last[k]for k in ('chrome','poses','floors'))
        rows={}
        for mode,samples in last['masks'].items():
            earlier=first['masks'][mode]
            assert earlier.keys()==samples.keys()
            rows[mode]={k:{key:value for key,value in v.items()if value!=earlier[k][key]}
                        for k,v in samples.items()if earlier[k]!=v}
        store(OUT/f'{part}.json.gz',dict(revision=last['revision'],base=digest(first),full=digest(last),rows=rows))


def physical():
    basic=read(crest.OUT/'before.json.gz')['room']
    baseline=read(crest.OUT/'after.json.gz')['art']
    builds={}
    rooms=[]
    profiles={}
    angles={}
    for stage in ('before','after'):
        sample=read(OUT/f'{stage}.json.gz')
        art=sample['art']
        if stage=='before':
            assert art==digest(baseline)
            art=baseline
        book=dict(basic,server=sample['server'],mapRevision=sample['revision'])
        assert digest(book)==sample['room']
        rooms.append(book)
        builds[stage]=dict(server=sample['server'],revision=sample['revision'],room=sample['room'],
                           mesh=art['mesh'],faces=art['faces'],points=art['points'],sceneTriangles=art['count'],
                           aperture=art['source'],bounds=[art['lo'],art['hi']])
        profiles[stage]=sample['section']['profiles']
        sweep=sample['section']['oblique']
        assert len(sweep)==32 and all(not row['misses'] for row in sweep)
        angles[stage]=dict(lines=sum(row['inside'] for row in sweep),empty=sum(row['unmarked']for row in sweep),
                           deepestMm=max(row['deepest'] for row in sweep))
        assert sum(data['cells']for data in profiles[stage].values())==6100
        for data in profiles[stage].values():
            assert data['empty']==sum(b-a for a,b in data['intervals'])
    assert builds['before']['server']==builds['after']['server']
    assert builds['before']['revision']==load(crest.OUT/'comparison.json')['builds']['after']['revision']
    assert builds['after']['revision']=='d75040541e8ce016c277dd8d8c1e409bb5d395d76fb77521a206a24de89890db'
    assert [sum(v['empty']for v in row.values())for row in profiles.values()]==[475,90]
    check.OUT=OUT
    movement=check.movement(*rooms)
    book=rooms[-1]
    assert art['steps']==baseline['steps']==628
    assert art['count']==baseline['count']+108 and art['faces']==670 and art['points']==1814
    assert art['lo']==[6.95,.004624999999999991,-6.9749] and art['hi']==[9.05,1.84815,-6.0251]
    assert len(book['visits'])==48 and all(not v['contacts']for v in book['visits'])
    assert sum(v['ticks']for v in book['visits'])==10902
    clearance=[]
    for run in book['runs']:
        assert len({f['actor']['wallContactSequence']for f in run['frames']})==1
        for f in run['frames']:
            p=f['actor']
            assert p['grounded'] and f['sight'] and p['crouching']==run['low']
            clearance.append(1000*((p['z']+6.5)*run['side']-.475-.45))
    assert len(clearance)==628 and min(clearance)>18
    groups={k:[]for k in ('clear','blocked','repaired','prior','patch')}
    repaired={}
    shifts=[]
    for r,a,b in zip(book['rays'],baseline['shot'],art['shot'],strict=True):
        key=crest.ray_key(r)
        opened=r['mm']>0
        assert r['sight']==r['reaches']==opened
        assert r['recipient']==(r['target']if opened else None)
        if opened:
            groups['clear'].append(key)
            assert a is b is r['hit'] is None
        else:
            groups['blocked'].append(key)
            assert b and b[0]=='frontline-salvage'
            assert abs(r['hit']-r['entry'])<1e-6
            if r['side']=='patch':
                assert a[2:]==b[2:]
                groups['patch'].append(key)
            if a:
                groups['prior'].append(key)
                if a[2:]!=b[2:]:
                    shifts.append(round(1000*(a[3]-b[3]),3))
            else:
                groups['repaired'].append(key)
                repaired[key]=round(1000*(b[3]-r['entry']),3)
    assert list(map(len,groups.values()))==[192,240,54,186,8]
    assert len(shifts)==66
    visits=dict(legs=48,ticks=10902,contacts=0,passes=8,closeTicks=628,clearanceMm=round(min(clearance),4),
                shots=432,hits=192,blocked=240,closed=54,unmarked=0,repairedDepthMm=repaired,
                nearer=len(shifts),nearerRangeMm=[min(shifts),max(shifts)])
    return dict(builds=builds,movement=movement,visits=visits,profiles=profiles,oblique=angles),groups


def compare_masks(report,groups):
    measurements={}
    for part in crest.PARTS:
        first,last=mask_pair(part)
        for stage,raw in zip(('before','after'),(first,last)):
            build=report['builds'][stage]
            assert raw['revision']==build['revision']
            build[part]=digest(raw)
        assert len(first['masks'])==len(last['masks'])==4
        for mode,rows in last['masks'].items():
            old=first['masks'][mode]
            sets=dict(groups)
            assert len(rows)==832
            for label in ('current','shown'):
                sets[label]=[k for k in rows if k.startswith('pass/') and k.endswith('/'+label)]
                assert len(sets[label])==200
            sets['all']=list(rows)
            data=measurements[part+'-'+mode]={name:summary(rows,old,keys)for name,keys in sets.items()}
            for name in ('clear','current','shown','repaired'):
                assert data[name]['visible']==data[name]['samples']
            assert all(data[name]['changedFootprints']==0 for name in ('current','shown','patch'))
            assert set(data['all']['hidden'])==set(data['prior']['hidden'])
    coverage={}
    for name in next(iter(measurements.values())):
        rows=[v[name]for v in measurements.values()]
        group=coverage[name]={k:sum(row[k]for row in rows) for k in ('samples','visible','beforeVisible',
            'changedReadings','changedFootprints','changedPixelCounts','colourOnly')}
        group['hidden']=sum(len(row['hidden'])for row in rows)
        group['minimum']=min(row['minimum']for row in rows)
        if 'coverageWorst'in rows[0]:
            group['leastCoveragePercent']=min(row['coverageWorst']['retainedPercent']for row in rows)
    assert coverage['all']['samples']==6656 and coverage['all']['hidden']==60
    assert coverage['clear']['samples']==1536 and coverage['repaired']['samples']==432
    report.update(chrome=first['chrome'],coverage=coverage,masks=measurements)


def verify(write=False,partial=False):
    report,groups=physical()
    compare_masks(report,groups)
    report.update(private=True,studySource=sha256(SCRIPT.read_bytes()).hexdigest(),photos=photo_report())
    if partial:
        print(report['visits'],report['coverage'])
        return
    report.update(timing=timings(),timingSha256=sha256((OUT/'timing.json.gz').read_bytes()).hexdigest())
    dest=OUT/'comparison.json'
    if write:
        dest.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    else:
        assert load(dest)==report
    print('Verified the private Parallax study, 54 repaired lines, 6,656 paired masks and 10 photo pairs.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=('capture','measure','verify'))
    parser.add_argument('--publication',type=Path,default=W.parent/'daypost-live')
    args=parser.parse_args()
    pub=args.publication.resolve()
    if args.task=='capture':
        prepare(pub)
        sections(pub)
        masks()
        photos(pub)
        pack()
        verify(partial=True)
    elif args.task=='measure':
        timing(pub)
        verify(write=True)
    else:
        verify()
