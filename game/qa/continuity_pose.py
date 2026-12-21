"""Continuity · isolate remote pose changes in occupied room snapshots."""
import argparse
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import json
import subprocess

QA=Path(__file__).resolve().parent
OUT=QA.parent/'verification/arda-worlds/continuity/pose'
WORK=Path('.local-check/continuity-final/pose')


def native(package):
    import wickflash_edges as w
    seeds=w.queries()
    trials={}
    for site,observer,seed,slots in [
        ('north','c1','north-idle-hit-1x',range(18,35)),
        ('edge','c1','north-idle-open-1x',[19,27]),
        ('witness','c4','salt-idle-hit-1x',[19,27]),
        ('blocked','a4','salt-idle-hit-1x',[19,27]),
    ]:
        for slot in slots:
            trials[f'{site}-{slot}']=dict(seeds[seed],observer=observer,slot=slot)
    # Reuse the occupied 8v8 fixture, pin the observer loadout and capture one
    # authoritative shot, reload, crouch, cancel, restore, then complete.
    folder=WORK
    folder.mkdir(exist_ok=True,parents=True)
    src=(QA/'wickflash_edges.cs').read_text()
    src=src.replace('JsonArray Public(){','JsonArray Public(double ms=0){').replace(
        'Players(room,TimeSpan.Zero)','Players(room,TimeSpan.FromMilliseconds(ms))')
    src=src[:src.index('    var prior=Public();')]+'''
    fixture[q["observer"]!.ToString()].Loadout.Equip(27);
    if(key.StartsWith("edge-")) actor.SetInput(0,0,actor.Yaw+1.15);
    var d=FirearmProfile.For(slot).ReloadMs;
    var prior=Public();
    room.Apply(actor,new ClientCommand("pulse",null,null,null));
    var fired=Public();
    room.Apply(actor,new ClientCommand("reload",null,null,null));
    var start=Public();
    var half=Public(d/2d);
    actor.SetMovementInput(0,0,actor.Yaw,true,false);
    var low=Public(d/2d);
    actor.SetMovementInput(0,0,actor.Yaw,false,false);
    actor.Loadout.Equip(35);
    var knife=Public(d/2d);
    actor.Loadout.Equip(slot);
    var back=Public(d/2d);
    room.Apply(actor,new ClientCommand("reload",null,null,null));
    actor.Loadout.ActiveMagazine!.Advance(TimeSpan.FromMilliseconds(d));
    var done=Public(d);
    output[key]=new {world.MapRevision,prior,fired,start,half,low,knife,back,done};
'''+src[src.index('}\nFile.WriteAllText'):]
    project=(QA/'wickflash_edges.csproj').read_text().replace(
        'Include="BotNavigationChecks/',f'Include="{QA.as_posix()}/BotNavigationChecks/')
    (folder/'wickflash_edges.cs').write_text(src)
    (folder/'room.csproj').write_text(project)
    (folder/'trials.json').write_text(json.dumps(trials))
    app=folder/'app'
    subprocess.run(['dotnet','build',str(folder/'room.csproj'),'-c','Release',
          '-p:Publication='+str(package.resolve()),'--artifacts-path',str((folder/'obj').resolve()),
          '-o',str(app.resolve()),'-v:q'],check=True)
    subprocess.run(['dotnet',str(app/'BotNavigationChecks.dll'),str(package.resolve()),
          str(folder/'trials.json'),str(folder/'room.json')],check=True)
    snapshots=json.loads((folder/'room.json').read_bytes())
    for tag,trial in trials.items():
        row=snapshots['output'][tag]
        def actor(key):
            return next(p for p in row[key] if p['id']==trial['seat'])
        assert actor('knife')['activeSlot']==35 and not actor('back')['longAmmo']['reloading']
        assert actor('low')['crouching'] and actor('half')['longAmmo']['reloading']
        assert actor('done')['longAmmo']['reloadCompletedSequence']==1
        assert actor('half')['activeSlot']==trial['slot'] and actor('fired')['pulseSequence']==1
    return trials,snapshots

def mask_weapon(source):
    # Foilmark's per-joint triangle count, extended to the software face loop.
    edits=[
        ('return {id:part.id,pivot:part.pivot,parent,vertices,faces,',
         'return {id:part.id,pivot:part.pivot,parent,propBase:part.mesh.propBase,vertices,faces,'),
        ('gl.drawArrays(gl.TRIANGLES,joint.first,joint.count);', '''if(window.maskActor===rival.id && joint.propBase!=null){
          const base=joint.faces.slice(0,joint.propBase).reduce((n,face)=>n+3*(face.indices.length-2),0);
          gl.drawArrays(gl.TRIANGLES,joint.first,base);
        }else gl.drawArrays(gl.TRIANGLES,joint.first,joint.count);'''),
        ('for(const face of joint.faces){', '''for(const face of window.maskActor===rival.id && joint.propBase!=null ?
            joint.faces.slice(0,joint.propBase) : joint.faces){''')]
    for old,new in edits:
        assert source.count(old)==1,old
        source=source.replace(old,new)
    return source


