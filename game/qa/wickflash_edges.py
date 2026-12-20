"""Wickflash · compare the published impact ring and central cue at signed corners."""
import argparse
import base64
import gzip
import io
import json
from pathlib import Path
import subprocess

from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright

import brassline_edges as b
from gatefoil_edges import pose
from prismline_art import LOAD
from springseal_edges import MOTION

INPUTS=('threadwell/routes/poses','threadwell/routes/impact','larkstamp/edges/traces')
SALT='salt-archive'
ROSE='yerevan'
STAGES=('before','after')
MODES=('webgl','canvas')
SLOTS={1:19,3:27}
WORK=Path('.local-check/wickflash-edges')


def feeds():
    packed=[b.ARCHIVE/(key+'.json.gz') for key in INPUTS]
    samples,shots,rose=[json.loads(gzip.decompress(p.read_bytes())) for p in packed]
    return (samples['policies']['contact']['samples'],shots['rows'],rose['after']['room'],
            {name:b.sha(p) for p,name in zip(packed,INPUTS)})


def queries():
    timeline,impacts,rose,_=feeds()
    trials={}
    for policy in ('idle','walk'):
        for site in ('salt','north','shelf'):
            for kind,tick in zip(('miss','hit','open'),(11,12,15) if site=='salt' else (0,0,5)):
                if site=='salt':
                    world,model=SALT,'fitter'
                    shot=next(r for r in impacts if r['tick']==tick and r['stance']=='SSS' and
                              r['origin']=='a2' and r['aim']=='c5' and r['model']==model)
                    seat,aim,victim=shot['origin'],shot['aim'],shot['recipient']
                    seats={k:dict(v) for k,v in timeline[tick]['players'].items()}
                    seats[seat]['yaw']=shot['yaw']
                    players=list(seats.values())
                else:
                    world,model=ROSE,'wayfinder'
                    row=rose[policy][f'{site}/SS/{tick}']
                    p=pose(row)
                    seat,aim=row['id'],row['subject']
                    if kind=='miss':
                        p['camera']['yaw']=row['centre']
                        victim=row['centreVictim']
                    else:
                        victim=row['victim']
                    players=[p['camera'],p['rival']]
                assert (victim is None)==(kind=='miss')
                for zoom,slot in SLOTS.items():
                    tag=f'{site}-{policy}-{kind}-{zoom}x'
                    trials[tag]=dict(world=world,site=site,model=model,policy=policy,tick=tick,seat=seat,
                        kind=kind,aim=aim,victim=victim,zoom=zoom,slot=slot,seats=players)
    return trials


def crossing_trials():
    return {f'{tag}-{sign}':dict(frame,cross=sign) for tag,frame in queries().items()
            if tag.startswith('salt-walk-hit-') for sign in (-1,1)}


def photo_name(q,tag,mode):
    if 'cross' in q:
        side='east' if q['cross']==-1 else 'west'
        return f"{side}-{q['zoom']}x-{mode}.webp"
    return f'{tag}-{mode}.webp'


def native(package,stage,work,extra=False):
    folder=work/stage
    folder.mkdir(parents=True,exist_ok=True)
    plans=crossing_trials() if extra else queries()
    b.write(folder/'trials.json',plans)
    app=folder/'app'
    subprocess.run(['dotnet','build',str(b.QA/'wickflash_edges.csproj'),'-c','Release',
                    '-p:Publication='+str(package.resolve()),'--artifacts-path',str((folder/'obj').resolve()),
                    '-o',str(app.resolve()),'-v:q'],check=True)
    subprocess.run(['dotnet',str(app/'BotNavigationChecks.dll'),str(package.resolve()),
                    str(folder/'trials.json'),str(folder/'room.json')],check=True)
    print(stage,len(b.read(folder/'room.json')['output']),'occupied native shots',flush=True)


