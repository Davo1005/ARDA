"""Exercise the last blocked tap and first fresh trigger after sprint reloads."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from lastseat_browser import DEFAULT, SETTINGS
from remainder_rooms import PROFILES
from roundtrip_series import TEAMS, digest, focus, join, save, setup

# Keep both pairs comfortably within a natural 90-second round.
BATCHES=(range(18,26),range(26,35))
AUTOMATIC={19,22,24,26,28,29,30,32,33,34}
CAPTURE={18,24,27,33}
WIRE=['serverMs','pulse','loaded','reserve','started','completed','reloading','ready']
EVENT=['source','action','serverMs','pulse','loaded','remainingMs','completed','ready','sprint','accuracy']
MOVE=['serverMs','xMilli','zMilli']

# Observe the socket after roundtrip_series' listener. Never alter traffic,
# input or state. Retain only gameplay and weapon state.
WATCH="""async ()=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  let q;
  const observe=()=>{
    if(!q)return;
    const state=audit.state,p=state.players.find(p=>p.team===q.team),m=p?.longAmmo;
    if(!m||state.phase!=='playing'||state.activeCount!==2||state.heldCount||
       state.players.some(p=>p.isBot||p.hp!==100||p.armor!==50)||
       p.activeSlot!==q.slot||p.spawnSequence!==q.spawn||p.equipSequence!==q.equip||m.emptySequence){
      q.errors++;return;
    }
    const t=state.inputTimeMs,n=p.pulseSequence;
    q.received++;
    const pose=[n,m.loaded,m.reserve,m.reloadStartedSequence,m.reloadCompletedSequence,m.reloading];
    if(String(q.wire.at(-1)?.slice(1,7))!==String(pose)){
      if(q.wire.length&&n!==q.wire.at(-1)[1]){
        const u=p.lastLongUse;
        if(u?.sourceId!==p.id||u.pulseSequence!==n||u.slot!==q.slot||
           u.skinId!==p.activeSkinId||u.weaponId!==p.deviceKey)q.errors++;
        q.shots.push([t,n,u?.outcome,p.sprinting,m.accuracy]);
      }
      q.wire.push([t,...pose,p.weaponReady]);
    }
    if(m.reloading&&p.sprinting&&m.accuracy==='sprinting')
      q.motion.push([t,Math.round(p.x*1000),Math.round(p.z*1000)]);
    if(m.reloading&&!p.sprinting&&m.accuracy==='steady')q.stopped??=t;
    if(m.reloadCompletedSequence===1&&p.weaponReady)q.completed??=t;
    if(m.reloadCompletedSequence===1&&p.weaponReady&&n>q.prior+1)q.readyAgain??=t;
  };
  window.arm=([team,slot,capture])=>{
    const p=audit.state.players.find(p=>p.team===team),m=p.longAmmo;
    q=window.trial={team,slot,capture,prior:p.pulseSequence,spawn:p.spawnSequence,equip:p.equipSequence,
      profile:[p.deviceKey,m.capacity,m.reloadDurationMs,m.cadenceMs,m.automatic],
      wire:[],motion:[],events:[],shots:[],cues:[],errors:0,received:0,photos:{},marks:{}};
    observe();
  };
  const event=(source,action)=>{
    const p=audit.me,m=p.longAmmo;
    q.events.push([source,action,audit.state.inputTimeMs,p.pulseSequence,m.loaded,
      m.reloadRemainingMs,m.reloadCompletedSequence,p.weaponReady,p.sprinting,m.accuracy]);
  };
  for(const type of ['keydown','keyup'])addEventListener(type,e=>{
    if(!q||audit.me?.team!==q.team||!['Space','KeyR','KeyA','KeyD','ShiftLeft'].includes(e.code))return;
    if(!e.isTrusted||e.repeat)q.errors++;
    event(type,e.code);
  },true);
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{if(e.isTrusted)observe()});
    }
    send(raw){
      if(q&&audit.me?.team===q.team){
        const c=JSON.parse(raw);
        if(c.type==='pulse'||c.type==='reload'){
          if(c.seenSlot!==q.slot||c.seenEquip!==q.equip||c.seenSpawn!==q.spawn||
             (c.type==='pulse'&&c.seenTimeMs!==audit.state.inputTimeMs))q.errors++;
          event('packet',c.type);
        }
      }
      return super.send(raw);
    }
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(!q)return;
    const actor=audit.state.players.find(p=>p.id===d.actorId);
    q.cues.push([d.cue,actor?.team,d.slot,d.pulseSequence]);
  });
  // Capture only arena pixels. Copy before encoding to keep file I/O
  // outside the late input and the subsequent automatic burst.
  const feedback=LongEmitterFeedback.prototype,faces=feedback.faces;
  feedback.faces=function(t,origin,...args){
    const result=faces.call(this,t,origin,...args);
    if(q?.capture&&origin&&audit.me.team===q.team&&origin.pulseSequence===q.prior+2){
      if(!result.length||!this.shots.some(s=>s.carrierAnchored&&s.sourceId===audit.id&&
          s.slot===q.slot&&s.pulseSequence===origin.pulseSequence))q.errors++;
      q.fired=t;
    }
    return result;
  };
  const proto=HeldDeviceView.prototype,draw=proto.draw;
  proto.draw=function(ctx,p,t,...args){
    const result=draw.call(this,ctx,p,t,...args);
    if(q?.capture&&p.team===q.team&&p.activeSlot===q.slot){
      const m=p.longAmmo;
      const copy=name=>{
        if(q.photos[name])return;
        const c=q.photos[name]=document.createElement('canvas');
        c.width=ctx.canvas.width;c.height=ctx.canvas.height;
        c.getContext('2d').drawImage(ctx.canvas,0,0);
        q.marks[name]=[p.pulseSequence,m.loaded,m.reloading,m.reloadCompletedSequence];
      };
      if(m.reloading&&m.reloadRemainingMs<=.58*m.reloadDurationMs)copy('before');
      if(t-q.fired>=36&&p.pulseSequence===q.prior+2)copy('after');
    }
    return result;
  };
  window.finish=()=>{
    const {photos,capture,fired,...data}=q;
    q=null;
    return data;
  };
}"""


def check(row,prior,equip,folder=None):
    team,slot=row['team'],row['slot']
    name,cap,duration,cadence=PROFILES[slot]
    auto=slot in AUTOMATIC
    n=prior+1
    last=n+1+int(auto)
    reserve=cap*2
    states=[[prior,cap,reserve,0,0,False],[n,cap-1,reserve,0,0,False],
            [n,cap-1,reserve,1,0,True],[n,cap,reserve-1,1,1,False]]
    states.extend([k,cap-(k-n),reserve-1,1,1,False] for k in range(n+1,last+1))
    cues=[['pulse',team,slot,n],['long-reload-complete',team,slot,n]]
    cues.extend(['pulse',team,slot,k] for k in range(n+1,last+1))
    a,b=row['actor'],row['observer']
    assert a['shots']==b['shots'] and a['spawn']==b['spawn']
    assert not b['events'] and not b['marks']
    for seat in (a,b):
        assert [seat[k] for k in ('team','slot','prior','equip')]==[team,slot,prior,equip]
        assert seat['profile']==[name,cap,duration,cadence,auto] and not seat['errors']
        wire=seat['wire']
        assert [r[1:7] for r in wire]==states,wire
        assert all(s[0]<=t[0] for s,t in zip(wire,wire[1:])) and seat['received']>=len(states)
        assert wire[0][-1] and wire[3][-1] and not any(s[-1] for s in [wire[1],*wire[4:]])
        assert seat['completed']==wire[3][0]
        assert seat['shots']==[[r[0],r[1],'miss',False,'steady'] for r in [wire[1],*wire[4:]]]
        assert seat['cues']==cues,seat['cues']
        path=seat['motion']
        assert len(path)>=2 and wire[2][0]<=path[0][0]<path[-1][0]<seat['stopped']<wire[3][0],(wire,path,seat.get('stopped'))
        assert abs(path[0][2]-path[-1][2])>=250,path
    events=a['events']
    key=events[4][1]
    assert key in ('KeyA','KeyD')
    actions=[['keydown','Space'],['packet','pulse'],['keyup','Space'],['keydown','ShiftLeft'],
             ['keydown',key],['keydown','KeyR'],['packet','reload'],['keyup','KeyR'],
             ['keyup',key],['keyup','ShiftLeft'],['keydown','Space'],['keyup','Space'],
             ['keydown','Space'],['packet','pulse']]
    if auto:
        actions.append(['packet','pulse'])
    actions.append(['keyup','Space'])
    assert [e[:2] for e in events]==actions,events
    assert all(s[2]<=t[2] for s,t in zip(events,events[1:]))
    assert events[0][2:]==events[1][2:] and events[0][3:]==[prior,cap,0,0,True,False,'steady']
    assert events[5][2:]==events[6][2:] and events[6][8:]==[True,'sprinting']
    assert events[6][3:7]==[n,cap-1,0,0]
    assert events[8][5]>0 and events[8][8:]==[True,'sprinting']
    assert events[9][5]>0 and events[9][6]==0
    sign=1 if key=='KeyA' else -1
    for seat in (a,b):
        path=seat['motion']
        assert all(s[0]<=t[0] and sign*(t[2]-s[2])>=0 for s,t in zip(path,path[1:]))
    early,fresh=events[10],events[12]
    assert early[3:5]==[n,cap-1] and 0<early[5]<=200 and early[6:]==[0,True,False,'steady']
    assert a['stopped']<=early[2]<a['completed']<=fresh[2]<=a['shots'][1][0]
    assert fresh[2:]==events[13][2:] and fresh[3:]==[n,cap,0,1,True,False,'steady']
    if auto:
        assert events[14][3:]==[n+1,cap-1,0,1,True,False,'steady']
        assert a['readyAgain']<=events[14][2]<=a['shots'][2][0]
    images=row['images']
    if slot in CAPTURE:
        assert a['marks']==dict(before=[n,cap-1,True,0],after=[n+1,cap-1,False,1])
        assert set(images)=={f'{team}-{name}-{tag}.webp' for tag in ('before','after')}
        for filename,stamp in images.items():
            assert re.fullmatch('[a-f0-9]{64}',stamp)
            if folder is not None:
                assert digest(Path(folder)/filename)==stamp
    else:
        assert not images and not a['marks']
    return last


def verify(report,folder=None):
    if not __debug__:
        raise AssertionError('Enable assertions')
    assert report['world']=='depot' and report['loopbackOnly'] and report['sound']==DEFAULT
    assert report['wireFields']==WIRE and report['eventFields']==EVENT and report['motionFields']==MOVE
    assert not re.search(r'https?://|wss?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token',
                         json.dumps(report),re.I)
    rows=report['rows']
    assert [(r['team'],r['slot']) for r in rows]==[(t,s) for group in BATCHES for t in TEAMS for s in group]
    shots=holds=images=0
    for row in rows:
        slot=row['slot']
        group=next(g for g in BATCHES if slot in g)
        equip=1+group.index(slot)
        if equip==1:
            prior=0
        last=check(row,prior,equip,folder)
        shots+=last-prior
        prior=last
        holds+=int(slot in AUTOMATIC)
        images+=len(row['images'])
    return dict(rooms=len(BATCHES),weapons=len(PROFILES),teams=2,shots=shots,blocked=len(rows),
                reloads=len(rows),holds=holds,taps=len(rows)-holds,images=images)


def compare(before,after):
    """Compare gameplay across archives without treating delivery time as a guarantee."""
    old,new=verify(before),verify(after)
    assert old==new and before['worldRevision']==after['worldRevision']
    for left,right in zip(before['rows'],after['rows'],strict=True):
        for side in ('actor','observer'):
            assert left[side]['cues']==right[side]['cues']
            assert [s[1:7] for s in left[side]['wire']]==[s[1:7] for s in right[side]['wire']]
    return new


def exercise(actor,peer,slot,prior,equip,out):
    team=actor.evaluate('audit.me.team')
    name,_,duration,_=PROFILES[slot]
    keys=actor.keyboard
    # Allow the previous recoil and both observed positions to settle
    # before opening the rack. The reload and trigger path has no delay.
    actor.wait_for_function("""()=>{const p=audit.me;
        return !p.sprinting&&!p.feedback&&p.longAmmo.accuracy==='steady'}""")
    actor.wait_for_function("""([t,x,z])=>audit.state.inputTimeMs>t&&
        audit.me.x===x&&audit.me.z===z""",arg=actor.evaluate('[audit.state.inputTimeMs,audit.me.x,audit.me.z]'))
    actor.locator('#loadout-toggle').click()
    actor.locator(f'#loadout-options [data-slot="{slot}"]').click()
    focus(actor)
    for page in (actor,peer):
        page.wait_for_function("""([team,s])=>audit.state.players.some(p=>p.team===team&&p.activeSlot===s&&
            p.weaponReady&&p.longAmmo.accuracy==='steady')""",arg=[team,slot])
        page.evaluate('arm',[team,slot,slot in CAPTURE])
    # Across the yard, clear of the other seat. Alternate travel to stay in
    # the open strip. All state changes below use ordinary trusted key events.
    z=actor.evaluate('audit.me.z')
    # Cover near the cyan spawn reaches z=-7.05. Start toward the outside
    # lane and reverse around |z|=9 to leave room to accelerate.
    direction='a' if z<-9 or 0<z<9 else 'd'
    keys.press('Space')
    actor.wait_for_function('trial.shots.length===1',polling=8)
    keys.down('Shift')
    keys.down(direction)
    actor.wait_for_function("audit.me.longAmmo.accuracy==='sprinting'")
    keys.press('r')
    actor.wait_for_function("m=>audit.me.longAmmo.reloading&&audit.me.longAmmo.reloadRemainingMs<=m",
                            arg=duration-165,polling=8)
    keys.up(direction)
    keys.up('Shift')
    actor.wait_for_function("""()=>{const p=audit.me,m=p.longAmmo;
        return m.reloading&&m.reloadRemainingMs<=160&&p.weaponReady&&!p.sprinting&&m.accuracy==='steady'}""",polling=6)
    keys.press('Space')
    actor.wait_for_function('trial.completed',polling=5)
    if slot in AUTOMATIC:
        keys.down('Space')
        actor.wait_for_function('trial.shots.length>=3',polling=6)
        keys.up('Space')
    else:
        keys.press('Space')
    actor.wait_for_function('n=>trial.shots.length>=n&&audit.me.weaponReady',arg=2+int(slot in AUTOMATIC))
    peer.wait_for_function('n=>trial.shots.length>=n',arg=2+int(slot in AUTOMATIC))
    images={}
    if slot in CAPTURE:
        for tag in ('before','after'):
            path=out/f'{team}-{name}-{tag}.webp'
            path.write_bytes(b64decode(actor.evaluate("tag=>trial.photos[tag].toDataURL('image/webp',.97).split(',')[1]",tag)))
            images[path.name]=digest(path)
    a,b=[p.evaluate('finish()') for p in (actor,peer)]
    row=dict(team=team,slot=slot,actor=a,observer=b,images=images)
    print(team,name,len(a['shots']),'shots',a['events'][10][5],'ms left before refill, first ready delta',
          a['events'][12][2]-a['completed'],flush=True)
    return row,check(row,prior,equip,out)


def run(game,out,receipt):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,local_game
    assert digest(game/'SHA256SUMS')==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        stamp,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==stamp
    errors=[]
    rows=[]
    with TemporaryDirectory(dir=out) as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            for group in BATCHES:
                tabs=setup(browser,f'http://127.0.0.1:{server.port}',errors)
                for p in tabs:
                    p.evaluate(WATCH)
                join(tabs,'casual','TW-'+token_hex(4).upper())
                for i,actor in enumerate(tabs):
                    assert actor.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
                    focus(actor)
                    turn='ArrowRight' if i==0 else 'ArrowLeft'
                    actor.keyboard.down(turn)
                    actor.wait_for_function('Math.sin(audit.me.yaw)>.97',polling=8)
                    actor.keyboard.up(turn)
                    prior=0
                    for equip,slot in enumerate(group,1):
                        row,prior=exercise(actor,tabs[1-i],slot,prior,equip,out)
                        rows.append(row)
                assert all(p.evaluate(SETTINGS)==DEFAULT for p in tabs) and not errors
                for p in tabs:
                    p.context.close()
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        chrome=browser.version,world='depot',worldRevision=receipt['worlds']['depot'],loopbackOnly=True,
                        sound=DEFAULT,rows=rows,wireFields=WIRE,eventFields=EVENT,motionFields=MOVE)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose a separate output folder')
    args.out.mkdir(parents=True,exist_ok=True)
    report=run(args.game.resolve(),args.out.resolve(),json.loads(args.receipt.read_bytes()))
    print('Verified',verify(report,args.out))
    save(args.out/'summary.json',report)