REPLAY="""async ({q,state,engine,capture,short})=>{
  const {canvas,ctx}=view;
  const source=state.prior.find(p=>p.id===q.seat);
  const player=state.prior.find(p=>p.id===q.observer);
  const yaw=Math.atan2(source.x-player.x,source.z-player.z);
  const diff=(a,b)=>{
    let n=0;
    for(let i=0;i<a.length;i++) n+=a[i]!==b[i];
    return n;
  };
  const draws={},photos={},results={};
  async function render(stage,zoom){
    window.maskActor=stage==='bare'||stage==='reloadBare'?source.id:null;
    const group=stage==='off'?state.prior.filter(p=>p.id!==source.id):
        stage==='bare'?state.prior:stage==='reloadBare'?state.half:state[stage];
    const peers=group.filter(p=>p.id!==player.id);
    view.movement.reset();
    view.longEmitterFeedback.reset();
    view.heldDevice.observe(null,4440);
    view.heldDevice.observe(player,4450);
    view.scoped=zoom===3;
    if(view.depot)view.depot.lastView=null;
    view.render(player,peers,yaw,4500,true,[],[],[],null);
    if(canvas.width!==640 || canvas.height!==360 || !!view.software!==(engine==='canvas') ||
       view.depot?.gl.getError())throw Error('renderer');
    const data=new Uint32Array(ctx.getImageData(0,0,640,360).data.buffer);
    draws[stage+zoom]=data;
    if(capture && stage==='half')photos['x'+zoom]=canvas.toDataURL('image/jpeg',.96).split(',')[1];
    const hash=await crypto.subtle.digest('SHA-256',data);
    return Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('');
  }
  const hashes={};
  for(const z of [1,3]){
    for(const key of short?['prior','half','knife','bare','reloadBare']:['prior','bare','reloadBare','off','fired','start','half','low','knife','back','done']){
      hashes[key+z]=await render(key,z);
    }
    const test=(k1,k2)=>diff(draws[k1+z],draws[k2+z]);
    results[z]={reload:test('prior','half'),switch:test('prior','knife'),
       weapon:test('prior','bare'),liftedWeapon:test('half','reloadBare')};
    if(!short)Object.assign(results[z],{body:test('prior','off'),crouch:test('half','low'),
       shot:test('prior','fired'),start:test('prior','start'),cancel:test('prior','back'),finish:test('prior','done')});
  }
  const restore=await render('half',1);
  if(hashes.half1!==restore || hashes.half3===restore)throw Error('zoom');
  return {results,photos,hashes};
}"""


def collect(browser,url,package,trials,snapshots,mode):
    import wickflash_edges as w
    rows={}
    source=(package/'wwwroot/world-renderer.js').read_bytes().decode('utf8')
    for world in (w.ROSE,w.SALT):
        page=browser.new_page(viewport=dict(width=640,height=360))
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        intercepted=[]
        def intercept(route):
            intercepted.append(1)
            body=mask_weapon(source)
            route.fulfill(status=200,content_type='text/javascript',body=body)
        from foilmark_emitter import intercept as mark_base
        page.route('**/loadout-model.js*',mark_base)
        page.route('**/world-renderer.js*',intercept)
        page.goto(url+'/health')
        setup=w.b.OPEN.replace('window.view=new ArenaView(canvas);',
              'canvas.getContext("2d",{alpha:false,willReadFrequently:true});window.view=new ArenaView(canvas);')
        page.evaluate(setup)
        revision=page.evaluate(w.LOAD,world)
        assert intercepted
        for engine in ('webgl','canvas'):
            if engine=='canvas':
                page.evaluate('window.oldDepot=view.depot;view.depot=null')
            for tag,q in trials.items():
                if q['world']!=world:
                    continue
                state=snapshots['output'][tag]
                assert revision==state['mapRevision']
                for reduced in ([False,True] if tag in ('north-19','north-18') else [False]):
                    page.emulate_media(reduced_motion='reduce' if reduced else 'no-preference')
                    key=f'{engine}-{tag}'+('-reduce' if reduced else '')
                    row=page.evaluate(REPLAY,dict(q=q,state=state,engine=engine,
                        capture=not reduced and q['slot'] in [18,19,27],short=q['slot'] not in (18,19,27)))
                    for zoom,data in row.pop('photos').items():
                        (WORK/f'{mode}-{key}-{zoom}.jpg').write_bytes(b64decode(data))
                    if tag in ('north-18','edge-19','witness-27','blocked-19'):
                        row['timeline']=page.evaluate(TIMELINE,dict(q=q,state=state))
                    rows[key]=row
            print(mode,world,engine,flush=True)
        page.close()
        assert not errors,errors
    (WORK/f'{mode}.json').write_text(json.dumps(rows))
    return rows