# Run the original render first. Two redraws at the identical instant isolate
# the impact (last eight quads) and local HUD separately. Leave the beam, weapon,
# scope, muzzle movement and remote actors intact for both comparisons.
DRAW="""({q,state,gait,gpu,updated})=>{
  const {canvas,ctx,depot,heldDevice:held,longEmitterFeedback:feedback}=view;
  const {prior,now}=state;
  if((typeof feedback.drawHit==='function')!==updated)throw Error('Wrong feedback build');
  const t=4500+1000*q.tick/60;
  const player=now.find(p=>p.id===q.seat),prev=prior.find(p=>p.id===q.seat);
  const use=player.lastLongUse;
  if(!use || use.targetId!==q.victim || use.sourceId!==q.seat ||
      prev.spawnSequence!==player.spawnSequence || prev.pulseSequence+1!==player.pulseSequence ||
      use.pulseSequence!==player.pulseSequence || use.slot!==q.slot || prev.activeSlot!==q.slot ||
      now.length!==16 || prior.length!==16)throw Error('Broken pulse sequence');
  for(const p of now){
    const a=gait[p.id];
    p.walkAmount=q.policy==='walk'?a?.walkAmount||0:0;
    p.walkPhase=q.policy==='walk'?a?.walkPhase||0:0;
  }
  const others=now.filter(p=>p.id!==q.seat);
  const messages=[],audio={play:name=>messages.push(name)};
  const step=(players,ms)=>feedback.update({players,roundId:'receipt',phase:'playing'},q.seat,audio,ms);
  const render=ms=>{
    depot.lastView=null;
    view.render(player,others,player.yaw,ms,true,[],[],[],null);
    if(canvas.width!==640 || canvas.height!==360 || !!view.software===gpu || depot.gl.getError())
       throw Error('Raster mismatch');
  };
  const read=()=>ctx.getImageData(0,0,640,360).data;
  const diff=(a,b)=>{
    let pixels=0,l=640,u=360,r=-1,v=-1,peak=0;
    for(let i=0;i<a.length;i+=4){
      const d=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]));
      if(!d)continue;
      const x=(i/4)%640,y=Math.floor(i/2560);
      pixels++;l=Math.min(l,x);r=Math.max(r,x);u=Math.min(u,y);v=Math.max(v,y);peak=Math.max(peak,d);
    }
    return {pixels,peak,bbox:pixels?[l,u,r-l+1,v-u+1]:null};
  };
  const faces=feedback.faces,hud=feedback.drawHit,stroke=ctx.stroke;
  try {
    view.depot=gpu?depot:null;
    view.software=null;view.scoped=q.zoom===3;
    view.movement.reset();held.observe(null,t-51);feedback.reset();
    step(prior,t-50);held.observe(prev,t-50);
    step(now,t);
    if(feedback.shots.length!==1 || messages[0]!=='pulse')throw Error('Rejected launch');
    render(t);
    render(t+105);
    const full=read(),png=canvas.toDataURL().split(',')[1];
    feedback.faces=function(...args){
      const f=faces.apply(this,args);
      if(f.length!==24||f.slice(-8).some(a=>a.points.length!==4))throw Error('Unknown ring');
      return f.slice(0,-8);
    };
    render(t+105);
    const ring=diff(full,read());
    feedback.faces=faces;
    if(updated)feedback.drawHit=()=>{};
    else ctx.stroke=function(...args){
      if(this.lineWidth===2.5&&this.strokeStyle==='#a6fbff')return;
      return stroke.apply(this,args);
    };
    render(t+105);
    const marker=diff(full,read());
    return {png,ring,marker,messages,origin:feedback.shots[0].from,carrier:feedback.shots[0].carrierAnchored,
            motion:others.filter(p=>p.walkAmount>0).map(p=>p.id)};
  } finally{
    view.depot=depot;view.software=null;feedback.faces=faces;
    if(updated)feedback.drawHit=hud;
    ctx.stroke=stroke;
  }
}"""


def movement(page):
    timeline,_,rose,_=feeds()
    salt=[dict(tick=r['tick'],players=r['players']) for r in timeline[:16]]
    tracks={'salt':page.evaluate(MOTION,salt)}
    for site in ('north','shelf'):
        series=[]
        for t in range(7):
            r=rose['walk'][f'{site}/SS/{t}']
            actor=pose(r)['rival']
            series.append(dict(tick=t,players={actor['id']:dict(actor,spawnSequence=1)}))
        tracks[site]=page.evaluate(MOTION,series)
    return tracks


