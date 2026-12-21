"""Two authenticated Chrome seats. Measure the drawn wrist roll during a sprint reload."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

import bridle_room as room
from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import TEAMS, digest, focus, join, save, setup

GUNS={18:('five-seven',10,950),31:('p250',11,920)}
MOTION=['serverMs','xMilli','zMilli','sprinting','accuracy']
ANGLES=['carryMrad','wristMrad','combinedMrad']

# Extend the existing room tap with physical movement on each incoming stream.
# Measure rotation at the actual canvas paint, independent of the pose formula.
WATCH="""async ()=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const arm=window.arm;
  window.arm=args=>{
    arm(args);
    Object.assign(bridle,{motion:[[],[]],angles:[[],[]],shots:[],launches:[]});
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        const q=window.bridle;
        if(!q||!e.isTrusted)return;
        const state=audit.state,p=state.players.find(p=>p.team===q.team),m=p?.longAmmo;
        if(!m||p.activeSlot!==q.slot)return;
        if(m.reloading)q.motion[m.reloadStartedSequence-1].push([state.inputTimeMs,
          Math.round(p.x*1000),Math.round(p.z*1000),p.sprinting,m.accuracy]);
        const use=p.lastLongUse;
        if(use?.slot===q.slot&&use.pulseSequence!==q.shots.at(-1)?.[0]){
          if(use.sourceId!==p.id||use.pulseSequence!==p.pulseSequence||use.skinId!==p.activeSkinId)q.errors++;
          q.shots.push([use.pulseSequence,m.loaded,m.reloadCompletedSequence,use.outcome]);
        }
      });
    }
  };
  const feedback=LongEmitterFeedback.prototype,faces=feedback.faces;
  feedback.faces=function(now,origin,...args){
    const result=faces.call(this,now,origin,...args),q=window.bridle;
    if(q&&origin&&audit.me.team===q.team&&audit.me.activeSlot===q.slot){
      if(!result.length||!this.shots.some(s=>s.carrierAnchored&&s.sourceId===audit.id&&
           s.pulseSequence===origin.pulseSequence&&s.slot===q.slot))q.errors++;
      q.launches.push(origin.pulseSequence);
      if(audit.me.longAmmo.reloadCompletedSequence===1)q.shotTime=now;
    }
    return result;
  };
  const proto=HeldDeviceView.prototype,draw=proto.draw;
  const angle=ctx=>{const m=ctx.getTransform();return Math.atan2(m.b,m.a)};
  proto.draw=function(ctx,p,t,light,kick,f){
    const q=window.bridle,m=p.longAmmo;
    if(!q||p.team!==q.team||p.activeSlot!==q.slot)return draw.apply(this,arguments);
    const paint=ctx.drawImage,base=angle(ctx);
    let combined;
    ctx.drawImage=function(...args){
      combined=angle(this)-base;
      return paint.apply(this,args);
    };
    try{draw.apply(this,arguments)}finally{ctx.drawImage=paint}
    if(!Number.isFinite(combined)||Math.abs(angle(ctx)-base)>.00001)q.errors++;
    if(m.reloading){
      q.angles[m.reloadStartedSequence-1].push([f.carryAngle,combined-f.carryAngle,combined]
        .map(v=>Math.round(v*1000)));
    }
    if(!q.shotImage&&t-q.shotTime>=35){
      const c=q.shotImage=document.createElement('canvas');
      c.width=ctx.canvas.width;c.height=ctx.canvas.height;
      c.getContext('2d').drawImage(ctx.canvas,0,0);
      q.shotSample=[p.pulseSequence,m.loaded,m.reloadCompletedSequence,Math.round(t-q.shotTime)];
    }
  };
}"""
READ="""()=>{const {motion,shots,angles,launches,shotSample}=bridle;
  return {motion,shots,angles,launches,shotSample}}"""


def verify(report,folder=None):
    if not __debug__:
        raise AssertionError('Enable assertions')
    assert report['world']=='depot' and report['loopbackOnly'] and report['sound']==DEFAULT
    assert report['fields']==room.FIELDS and report['motionFields']==MOTION and report['angleFields']==ANGLES
    assert type(report['reference']) is bool and report['motion']=='no-preference'
    wrist=-290 if report['reference'] else -245
    assert [(r['team'],r['slot']) for r in report['rows']]==[(t,s) for t in TEAMS for s in GUNS]
    for row in report['rows']:
        team,slot=row['team'],row['slot']
        key,cap,duration=GUNS[slot]
        assert row['weapon']==key and row['reloadMs']==duration and row['waitedMs']>=duration+80
        expected=room.expected(slot,guns=GUNS)
        n=expected[1][1]
        actor,peer=row['actor'],row['observer']
        assert actor['draws']==actor['wire']==peer['wire']==expected
        cues=[['pulse',team,slot,n],['swap',team,35,n],['swap',team,slot,n],
              ['long-reload-complete',team,slot,n],['pulse',team,slot,n+1]]
        assert actor['cues']==peer['cues']==cues,(actor['cues'],peer['cues'])
        assert actor['shots']==peer['shots']==[[n,cap-1,0,'miss'],[n+1,cap-1,1,'miss']]
        assert actor['launches']==[n,n+1] and actor['shotSample'][:3]==[n+1,cap-1,1]
        assert actor['shotSample'][3]>=35
        for client in (actor,peer):
            assert not client['errors'] and client['received']>=8
            for i,path in enumerate(client['motion']):
                assert len(path)>=2 and all(p[3:] == [True,'sprinting'] for p in path),path
                sign=(1 if team=='cyan' else -1)*(-1 if i else 1)
                assert sign*(path[-1][1]-path[0][1])>(4500 if i else 900)
                assert all(a[0]<=b[0] and sign*(b[1]-a[1])>=0 for a,b in zip(path,path[1:]))
                assert path[-1][0]-path[0][0]>duration*(.7 if i else .25)
        assert len(actor['angles'])==len(actor['samples'])==2
        for i,(samples,angles) in enumerate(zip(actor['samples'],actor['angles'])):
            assert len(samples)==len(angles)>0
            assert max(s[1] for s in samples)>=(75 if i else 30)
            assert all(a[0]<=b[0] and a[1]<=b[1] for a,b in zip(samples,samples[1:]))
            assert all(s[2:5]==[1,None,None] for s in samples)
            assert all(abs(a+b-c)<=1 for a,b,c in angles)
            assert min(a[1] for a in angles)==wrist
            assert any(carry<=-125 and roll==wrist for carry,roll,_ in angles)
        full=actor['samples'][1]
        mid=actor['mid']
        assert mid in full and 34<=mid[1]<=54
        carry,roll,total=actor['angles'][1][full.index(mid)]
        assert carry<=-125 and roll==wrist and total<roll
        assert actor['travel'] in full and 21<=actor['travel'][1]<=36 and actor['travel'][0]<mid[0]
        assert set(row['images'])=={f'{team}-{key}{tag}.webp' for tag in ('','-travel','-shot')}
        for name,stamp in row['images'].items():
            assert re.fullmatch('[a-f0-9]{64}',stamp)
            if folder is not None:
                assert digest(Path(folder)/name)==stamp
    assert not re.search(r'https?://|wss?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token',
                         json.dumps(report),re.I)
    return dict(teams=2,weapons=2,shots=8,canceled=4,recovered=4,images=12,layers=1,wristMrad=wrist)


def compare(before,after):
    assert before['reference'] and not after['reference']
    assert before['worldRevision']==after['worldRevision']
    result=dict(before=verify(before),after=verify(after))
    for old,new in zip(before['rows'],after['rows'],strict=True):
        for side in ('actor','observer'):
            for key in ('wire','shots','cues'):
                assert old[side][key]==new[side][key]
    return result


def exercise(actor,peer,slot,out):
    team=actor.evaluate('audit.me.team')
    name,cap,duration=GUNS[slot]
    print('Exercising',team,name,flush=True)
    states=room.expected(slot,guns=GUNS)
    keys=actor.keyboard

    def select():
        actor.locator('#loadout-toggle').click()
        actor.locator(f'#loadout-options [data-slot="{slot}"]').click()
        focus(actor)
        for p in (actor,peer):
            p.wait_for_function("""([team,slot])=>audit.state.players.some(p=>
                p.team===team&&p.activeSlot===slot&&p.weaponReady)""",arg=[team,slot])
        actor.wait_for_timeout(215)

    def check(index):
        actor.wait_for_function('s=>JSON.stringify(bridle.draws.at(-1))===JSON.stringify(s)',arg=states[index])
        peer.wait_for_function('s=>JSON.stringify(bridle.wire.at(-1))===JSON.stringify(s)',arg=states[index])

    def sprint(key):
        keys.down('Shift')
        keys.down(key)
        actor.wait_for_function("audit.me.sprinting&&audit.me.longAmmo.accuracy==='sprinting'")
        keys.press('r')

    def stop(key):
        keys.up(key)
        keys.up('Shift')
        actor.wait_for_function('!audit.me.sprinting')
        actor.wait_for_timeout(195)

    focus(actor)
    select()
    assert actor.evaluate('audit.me.longAmmo.reloadDurationMs')==duration
    for p in (actor,peer):
        p.evaluate('arm',[team,slot])
    check(0)
    keys.press('Space')
    check(1)
    actor.wait_for_function('audit.me.weaponReady')
    sprint('d')
    check(2)
    actor.wait_for_function('bridle.samples[0].at(-1)?.[1]>=34',polling=8)
    keys.press('k')
    check(3)
    stop('d')
    select()
    check(4)
    began=actor.evaluate('audit.state.inputTimeMs')
    actor.wait_for_function('t=>audit.state.inputTimeMs>=t',arg=began+duration+80)
    waited=actor.evaluate('audit.state.inputTimeMs')-began
    check(4)
    sprint('a')
    check(5)
    check(6)
    stop('a')
    keys.press('Space')
    check(7)
    actor.wait_for_function('audit.me.weaponReady&&bridle.shotImage')
    actor.wait_for_timeout(150)
    clients=[]
    for p in (actor,peer):
        assert p.evaluate(SETTINGS)==DEFAULT
        clients.append({**p.evaluate(room.REPORT),**p.evaluate(READ)})
    left,right=clients
    for key in ('draws','frames','samples','angles','launches'):
        del right[key]
    shots={}
    for tag,field in [('','image'),('-travel','travelImage'),('-shot','shotImage')]:
        path=out/f'{team}-{name}{tag}.webp'
        path.write_bytes(b64decode(actor.evaluate("k=>bridle[k].toDataURL('image/webp',.98).split(',')[1]",field)))
        shots[path.name]=digest(path)
    print('roll',min(left['angles'][1]),'cues',left['cues'],flush=True)
    return dict(team=team,slot=slot,weapon=name,reloadMs=duration,waitedMs=waited,
                actor=left,observer=right,images=shots)


def run(game,out,receipt,reference):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,local_game
    assert digest(game/'SHA256SUMS')==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        stamp,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==stamp
    errors=[]
    with TemporaryDirectory(dir=out) as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            tabs=setup(browser,f'http://127.0.0.1:{server.port}',errors)
            for p in tabs:
                p.emulate_media(reduced_motion='no-preference')
                p.evaluate(room.WATCH,True)
                p.evaluate(WATCH)
            join(tabs,'casual','SE-'+token_hex(4).upper())
            revision=receipt['worlds']['depot']
            for p in tabs:
                assert p.evaluate('audit.state.mapRevision')==revision
                assert not p.evaluate("matchMedia('(prefers-reduced-motion:reduce)').matches")
            rows=[exercise(tabs[i],tabs[1-i],slot,out) for i in (0,1) for slot in GUNS]
            assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        chrome=browser.version,world='depot',worldRevision=revision,loopbackOnly=True,
                        reference=reference,sound=DEFAULT,rows=rows,motion='no-preference',fields=room.FIELDS,
                        motionFields=MOTION,angleFields=ANGLES)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose a separate output folder')
    args.out.mkdir(parents=True,exist_ok=True)
    report=run(args.game.resolve(),args.out.resolve(),json.loads(args.receipt.read_bytes()),args.reference)
    save(args.out/'summary.json',report)
    print('Verified',verify(report,args.out))