TIMELINE="""async ({q,state})=>{
  const {RemotePlayers}=await import('/rival-motion.js');
  const remote=new RemotePlayers();
  const feedback=view.longEmitterFeedback;
  view.movement.reset();
  view.heldDevice.observe(null,0);
  feedback.reset();
  const sounds=[];
  const self=q.observer;
  const source=state.prior.find(p=>p.id===q.seat);
  const d=source.longAmmo.reloadDurationMs;
  const samples={};
  const hash=async()=>{
    const bytes=view.ctx.getImageData(0,0,640,360).data;
    const h=await crypto.subtle.digest('SHA-256',bytes);
    return Array.from(new Uint8Array(h),x=>x.toString(16).padStart(2,'0')).join('');
  };
  for(const [stage,ms] of [['prior',0],['fired',50],['start',100],['half',100+d/2],['low',150+d/2],
           ['knife',200+d/2],['back',250+d/2],['done',250+1.5*d]]){
    const players=state[stage], now=4500+ms;
    remote.observe(players,self,now,[],'one');
    feedback.update({players,phase:'playing',roundId:'one'},self,{play:name=>sounds.push(name)},now);
    const player=players.find(p=>p.id===self), peers=remote.sample(players,now);
    const actor=peers.find(p=>p.id===source.id);
    if(actor.longAmmo?.reloading!==players.find(p=>p.id===actor.id).longAmmo?.reloading)
      throw Error('reload dropped');
    const yaw=Math.atan2(actor.x-player.x,actor.z-player.z);
    async function frame(scoped){
      view.scoped=scoped;
      view.render(player,peers,yaw,now,true,[],[],[],null);
      if(view.depot?.gl.getError())throw Error('gl');
      return hash();
    }
    const close=await frame(true);
    if(stage==='half'||stage==='knife'){
      const wide=await frame(false);
      if(close===wide || close!==await frame(true))throw Error('stale zoom '+stage);
    }
    samples[stage]=close;
    if(stage==='fired'){
      if(feedback.shots.length!==1)throw Error('missing shot');
      samples.from=feedback.shots[0].from;
      samples.to=feedback.shots[0].to;
    }
    if(ms>=100+d/2 && feedback.shots.length)throw Error('stale trace');
  }
  if(sounds.filter(s=>s==='pulse').length!==1 ||
     sounds.filter(s=>s==='long-reload-complete').length!==1)throw Error('shot cues '+sounds);
  return {...samples,sounds};
}"""

def run(package,mode):
    from frontline_load_check import local_build
    from playwright.sync_api import sync_playwright
    trials,snapshots=native(package)
    meta=dict(server=snapshots['server'],
              renderer=sha256((package/'wwwroot/world-renderer.js').read_bytes()).hexdigest(),
              maps={q['site']:snapshots['output'][tag]['mapRevision'] for tag,q in trials.items()})
    with local_build(package) as url,sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        meta['chrome']=browser.version
        collect(browser,url,package,trials,snapshots,mode)
    (WORK/f'{mode}-meta.json').write_text(json.dumps(meta))


def profile(before,after):
    """Interleave both renderer modules in one tab using identical supporting files."""
    from frontline_load_check import local_build
    from playwright.sync_api import sync_playwright
    import wickflash_edges as w
    rows=json.loads((WORK/'room.json').read_bytes())['output']
    samples={phase:[next(p for p in rows[f'north-{slot}'][phase] if p['id']=='a1')
                    for slot in range(18,35)] for phase in ('prior','half')}
    sources={}
    for side,folder in [('before',before),('after',after)]:
        src=(folder/'wwwroot/world-renderer.js').read_bytes().decode('utf8')
        assert sha256((folder/'wwwroot/world-renderer.js').read_bytes()).hexdigest()==load(side+'-meta')['renderer']
        sources[side]=src+"""
export function prepare(actor,height){
  const rig=rigFor(actor);
  return now=>poseMatrices(actor,now,rig,height)[0][13];
}"""
    with local_build(after) as origin,sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page(viewport=dict(width=640,height=360))
        for side,source in sources.items():
            page.route(f'**/qa-{side}.js',lambda route,request,s=source:route.fulfill(
                status=200,content_type='text/javascript',body=s))
        page.goto(origin+'/health')
        page.evaluate(w.b.OPEN)
        page.evaluate(w.LOAD,w.ROSE)
        profile=page.evaluate("""async samples=>{
          const prepared={},records={};
          for(const side of ['before','after']){
            const {prepare}=await import('/qa-'+side+'.js');
            for(const phase of ['prior','half']){
              const key=side+'-'+phase;
              prepared[key]=samples[phase].map(p=>prepare(p,view.floorAt.heightAt));
              records[key]=[];
            }
          }
          const keys=Object.keys(records);
          let sum=0;
          for(let pass=-4;pass<12;pass++){
            for(const key of (pass%2?keys.slice().reverse():keys)){
              const batch=prepared[key], start=performance.now();
              for(let i=0;i<64;i++)for(const pose of batch)sum+=pose(4500+i*16);
              if(pass>=0)records[key].push(+(1000*(performance.now()-start)/(64*batch.length)).toFixed(3));
            }
          }
          if(!Number.isFinite(sum))throw Error('pose');
          return records;
        }""",samples)
    (WORK/'cpu.json').write_text(json.dumps(profile))