def render(stage,url,work,output):
    folder=work/stage
    records={}
    shots=b.read(folder/'room.json')['output']
    plans=b.read(folder/'trials.json')
    photos=output/'photos'/stage
    photos.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for world,policy in ((SALT,None),(ROSE,"idle"),(ROSE,"walk")):
            if not any(v['world']==world for v in plans.values()):continue
            # Fresh page per short batch avoids a Canvas backend change after repeated readbacks.
            page=browser.new_page(viewport=dict(width=640,height=360),reduced_motion='no-preference')
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(b.OPEN)
            revision=page.evaluate(LOAD,world)
            gait=movement(page)
            for tag,q in plans.items():
                if q['world']!=world or (policy and q['policy']!=policy):
                    continue
                s=shots[tag]
                assert revision==s['mapRevision']
                use=next(p['lastLongUse'] for p in s['now'] if p['id']==q['seat'])
                observed=dict(gait[q['site']][str(q['tick'])])
                if 'cross' in q:
                    observed.update(page.evaluate(MOTION,s['path'])['6'])
                for mode in MODES:
                    name=photo_name(q,tag,mode)
                    result=page.evaluate(DRAW,dict(q=q,state=s,gpu=mode=='webgl',
                        updated=stage=='after',gait=observed))
                    img=Image.open(io.BytesIO(base64.b64decode(result.pop('png')))).convert('RGB')
                    path=photos/name
                    img.save(path,lossless=True,method=1)
                    assert img.size==(640,360) and Image.open(path).convert('RGB').tobytes()==img.tobytes()
                    ring=result.pop('ring')
                    marker=result.pop('marker')
                    assert bool(marker['pixels'])==bool(q['victim'] and (stage=='after' or q['zoom']==1)),(name,marker)
                    assert result['messages']==(['pulse','long-hit'] if q['victim'] else ['pulse'])
                    if marker['pixels']:
                        assert marker['bbox'][2]<=34 and marker['bbox'][3]<=34, (name,marker)
                    records[name]=dict({k:v for k,v in q.items() if k!='seats'},engine=mode,sha256=b.sha(path),
                        ringPixels=ring['pixels'],ringBox=ring['bbox'],hudPixels=marker['pixels'],hudBox=marker['bbox'],
                        endpoint=[use[k] for k in ('x','y','z')],weapon=use['weaponId'],**result)
                b.write(folder/'photos.json',records)
                print(tag,ring,marker,flush=True)
            page.close()
    assert len(records)==len(plans)*2
# Replay exactly the same native pulses on transparent 640×360 contexts. This
# separates intrinsic cue pixels from blending against the actual background.
MASK="""async trials=>{
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const ctx=document.createElement("canvas").getContext('2d',{willReadFrequently:true});
  ctx.canvas.width=640;ctx.canvas.height=360;
  const result={};
  for(const [tag,{now,prior}] of Object.entries(trials)){
    const feedback=new LongEmitterFeedback(()=>[0,0,0]);
    const origin=now.find(p=>p.lastLongUse);
    const state=players=>({phase:'playing',players,roundId:'verify'});
    feedback.update(state(prior),origin.id,{play(){}},4450);
    feedback.update(state(now),origin.id,{play(){}},4500);
    ctx.clearRect(0,0,640,360);
    feedback.drawHit(ctx,4605,origin);
    const data=ctx.getImageData(0,0,640,360).data;
    const raw=await crypto.subtle.digest('SHA-256',data);
    const index=[];
    for(let i=3;i<data.length;i+=4)if(data[i])index.push(i>>2);
    result[tag]={pixels:index.length,sha256:Array.from(new Uint8Array(raw),u=>u.toString(16).padStart(2,'0')).join(''),
      axisClear:index.every(k=>k%640!==320&&Math.floor(k/640)!==180)};
  }
  return result;
}"""


def cue_test(url,work):
    output=b.read(work/'after'/'room.json')['output']
    output.update(b.read(work/'crossing'/'after'/'room.json')['output'])
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        masks=page.evaluate(MASK,output)
    for group in ('miss','hit'):
        chosen=[v for k,v in masks.items() if ('-miss-' in k)==(group=='miss')]
        assert all(m['axisClear'] and bool(m['pixels'])==(group=='hit') for m in chosen)
        assert all(m==chosen[0] for m in chosen)
        print(group,len(chosen),chosen[0],flush=True)
    b.write(work/'cue.json',masks)


def compare(a,bp):
    with Image.open(a) as left,Image.open(bp) as right:
        assert left.size==right.size==(640,360)
        delta=ImageChops.difference(left.convert('RGB'),right.convert('RGB'))
        r,g,blue=delta.split()
        mask=ImageChops.lighter(ImageChops.lighter(r,g),blue)
        box=mask.getbbox()
        return dict(pixels=640*360-mask.histogram()[0],peak=mask.getextrema()[1],
                    bbox=None if box is None else [box[0],box[1],box[2]-box[0],box[3]-box[1]])


