"""Larkstamp · lateral exits at both pottery corners in Rosevault."""
import argparse
import gzip
import json
import math
from pathlib import Path
import subprocess

from PIL import Image
from playwright.sync_api import sync_playwright
import brassline_edges as b
from drawell_sight import FRAME, image
from gatefoil_edges import native, pose
from springseal_edges import MODES, MOTION, bbox
from prismline_art import LOAD
from threadwell_edges import PROBE
from underleaf_sight import allow_omissions

WORK=Path('.local-check/larkstamp-edges')
SCENES=('north','shelf')
STANCES=('SS','SC','CS','CC')
TAGS=(0,3,4,5)


def room(package,folder,known=None):
    folder.mkdir(exist_ok=True,parents=True)
    if known:
        anchors=b.read(known)
        assert b.sha(package/'PrismYard.Server.dll')==anchors['server']
        b.write(folder/'room.json',anchors)
    else:
        anchors=native(package,folder)
    history=json.loads(gzip.decompress((b.ARCHIVE/'gatefoil/edges/traces.json.gz').read_bytes()))
    assert history['rosevault']==anchors['rows']
    script=b.QA/'larkstamp_edges.csproj'
    build=folder/'moving'
    subprocess.run(['dotnet','build',str(script),'-p:Publication='+str(package.resolve()),
                    '--artifacts-path',str((folder/'obj-moving').resolve()),'-c','Release',
                    '-o',str(build.resolve()),'-v:q'],check=True)
    subprocess.run(['dotnet',str(build/'BotNavigationChecks.dll'),str(package.resolve()),
                    str(folder/'room.json'),str(folder/'walk.json')],check=True)


# Keep weapon geometry on the hand when omitting the limb. This is a colour
# comparison with only one part removed, not a tint applied to a screenshot.
def diagnostics(route):
    class Hook:
        def fetch(self):
            return route.fetch()
        def fulfill(self,response,body):
            key='const key=[bare,id,'
            line='const rig=compileRig({...model,materials,parts});'
            assert body.count(key)==body.count(line)==1
            body=body.replace(key,'const partMode=window.omitPart;const key=[partMode,bare,id,')
            body=body.replace(line,"""
                const components=partMode?parts.map(p=>{
                    const remove=partMode==='arms'?/^(upperArm|forearm|hand)[LR]$/.test(p.id):p.id==='torso';
                    if(!remove)return p;
                    const faces=p.mesh.faces.filter(f=>p.id===propId && f.material.startsWith('equipment-'+p.id+'-'));
                    return {...p,mesh:{...p.mesh,faces}};
                }):parts;
                const rig=compileRig({...model,materials,parts:components});
            """)
            route.fulfill(response=response,body=body)
    allow_omissions(Hook())


PARTS=PROBE.replace('const full=frame(),result={};',"""const full=frame(),result={};""").replace(
    'window.omitBoot=null;\n      const rgb=',"""window.omitPart='arms';
      const noArms=frame();
      window.omitPart='torso';
      const noTorso=frame();
      window.omitPart=null;
      window.omitBoot=null;
      const marked=new Uint8Array(width*height);
      let high=0,square=false;
      for(let i=0;i<plain.length;i+=4){
        const d=Math.max(Math.abs(plain[i]-absent[i]),Math.abs(plain[i+1]-absent[i+1]),Math.abs(plain[i+2]-absent[i+2]));
        if(d<32)continue;
        high++;
        const k=i>>2;marked[k]=1;
        if(k%width&&marked[k-1]&&marked[k-width]&&marked[k-width-1])square=true;
      }
      const rgb=""").replace(
    'result[id]={body:', 'result[id]={armRgb:diff(gear,noArms).n,torsoRgb:diff(gear,noTorso).n,high,square,body:')
assert 'armRgb:' in PARTS and 'const noArms=frame()' in PARTS


