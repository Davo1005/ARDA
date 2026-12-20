"""Threadwell · replay C2 against the actual outline of Salt Archive shelf 20."""
import argparse
import gzip
import json
import math
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

import brassline_edges as b
from drawell_sight import FRAME, image, start
from springseal_edges import MODES, MOTION, bbox
from underleaf_sight import allow_omissions

WORK = Path('.local-check/threadwell-edges')
HISTORY = b.ARCHIVE/'springseal/routes'
STANCES = ('SS','SC','CS','CC')
VIEWS = {'a2-c5':'c2','c5-a2':'a2','a2-c2':'c2','c2-a2':'a2'}
PROFILES = ('fitter','wayfinder','signal','still')


def poses(page):
    packed = HISTORY/'poses.json.gz'
    assert b.sha(packed)==b.read(HISTORY/'comparison.json')['sha256'][packed.name]
    frames = json.loads(gzip.decompress(packed.read_bytes()))['policies']['contact']['samples'][:17]
    people = page.evaluate(MOTION,[dict(tick=f['tick'],players=f['players']) for f in frames])
    for t in range(10,17):
        for direction,target in VIEWS.items():
            observer,aim = direction.split('-')
            for profile in PROFILES:
                for stance in STANCES:
                    seats = {k:dict(p) for k,p in people[str(t)].items()}
                    for actor in seats.values():
                        if profile=='still':
                            actor.update(walkAmount=0,walkPhase=0)
                        else:
                            actor.update(modelId=profile)
                    seats[observer]['crouching']=stance[0]=='C'
                    seats[target]['crouching']=stance[1]=='C'
                    camera = seats.pop(observer)
                    rival = seats[aim]
                    camera['yaw'] = math.atan2(rival['x']-camera['x'],rival['z']-camera['z'])
                    if direction in ('a2-c5','c5-a2'):
                        assert abs(camera['yaw']-frames[t]['aim'][observer])<1e-9
                        camera['yaw']=frames[t]['aim'][observer]
                    key=f'{direction}/{profile}/{stance}/{t}'
                    yield key,dict(camera=camera,actors=list(seats.values()),timeMs=4500+1000*t/60)


# Project posed mesh vertices onto the vertical plane through the southern
# face. All relevant actor points are farther away than this face.
MARGIN = """async ({poses,block})=>{
  const {brasslineJoints}=await import('/world-renderer.js');
  const {eyeHeight}=await import('/movement-stance.js');
  const out={};
  for(const [key,q] of poses){
    const eye=q.camera,actor=q.actors.find(p=>p.id==='c2');
    const x=eye.x,z=eye.z,y=eyeHeight(eye),cut=block.z-block.d/2;
    const xr=block.x+block.w/2,xl=block.x-block.w/2;
    const k=(xr-x)/(z-cut),scale=1000/Math.hypot(1,k);
    const inside=(u,w)=>(x+k*(z-w)-u)*scale;
    const centre=inside(actor.x,actor.z);
    let best=Infinity,part=null,top=Infinity,left=Infinity,ground=Infinity;
    for(const joint of brasslineJoints(actor,q.timeMs,view.floorAt.heightAt)){
      for(const face of joint.faces)for(const vi of face.indices){
        const [u,v,w]=joint.vertices[vi];
        if(z<=cut || w>=cut) throw Error('Depth overlap');
        const f=(z-cut)/(z-w),h=y+(v-y)*f;
        ground=Math.min(ground,h);
        left=Math.min(left,x+(u-x)*f-xl);
        top=Math.min(top,block.h-h);
        const d=inside(u,w);
        if(d<best){best=d;part=joint.id}
      }
    }
    if(top<=0||left<=0||!Number.isFinite(best))throw Error('Point escapes other edge');
    out[key]={part,insideMm:best,centreMm:centre,radiusOutMm:450-centre,topMm:1000*top,leftMm:left*1000,groundMm:ground*1000};
  }
  return out;
}"""


def limits(browser,url,work):
    page=browser.new_page()
    page.route('**/world-renderer.js*',lambda route:b.hook(route,'full'))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(b.OPEN)
    revision=page.evaluate(b.SETUP.replace('montreal','salt-archive'),[])['revision']
    block=page.evaluate("async ()=> (await (await fetch('/api/arena?world=salt-archive')).json()).blocks[20]")
    cases=[(k,q) for k,q in poses(page) if k.startswith('a2-c5/')]
    checks=page.evaluate(MARGIN,dict(poses=cases,block=block))
    b.write(work/'limits.json',dict(revision=revision,block=block,rows=checks))
    print('Shelf clearance mm',[(t,round(checks[f'a2-c5/fitter/SS/{t}']['insideMm'],2)) for t in range(10,17)],flush=True)
    page.close()


