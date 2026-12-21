"""Check moving first-person guns and interrupted reloads with two native Chrome clients."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from frontline_load_check import register
from shoulder_room import WATCH, WORLD, digest, focus, wait
from verify_web_package import environment, local_game, require


# Subscribe before joining. Both tabs independently check the Cyan actor in the
# latest wire snapshot against the player handed to ArenaView on every frame.
# No network messages, commands, poses or render arguments are changed.
OBSERVE = """async self=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const render=ArenaView.prototype.render,draw=HeldDeviceView.prototype.draw;
  let paints;
  qa.paintCounts={};qa.reloadPercent={};
  if(self)HeldDeviceView.prototype.draw=function(ctx,player,...args){
    const original=ctx.drawImage;
    paints=0;
    ctx.drawImage=function(...params){paints++;return original.apply(this,params)};
    try{return draw.call(this,ctx,player,...args)}
    finally{ctx.drawImage=original}
  };
  const wire=()=>self?qa.me:qa.peer;
  Object.assign(qa,{audio:[],states:[],draws:[],traces:[],weapons:[],failed:0});
  addEventListener('prism:audio-cue',({detail:e})=>{
    if(e.cue==='pulse'||e.cue==='long-reload-complete')qa.audio.push([e.cue,e.slot,e.pulseSequence]);
  });
  const stats=p=>{
    const m=p.longAmmo;
    return [p.activeSlot,p.pulseSequence,p.sprinting,m?.loaded??null,m?.reserve??null,
      !!m?.reloading,m?.reloadStartedSequence??0,m?.reloadCompletedSequence??0];
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!e.isTrusted||!wire())return;
        const p=wire(), s=stats(p);
        if(p.team!=='cyan')qa.failed++;
        if(JSON.stringify(qa.states.at(-1))!==JSON.stringify(s))qa.states.push(s);
        if(qa.weapons.at(-1)?.[0]!==p.activeSlot)qa.weapons.push([p.activeSlot,performance.now()]);
      });
    }
  };
  ArenaView.prototype.render=function(player,all,yaw,now,active,...args){
    paints=0;
    const result=render.call(this,player,all,yaw,now,active,...args);
    if(!active||!wire())return result;
    const p=self?player:all.find(r=>r.id===wire().id);
    if(!p||qa.signature(p)!==qa.signature(wire()))qa.failed++;
    if(!p)return result;
    qa.frames++;
    if(self&&p.longAmmo&&!p.longAmmo.reloading&&paints!==1)qa.failed++;
    qa.draw=stats(p);
    if(JSON.stringify(qa.draws.at(-1))!==JSON.stringify(qa.draw))qa.draws.push(qa.draw);
    for(const shot of this.longEmitterFeedback.shots){
      if(shot.sourceId!==p.id)continue;
      if(!qa.traces.some(r=>r[0]===shot.pulseSequence)){
        const u=p.lastLongUse;
        if(!u||u.slot!==shot.slot||u.pulseSequence!==shot.pulseSequence||
           [u.x,u.y,u.z].some((n,i)=>n!==shot.to[i]))qa.failed++;
        qa.traces.push([shot.pulseSequence,shot.slot,shot.hit]);
      }
    }
    if(self)for(const [name,fn] of Object.entries(qa.waiting)){
      if(!fn(p,now))continue;
      delete qa.waiting[name];
      const copy=document.createElement('canvas');
      copy.width=this.canvas.width;copy.height=this.canvas.height;
      copy.getContext('2d').drawImage(this.canvas,0,0);
      qa.photos[name]=copy;
      qa.samples[name]=qa.draw;
      qa.paintCounts[name]=paints;
      if(p.longAmmo?.reloading)qa.reloadPercent[name]=Math.round(100*(1-p.longAmmo.reloadRemainingMs/p.longAmmo.reloadDurationMs));
    }
    return result;
  };
}"""

REPORT = """()=>({frames:qa.frames,received:qa.received,failed:qa.failed,revision:qa.revision,
    states:qa.states,traces:qa.traces,audio:qa.audio,slots:qa.weapons.map(r=>r[0]),
    knifeMs:qa.weapons.flatMap(([slot,t],i)=>slot===35?[Math.round(qa.weapons[i+1][1]-t)]:[]),
    draws:qa.draws,samples:qa.samples,paintCounts:qa.paintCounts,reloadPercent:qa.reloadPercent})"""


def seat(browser, url, room, actor, errors):
    p = browser.new_page(viewport=dict(width=1360,height=850))
    p.set_default_timeout(9000)
    p.on('pageerror',lambda _: errors.append('page'))
    p.on('response',lambda r: errors.append('server') if r.status>=500 else None)
    p.add_init_script('('+WATCH+')(0)')
    register(p,url)
    p.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    if p.locator('#arda-intro-skip').is_visible():
        p.locator('#arda-intro-skip').click()
    expect(p.locator('#world')).to_have_value(WORLD)
    p.locator('#player-name').fill('Cloud' if actor else 'Copper')
    p.locator('#room-code').fill(room)
    p.locator('#team-size').select_option('1')
    p.evaluate(OBSERVE,actor)
    p.locator('#join').click()
    if actor:
        expect(p.locator('#inspect-waiting')).to_be_visible()
    return p


def capture(p, name, when='true'):
    p.evaluate('name=>{qa.waiting[name]=(p,now)=>('+when+')}',name)


def saved(p, name):
    wait(p,'qa.samples.'+name,3700)


def select(p,slot):
    if slot==19:
        p.keyboard.press('1')
    elif slot==33:
        p.locator('#loadout-toggle').click()
        p.locator('#loadout-options [data-slot="33"]').click()
    else:
        raise ValueError('unknown firearm')
    wait(p,f'qa.me.activeSlot==={slot}&&qa.me.weaponReady')


def check(tabs,slot,pulse,loaded,reserve,started,completed):
    expected = [slot,pulse,False,loaded,reserve,False,started,completed]
    for p in tabs:
        try:
            p.wait_for_function('s=>JSON.stringify(qa.draw)===JSON.stringify(s)',arg=expected,timeout=3200)
        except Exception:
            print('Expected',expected,'last rendered',p.evaluate('qa.draw'),flush=True)
            raise
        assert p.evaluate('!qa.failed')
    expect(tabs[0].locator('#reload-device')).to_contain_text(f'{loaded}/12 +{reserve}')


def cycle(tabs,slot,label,first):
    actor,peer = tabs
    keys = actor.keyboard
    print('Checking',label,'moving shot',flush=True)
    focus(actor)
    if slot==33:
        select(actor,slot)
    capacity = 12
    reserve = 2*capacity
    check(tabs,slot,first,capacity,reserve,0,0)
    actor.wait_for_timeout(320)
    start, duration = actor.evaluate('[qa.me.z,qa.me.longAmmo.reloadDurationMs]')
    running, shot, loading = label+'Run',label+'Fire',label+'Reload'
    capture(actor,running,f'p.sprinting&&p.z>{start+.6}')
    capture(actor,shot,f'p.sprinting&&p.pulseSequence==={first+1}')
    keys.down('Shift')
    keys.down('w')
    try:
        saved(actor,running)
        wait(peer,'qa.draw?.[2]===true')
        keys.press('Space')
        saved(actor,shot)
        wait(peer,f'qa.draw[1]==={first+1} && qa.draw[2]')
    finally:
        keys.up('w')
        keys.up('Shift')
    wait(actor,'!qa.me.sprinting&&qa.me.weaponReady')
    end = actor.evaluate('qa.me.z')
    assert end>start+.6
    keys.down('s')
    try:
        wait(actor,'qa.me.z<'+str(start+.38),2500)
    finally:
        keys.up('s')
    actor.wait_for_timeout(300)
    check(tabs,slot,first+1,capacity-1,reserve,0,0)
    print('Interrupting reload',flush=True)
    capture(actor,label+'Reach','p.longAmmo?.reloading && p.longAmmo.reloadRemainingMs<.8*p.longAmmo.reloadDurationMs')
    capture(actor,loading,'p.longAmmo?.reloading && p.longAmmo.reloadRemainingMs<.59*p.longAmmo.reloadDurationMs')
    keys.press('r')
    saved(actor,loading)
    wait(peer,'qa.peer.longAmmo.reloading')
    capture(actor,label+'Knife','p.activeSlot===35')
    keys.press('k')
    saved(actor,label+'Knife')
    wait(peer,'qa.draw[0]===35')
    wait(actor,'qa.me.activeSlot===35')
    select(actor,slot)
    actor.wait_for_timeout(duration+80)
    check(tabs,slot,first+1,capacity-1,reserve,1,0)
    for p in tabs:
        assert p.evaluate("slot=>!qa.audio.some(v=>v[0]==='long-reload-complete'&&v[1]===slot)",slot)
    print('Reload recovery',flush=True)
    capture(actor,label+'Seat','p.longAmmo?.reloading && p.longAmmo.reloadRemainingMs<.38*p.longAmmo.reloadDurationMs')
    keys.press('r')
    wait(peer,'qa.peer.longAmmo.reloading')
    check(tabs,slot,first+1,capacity,reserve-1,2,1)
    actor.wait_for_timeout(240)
    capture(actor,label+'Restored')
    saved(actor,label+'Restored')
    # Hold Space through K then 1, long enough for multiple automatic repeats.
    # A leaked trigger would spend a round after the equip settles.
    print('Rapid switch',flush=True)
    wait(actor,'qa.me.weaponReady')
    keys.down('Space')
    try:
        keys.press('k')
        wait(peer,'qa.peer.activeSlot===35',1500)
        keys.press('1')
        wait(actor,f'qa.me.activeSlot===19 && qa.me.pulseSequence==={first+2}')
        actor.wait_for_timeout(650)
    finally:
        keys.up('Space')
    if slot==33:
        check(tabs,19,first+2,12,22,3,2)
        select(actor,slot)
    check(tabs,slot,first+2,capacity-1,reserve-1,2,1)
    keys.press('r')
    wait(peer,'qa.peer.longAmmo.reloading')
    check(tabs,slot,first+2,capacity,reserve-2,3,2)
    actor.wait_for_timeout(220)
    return dict(slot=slot,sprintMetres=round(end-start,3),reloadMs=duration,
        cancelled=[capacity-1,reserve],recovered=[capacity,reserve-1],final=[capacity,reserve-2])


def verify(results,revision,layers):
    actor, peer = results
    expected = [19,35,19,35,19,33,35,33,35,19,33]
    assert actor['states']==peer['states'] and actor['traces']==peer['traces']
    assert [r[:2] for r in actor['traces']]==[[1,19],[2,19],[3,33],[4,33]]
    cues = [[name,slot,i] for i,slot in enumerate((19,19,33,33),1)
            for name in ('pulse','long-reload-complete')]
    for r in results:
        assert not r['failed'] and r['frames']>20 and r['received']>20
        assert r['revision']==revision and r['audio']==cues and r['slots']==expected
        assert len(r['knifeMs'])==4
        assert all(state in r['states'] for state in r['draws'])
        for stage,state in actor['samples'].items():
            assert state in r['draws'], stage
        assert not any(s[2] and s[5] for s in r['states'])
    assert len(actor['samples'])==14
    for slot,name,prior in [(19,'m4a4',0),(33,'ak47',2)]:
        for step in ('Reach','Reload','Seat'):
            assert actor['paintCounts'][name+step]==layers, actor['paintCounts']
        frames = actor['samples']
        assert frames[name+'Run']==[slot,prior,True,12,24,False,0,0]
        assert frames[name+'Fire']==[slot,prior+1,True,11,24,False,0,0]
        assert frames[name+'Reach']==frames[name+'Reload']==[slot,prior+1,False,11,24,True,1,0]
        assert frames[name+'Seat']==[slot,prior+1,False,11,24,True,2,0]
        assert frames[name+'Knife']==[35,prior+1,False,None,None,False,0,0]
        assert frames[name+'Restored']==[slot,prior+1,False,12,23,False,2,1]


PHOTOS = """commit=>{
  const c=document.createElement('canvas'),g=c.getContext('2d');
  const w=688,h=306,m=28,gap=20,W=c.width=2*w+gap+2*m,H=c.height=1599;
  const label=(s,x,y,n,ink,weight=600)=>{
    g.font=weight+' '+n+'px "Segoe UI", Arial, sans-serif';g.fillStyle=ink;g.fillText(s,x,y);
  };
  g.fillStyle='#101d29';g.fillRect(0,0,W,H);
  label('ARDA   /   HARBOR    •    LIVE 1v1    /    '+commit,m,35,17,'#88deeb',700);
  label('Firing on the move and recovering after a switch',m,84,35,'#f7fafc',700);
  const fields=[['Fire','Sprint and fire','11 loaded'],['Reach','Reload before the knife switch','11 loaded'],
                ['Seat','Second reload in progress','11 loaded'],
                ['Restored','Fresh reload complete','12 loaded']];
  for(const [j,key] of ['m4a4','ak47'].entries()){
    const x=m+j*(w+gap);
    label(j?'AK-47':'M4A4',x,132,24,'#ffca85',700);
    for(const [i,[tag,title,count]] of fields.entries()){
      const src=qa.photos[key+tag],y=182+i*349;
      label(title,x,y-11,19,'#ecf1f7');
      label(count,x+w-95,y-11,17,'#aec7d8');
      const scale=Math.min(w/src.width,h/src.height),dw=src.width*scale,dh=src.height*scale;
      g.drawImage(src,x+(w-dw)/2,y+(h-dh)/2,dw,dh);
    }
  }
  label('Both clients saw the same ammo counts. Switching to the knife cancelled each reload. A new reload filled the magazine.',
        m,H-23,18,'#c4d6e6',500);
  return Object.fromEntries(Object.entries({...qa.photos,comparison:c}).map(
      ([name,image])=>[name,image.toDataURL('image/webp',.97).split(',')[1]]));
}"""


def exercise(browser,url,out,receipt,layers):
    errors = []
    room = 'BR-'+token_hex(5).upper()
    actor = seat(browser,url,room,True,errors)
    peer = seat(browser,url,room,False,errors)
    tabs = [actor,peer]
    wait(actor,"qa.me.team==='cyan' && qa.me.weaponReady")
    wait(peer,"qa.me.team==='amber' && qa.me.weaponReady")
    # Move into the open lane beside the Harbor crate.
    focus(actor)
    actor.keyboard.down('d')
    wait(actor,'qa.me.x>=-1.52')
    actor.keyboard.up('d')
    actor.wait_for_timeout(360)
    checks = [cycle(tabs,19,'m4a4',0),cycle(tabs,33,'ak47',2)]
    results = [p.evaluate(REPORT) for p in tabs]
    assert not errors
    verify(results,receipt['worlds'][WORLD],layers)
    photos = actor.evaluate(PHOTOS,receipt['commit'][:12])
    images = {}
    for name,data in photos.items():
        file = out/(name+'.webp')
        file.write_bytes(b64decode(data))
        images[file.name] = digest(file)
    actor_report, peer_report = results
    for row in results:
        row['drawnTransitions'] = len(row.pop('draws'))
    for key in ('revision','samples','states','traces','audio','slots','paintCounts','reloadPercent'):
        del peer_report[key]
    print('PASS',actor_report['frames'],peer_report['frames'],'frames,',
          len(actor_report['states']),'common wire transitions',flush=True)
    return dict(checks=checks,images=images,actor=actor_report,observer=peer_report,
        stateFields=['slot','pulse','sprinting','loaded','reserve','reloading','started','completed'],
        method='Live two-client Harbor game using keyboard and loadout controls. Cyan fires on the run, '
               'interrupts a reload with the knife, then holds Space through K and 1 on the next shot. '
               'Both clients agree on all delivered state changes and sampled poses. The observer '
               'shares the recorded shot, audio and ammunition sequences. Images show the actor canvas.')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--before',action='store_true',help='Expect single-image reloads on Gauntlet')
    args = parser.parse_args()
    game = args.game.resolve()
    out = args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output directory')
    receipt = json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        h,name = line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==h
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            report = exercise(browser,f'http://127.0.0.1:{server.port}',out,receipt,1 if args.before else 3)
            report.update(world=WORLD,chrome=browser.version,commit=receipt['commit'],archiveSha256=receipt['sha256'])
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
