"""Check both Breakwater openings in an occupied room and in the shipped WebGL rig."""

import argparse
import base64
from collections import Counter
import gzip
from hashlib import sha256
from io import BytesIO
import json
from math import asin
from pathlib import Path
from shutil import copyfile
import subprocess

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/wakebend/cover'
WORK=Path('.local-check/wakebend-cover')
MODES=('800-off','360-off','360-on')
STAGES=('before','after')
SERVERS={'before':'http://127.0.0.1:5081','after':'http://127.0.0.1:7299'}
BUILDS={'before':Path('.local-check/claylight-live'),'after':Path('.local-check/wakebend-live')}


def read(path):
    return json.loads(path.read_bytes())


def write(path,value):
    path.write_bytes((json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def native(tag):
    pub=BUILDS[tag].resolve()
    binary=WORK/('bin-'+tag)
    WORK.mkdir(parents=True,exist_ok=True)
    subprocess.run(['dotnet','build',Path(__file__).with_suffix('.csproj'),'-c','Release',
                    '-p:Publication='+str(pub),'--artifacts-path',WORK/('obj-'+tag),'-o',binary,'-v:q'],check=True)
    subprocess.run(['dotnet',binary/'BotNavigationChecks.dll',pub,WORK/(tag+'-native.json')],check=True)


def poses(data):
    for route in data['routes']:
        if not route['frames']:
            continue
        s,t=route['source'],route['target']
        stance=''.join('c' if route[k] else 's' for k in ('sourceLow','targetLow'))
        walk='low' if route['lowWalk'] else 'walk'
        prefix=f'{s}-{t}-{walk}-{stance}'
        ticks=(0,*range(9,21)) if s in ('c2','a3') else (0,9,12,15)
        for tick in ticks:
            f=route['frames'][tick]
            assert f['tick']==tick and f['camera']['id']==s and f['actor']['id']==t
            offsets=[0]
            if tick in (0,12) and s in ('c2','c7') and stance=='ss':
                offsets.extend((-429,-428) if s=='c2' else (1028,1029))
            for i in offsets:
                key=f'{prefix}-{tick}'+(f'-edge{abs(i)}' if i else '')
                take=(tick==0 and i!=0) or (i==0 and (
                    (s in ('c2','a3') and tick in (9,12,15) and stance in ('ss','cc'))
                    or (s in ('c7','a8') and tick==12 and stance=='ss')
                    or (s=='c2' and tick==19 and (stance=='ss' or (stance=='cc' and route['lowWalk'])))))
                yield key,route,f,i,take


# Keep native world-space centres for the visibility question. Sample the published
# gait at a 20 Hz observation cadence, independent of packet position interpolation.
GAIT="""async routes=>{
    const {RivalMotion}=await import('/rival-motion.js');
    return routes.map(frames=>{
        const motion=new RivalMotion();
        return frames.map(({actor,tick})=>{
            const ms=4500+1000*tick/60;
            if(tick%3===0)motion.observe(actor,ms);
            const {walkPhase,walkAmount}=motion.sample(ms);
            return {walkPhase,walkAmount};
        });
    });
}"""


def cases(data,legs):
    stride={id(r):leg for r,leg in zip(data['routes'],legs,strict=True)}
    for key,route,f,i,take in poses(data):
        cam=f['camera']
        yaw=cam['yaw']+asin(i/10000/f['range'])
        roster={k:v for k,v in data['roster'].items() if k!=cam['id']}
        target=f['actor']['id']
        tick=f['tick']
        roster[target]={**f['actor'],**stride[id(route)][tick]}
        assert len(roster)==15
        q=dict(timeMs=4500+1000*tick/60,camera={**cam,'yaw':yaw},target=target,actors=list(roster.values()))
        yield key,q,take


def picture(page,q,folder,key,expected):
    from PIL import Image
    row=page.evaluate('q=>{const {v,box,image}=stepSample(q,true);return {v,box,image}}',q)
    assert row['box']==expected['box'] and len(row['v'])==expected['body']
    image=Image.open(BytesIO(base64.b64decode(row['image']))).convert('RGB')
    assert image.size==(800,450)
    image.save(folder/(key+'.webp'),lossless=True,method=1)
    x,y,w,h=row['box']
    left,top=x+w//2-24,y+h//2-32
    assert left<=x and top<=y and left+48>=x+w and top+64>=y+h
    mask=Image.new('L',image.size)
    for pixel in row['v']:
        index,alpha=divmod(pixel,256)
        mask.putpixel((index%800,index//800),alpha)
    crop=(left,top,left+48,top+64)
    both=Image.new('RGB',(96,64))
    both.paste(image.crop(crop))
    both.paste(mask.crop(crop),(48,0))
    both.resize((384,256),Image.Resampling.NEAREST).save(folder/(key+'-detail.png'))


def capture(tag,url):
    from playwright.sync_api import sync_playwright
    from coalclay_motion_check import OPEN,SAMPLE,MODES as sizes,probe_path
    data=read(WORK/(tag+'-native.json'))
    folder=WORK/tag
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in MODES:
            w,h,smooth=sizes[mode]
            page=browser.new_page(viewport={'width':w,'height':h})
            page.goto(url.rstrip('/')+'/health')
            revision=page.evaluate(OPEN.replace('gyumri','harbor').replace('Coalclay','Breakwater'))
            assert revision==data['revision'],(revision,data['revision'])
            page.evaluate(probe_path().read_text('utf-8-sig'),dict(width=w,height=h,smooth=smooth))
            page.evaluate('src=>{window.readBody=(0,eval)(src)}',SAMPLE)
            legs=page.evaluate(GAIT,[r['frames']for r in data['routes']])
            tests=list(cases(data,legs))
            rows={}
            for j in range(0,len(tests),12):
                batch=tests[j:j+12]
                frame=page.evaluate('async qs=>{const a=[];for(const q of qs)a.push(await readBody(q));return a}',[q for _,q,_ in batch])
                for (key,q,take),record in zip(batch,frame,strict=True):
                    rows[key]=record
                    if take and mode=='800-off':
                        picture(page,q,folder,key,record)
            page.close()
            write(folder/(mode+'.json'),dict(revision=revision,rows=rows,legs=legs))
            print(tag,mode,len(rows),sum(r['body']==0 for r in rows.values()),'hidden',flush=True)


def angles():
    # Use the occupied-room regression exactly as published with Claylight.
    import sys
    subprocess.run([sys.executable,'-B',Path(__file__).with_name('claylight_angles.py'),
                    BUILDS['before'],BUILDS['after'],WORK/'angles'],check=True)


def contacts(blocks,point):
    if point is None:
        return None
    x,y,z=point
    found=[b.get('id',i) for i,b in enumerate(blocks)
           if abs(x-b['x'])<=b['w']/2+1e-8 and abs(z-b['z'])<=b['d']/2+1e-8
           and 0<=y<=b['h']]
    assert found,point
    return found


def native_check(data,blocks):
    from itertools import product
    models=data['models']
    assert set(models)=={'wayfinder','fitter','signal'} and len(data['roster'])==16
    directions={'c2':'a3','a3':'c2','c7':'a8','a8':'c7'}
    combinations=set()
    shot_tapes={}
    by_victim=Counter()
    for r in data['routes']:
        s,t=r['source'],r['target']
        assert directions[s]==t
        low=r['lowWalk']
        tag=s,r['sModel'],r['tModel'],r['sourceLow'],r['targetLow'],low
        assert tag not in combinations
        combinations.add(tag)
        tape=r['shots']
        assert len(tape)==25
        assert shot_tapes.setdefault((s,low),tape)==tape
        for row in tape:
            assert len(row)==len(data['offsets'][s]) and set(row)<={None,t}
            by_victim.update(row)
        if r['sModel']==r['tModel']=='wayfinder':
            assert len(r['frames'])==25
            for f in r['frames']:
                assert f['camera']['crouching']==r['sourceLow'] and f['actor']['crouching']==r['targetLow']
                tick=f['tick']
                hit=tape[tick][data['offsets'][s].index(0)]
                assert (f['contact'] is None)==bool(hit)
                cover=contacts(blocks,f['contact'])
                if s=='c7' and not low and tick>=21:
                    assert set(cover)=={'mending-west-wall','mending-south-left'}
                elif s in ('c7','a8'):
                    assert cover==[4]
                else:
                    start,end=(11,19) if low else (10,14)
                    assert cover==([6] if tick<start else [0] if tick>end else None)
        else:
            assert not r['frames']
    flag=(False,True)
    assert combinations=={
        (s,m,n,x,y,l) for s,m,n,x,y,l in product(directions,models,models,flag,flag,flag)
        if not l or (x if s[0]=='c' else y)}
    records={}
    for (s,low),tape in shot_tapes.items():
        tag=s+'>'+directions[s]+('/low' if low else '/walk')
        records[tag]={str(i/10):''.join('.' if target is None else target[1]for target in col)
                      for i,col in zip(data['offsets'][s],zip(*tape),strict=True)}
    assert records['c2>a3/walk']['-42.9'][0]=='3' and records['c2>a3/walk']['-42.8'][0]=='.'
    assert records['c7>a8/walk']['102.8'][0]=='.' and records['c7>a8/walk']['102.9'][0]=='8'
    total=sum(by_victim.values())
    assert total==29700 and by_victim.pop(None)==22068
    return dict(shots=total,byVictim=dict(sorted(by_victim.items())),ticks=records)


def mask_check(data,frames):
    sampled=list(poses(data))
    assert len(sampled)==212
    assert list(frames)==[key for key,*_ in sampled]
    hit=miss=hidden=0
    for key,route,f,i,_ in sampled:
        readout=frames[key]
        assert 0<=readout['onBody']<=readout['body']<=readout['unobstructed']
        assert readout['unobstructed']>0
        victim=route['shots'][f['tick']][data['offsets'][route['source']].index(i)]
        if victim:
            hit+=1
            assert victim==route['target'] and readout['onBody']>0
        elif readout['body']:
            miss+=1
        else:
            hidden+=1
    assert (hit,miss,hidden)==(82,98,32)
    return dict(samples=len(frames),visibleHits=hit,visibleMisses=miss,hiddenMisses=hidden)


def surfaces(pub):
    assets=pub/'wwwroot/assets'
    return read(assets/'frontlines.json')['harbor']['cover']+read(assets/'maps/harbor.json')['blocks']


def package():
    ROOT.mkdir(exist_ok=True,parents=True)
    angles_file=WORK/'angles/angles.json'
    copyfile(angles_file,ROOT/'angles.json')
    both={}
    for tag in STAGES:
        pub=BUILDS[tag]
        data=read(WORK/(tag+'-native.json'))
        assert data['server']==digest(pub/'PrismYard.Server.dll')
        rows={}
        legs=None
        for mode in MODES:
            views=read(WORK/tag/(mode+'.json'))
            assert views['revision']==data['revision']
            if legs is None:
                legs=views['legs']
            assert legs==views['legs']
            rows[mode]=views['rows']
        for key,_,_,_,take in poses(data):
            if not take:
                continue
            for ext in ('.webp','-detail.png'):
                name=key+ext
                copyfile(WORK/tag/name,ROOT/(tag+'-'+name))
        both[tag]=dict(data=data,legs=legs,views=rows,blocks=surfaces(pub))
    return gzip.compress(json.dumps(both,separators=(',',':')).encode(),mtime=0)


def verify(seal=False):
    storage=ROOT/'records.json.gz'
    if seal:
        storage.write_bytes(package())
    archive=json.loads(gzip.decompress(storage.read_bytes()))
    angles=read(ROOT/'angles.json')
    previous=read(ROOT.parents[1]/'claylight/angles/angles.json')
    assert angles['editions'][0]==previous['editions'][1]
    assert {k:v for k,v in angles.items() if k!='editions'}=={k:v for k,v in previous.items() if k!='editions'}
    matches=[]
    photos={}
    for index,tag in enumerate(STAGES):
        build=archive[tag]
        data=build['data']
        assert angles['editions'][index]==dict(serverSha256=data['server'],mapRevision=data['revision'])
        movement=native_check(data,build['blocks'])
        narrow=build['views']['360-off']
        assert narrow['c2-a3-walk-ss-0-edge429']==narrow['c2-a3-walk-ss-0-edge428']
        assert narrow['c7-a8-walk-ss-0-edge1028']==narrow['c7-a8-walk-ss-0-edge1029']
        for t,expected in ((9,287),(12,316),(14,378),(15,382),(19,0)):
            assert build['views']['800-off'][f'c2-a3-walk-ss-{t}']['body']==expected
        for mode in MODES:
            report=mask_check(data,build['views'][mode])
            if index==0:
                matches.append(dict(mode=mode,**report))
        for key,_,take in cases(data,build['legs']):
            if not take:
                continue
            for ext in ('.webp','-detail.png'):
                name=key+ext
                photos.setdefault(name,{})[tag]=digest(ROOT/(tag+'-'+name))
    for build in archive.values():
        del build['data']['server'],build['data']['revision']
    assert archive['before']==archive['after']
    assert len(photos)==52 and all(v['before']==v['after']for v in photos.values())
    report=dict(records=digest(storage),angles=digest(ROOT/'angles.json'),editions=angles['editions'],
                moving=movement,matches=matches,photos=photos)
    if seal:
        write(ROOT/'cover.json',report)
    assert report==read(ROOT/'cover.json')
    print('Breakwater',movement['shots'],'additional native shots,',sum(m['samples']for m in matches),
          'WebGL views and',len(photos),'image pairs per comparison.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions are required')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=(*STAGES,'angles','seal','verify'))
    parser.add_argument('--before',type=Path,default=BUILDS['before'])
    parser.add_argument('--after',type=Path,default=BUILDS['after'])
    parser.add_argument('--url')
    args=parser.parse_args()
    BUILDS.update(before=args.before,after=args.after)
    if args.mode in STAGES:
        native(args.mode)
        capture(args.mode,args.url or SERVERS[args.mode])
    elif args.mode=='angles':
        angles()
    else:
        verify(args.mode=='seal')