# Keep Drawell's normal rendering, alpha and depth controls and replace the
# local weapon toggle with separate rival shadow and prop colour comparisons.
PROBE = FRAME[:FRAME.index('  try{\n    const full=frame()')] + """
  try{
    const full=frame(),result={};
    const png=probe===2?canvas.toDataURL('image/png').split(',')[1]:null;
    for(const id of targets){
      const absent=frame(id),other=gpu?null:view.software.depth.slice();
      window.omitBoot=id;
      const plain=frame(null,id),body=gpu?alpha(id,id):depth(other);
      const gear=frame(),equipped=gpu?alpha(id,null):depth(other);
      window.omitBoot=null;
      const rgb=diff(full,absent,equipped),base=diff(plain,absent,body);
      result[id]={body:body.size,full:equipped.size,box:bounds(equipped),bodyBox:bounds(body),
          rgb:rgb.n,onFull:rgb.inMask,peak:rgb.high,bodyRgb:base.n,onBody:base.inMask,
          noBootRgb:diff(gear,absent).n,shadowRgb:diff(full,gear).n,gearRgb:diff(plain,gear).n};
    }
    return {png,result};
  }finally{
    view.depot=r;rig.draw=draw;view.heldDevice.draw=held;
    view.software=null;window.omitProp=null;window.omitBoot=null;
  }
}"""


def selected(key):
    direction,profile,stance,tick = key.split('/')
    # Focus the full matrix on C2, the unintended recipient. Hold the other
    # directions at the original model plus alternate standing controls.
    return direction=='a2-c5' or profile=='fitter' or stance=='SS'


def gallery(key):
    _,profile,stance,tick = key.split('/')
    return profile=='fitter' and stance=='SS' and 12<=int(tick)<=15


def photo_name(key,mode):
    direction,_,_,tick = key.split('/')
    return f'{direction}-{tick}-{mode}.webp'


def capture(stage,url,work,output):
    folder = work/stage
    folder.mkdir(parents=True,exist_ok=True)
    photos = output/'photos'/stage
    photos.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        limits(browser,url,folder)
        page,revision = start(browser,url,False)
        assert revision==b.read(folder/'limits.json')['revision']
        cases = {k:v for k,v in poses(page) if selected(k)}
        for key,q in cases.items():
            if not gallery(key):
                continue
            for mode in MODES:
                args=dict(q=q,targets=[],width=640,height=360,gpu=mode=='webgl',probe=False)
                img=image(page.evaluate(FRAME,args))
                path=photos/photo_name(key,mode)
                img.save(path,lossless=True,method=1)
                assert img.tobytes()==Image.open(path).convert('RGB').tobytes()
        print(stage,revision,'clean photos',flush=True)
        page.close()
        page = browser.new_page()
        page.route('**/world-renderer.js*',allow_omissions)
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(b.OPEN)
        from prismline_art import LOAD
        assert page.evaluate(LOAD,'salt-archive')==revision
        for mode in MODES:
            rows = {}
            for key,q in sorted(cases.items(),key=lambda item:not gallery(item[0])):
                direction,profile,stance,tick = key.split('/')
                target=VIEWS[direction]
                tracked=['c2','c5','c7'] if direction=='a2-c5' and profile=='fitter' and stance=='SS' else [target]
                args=dict(q=q,targets=tracked,width=640,height=360,gpu=mode=='webgl',probe=2 if gallery(key) else 1)
                result=page.evaluate(PROBE,args)
                if gallery(key):
                    path=photos/photo_name(key,mode)
                    assert image(result).tobytes()==Image.open(path).convert('RGB').tobytes(),key
                for row in result['result'].values():
                    row['bbox']=bbox(row.pop('box'))
                    row['bodyBox']=bbox(row['bodyBox'])
                rows[key]=result['result']
                if len(rows)==16 or len(rows)%50==0:
                    b.write(folder/f'{mode}.json',rows)
                    print(stage,mode,len(rows),flush=True)
            b.write(folder/f'{mode}.json',rows)
            print(stage,mode,len(rows),'complete',flush=True)
        page.close()
        stride_checks(browser,url,folder)