def load(name):
    return json.loads((WORK/(name+'.json')).read_bytes())

def summarize():
    a,b=load('before'),load('after')
    assert len(a)==50 and a.keys()==b.keys()
    rows=[]
    timelines=stable=changed=0
    for key,new in b.items():
        old=a[key]
        blocked='blocked' in key
        lifted=not blocked and not key.endswith('-reduce')
        assert new['hashes'].keys()==old['hashes'].keys()
        for frame,hash_ in new['hashes'].items():
            difference=old['hashes'][frame]!=hash_
            assert difference==(lifted and frame[:-1] in ('half','low','reloadBare')),(key,frame)
            changed+=difference
            stable+=not difference
        if 'timeline' in new:
            timelines+=1
            for frame,value in new['timeline'].items():
                difference=old['timeline'][frame]!=value
                assert difference==(lifted and frame in ('half','low')),(key,frame)
        for z,r in new['results'].items():
            prior=old['results'][z]
            assert prior['reload']==0 and (r['reload']>0)==lifted
            assert (r['weapon']>0)==(r['liftedWeapon']>0)==(r['switch']>0)==(not blocked)
            if 'body' in r:
                assert (r['body']>0)==(r['crouch']>0)==(not blocked)
                assert all(r[k]==0 for k in ('shot','start','cancel','finish'))
            rows.append([key,int(z),prior['reload'],r['reload'],r['weapon'],r['liftedWeapon'],
                         r['switch'],prior.get('crouch'),r.get('crouch')])
    report={'before':load('before-meta'),'after':load('after-meta'),
            'stableFramePairs':stable,'changedFramePairs':changed,'timelines':timelines,
            'cpuUs':load('cpu'),'photos':{},
            'columns':['case','zoom','oldReload','reload','restingProp','liftedProp','switch','oldCrouch','crouch'],
            'frames':rows}
    OUT.mkdir(parents=True,exist_ok=True)
    for case in ('webgl-edge-19-x3','canvas-edge-27-x1','webgl-north-18-x3','canvas-witness-27-x3'):
        for side in ('before','after'):
            name=f'{side}-{case}.jpg'
            data=(WORK/name).read_bytes()
            (OUT/name).write_bytes(data)
            report['photos'][name]=sha256(data).hexdigest()
    (OUT/'measurements.json').write_text(json.dumps(report,separators=(',',':'))+'\n',encoding='utf8')


def verify():
    import statistics
    evidence=json.loads((OUT/'measurements.json').read_bytes())
    for name,h in evidence['photos'].items():
        assert sha256((OUT/name).read_bytes()).hexdigest()==h
    rows=evidence['frames']
    assert len(rows)==len({tuple(r[:2]) for r in rows})==100
    assert all(r[2]==0 for r in rows)
    assert sum(r[3]>0 for r in rows)==84
    assert sum(r[8] is not None and r[8]>0 for r in rows)==36
    assert evidence['timelines']==10
    for i in (3,4,5):
        data=[r[i] for r in rows if r[3]]
        print(evidence['columns'][i],min(data),max(data))
    print('Stable and changed frame hashes',evidence['stableFramePairs'],evidence['changedFramePairs'])
    print('Median microseconds', {k:round(statistics.median(v),3) for k,v in evidence['cpuUs'].items()})


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--pair',type=Path,nargs=2,metavar=('OLD','NEW'))
    args=parser.parse_args()
    if args.pair:
        before,after=(p.resolve() for p in args.pair)
        run(before,'before')
        run(after,'after')
        profile(before,after)
        summarize()
    verify()