def seal(work,output,masks,extra=False):
    tests=crossing_trials() if extra else queries()
    snapshots={}
    photos={}
    builds={}
    for stage in STAGES:
        root=work/stage
        room=b.read(root/'room.json')
        rows=room['output']
        assert len(tests)==len(rows)==(4 if extra else 36) and tests==b.read(root/'trials.json')
        builds[stage]=dict(server=room['server'],revisions={v['world']:rows[k]['mapRevision'] for k,v in tests.items()})
        data=photos[stage]=b.read(root/'photos.json')
        disk=output/'photos'/stage
        assert len(data)==len(tests)*2 and set(data)=={p.name for p in disk.glob('*.webp')}
        for tag,test in tests.items():
            r=rows[tag]
            assert r['mapRevision']==builds[stage]['revisions'][test['world']]
            pulses={k:r[k] for k in ('prior','now')}
            if extra:
                path=r['path']
                assert len(path)==7 and abs(path[-1]['players']['c2']['x']-22+.15*test['cross'])<1e-8
                pulses['path']=path
            if stage=='before':
                snapshots[tag]=pulses
            assert snapshots[tag]==pulses
            for mode in MODES:
                name=photo_name(test,tag,mode)
                m=data[name]
                assert b.sha(disk/name)==m['sha256']
                assert (test['zoom']==1)==m['carrier']
                assert bool(m['hudPixels'])==bool(m['victim'] and (stage=='after' or test['zoom']==1))
                assert m['hudBox'] is None or max(m['hudBox'][2:])<=34
                assert m['site']==test['site'] and m['victim']==test['victim']
                assert bool(m['ringPixels'])!=bool(m['victim']),name
                if stage=='after' and m['victim']:
                    assert m['hudBox']==[303,163,34,34],name
                if extra:
                    assert {'c2','c5'}<=set(m['motion']) and m['victim']=='c2'
                if m['policy']=='idle':
                    assert not m['motion']
                elif m['kind']=='open':
                    assert m['aim'] in m['motion']
    deltas={}
    for name,old in photos['before'].items():
        current=photos['after'][name]
        for field in old.keys()-{'sha256','hudPixels','hudBox'}:
            assert old[field]==current[field],(field,name)
        change=deltas[name]=compare(*(output/'photos'/stage/name for stage in STAGES))
        assert bool(change['pixels'])==bool(old['victim']),name
        if change['pixels']:
            assert change['bbox']==[303,163,34,34],(name,change)
    masks={k:masks[k] for k in tests}
    archive=output/'snapshots.json.gz'
    archive.write_bytes(gzip.compress(json.dumps(snapshots,separators=(',',':')).encode(),mtime=0))
    b.write(output/'receipt.json',dict(photos=photos,delta=deltas,marker=masks,builds=builds,inputs=feeds()[-1],
        width=640,height=360,ageMs=105,sameSnapshots=True,shotsPerBuild=len(tests),sha256=b.sha(archive)))
    print('Paired frames',len(deltas),'central changes',sum(bool(d['pixels']) for d in deltas.values()))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=(*STAGES,'seal'))
    p.add_argument('package',nargs='?',type=Path)
    p.add_argument('url',nargs='?')
    p.add_argument('--out',type=Path,default=WORK/'verified')
    p.add_argument('--work',type=Path,default=WORK)
    args=p.parse_args()
    if args.stage=='seal':
        masks=b.read(args.work/'cue.json')
        expected={**queries(),**crossing_trials()}
        assert set(expected)==set(masks)
        assert len({m['sha256'] for m in masks.values()})==2
        for key,trial in expected.items():
            assert masks[key]['axisClear'] and bool(masks[key]['pixels'])==bool(trial['victim'])
        seal(args.work,args.out,masks)
        seal(args.work/'crossing',args.out/'crossing',masks,True)
    elif not args.url or args.package is None:
        p.error('Supply publication path and local server URL')
    else:
        native(args.package,args.stage,args.work)
        render(args.stage,args.url,args.work,args.out)
        native(args.package,args.stage,args.work/'crossing',True)
        render(args.stage,args.url,args.work/'crossing',args.out/'crossing')
        if args.stage=='after':
            cue_test(args.url,args.work)