def stride_checks(browser,url,folder):
    """Alternate walking phases at the same spawn, never new room poses."""
    from copy import deepcopy
    from prismline_art import LOAD
    page=browser.new_page()
    page.route('**/world-renderer.js*',lambda route:b.hook(route,'full'))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(b.OPEN)
    ground=b.read(folder/'limits.json')
    assert page.evaluate(LOAD,'salt-archive')==ground['revision']
    extra=[]
    for key,q in poses(page):
        if not key.startswith('a2-c5/fitter/') or not (12<=int(key.split('/')[-1])<=15):
            continue
        if key.split('/')[2] not in ('SS','SC'):
            continue
        for phase in range(4):
            trial=deepcopy(q)
            actor=next(p for p in trial['actors'] if p['id']=='c2')
            actor.update(walkPhase=phase*math.pi/2,walkAmount=1)
            extra.append((f'{key}/{phase}',trial))
    checks=page.evaluate(MARGIN,dict(poses=extra,block=ground['block']))
    page.close()
    page=browser.new_page()
    page.route('**/world-renderer.js*',allow_omissions)
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(b.OPEN)
    assert page.evaluate(LOAD,'salt-archive')==ground['revision']
    for mode in MODES:
        for key,q in extra:
            cfg=dict(q=q,targets=['c2'],width=640,height=360,gpu=mode=='webgl',probe=1)
            v=page.evaluate(PROBE,cfg)['result']['c2']
            checks[key][mode]={metric:v[metric] for metric in
                              ('body','full','rgb','shadowRgb','gearRgb','noBootRgb')}
    page.close()
    b.write(folder/'stride.json',checks)
    print('phase probes',len(checks),flush=True)


def impact(nav,stage):
    source = nav/f'{stage}-impact.json'
    if source.exists():
        return b.read(source)
    # Archived ledgers share the after rows and preserve both publication IDs.
    refs=b.read(nav/'comparison.json')
    path=nav/'impact.json.gz'
    assert b.sha(path)==b.read(nav/'controls.json')['hashes'][path.name]
    saved=json.loads(gzip.decompress(path.read_bytes()))
    pub=refs['publications'][int(stage=='after')]
    return dict(saved,mapRevision=pub['mapRevision'],serverSha256=pub['serverSha256'])


def match_key(key):
    direction,profile,stance,tick = key.split('/')
    origin,aim = direction.split('-')
    cues = {origin:stance[0],VIEWS[direction]:stance[1]}
    stances = ''.join(cues.get(p,'S') for p in ('a2','c2','c5'))
    return (int(tick),'fitter' if profile=='still' else profile,stances,origin,aim)


def index_rows(data):
    return {(r['tick'],r['model'],r['stance'],r['origin'],r['aim']):r for r in data['rows']}


def collect(stage,nav,work,output):
    rows = index_rows(impact(nav,stage))
    photos = {}
    for mode in MODES:
        data = b.read(work/stage/f'{mode}.json')
        for key,v in data.items():
            if not gallery(key):
                continue
            native = rows[match_key(key)]
            name = photo_name(key,mode)
            path = output/'photos'/stage/name
            with Image.open(path) as img:
                assert img.size==(640,360)
            for actor in v.values():
                for field in ('bbox','bodyBox'):
                    if actor[field] is not None:
                        x,y,w,h = actor[field]
                        assert 0<=x<x+w<=640 and 0<=y<y+h<=360
                assert actor['onBody']<=actor['body'] and actor['onFull']<=actor['full']
            photos[name] = dict(key=key,seat=native['origin'],aim=native['aim'],tick=native['tick'],
                                victim=native['recipient'],duel=native['duel'],actors=v,sha256=b.sha(path))
    assert set(photos)=={p.name for p in (output/'photos'/stage).glob('*.webp')}
    assert len(photos)==32
    return photos


def verify_anchors(data):
    # The room uses A2/C2/C5 order. Check its headings before joining the views.
    rows=index_rows(data)
    assert len(rows)==672 and len(data['rows'])==len(rows)
    snapshots=json.loads(gzip.decompress((HISTORY/'poses.json.gz').read_bytes()))
    controls=snapshots['policies']['contact']['samples']
    for (t,_,_,observer,aim),native in rows.items():
        p=controls[t]['players']
        yaw=math.atan2(p[aim]['x']-p[observer]['x'],p[aim]['z']-p[observer]['z'])
        assert abs(yaw-native['yaw'])<1e-9
    return rows