def cases(page,folder):
    fixed=b.read(folder/'room.json')['rows']
    motion=b.read(folder/'walk.json')['rows']
    for site in SCENES:
        for stance in STANCES:
            series=[motion[f'{site}/{stance}/{t}'] for t in range(7)]
            samples=[dict(tick=t,players={r['subject']:dict(pose(r)['rival'],spawnSequence=1)}) for t,r in enumerate(series)]
            gait=page.evaluate(MOTION,samples)
            for tick,r in enumerate(series):
                key=f'{site}/{stance}/{tick}'
                for policy in ('idle','walk','phase0','phase1','phase2','phase3'):
                    if policy.startswith('phase') and stance[0]=='C':
                        continue
                    p=pose(r if policy=='walk' else fixed[key])
                    other=p['rival']
                    if policy=='walk':
                        observed=gait[str(tick)][r['subject']]
                        other.update(walkAmount=observed['walkAmount'],walkPhase=observed['walkPhase'])
                        assert tick<=3 or other['walkAmount']>0
                    elif policy.startswith('phase'):
                        other.update(walkAmount=1,walkPhase=int(policy[-1])*math.pi/2)
                    q=dict(camera=p['camera'],actors=[other],timeMs=4500+tick*1000/60)
                    yield f'{key}/{policy}',q


def gallery(key):
    _,stance,tick,policy=key.split('/')
    return stance=='SS' and int(tick) in TAGS and policy in ('idle','walk')


def name(key,mode):
    site,_,tick,policy=key.split('/')
    return f'{site}-{policy}-{tick}-{mode}.webp'


def capture(stage,url,work,output):
    folder=work/stage
    photos=output/'photos'/stage
    photos.mkdir(parents=True,exist_ok=True)
    revision=b.read(folder/'room.json')['mapRevision']
    assert revision==b.read(folder/'walk.json')['mapRevision']
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for probe in (False,True):
            page=browser.new_page(viewport=dict(width=640,height=360))
            if probe:
                page.route('**/world-renderer.js*',diagnostics)
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(b.OPEN)
            assert page.evaluate(LOAD,b.ROSE)==revision
            queries=dict(cases(page,folder))
            for mode in MODES:
                rows={}
                for key,q in sorted(queries.items(),key=lambda x:not gallery(x[0])):
                    info=gallery(key)
                    if not info and not probe:
                        continue
                    actor=q['actors'][0]
                    args=dict(q=q,targets=[actor['id']],width=640,height=360,
                              gpu=mode=='webgl',probe=(2 if info else 1) if probe else False)
                    frame=page.evaluate(PARTS if probe else FRAME,args)
                    if info:
                        img=image(frame)
                        path=photos/name(key,mode)
                        if not probe:
                            img.save(path,lossless=True,method=1)
                        assert img.tobytes()==Image.open(path).convert('RGB').tobytes(),key
                    if probe:
                        data=rows[key]=frame['result'][actor['id']]
                        data['bbox']=bbox(data.pop('box'))
                        data['bodyBox']=bbox(data['bodyBox'])
                        data.update(walkPhase=actor['walkPhase'],walkAmount=actor['walkAmount'])
                        if len(rows)==16 or len(rows)%56==0:
                            print(stage,mode,len(rows),flush=True)
                            b.write(folder/f'{mode}.json',rows)
                if probe:
                    b.write(folder/f'{mode}.json',rows)
                else:
                    print(stage,mode,'clean photos',flush=True)
            page.close()


def load_stage(folder):
    fixed=b.read(folder/'room.json')
    moving=b.read(folder/'walk.json')
    assert fixed['server']==moving['server'] and fixed['mapRevision']==moving['mapRevision']
    assert fixed['radius']==moving['radius']==.45
    assert len(fixed['rows'])==120 and len(moving['rows'])==56
    return dict(id=fixed['mapRevision'],server=fixed['server'],
                idle=fixed['rows'],walk=moving['rows'])


