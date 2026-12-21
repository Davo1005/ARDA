"""Exercise a held AWP zoom over a trusted tab switch in real Chrome rooms."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from math import atan2,cos,sin
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import TEAMS, digest, focus, join, save, setup


WATCH="""()=>{
 let trial;
 const canvas=document.getElementById('arena-view');
 const state=()=>[document.pointerLockElement===canvas,document.activeElement.id,
    document.getElementById('stage').hasAttribute('data-scoped'),document.getElementById('released').hidden];
 window.watchTeam=team=>{
    trial=window.logTest={team,tabs:[],frames:[],buttons:[],moves:[],commands:[],samples:[],errors:0};
 };
 window.checkPoint=key=>{
    const m=qa.me.longAmmo;
    trial.samples.push([key,...state(),qa.me.pulseSequence,m.loaded,m.reserve,m.reloading]);
 };
 for(const type of ['blur','focus'])window.addEventListener(type,e=>{
   if(!trial||e.target!==window)return;
   trial.tabs.push([type,e.isTrusted,document.hasFocus()]);
   if(type==='blur')trial.remaining=qa.me.longAmmo.reloadRemainingMs;
 });
 for(const type of ['mousedown','mouseup'])window.addEventListener(type,e=>{
   if(trial)trial.buttons.push([type,e.button,e.isTrusted,...state()]);
 });
 window.addEventListener('mousemove',e=>{
   if(trial&&document.pointerLockElement===canvas&&e.movementX)
     trial.moves.push([e.isTrusted,e.movementX,...state()]);
 });
 window.WebSocket=class extends WebSocket{
   constructor(...args){
     super(...args);
     this.addEventListener('message',e=>{
       if(!trial)return;
       const s=JSON.parse(e.data);
       if(s.type!=='state')return;
       const p=s.players.find(x=>x.team===trial.team);
       const m=p?.longAmmo;
       if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||s.players.some(x=>x.isBot)||
          !p||p.activeSlot!==27||m?.automatic||m?.capacity!==5||m.cadenceMs!==820||
          m.reloadDurationMs!==1780){trial.errors++;return}
       const row=[s.inputTimeMs,p.pulseSequence,m.loaded,m.reserve,m.reloading,
          m.reloadStartedSequence,m.reloadCompletedSequence];
       const prev=trial.frames.at(-1);
       if(!prev||prev.slice(1).some((v,i)=>v!==row[i+1]))trial.frames.push(row);
       trial.last=row[0];
     });
   }
   send(raw){
     if(trial){
       const m=JSON.parse(raw);
       if(m.type==='input')trial.lastInput=m.yaw;
       if(m.type==='pulse'||m.type==='reload')trial.commands.push([m.type,qa.me.activeSlot,...state()]);
     }
     super.send(raw);
   }
 };
 window.finishTest=()=>{
    trial.lag=[Math.min(...qa.lag),Math.max(...qa.lag)];
    const result=trial;trial=null;
    return result;
 };
}"""

ARENA=[True,'arena-view',False,True]
SCOPE=[True,'arena-view',True,True]
HELD=[False,'arena-view',False,True]
PAUSE=[False,'resume',False,False]
FRAMES=[
    [0,5,10,False,0,0],
    [1,4,10,False,0,0],
    [1,4,10,True,1,0],
    [1,5,9,False,1,1],
    [2,4,9,False,1,1],
]


def delta(a,b):
    return atan2(sin(b-a),cos(b-a))


def verify(report,folder=None):
    if not __debug__:
        raise AssertionError('Run with assertions enabled')
    assert report['loopbackOnly'] and report['world']=='depot' and report['sound']==DEFAULT
    assert type(report['reference']) is bool
    rows=report['rows']
    assert [(r['team'],r['delay']) for r in rows]==[(t,d) for d in (0,160) for t in TEAMS]
    for row in rows:
        team,delay=row['team'],row['delay']
        assert set(row['images'])=={f'{team}-{delay}-{s}.webp' for s in ('reload','resumed','turn','fresh')}
        if folder is not None:
            for name,stamp in row['images'].items():
                assert digest(Path(folder)/name)==stamp
        a,b=row['actor'],row['observer']
        assert not any(b[k] for k in ('tabs','moves','buttons','commands','samples'))
        assert a['tabs']==[['blur',True,False],['focus',True,True]]
        assert 0<a['remaining']<=1780
        assert a['commands']==[['pulse',27,*SCOPE],['reload',27,*SCOPE],['pulse',27,*ARENA]]
        assert a['frames'][1:]==b['frames'][1:]
        for log in (a,b):
            assert log['team']==team and not log['errors']
            minimum,peak=log['lag']
            assert delay-2<=minimum<=peak
            if not delay:
                assert not minimum and not peak
            frames=log['frames']
            assert [r[1:] for r in frames]==FRAMES
            ticks=[r[0] for r in frames]
            assert ticks==sorted(ticks)
            assert log['last']-ticks[-1]>=820
        assert a['samples']==[
            ['reload',*SCOPE,*FRAMES[2][:4]],
            ['pause',*PAUSE,*FRAMES[3][:4]],
            ['resumed',*HELD,*FRAMES[3][:4]],
            ['released',*HELD,*FRAMES[3][:4]],
            ['fired',*ARENA,*FRAMES[4][:4]],
            ['fresh',*SCOPE,*FRAMES[4][:4]],
            ['idle',*ARENA,*FRAMES[4][:4]],
        ],a['samples']
        assert a['buttons']==[
            ['mousedown',2,True,*SCOPE],['mouseup',2,True,*HELD],
            ['mousedown',0,True,*HELD],['mouseup',0,True,*HELD],
            ['mousedown',0,True,*ARENA],['mouseup',0,True,*ARENA],
            ['mousedown',2,True,*SCOPE],['mouseup',2,True,*ARENA],
        ],a['buttons']
        assert len(a['moves'])==len(row['turns'])==8
        for i,(move,turn) in enumerate(zip(a['moves'],row['turns'],strict=True)):
            scoped=i%4>=2
            dx=60 if i%2==0 else -60
            assert move==[True,dx,*(SCOPE if scoped else ARENA)],move
            expected=dx*(.0008 if scoped and not report['reference'] else .0024)
            start,sent,local,remote=turn
            assert abs(delta(start,sent)-expected)<.0002,turn
            assert abs(delta(sent,local))<.0002 and abs(delta(sent,remote))<.0002,turn
    return dict(switches=len(rows),shots=8,turns=32,images=16,staleShots=0)


def exercise(actor,peer,away,delay,out):
    focus(actor)
    team=actor.evaluate('qa.me.team')
    print('Checking',team,delay,flush=True)
    actor.locator('#loadout-toggle').click()
    actor.locator('#loadout-options [data-slot="27"]').click()
    actor.wait_for_function('qa.me.activeSlot===27&&qa.me.weaponReady')
    peer.wait_for_function('qa.peer.activeSlot===27&&qa.peer.weaponReady')
    canvas=actor.locator('#arena-view')

    def lock():
        actor.mouse.click(750,405)
        actor.wait_for_function('document.pointerLockElement===document.activeElement&&document.activeElement.id==="arena-view"')
    lock()
    for p in (actor,peer):
        p.evaluate('watchTeam',team)
        p.wait_for_function('logTest.frames.length')
    turns=[]
    images={}

    def capture(name):
        actor.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))")
        f=out/f'{team}-{delay}-{name}.webp'
        f.write_bytes(b64decode(canvas.evaluate("c=>c.toDataURL('image/webp',.86).split(',')[1]")))
        images[f.name]=digest(f)

    def pan(photograph=False):
        for x in (810,750):
            start=actor.evaluate('qa.me.yaw')
            actor.mouse.move(x,405)
            actor.wait_for_function('y=>Math.abs(qa.me.yaw-y)>.01',arg=start)
            sent,local=actor.evaluate('[logTest.lastInput,qa.me.yaw]')
            peer.wait_for_function('y=>Math.abs(qa.peer.yaw-y)<.0002',arg=local)
            turns.append([start,sent,local,peer.evaluate('qa.peer.yaw')])
            if photograph and x==810:
                capture('turn')

    def sample(name,image=False):
        actor.evaluate('checkPoint',name)
        if image:
            capture(name)

    pan()
    actor.mouse.down(button='right')
    pan()
    actor.keyboard.press('Space')
    actor.wait_for_function('qa.me.pulseSequence===1')
    actor.keyboard.press('r')
    actor.wait_for_function('qa.me.longAmmo.reloading')
    sample('reload',True)
    away.bring_to_front()
    away.wait_for_timeout(480)
    actor.bring_to_front()
    actor.wait_for_function('document.hasFocus()&&document.activeElement.id==="resume"&&qa.me.weaponReady')
    actor.wait_for_function('qa.me.longAmmo.reloadCompletedSequence===1')
    sample('pause')
    actor.keyboard.press('Enter')
    actor.wait_for_function('document.activeElement.id==="arena-view"')
    sample('resumed',True)
    actor.mouse.up(button='right')
    sample('released')
    lock()
    pan()
    actor.mouse.click(750,405)
    actor.wait_for_function('qa.me.pulseSequence===2&&qa.me.weaponReady')
    sample('fired')
    actor.mouse.down(button='right')
    pan(photograph=True)
    sample('fresh',True)
    actor.mouse.up(button='right')
    sample('idle')
    for p in (actor,peer):
        p.wait_for_function('logTest.last-logTest.frames.at(-1)[0]>=820')
    a,b=[p.evaluate('finishTest()') for p in (actor,peer)]
    print(team,delay,'unscoped and 3x turns',*[round(delta(x,y),4) for x,y,*_ in turns],flush=True)
    return dict(team=team,delay=delay,actor=a,observer=b,turns=turns,images=images)


def run(game,out,receipt,reference):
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
                join(tabs,'casual','LB-'+token_hex(4).upper())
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
                        sound=DEFAULT,rows=rows,reference=reference)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use assertions and an unused output folder outside the package')
    report=run(args.game.resolve(),args.out.resolve(),json.loads(args.receipt.read_bytes()),args.reference)
    print(verify(report,args.out))
    save(args.out/'summary.json',report)
    (args.out/'progress.json').unlink()