def details(folder):
    limits=b.read(folder/'limits.json')
    rows=limits['rows']
    stride=b.read(folder/'stride.json')
    assert len(rows)==112 and len(stride)==32
    # The standing stride extends a boot. Half of the crouched samples
    # keep both feet inside the torso outline.
    for key,check in stride.items():
        compact = '/SC/' in key and key.endswith(('/0','/2'))
        assert check['part'] in (('torso',) if compact else ('footL','footR'))
    for values in (rows,stride):
        for x in values.values():
            assert min(x['topMm'],x['leftMm'],x['groundMm'])>0
    frames={mode:b.read(folder/f'{mode}.json') for mode in MODES}
    for mode,data in frames.items():
        assert len(data)==259 and set(data)==set(frames['webgl'])
        for tick in (12,13,14):
            key=f'a2-c5/fitter/SS/{tick}'
            target=data[key]['c2']
            assert target['body']==target['full']==target['noBootRgb']==target['gearRgb']==0
            assert target['shadowRgb']==target['rgb']
            assert rows[key]['insideMm']>0 and rows[key]['radiusOutMm']>0
        assert data['a2-c5/fitter/SS/15']['c2']['body']>0
    return dict(limits=rows,stride=stride,frames=frames)


def compare(before,after):
    a,z=before['frames'],after['frames']
    assert before['limits']==after['limits']
    origin = {}
    changes = {}
    for mode,previous in a.items():
        modified=[]
        for key,actors in previous.items():
            for actor,old in actors.items():
                current=z[mode][key][actor]
                if old!=current:
                    fields={k:[o,current[k]] for k,o in old.items() if o!=current[k]}
                    modified.append(dict(key=key,actor=actor,fields=fields))
        changes[mode]=modified
        for stage,data in (('before',a),('after',z)):
            first={}
            for key,actors in sorted(data[mode].items()):
                direction,profile,stance,t=key.split('/')
                who=VIEWS[direction]
                trial=f'{direction}/{profile}/{stance}'
                if trial not in first:
                    first[trial]=None
                if not first[trial] and actors[who]['body']:
                    first[trial]=int(t)
            origin.setdefault(stage,{})[mode]=first
    phase_delta={k:(before['stride'][k],row)
                 for k,row in after['stride'].items() if row!=before['stride'][k]}
    return dict(first=origin,changes=changes,strideChanges=phase_delta)


def seal(nav,work,output):
    inputs = {}
    photos = {}
    reports = {}
    for stage in ('before','after'):
        inputs[stage]=impact(nav,stage)
        receipts=verify_anchors(inputs[stage])
        photos[stage]=collect(stage,nav,work,output)
        reports[stage]=details(work/stage)
        assert all(match_key(k) in receipts for k in reports[stage]['frames']['webgl'])
        for t in (12,13,14):
            key=match_key(f'a2-c5/fitter/SS/{t}')
            assert receipts[key]['recipient']=='c2'
            assert receipts[key]['withoutC2']==receipts[key]['duel']=='c5'
        assert b.read(work/stage/'limits.json')['revision']==inputs[stage]['mapRevision']
    assert inputs['before']['rows']==inputs['after']['rows']
    trial=compare(reports['before'],reports['after'])
    changed=[k for k,v in photos['before'].items() if v['sha256']!=photos['after'][k]['sha256']]
    for changes in trial['changes'].values():
        for row in changes:
            assert set(row['fields'])=={'peak'}, row
            start_peak,end_peak=row['fields']['peak']
            assert abs(start_peak-end_peak)<=1, row
    assert trial['first']['before']==trial['first']['after']
    assert not trial['strideChanges']
    publications={k:dict(revision=v['mapRevision'],server=v['serverSha256']) for k,v in inputs.items()}
    path=output/'traces.json.gz'
    path.write_bytes(gzip.compress(json.dumps(reports,separators=(',',':')).encode(),mtime=0))
    summary=dict(photos=photos,changed=changed,perMode=259,phaseControls=32,builds=publications,
                 sha256=b.sha(path),sameRecipients=True,**trial)
    b.write(output/'receipt.json',summary)
    print('Matched',len(photos['after']),'pairs. Different artwork in',len(changed))
    print('Changed actor measurements', {k:len(v) for k,v in trial['changes'].items()},
          'stride changes',len(trial['strideChanges']))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['before','after','seal'])
    parser.add_argument('url',nargs='?')
    parser.add_argument('--nav',type=Path,default=b.ARCHIVE/'threadwell/routes')
    parser.add_argument('--work',type=Path,default=WORK)
    parser.add_argument('--out',type=Path,default=WORK/'verified')
    args=parser.parse_args()
    if args.stage=='seal':
        seal(args.nav,args.work,args.out)
    elif not args.url:
        parser.error('Supply the matching published URL.')
    else:
        capture(args.stage,args.url,args.work,args.out)