def labels(stage,work,output):
    folder=work/stage
    ledger=load_stage(folder)
    photos={}
    for mode in MODES:
        measures=b.read(folder/f'{mode}.json')
        for key,v in measures.items():
            if not gallery(key):
                continue
            site,stance,t,policy=key.split('/')
            if policy=='walk' and int(t)>3:
                assert v['walkAmount']>0 and v['walkPhase']>0, key
            f=ledger[policy][f'{site}/{stance}/{t}']
            path=output/'photos'/stage/name(key,mode)
            with Image.open(path) as img:
                assert img.size==(640,360)
            photos[path.name]=dict(key=key,site=site,seat=f['id'],aim=f['subject'],
                tick=int(t),policy=policy,victim=f['victim'],duel=f['centreVictim'],
                centreVictim=f['centreVictim'],actorShiftMm=f.get('rivalMm',0),
                shiftMm=f['shiftMm'],actors={f['subject']:v},sha256=b.sha(path))
    assert len(photos)==32
    assert set(photos)=={p.name for p in (output/'photos'/stage).glob('*.webp')}
    return photos


def series(data):
    summary={}
    for key in sorted(data):
        site,stance,t,policy=key.split('/')
        if t!='0':
            continue
        seq=[data[f'{site}/{stance}/{tick}/{policy}'] for tick in range(7)]
        def first(metric):
            return next((i for i,r in enumerate(seq) if metric(r)),None)
        result={field:first(lambda r:r[field]) for field in
                ('rgb','full','body','armRgb','torsoRgb','gearRgb','shadowRgb')}
        result['signal']=first(lambda r:r['square'] and r['high']>=32)
        summary[f'{site}/{stance}/{policy}']=result
    return summary


def seal(work,output):
    trials={}
    shared={}
    photos={}
    for stage in ('before','after'):
        folder=work/stage
        ledger=load_stage(folder)
        shots=photos[stage]=labels(stage,work,output)
        builds=trials[stage]=dict(revision=ledger['id'],server=ledger['server'])
        shared[stage]=dict(room=ledger,views={})
        for mode in MODES:
            views=b.read(folder/f'{mode}.json')
            assert len(views)==224
            for key,v in views.items():
                site,stance,tick,policy=key.split('/')
                assert policy!='walk' or int(tick)<=3 or v['walkAmount']>0
                assert policy!='idle' or v['walkAmount']==0
                assert v['bodyRgb']>=v['high'] and v['onBody']<=v['body'] and v['onFull']<=v['full']
                assert bool(v['body'])==bool(v['bodyBox']) and bool(v['full'])==bool(v['bbox'])
                if gallery(key):
                    assert shots[name(key,mode)]['actors'][ledger[policy][f'{site}/{stance}/{tick}']['subject']]==v
            shared[stage]['views'][mode]=views
            builds[mode]=series(views)
    a,z=shared['before'],shared['after']
    for policy in ('idle','walk'):
        assert a['room'][policy]==z['room'][policy]
    assert a['room']['id']!=z['room']['id']
    changes={}
    for mode in MODES:
        before=a['views'][mode]
        after=z['views'][mode]
        changes[mode]={key:{field:[r[field],after[key][field]]
                            for field in r if r[field]!=after[key][field]}
                       for key,r in before.items() if r!=after[key]}
        assert not any(row['body']>0 and not after[key]['body'] for key,row in before.items())
    archive=output/'traces.json.gz'
    archive.write_bytes(gzip.compress(json.dumps(shared,separators=(',',':')).encode(),mtime=0))
    changed=[p for p,r in photos['before'].items() if r['sha256']!=photos['after'][p]['sha256']]
    b.write(output/'receipt.json',dict(photos=photos,summary=trials,changedPhotos=changed,
        changes=changes,perMode=224,sameRecipients=True,traceSha256=b.sha(archive)))
    print('Pairs',len(photos['after']),'changed frames',len(changed),
          'numeric changes',{k:len(d) for k,d in changes.items()})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['before','after','seal'])
    parser.add_argument('package',type=Path,nargs='?')
    parser.add_argument('url',nargs='?')
    parser.add_argument('--work',type=Path,default=WORK)
    parser.add_argument('--out',type=Path,default=WORK/'verified')
    parser.add_argument('--room',type=Path,help='Existing fixed Gatefoil room trace for this build')
    args=parser.parse_args()
    if args.stage=='seal':
        seal(args.work,args.out)
    elif not args.url or not args.package:
        parser.error('Supply publication folder and URL')
    else:
        room(args.package,args.work/args.stage,args.room)
        capture(args.stage,args.url,args.work,args.out)
