"""Check actual keyboard and picker input during reload cancellation in a private two-seat match."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import TEAMS, digest, focus, join, save, setup

AUTOMATIC={19,22,24,26,28,29,30,32,33,34}
ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/selvedge/sidearms'
PROFILES={r['slot']:r for r in json.loads((ROOT/'rooms.json').read_bytes())['rows']}
PHOTOS={18,24,27,31,33}
FIELDS=['slot','equip','pulse','loaded','reserve','reloading','started','completed']
COMMANDS=['type','seenTime','slot','equip','spawn','prior','ready']

WATCH="""async ()=>{
 const {HeldDeviceView}=await import('/loadout-view.js');
 const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
 let q;
 window.listenFor=([team,slot])=>{
   const p=qa.me.team===team?qa.me:qa.peer;
   q=window.eventLog={team,slot,prior:p.pulseSequence,equip:p.equipSequence,spawn:p.spawnSequence,
     wire:[],ticks:[],commands:[],keys:[],cues:[],misses:[],origins:[],photos:{},sprint:[],errors:0};
 };
 const now=()=>Math.round(performance.now()*1000);
 function packet(s){
   if(!q||s.type!=='state')return;
   const p=s.players.find(x=>x.team===q.team);
   if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||!p||p.spawnSequence!==q.spawn||
      s.players.some(x=>x.isBot||x.hp!==100||x.armor!==50)){q.errors++;return}
   const m=p.longAmmo,n=p.pulseSequence,t=s.inputTimeMs;
   if(![35,q.slot].includes(p.activeSlot)){q.errors++;return}
   const row=[p.activeSlot,p.equipSequence,n,m?.loaded??null,m?.reserve??null,
     !!m?.reloading,m?.reloadStartedSequence??0,m?.reloadCompletedSequence??0];
   if(m){
     q.profile??=[p.deviceKey,m.capacity,m.cadenceMs,m.reloadDurationMs,m.automatic];
     if(m.emptySequence||p.deviceKey!==q.profile[0])q.errors++;
   }
   if(m?.reloading&&p.sprinting)q.sprint.push([t,Math.round(p.x*1000),Math.round(p.z*1000),m.reloadRemainingMs]);
   const last=q.wire.at(-1);
   if(!last||last.some((v,i)=>v!==row[i])){
     if(last&&last[2]!==n){
       const use=p.lastLongUse;
       if(use?.sourceId!==p.id||use?.pulseSequence!==n||use?.slot!==q.slot||use?.outcome!=='miss')q.errors++;
       q.misses.push([n,t,...[use?.x,use?.y,use?.z].map(v=>Math.round(1000*v))]);
     }
     q.wire.push(row);q.ticks.push(t);
   }
   if(p.equipSequence===q.equip+2&&m&&!m.reloading&&p.weaponReady&&!p.sprinting){
     q.readyAt??=now();q.readyTick??=t;
   }
   q.last=t;
 }
 window.WebSocket=class extends WebSocket{
   constructor(...args){
     super(...args);
     this.addEventListener('message',e=>packet(JSON.parse(e.data)));
   }
   send(raw){
     const c=JSON.parse(raw);
     if(q&&qa.me.team===q.team&&['pulse','reload','equip'].includes(c.type)){
       q.commands.push([c.type,c.seenTimeMs??null,c.seenSlot??c.slot,c.seenEquip??null,c.seenSpawn,
         qa.me.pulseSequence,qa.me.weaponReady]);
       if(c.type==='pulse'&&qa.me.equipSequence===q.equip+2)q.firstUs??=now()-q.readyAt;
     }
     return super.send(raw);
   }
 };
 addEventListener('keydown',e=>{
   if(q&&qa.me.team===q.team&&e.code==='Space'&&e.isTrusted&&!e.repeat)
     q.keys.push([qa.me.equipSequence,qa.me.pulseSequence,!!qa.me.longAmmo?.reloading,qa.me.weaponReady]);
 },true);
 addEventListener('prism:audio-cue',({detail:d})=>{
   if(q&&d.actorId===(qa.me.team===q.team?qa.me:qa.peer).id)
     q.cues.push([d.cue,d.slot,d.pulseSequence]);
 });
 const feedback=LongEmitterFeedback.prototype,faces=feedback.faces;
 feedback.faces=function(t,origin,...rest){
   const result=faces.call(this,t,origin,...rest);
   if(q&&origin&&qa.me.team===q.team){
     const shot=this.shots.find(s=>s.sourceId===origin.sourceId&&s.pulseSequence===origin.pulseSequence);
     if(!shot?.carrierAnchored||shot.slot!==q.slot||origin.sourceId!==qa.me.id||
        !origin.from.every(Number.isFinite)||!result.length)q.errors++;
     q.origins.push(origin.pulseSequence);
     if(q.origins.length===2)q.shotAt=t;
   }
   return result;
 };
 const hand=HeldDeviceView.prototype,draw=hand.draw;
 hand.draw=function(ctx,p,t,...rest){
   const result=draw.call(this,ctx,p,t,...rest);
   if(q&&p.team===q.team&&[18,24,27,31,33].includes(q.slot)){
     const name=p.longAmmo?.reloading&&p.sprinting?'reload':
       p.activeSlot===35?'knife':q.shotAt&&t-q.shotAt>=35?'fired':null;
     if(name&&!q.photos[name]){
       const c=document.createElement('canvas');c.width=ctx.canvas.width;c.height=ctx.canvas.height;
       c.getContext('2d').drawImage(ctx.canvas,0,0);
       q.photos[name]=c;
     }
   }
   return result;
 };
 window.finishEvents=()=>{
   const {photos,readyAt,shotAt,...record}=q;
   q=null;
   return record;
 };
}"""


def verify(report,folder=None):
    if not __debug__:
        raise AssertionError('Run with assertions enabled')
    assert report['world']=='depot' and report['loopbackOnly'] and report['sound']==DEFAULT
    assert report['fields']==FIELDS and report['commandFields']==COMMANDS
    delay=report['delayMs']
    assert delay in (0,160) and len(report['rooms'])==4
    for room in report['rooms']:
        assert len(room)==2
        for frames,low,high in room:
            assert frames>50 and delay-2<=low<=high
    rows=report['rows']
    assert [(r['team'],r['slot']) for r in rows]==[(t,s) for t in TEAMS for s in range(18,35)]
    totals=dict(returns=0,shots=0,holds=0,images=0)
    for r in rows:
        team,slot=r['team'],r['slot']
        a,b=r['actor'],r['observer']
        profile=PROFILES[slot]
        size=profile['capacity']
        duration=profile['reloadMs']
        hold=team=='cyan' and slot in AUTOMATIC
        assert hold==r['hold']
        start=18 if slot<27 else 27
        prior=(slot-start)*2+sum(team=='cyan' and s in AUTOMATIC for s in range(start,slot))
        equip=(slot-start)*3+1
        n=prior+1
        wire=[[slot,equip,prior,size,size*2,False,0,0],
              [slot,equip,n,size-1,size*2,False,0,0],
              [slot,equip,n,size-1,size*2,True,1,0],
              [35,equip+1,n,None,None,False,0,0],
              [slot,equip+2,n,size-1,size*2,False,1,0]]
        cues=[['pulse',slot,n],['swap',35,n],['swap',slot,n]]
        for i in range(1,2+int(hold)):
            wire.append([slot,equip+2,n+i,size-1-i,size*2,False,1,0])
            cues.append(['pulse',slot,n+i])
        numbers=list(range(n,n+2+int(hold)))
        for item in (a,b):
            assert not item['errors'] and item['team']==team and item['slot']==slot
            assert item['profile']==[profile['weapon'],size,profile['cadenceMs'],duration,slot in AUTOMATIC]
            assert item['spawn']==a['spawn']>0 and item['equip']==equip and item['prior']==prior
            assert item['wire']==wire and item['cues']==cues
            assert [s[0] for s in item['misses']]==numbers
            assert all(len(s)==5 and all(type(v) is int for v in s) for s in item['misses'])
            t=item['ticks']
            assert len(t)==len(wire) and t==sorted(t)
            assert [m[1] for m in item['misses']]==[t[1],*t[5:]]
            assert 0<t[3]-t[2]<duration
            assert t[4]<=item['readyTick']<=t[5]
            assert item['last']>=max(t[2]+duration+140,t[-1]+240)
            assert len(item['sprint'])>=3
            assert all(t[2]<=ms<=t[3] and 0<remaining<=duration for ms,x,z,remaining in item['sprint'])
        assert a['misses']==b['misses'] and a['ticks'][1:]==b['ticks'][1:]
        assert a['origins']==numbers and not b['origins'] and not b['commands'] and not b['keys']
        assert a['keys']==[[equip,prior,False,True],[equip,n,True,True],[equip+2,n,False,True]]
        assert a['firstUs']>=0
        expected=[('pulse',slot,equip,prior),('reload',slot,equip,n),
                  ('equip',35,None,n),('equip',slot,None,n),('pulse',slot,equip+2,n)]
        if hold:
            expected.append(('pulse',slot,equip+2,n+1))
        ticks=a['ticks']
        for i,(command,state) in enumerate(zip(a['commands'],expected,strict=True)):
            kind,seen,device,visit,spawn,pulse,ready=command
            assert (kind,device,visit,pulse)==state and spawn==a['spawn'] and ready
            if kind=='pulse':
                lower,upper=(ticks[0],ticks[1]) if i==0 else (a['readyTick'],ticks[5]) if i==4 else (ticks[5],ticks[6])
                assert lower<=seen<=upper
            else:
                assert seen is None
        names={f'{team}-{slot}-{k}.webp' for k in ('reload','knife','fired')} if slot in PHOTOS else set()
        assert set(r['images'])==names
        if folder is not None:
            for name,stamp in r['images'].items():
                assert digest(Path(folder)/name)==stamp
        totals['returns']+=1
        totals['shots']+=len(numbers)
        totals['holds']+=int(hold)
        totals['images']+=len(names)
    assert totals==dict(returns=34,shots=78,holds=10,images=30)
    return totals


def compare(first,second):
    assert first['delayMs']==0 and second['delayMs']==160
    assert verify(first)==verify(second)
    for x,y in zip(first['rows'],second['rows'],strict=True):
        assert all(x['actor'][k]==y['actor'][k] for k in ('wire','origins','cues','profile','keys'))


def exercise(actor,peer,slot,out):
    team=actor.evaluate('qa.me.team')
    keys=actor.keyboard
    print(team,slot,flush=True)
    profile=PROFILES[slot]
    hold=team=='cyan' and slot in AUTOMATIC

    def pick():
        actor.locator('#loadout-toggle').click()
        actor.locator(f'#loadout-options [data-slot="{slot}"]').click()
        focus(actor)

    pick()
    for tab in (actor,peer):
        tab.wait_for_function("""([team,slot])=>{
            const p=qa.me.team===team?qa.me:qa.peer;
            return p.activeSlot===slot&&p.weaponReady&&!p.sprinting;
        }""",arg=[team,slot])
        tab.evaluate('listenFor',[team,slot])
    for tab in (actor,peer):
        tab.wait_for_function('eventLog.wire.length===1')
    keys.press('Space')
    actor.wait_for_function('eventLog.origins.length===1&&qa.me.weaponReady')
    direction='a' if slot%2 else 'd'
    keys.down('Shift')
    keys.down(direction)
    actor.wait_for_function("qa.me.sprinting&&qa.me.longAmmo.accuracy==='sprinting'")
    keys.press('r')
    actor.wait_for_function('eventLog.sprint.length>=3',polling=5)
    # Hold an ignored press through the switch. No release may fire the knife.
    keys.down('Space')
    keys.press('k')
    keys.up(direction)
    keys.up('Shift')
    actor.wait_for_function('qa.me.activeSlot===35&&!qa.me.sprinting',polling=5)
    if slot in PHOTOS:
        actor.wait_for_function('eventLog.photos.knife')
    keys.up('Space')
    pick()
    actor.wait_for_function('eventLog.readyAt',polling=5)
    if hold:
        keys.down('Space')
        actor.wait_for_function('eventLog.misses.length>=3',polling=5)
        keys.up('Space')
    else:
        keys.press('Space')
    actor.wait_for_function('n=>eventLog.origins.length>=n',arg=3 if hold else 2)
    # Wait beyond the original deadline to detect a stale reload, extra shot or cue.
    for tab in (actor,peer):
        tab.wait_for_function("""duration=>eventLog.last>=eventLog.ticks[2]+duration+140&&
            eventLog.last>=eventLog.ticks.at(-1)+240""",arg=profile['reloadMs'])
    images={}
    if slot in PHOTOS:
        for stage in ('reload','knife','fired'):
            f=out/f'{team}-{slot}-{stage}.webp'
            f.write_bytes(b64decode(actor.evaluate("k=>eventLog.photos[k].toDataURL('image/webp',.95).split(',')[1]",stage)))
            images[f.name]=digest(f)
    clients=[tab.evaluate('finishEvents()') for tab in (actor,peer)]
    row=dict(team=team,slot=slot,hold=hold,images=images,actor=clients[0],observer=clients[1])
    return row


def run(game,out,receipt,delay):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,local_game,hashes
    from shoulder_room import WATCH as LAG
    inv=game/'SHA256SUMS'
    assert digest(inv)==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inv.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    rows=[]
    rooms=[]
    errors=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            for team in TEAMS:
                for slots in (range(18,27),range(27,35)):
                    tabs=setup(browser,f'http://127.0.0.1:{server.port}',errors)
                    for page in tabs:
                        page.emulate_media(reduced_motion='no-preference')
                        page.evaluate(LAG,delay)
                        page.evaluate(WATCH)
                    join(tabs,'casual','TW-'+token_hex(4).upper())
                    for p in tabs:
                        p.wait_for_function('qa.me&&qa.peer')
                        assert p.evaluate('qa.revision')==receipt['worlds']['depot']
                    actor,peer=sorted(tabs,key=lambda t:t.evaluate("qa.me.team")!=team)
                    focus(actor)
                    for slot in slots:
                        rows.append(exercise(actor,peer,slot,out))
                        save(out/'progress.json',rows)
                    room=[]
                    for page in tabs:
                        assert page.evaluate(SETTINGS)==DEFAULT
                        room.append(page.evaluate("()=>[qa.received,Math.min(...qa.lag),Math.max(...qa.lag)]"))
                        page.close()
                    rooms.append(room)
                    assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        chrome=browser.version,world='depot',worldRevision=receipt['worlds']['depot'],loopbackOnly=True,
                        sound=DEFAULT,fields=FIELDS,commandFields=COMMANDS,delayMs=delay,rooms=rooms,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--delay',type=int,choices=(0,160),default=0)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose a separate output folder')
    report=run(args.game.resolve(),args.out.resolve(),json.loads(args.receipt.read_bytes()),args.delay)
    print(verify(report,args.out))
    save(args.out/'summary.json',report)
    (args.out/'progress.json').unlink()
    print('Complete',len(report['rows']))
