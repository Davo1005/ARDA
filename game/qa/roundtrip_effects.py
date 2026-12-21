"""Replay occupied room receipts through the actual client impact, audio and rendering paths."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess

QA=Path(__file__).resolve().parent
OUT=QA.parent/'verification/arda-worlds/roundtrip/effects'
WORK=Path('.local-check/roundtrip-effects')
SIDES=('before','after')


def read(path):
    return json.loads(path.read_bytes())


def write(path,value):
    path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf8')


def native(package,folder):
    import wickflash_edges as w
    folder.mkdir(exist_ok=True,parents=True)
    # Use the existing real shot fixtures. Capture the accompanying public
    # impact history too, replacing generated player IDs with the same aliases.
    src=(QA/'wickflash_edges.cs').read_text()
    anchor='output[key]=new {world.MapRevision,prior,now,path};'
    assert src.count(anchor)==1
    src=src.replace(anchor,'''var impacts=JsonSerializer.SerializeToNode(Recent(room))!.AsArray();
    foreach(var item in impacts){
        var i=item!;
        i["sourceId"]=aliases[i["sourceId"]!.ToString()];
        i["targetId"]=aliases[i["targetId"]!.ToString()];
        i["id"]="round:"+i["sequence"]!.ToString();
    }
    output[key]=new {world.MapRevision,prior,now,impacts};''')+'''
[UnsafeAccessor(UnsafeAccessorKind.Method,Name="RecentDeviceImpacts")]
static extern object[] Recent(GameRoom room);
'''
    project=(QA/'wickflash_edges.csproj').read_text().replace(
        'Include="BotNavigationChecks/',f'Include="{QA.as_posix()}/BotNavigationChecks/')
    (folder/'wickflash_edges.cs').write_text(src)
    (folder/'room.csproj').write_text(project)
    write(folder/'trials.json',w.queries())
    app=folder/'app'
    subprocess.run(['dotnet','build',str(folder/'room.csproj'),'-c','Release',
          '-p:Publication='+str(package.resolve()),'--artifacts-path',str((folder/'obj').resolve()),
          '-o',str(app.resolve()),'-v:q'],check=True)
    subprocess.run(['dotnet',str(app/'BotNavigationChecks.dll'),str(package.resolve()),
          str(folder/'trials.json'),str(folder/'room.json')],check=True)
    rows=read(folder/'room.json')['output']
    assert len(rows)==36 and all(len(r['impacts'])==(0 if 'miss' in k else 1) for k,r in rows.items())
    print('Captured',len(rows),'occupied native shots',flush=True)



SETUP="""async () => {
  const {GameAudio}=await import('/game-audio.js');
  document.body.innerHTML='<button>Start audio</button><input type="checkbox" id="sector-bed"><input type="checkbox" id="sector-steps">';
  window.audio=new GameAudio();
  document.querySelector('button').addEventListener('click',e=>window.started=audio.activate(e));
}"""

AUDIO="""async ({rows})=>{
  const {GameAudio}=await import('/game-audio.js');
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const {DeviceImpacts}=await import('/device-impacts.js');
  const {sectors}=await import('/assets/sector-profiles.js');
  const {audio}=window;
  const assert=(ok,label)=>{if(!ok)throw Error(label)};
  assert(await window.started,'activation');
  const env=audio.environment;
  const feedback=new LongEmitterFeedback(p=>[p.x,p.y+1,p.z]);
  const device=new DeviceImpacts();
  const cueLog=[];
  addEventListener('prism:audio-cue',e=>cueLog.push(e.detail));
  function run(r,who,checkFaces=true){
    audio.reset();feedback.reset();device.reset();
    cueLog.length=0;
    const id=r.now.find(p=>p.lastLongUse).id;
    const self=r.now.find(p=>p.id===who);
    const step=(players,impacts,now,phase='playing')=>{
      const state={phase,roundId:'round',scores:{cyan:0,amber:0},players,deviceImpacts:impacts};
      audio.update(state,who,device.update(state,who));
      feedback.update(state,who,audio,now);
    };
    step(r.prior,[],5);
    assert(!cueLog.length,'ghost on join');
    step(r.now,r.impacts,55);
    const count=cueLog.length;
    step(r.now,r.impacts,80);
    assert(cueLog.length===count && feedback.shots.length===1,'duplicate trigger');
    for(const e of cueLog){
      const dx=e.x-self.x,dz=e.z-self.z,d=Math.hypot(dx,e.y-self.y,dz);
      const pan=d?(dx*Math.cos(self.yaw)-dz*Math.sin(self.yaw))/d:0;
      assert(e.listenerId===who && e.volume===audio.volume && Math.abs(e.pan-pan)<1e-5 &&
        Math.abs(e.gain-.68/(1+(d/6)**2))<1e-5,'listener mix');
    }
    if(checkFaces){
      const contact=r.now.find(p=>p.id===id).lastLongUse.outcome==='hit';
      const hud=document.createElement('canvas').getContext('2d',{willReadFrequently:true});
      hud.canvas.width=hud.canvas.height=60;
      for(const [age,n] of [[0,16],[84,16],[85,24],[174,24],[175,24],[219,24],[220,8],[229,8],[230,0]]){
        assert(feedback.faces(55+age).length===n,'cue age '+age);
        hud.clearRect(0,0,60,60);
        feedback.drawHit(hud,55+age,self);
        const visible=hud.getImageData(0,0,60,60).data.some((x,i)=>i%4===3&&x>0);
        assert(visible===(who===id && contact && age<175),'marker age '+age);
      }
      assert(feedback.shots.length===0,'old beam');
    }
    return cueLog.map(e=>e.cue);
  }
  const room={scene:{atmosphere:sectors['salt-archive']},sheltered:false};
  const walk=()=>{
    for(let i=0;i<6;i++)env.update(room,{id:'test',x:.41*i,y:0,z:6,grounded:true,spawnSequence:2},0,true);
    return [env.sources.length,env.strikes.size];
  };
  const defaults={bed:env.bed,steps:env.steps,volume:audio.volume,muted:audio.muted,walk:walk()};
  assert(!env.bed&&!env.steps&&!env.sources.length&&!env.strikes.size,'default background');
  const history={};
  for(const [tag,r] of Object.entries(rows)){
    const p=r.now.find(p=>p.lastLongUse),victim=p.lastLongUse.targetId;
    for(const listener of [p.id,victim,'c4'].filter(Boolean)){
      const role=listener===p.id?'local':listener===victim?'target':'witness';
      const key=(victim?'hit':'miss')+'-'+role;
      const events=run(r,listener);
      const record=history[key]??={count:0,events};
      assert(events.join()===record.events.join(),'inconsistent audio '+key);
      record.count++;
    }
  }
  const test=rows['salt-idle-open-1x'];
  // Coalesced updates retain one earlier shot. The latest has its own receipt.
  const pair=structuredClone(test),p=pair.now.find(p=>p.id==='a2');
  p.pulseSequence=p.lastLongUse.pulseSequence=2;
  pair.impacts.push({...pair.impacts[0],id:'round:2',sequence:2,pulseSequence:2});
  const coalesced=run(pair,'a2');
  // Another player's release and damage must still reach the ordinary device path.
  const other=structuredClone(test),actor=other.now.find(p=>p.id==='a1');
  actor.pulseSequence=1;
  other.impacts.push({...other.impacts[0],id:'round:2',sequence:2,sourceId:actor.id,sourceSpawnSequence:actor.spawnSequence,
    slot:2,deviceKey:'compact-emitter',skinId:'compact-emitter-base'});
  const unrelated=run(other,'a2');
  const altered={};
  for(const [key,value] of Object.entries({skinId:'other-finish',slot:18,deviceKey:'five-seven',targetId:'c2'})){
    const changed=structuredClone(test);
    changed.impacts[0][key]=value;
    altered[key]=run(changed,'a2');
  }
  const transitions={};
  for(const who of ['a2','c4','c5']){
    const log=[],relay=new LongEmitterFeedback(shooter=>[shooter.x,shooter.y+1,shooter.z]);
    const push=(players,ms,roundId='A')=>relay.update({phase:'playing',roundId,players},who,
       {play:cue=>log.push(cue)},ms);
    push(test.prior,0);
    push(test.now,50);
    push(test.now,140);
    const counts=[relay.faces(269).length];
    push(pair.now,270);
    counts.push(relay.faces(270).length,relay.faces(280).length);
    const switched=structuredClone(pair.now);
    switched.find(p=>p.id==='a2').activeSlot=18;
    push(switched,290);
    assert(relay.localHitAt===-Infinity,'switch kept a stale HUD');
    counts.push(relay.faces(500).length);
    push(pair.now,600,'B');
    counts.push(relay.faces(605).length);
    transitions[who]={counts,log};
  }
  audio.setMuted(true);
  const muted=run(test,'a2');
  audio.setMuted(false);
  audio.setVolume(0);
  const zero=run(test,'a2');
  audio.setVolume(.37);
  const restored=run(test,'a2');
  audio.reset();
  document.querySelector('#sector-steps').click();
  const steps=walk();
  document.querySelector('#sector-bed').click();
  const together=walk();
  audio.setMuted(true);
  const stopped=walk();
  const reopened=new GameAudio();
  const preferences={muted:reopened.muted,volume:reopened.volume,steps:reopened.environment.steps,bed:reopened.environment.bed};
  await audio.context.close();
  return {defaults,history,transitions,coalesced,unrelated,altered,muted,zero,restored,steps,together,stopped,preferences};
}"""


def sound(browser,url,folder):
    page=browser.new_page()
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'/health')
    page.evaluate(SETUP)
    page.locator('button').click()
    data=page.evaluate(AUDIO,dict(rows=read(folder/'room.json')['output']))
    assert not errors,errors
    write(folder/'audio.json',data)
    page.close()
    print(folder.name,'audio',data['history'],flush=True)

DRAW="""async ({q,state,observer,save,engine,walk})=>{
  const {canvas,ctx,heldDevice:held,longEmitterFeedback:feedback}=view;
  const {prior,now,impacts}=state;
  const t=4500+1000*q.tick/60;
  const source=now.find(p=>p.id===q.seat), use=source.lastLongUse;
  const observerId=observer==='witness'?'c4':observer==='blocked'?'a4':observer==='target'?q.victim:q.seat;
  const player=now.find(p=>p.id===observerId), prev=prior.find(p=>p.id===observerId);
  const yaw=observer==='local'?player.yaw:Math.atan2(source.x-player.x,source.z-player.z);
  const peers=now.filter(p=>p.id!==player.id);
  for(const p of peers){
    const track=walk[p.id];
    p.walkAmount=track?.walkAmount||0;
    p.walkPhase=track?.walkPhase||0;
  }
  view.movement.reset();
  held.observe(null,t-55);
  held.observe(prev,t-50);
  feedback.reset();
  const sounds=[];
  const update=(players,at)=>feedback.update({players,phase:'playing',roundId:'round'},
    player.id,{play:name=>sounds.push(name)},at);
  view.scoped=observer==='local' && q.zoom===3;
  update(prior,t-50);
  update(now,t);
  update(now,t+1);
  if(feedback.shots.length!==1 || sounds.length!==1+impacts.length)throw Error('shot lifecycle');
  const render=(age)=>{
    if(view.depot)view.depot.lastView=null;
    view.render(player,peers,yaw,t+age,true,[],[],[],null);
    if(canvas.width!==640 || canvas.height!==360 || !!view.software!==(engine==='canvas') ||
       view.depot?.gl.getError())throw Error('renderer');
  };
  const pixels=()=>ctx.getImageData(0,0,640,360).data;
  const diff=(a,b)=>{
    let changed=0,left=640,top=360,right=-1,bottom=-1;
    for(let i=0;i<a.length;i+=4){
      if(a[i]===b[i] && a[i+1]===b[i+1] && a[i+2]===b[i+2])continue;
      const x=(i/4)%640,y=Math.floor(i/2560);
      changed++;
      left=Math.min(left,x);right=Math.max(right,x);
      top=Math.min(top,y);bottom=Math.max(bottom,y);
    }
    return [changed,right<0?0:right-left+1,bottom<0?0:bottom-top+1];
  };
  const faces=feedback.faces,hud=feedback.drawHit;
  try{
    render(0);
    render(105);
    const full=pixels(), photo=save?canvas.toDataURL('image/jpeg',.94).split(',')[1]:null;
    const shot=feedback.shots[0];
    feedback.faces=function(...args){return faces.apply(this,args).slice(0,-8)};
    render(105);
    const ring=diff(full,pixels());
    feedback.faces=()=>[];
    render(105);
    const all=diff(full,pixels());
    feedback.faces=faces;
    feedback.drawHit=()=>{};
    render(105);
    const marker=diff(full,pixels());
    feedback.drawHit=hud;
    render(105);
    if(diff(full,pixels())[0])throw Error('uncontrolled pixel drift');
    const digest=await crypto.subtle.digest('SHA-256',full);
    return {photo,marker,ring,all,source:shot.from,target:shot.to,carrier:shot.carrierAnchored,
      digest:Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join('')};
  }finally{
    feedback.faces=faces;
    feedback.drawHit=hud;
  }
}"""

PHOTOS={
    ('north-idle-miss-1x','local','webgl'):'rosevault-near',
    ('north-idle-miss-3x','local','webgl'):'rosevault-scope',
    ('shelf-idle-miss-3x','local','canvas'):'rosevault-shelf',
    ('salt-idle-miss-3x','local','webgl'):'salt-cover',
    ('salt-idle-open-3x','local','webgl'):'salt-hit',
    ('salt-idle-hit-1x','witness','webgl'):'salt-witness',
    ('north-idle-hit-1x','target','webgl'):'rosevault-contact',
}


def capture(browser,url,folder):
    import wickflash_edges as w
    shots=read(folder/'room.json')['output']
    trials=read(folder/'trials.json')
    records={}
    for world in (w.ROSE,w.SALT):
        page=browser.new_page(viewport=dict(width=640,height=360))
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url+'/health')
        # Pin the composite canvas to the readback path from frame one. Chrome can
        # otherwise migrate this canvas midway through the four controlled redraws.
        setup=w.b.OPEN.replace('window.view=new ArenaView(canvas);',
              'canvas.getContext("2d",{alpha:false,willReadFrequently:true});window.view=new ArenaView(canvas);')
        page.evaluate(setup)
        revision=page.evaluate(w.LOAD,world)
        tracks=w.movement(page)
        for engine in ('webgl','canvas'):
            if engine=='canvas':
                page.evaluate('window.oldDepot=view.depot;view.depot=null')
            for tag,q in trials.items():
                if q['world']!=world:
                    continue
                if q['policy']=='walk' and q['site']!='salt':
                    continue
                assert revision==shots[tag]['mapRevision']
                walk=tracks[q['site']][str(q['tick'])] if q['policy']=='walk' else {}
                roles=['local']
                if tag in ('north-idle-hit-1x','salt-idle-open-1x'):
                    roles.append('target')
                if tag in ('salt-idle-hit-1x','salt-idle-miss-1x','salt-walk-open-1x'):
                    roles.extend(('witness','blocked'))
                if tag in ('north-idle-miss-3x','salt-idle-open-3x'):
                    roles.append('reduce')
                for role in roles:
                    name=PHOTOS.get((tag,role,engine))
                    if role=='reduce':
                        page.emulate_media(reduced_motion='reduce')
                    observer='local' if role=='reduce' else role
                    result=page.evaluate(DRAW,dict(q=q,state=shots[tag],observer=observer,save=bool(name),
                                                  engine=engine,walk=walk))
                    if role=='reduce':
                        page.emulate_media(reduced_motion='no-preference')
                    photo=result.pop('photo')
                    if name:
                        (folder/(name+'.jpg')).write_bytes(b64decode(photo))
                    records[tag+'/'+role+'/'+engine]=result
            print(folder.name,world,engine,len(records),flush=True)
            write(folder/'views.json',records)
        assert not errors,errors
        page.close()

def pair(work,out):
    out.mkdir(parents=True,exist_ok=True)
    def load(name):
        return [read(work/side/(name+'.json')) for side in SIDES]
    earlier,current=load('room')
    shots=earlier['output']
    assert shots==current['output']
    before,after=load('views')
    assert before.keys()==after.keys()
    summary={}
    for tag,data in shots.items():
        actor=next(p for p in data['now'] if p['lastLongUse'])
        use=actor['lastLongUse']
        distance=math.hypot(use['x']-actor['x'],use['z']-actor['z'])
        summary[tag]=[actor['id'],use['targetId'],use['slot'],round(distance,3)]
    views={}
    for key,old in before.items():
        new=after[key]
        assert old['source']==new['source'] and old['target']==new['target']
        assert old['carrier']==new['carrier']
        def measures(row):
            return [*row['ring'],row['all'][0],*row['marker']]
        views[key]=[measures(old),measures(new),old['digest']==new['digest']]
    photos={}
    for side in SIDES:
        for name in PHOTOS.values():
            image=(work/side/(name+'.jpg')).read_bytes()
            label=f'{side}-{name}.jpg'
            (out/label).write_bytes(image)
            photos[label]=sha256(image).hexdigest()
    receipt=sha256(json.dumps(shots,sort_keys=True).encode()).hexdigest()
    report=dict(browser=load('meta')[0]['browser'],servers=[earlier['server'],current['server']],
        sharedReceipts=receipt,shots=summary,audio=dict(zip(SIDES,load('audio'))),views=views,photos=photos)
    write(out/'effects.json',report)


def verify(out):
    report=read(out/'effects.json')
    assert len(report['shots'])==36 and len(report['views'])==68
    assert sum(a[1] is None for a in report['shots'].values())==12
    assert len(report['sharedReceipts'])==64
    remote=0
    for key,(old,new,equal) in report['views'].items():
        tag,role,renderer=key.split('/')
        hit=report['shots'][tag][1] is not None
        assert renderer in ('webgl','canvas')
        if role in ('target','witness','blocked'):
            remote+=1
            assert old==new and equal,key
            assert (new[3]==0)==(role=='blocked'),key
        elif not hit:
            assert new[0]>0 and max(new[1:3])<=18 and new[0]<old[0],key
            assert 0<new[3]<old[3],key
        assert old[4:]==new[4:],key
        for row in (old,new):
            mark=hit and role in ('local','reduce')
            assert bool(row[4])==mark and max(row[5:])<=34,key
    assert remote==16
    generic=['pulse','contact']
    direct=['pulse','long-hit']
    for side,trial in report['audio'].items():
        expected=generic+direct if side=='before' else direct
        assert trial['defaults']==dict(bed=False,steps=False,volume=.65,muted=False,walk=[0,0])
        assert not trial['muted'] and not trial['zero'] and trial['restored']==expected
        assert trial['steps']==[0,1] and trial['together']==[3,1] and trial['stopped']==[0,0]
        assert trial['preferences']==dict(steps=True,bed=True,muted=True,volume=.37)
        for role,test in trial['history'].items():
            hit=role.startswith('hit')
            assert test==dict(count=24 if hit else 12,events=expected if hit else ['pulse'])
        assert sum(t['count'] for t in trial['history'].values())==96
        assert all(t==dict(counts=[24,24,16,0,0],log=direct*2) for t in trial['transitions'].values())
        combined=['pulse','pulse','contact','contact']+direct if side=='before' else generic+direct
        assert trial['coalesced']==trial['unrelated']==combined
        assert all(v==generic+direct for v in trial['altered'].values())
    assert len(report['photos'])==14
    for name,digest in report['photos'].items():
        assert sha256((out/name).read_bytes()).hexdigest()==digest
    print('Verified 36 native cases, 68 paired views, 96 listener checks per build, 7 photo pairs')



def collect(package,folder):
    from frontline_load_check import local_build
    from playwright.sync_api import sync_playwright
    native(package,folder)
    with local_build(package) as origin,sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        sound(browser,origin,folder)
        capture(browser,origin,folder)
        write(folder/'meta.json',{'browser':browser.version})


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=OUT)
    parser.add_argument('--work',type=Path,default=WORK)
    commands=parser.add_subparsers(dest='task',required=True)
    replay=commands.add_parser('collect')
    replay.add_argument('before',type=Path)
    replay.add_argument('after',type=Path)
    commands.add_parser('pair')
    commands.add_parser('verify')
    args=parser.parse_args()
    if args.task=='collect':
        for side,package in zip(SIDES,(args.before,args.after)):
            collect(package,args.work/side)
    if args.task!='verify':
        pair(args.work,args.out)
    verify(args.out)
