"""Verify that a real Chrome tab switch cancels held keyboard fire and sprint."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import TEAMS, digest, focus, join, save, setup


# Restrict the log to controls and selected gameplay fields. Observe the real
# focus transition and both WebSocket clients, without synthesizing blur.
WATCH="""()=>{
 let log;
 window.watchTeam=team=>{
   log=window.trial={team,stage:'held',events:[],keys:[],inputs:[],shots:[],frames:[],errors:0};
 };
 for(const type of ['blur','focus'])window.addEventListener(type,e=>{
   if(!log||e.target!==window)return;
   log.stage=type;
   log.events.push([type,e.isTrusted,document.hasFocus()]);
 },true);
 for(const type of ['keydown','keyup'])window.addEventListener(type,e=>{
   if(log)log.keys.push([log.stage,type,e.code,e.repeat,e.isTrusted,document.activeElement.id]);
 },true);
 window.WebSocket=class extends WebSocket{
   constructor(...args){
     super(...args);
     this.addEventListener('message',e=>{
       if(!log)return;
       const s=JSON.parse(e.data);
       if(s.type!=='state')return;
       const p=s.players.find(x=>x.team===log.team);
       const m=p?.longAmmo;
       if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||s.players.some(x=>x.isBot)||
          !p||p.activeSlot!==19||!m?.automatic||m.capacity!==12||m.cadenceMs!==220||m.reloading||
          p.hp!==100||p.armor!==50){log.errors++;return}
       const row=[s.inputTimeMs,p.pulseSequence,m.loaded,p.sprinting,Math.round(p.x*1000),Math.round(p.z*1000)];
       const prev=log.frames.at(-1);
       if(!prev||prev.slice(1).some((v,i)=>v!==row[i+1]))log.frames.push(row);
       log.last=row[0];
     });
   }
   send(raw){
     if(log){
       const msg=JSON.parse(raw);
       if(msg.type==='input')log.inputs.push([log.stage,msg.forward,msg.strafe,msg.sprint,msg.crouch]);
       if(msg.type==='pulse')log.shots.push([log.stage,msg.seenSlot,qa.me.pulseSequence]);
     }
     super.send(raw);
   }
 };
 window.finishTest=()=>{
   log.lagMin=Math.min(...qa.lag);
   log.lagMax=Math.max(...qa.lag);
   const result=log;log=null;
   return result;
 };
}"""


def verify(report,folder=None):
    if not __debug__:
        raise AssertionError('Run with assertions enabled')
    assert report['loopbackOnly'] and report['world']=='depot' and report['sound']==DEFAULT
    rows=report['rows']
    assert [(r['team'],r['delay']) for r in rows]==[(t,d) for d in (0,160) for t in TEAMS]
    for row in rows:
        team,delay=row['team'],row['delay']
        assert row['picture']==f'{team}-{delay}.png'
        if folder is not None:
            assert digest(Path(folder)/row['picture'])==row['sha256']
        actor,observer=row['actor'],row['observer']
        assert not any(observer[k] for k in ('events','inputs','keys','shots'))
        assert actor['events']==[['blur',True,False],['focus',True,True]]
        assert actor['shots']==[['held',19,0],['held',19,1],['fresh',19,2]]
        held=['ShiftLeft','KeyD','Space']
        keys=actor['keys']
        assert keys[:3]==[['held','keydown',code,False,True,'arena-view'] for code in held]
        assert keys[3:6]==[['focus','keydown','Space',True,True,'resume'],
                          ['focus','keydown','Enter',False,True,'resume'],
                          ['focus','keyup','Enter',False,True,'arena-view']]
        assert keys[6:8]==[['resumed','keydown',code,True,True,'arena-view'] for code in held[1:]]
        assert keys[8:11]==[['resumed','keyup',code,False,True,'arena-view'] for code in reversed(held)]
        assert keys[11:]==[['fresh',kind,code,False,True,'arena-view']
                           for kind,codes in [('keydown',['KeyA','Space']),('keyup',['Space','KeyA'])] for code in codes]
        # Depending on the browser the neutral command may be sent by
        # canvas blur just before the window receives its blur event.
        movement=[]
        for stage,forward,strafe,sprint,crouch in actor['inputs']:
            assert forward==0 and not crouch
            if strafe or sprint:
                assert stage==('fresh' if strafe<0 else 'held')
            if not movement or movement[-1]!=(strafe,sprint):
                movement.append((strafe,sprint))
        assert movement==[(0,True),(1,True),(0,False),(-1,False),(0,False)]
        assert actor['frames'][0][1:]==observer['frames'][0][1:]
        assert actor['frames'][1:]==observer['frames'][1:]
        for log in (actor,observer):
            assert log['team']==team and not log['errors'] and log['stage']=='fresh'
            assert delay-2<=log['lagMin']<=log['lagMax']
            if delay==0:
                assert log['lagMin']==log['lagMax']==0
            frames=log['frames']
            ticks=[f[0] for f in frames]
            assert ticks==sorted(ticks) and log['last']-ticks[-1]>=310
            assert all(loaded==12-pulse for tick,pulse,loaded,sprint,x,z in frames)
            assert sorted(set(f[1] for f in frames))==[0,1,2,3]
            assert all(a[1]<=b[1] for a,b in zip(frames,frames[1:]))
            assert any(pulse==1 and sprint for tick,pulse,loaded,sprint,x,z in frames)
            early=[f for f in frames if f[0]<=log['stillAt']]
            late=frames[len(early):]
            parked=early[-1]
            assert parked[1:4]==[2,10,False] and log['stillAt']-parked[0]>=490
            assert abs(parked[4]-early[0][4])>100
            assert all(not f[3] for f in late) and late[-1][1:3]==[3,9]
            assert any(abs(f[4]-parked[4])>1 for f in late)
    return dict(switches=len(rows),shots=12,staleShots=0,images=len(rows))


def exercise(actor,peer,away,delay,out):
    focus(actor)
    team=actor.evaluate('qa.me.team')
    print('Checking',team,delay,flush=True)
    pages=(actor,peer)
    for p in pages:
        p.wait_for_function('qa.me.weaponReady && qa.peer.weaponReady')
        p.evaluate('watchTeam',team)
        p.wait_for_function('trial.frames.length')
    keys=actor.keyboard
    keys.down('Shift')
    keys.down('d')
    actor.wait_for_function('qa.me.sprinting')
    keys.down('Space')
    actor.wait_for_function("trial.shots.length>=2",polling=5)
    away.bring_to_front()
    away.wait_for_timeout(550)
    actor.bring_to_front()
    actor.wait_for_function('document.hasFocus()&&document.activeElement.id==="resume"')
    actor.wait_for_function('qa.me.weaponReady&&!qa.me.sprinting&&qa.me.pulseSequence>=2')
    # Old typematic Space cannot activate the newly focused Resume button.
    keys.down('Space')
    assert actor.evaluate('document.activeElement.id==="resume"')
    image=out/f'{team}-{delay}.png'
    actor.locator('#released').screenshot(path=str(image),animations='disabled')
    keys.press('Enter')
    actor.wait_for_function('document.activeElement.id==="arena-view"&&document.getElementById("released").hidden')
    actor.evaluate("trial.stage='resumed'")
    # Keep all three keys down across the transition and repeat the stale
    # movement and fire presses on the canvas before finally releasing them.
    keys.down('d')
    keys.down('Space')
    actor.wait_for_timeout(540)
    keys.up('Space')
    keys.up('d')
    keys.up('Shift')
    for p in pages:
        p.wait_for_function('trial.last-trial.frames.at(-1)[0]>=490')
        p.evaluate("trial.stillAt=trial.last;trial.stage='fresh'")
    keys.down('a')
    actor.wait_for_function("qa.me.longAmmo.accuracy==='moving'")
    keys.press('Space')
    keys.up('a')
    for p in pages:
        p.wait_for_function('trial.frames.at(-1)[1]>=3&&trial.last-trial.frames.at(-1)[0]>=310')
    a,b=[p.evaluate('finishTest()') for p in pages]
    return dict(team=team,delay=delay,actor=a,observer=b,picture=image.name,sha256=digest(image))


def run(game,out,receipt):
    from playwright.sync_api import sync_playwright
    from shoulder_room import WATCH as LAG
    from verify_web_package import environment,hashes,local_game
    inv=game/'SHA256SUMS'
    assert digest(inv)==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inv.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    rows=[]
    errors=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            # Each account has its own browser context. A second tab in that
            # context causes a trusted blur when Playwright's forced focus is off.
            class Pages:
                def new_page(self,**options):
                    return browser.new_context(**options).new_page()
            for delay in (0,160):
                tabs=setup(Pages(),f'http://127.0.0.1:{server.port}',errors)
                for p in tabs:
                    p.evaluate(LAG,delay)
                    p.evaluate(WATCH)
                join(tabs,'casual','RK-'+token_hex(4).upper())
                for p in tabs:
                    p.wait_for_function('qa.me&&qa.peer')
                    assert p.evaluate('qa.revision')==receipt['worlds']['depot']
                for actor,peer in (tabs,tabs[::-1]):
                    cdp=actor.context.new_cdp_session(actor)
                    cdp.send('Emulation.setFocusEmulationEnabled',{'enabled':False})
                    away=actor.context.new_page(background=True)
                    rows.append(exercise(actor,peer,away,delay,out))
                    save(out/'progress.json',rows)
                    away.close()
                    cdp.detach()
                for p in tabs:
                    assert p.evaluate(SETTINGS)==DEFAULT
                    p.context.close()
                assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        chrome=browser.version,world='depot',worldRevision=receipt['worlds']['depot'],loopbackOnly=True,
                        sound=DEFAULT,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use assertions and an unused output folder outside the package')
    report=run(args.game.resolve(),args.out.resolve(),json.loads(args.receipt.read_bytes()))
    print(verify(report,args.out))
    save(args.out/'summary.json',report)
    (args.out/'progress.json').unlink()
