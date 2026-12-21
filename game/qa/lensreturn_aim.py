"""Measure arrow turns and AWP recovery through real sprint, crouch and weapon changes."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS,digest,focus,join,save,setup

WATCH="""async()=>{
 const {ArenaView}=await import('/arena.js');
 const draw=ArenaView.prototype.render;
 const c=document.getElementById('arena-view'),stage=document.getElementById('stage');
 let last,dir=0;
 qa.frames=[];
 qa.errors=0;
 for(const event of ['keydown','keyup'])addEventListener(event,e=>{
    if(!e.code.startsWith('Arrow'))return;
    if(e.target!==c||!e.isTrusted)qa.errors++;
    dir=event==='keyup'?0:e.code==='ArrowRight'?1:-1;
 },true);
 ArenaView.prototype.render=function(me,players,yaw,t,active,...rest){
   const result=draw.call(this,me,players,yaw,t,active,...rest);
   if(!active||this.canvas!==c)return result;
   const scoped=stage.hasAttribute('data-scoped');
   if(scoped!==!!this.scoped||(scoped&&me.activeSlot!==27))qa.errors++;
   if(last&&dir){
     const angle=yaw-last.yaw;
     const elapsed=Math.min(t-last.t,80);
     if(elapsed>0)qa.frames.push([dir,me.activeSlot,scoped,+elapsed.toFixed(5),
        +Math.atan2(Math.sin(angle),Math.cos(angle)).toFixed(9)]);
   }
   last={t,yaw};
   qa.view=[me.activeSlot,scoped,document.activeElement===c,me.crouching,me.sprinting];
   return result;
 };
 qa.ledger=p=>[p.activeSlot,p.equipSequence,p.pulseSequence,p.longAmmo?.loaded??null,
   p.longAmmo?.reserve??null,p.longAmmo?.reloading??false,p.weaponReady];
}"""


def run_case(p,peer,team,delay,out):
    focus(p)
    p.locator('#round-start').wait_for(state='hidden')
    p.locator('#loadout-toggle').click()
    p.locator('#loadout-options [data-slot="27"]').click()
    keys=p.keyboard
    mouse=p.mouse
    mouse.move(750,405)
    frames={}
    images={}
    stages={}

    def wait(expr):
        p.wait_for_function(expr,polling=7)

    def ledger(label,expr):
        wait('qa.me.'+expr)
        peer.wait_for_function('qa.peer.'+expr.replace('qa.me.','qa.peer.'),polling=7)
        a=p.evaluate('qa.ledger(qa.me)')
        b=peer.evaluate('qa.ledger(qa.peer)')
        assert a==b,(label,a,b)
        stages[label]=a

    def turn(name,slot,zoom,direction,photo=False):
        wait(f'qa.view?.[0]==={slot}&&qa.view[1]==={str(zoom).lower()}&&qa.view[2]')
        p.evaluate('qa.frames=[]')
        keys.down(direction)
        wait('qa.frames.length>=4')
        keys.up(direction)
        frames[name]=p.evaluate('qa.frames')
        if photo:
            path=out/f'{team}-{delay}-{name}.webp'
            path.write_bytes(b64decode(p.evaluate("""document.querySelector('#arena-view')
                .toDataURL('image/webp',.94).split(',')[1]""")))
            images[path.name]=digest(path)

    ledger('initial','activeSlot===27&&qa.me.weaponReady')
    turn('open',27,False,'ArrowRight')
    mouse.down(button='right')
    turn('zoom',27,True,'ArrowLeft',True)
    keys.press('Space')
    ledger('fired','pulseSequence===1&&qa.me.weaponReady')
    # Each team repeats both stances across the two delivery timings.
    sprint=(team=='cyan')!=(delay>0)
    stance='Shift' if sprint else 'c'
    flag='sprinting' if sprint else 'crouching'
    keys.down(stance)
    keys.down('a' if team=='cyan' else 'd')
    wait('qa.me.'+flag)
    keys.press('r')
    ledger('reload','longAmmo?.reloading&&qa.me.'+flag)
    turn('reload',27,True,'ArrowRight',True)
    keys.press('k')
    ledger('knife','activeSlot===35')
    turn('knife',35,False,'ArrowLeft',True)
    # The wheel returns from 26 to 27 while the original scope button is down.
    keys.press('9')
    ledger('ump','activeSlot===26')
    mouse.wheel(0,120)
    ledger('back','activeSlot===27&&qa.me.weaponReady')
    assert p.evaluate('qa.me.'+flag)
    turn('back',27,False,'ArrowRight',True)
    mouse.up(button='right')
    keys.up('a' if team=='cyan' else 'd')
    keys.up(stance)
    wait('!qa.me.crouching&&!qa.me.sprinting')
    mouse.down(button='right')
    turn('fresh',27,True,'ArrowLeft',True)
    keys.press('Space')
    ledger('second','pulseSequence===2&&qa.me.weaponReady')
    mouse.up(button='right')
    turn('release',27,False,'ArrowRight')
    p.wait_for_timeout(350)
    ledger('settled','pulseSequence===2&&qa.me.weaponReady')
    assert p.evaluate('qa.errors===0')
    print(team,delay,flag,stages,flush=True)
    return dict(team=team,delay=delay,stance=flag,stages=stages,frames=frames,images=images,
                minDelay=min(p.evaluate('qa.lag')),peakDelay=max(p.evaluate('qa.lag')),
                commands=p.evaluate("audit.sent.filter(c=>c[1]!=='input').map(c=>c.slice(1,3))"))


def verify(report,out):
    reference=report['reference']
    assert type(reference) is bool
    assert [(r['team'],r['delay']) for r in report['rows']]==[(t,d) for d in (0,160) for t in TEAMS]
    count=0
    for row in report['rows']:
        team,d=row['team'],row['delay']
        assert row['stance']==('sprinting' if (team=='cyan')!=(d>0) else 'crouching')
        assert d-2<=row['minDelay']<=row['peakDelay']
        if not d:
            assert row['peakDelay']==0
        states=row['stages']
        assert states['initial']==[27,1,0,5,10,False,True]
        assert states['fired']==[27,1,1,4,10,False,True]
        assert states['reload'][:6]==[27,1,1,4,10,True]
        assert states['knife'][:3]==[35,2,1] and states['ump'][:3]==[26,3,1]
        assert states['back']==[27,4,1,4,10,False,True]
        assert states['second']==states['settled']==[27,4,2,3,10,False,True]
        assert row['commands']==[['equip',27],['pulse',None],['reload',None],['equip',35],
                                 ['equip',26],['equip',27],['pulse',None]],row['commands']
        order=['open','zoom','reload','knife','back','fresh','release']
        assert list(row['frames'])==order
        for i,name in enumerate(order):
            records=row['frames'][name]
            assert len(records)>=4
            zoom=name in ('zoom','reload','fresh')
            for sign,slot,scoped,dt,yaw in records:
                assert sign==(-1)**i and slot==(35 if name=='knife' else 27)
                assert scoped==zoom and 0<dt<=80
                rate=2.3/(3 if zoom and not reference else 1)
                assert abs(sign*dt*rate/1000-yaw)<1e-7,(name,records)
            count+=len(records)
        expected={f'{team}-{d}-{name}.webp' for name in order[1:-1]}
        assert set(row['images'])==expected
        for name,stamp in row['images'].items():
            assert digest(out/name)==stamp
    return dict(heldTurns=28,frames=count,shots=8,images=20)


def run(game,receipt,out,reference):
    from playwright.sync_api import sync_playwright
    from shoulder_room import WATCH as LAG
    from verify_web_package import environment,local_game,hashes
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    rows=[]
    errors=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome') as browser:
            for delay in (0,160):
                tabs=setup(browser,f'http://127.0.0.1:{server.port}',errors)
                for p in tabs:
                    p.evaluate(LAG,delay)
                    p.evaluate(WATCH)
                join(tabs,'casual','LR-'+token_hex(4).upper())
                for p,other in zip(tabs,reversed(tabs)):
                    p.wait_for_function('qa.me&&qa.peer')
                    assert p.evaluate('qa.revision')==receipt['worlds']['depot']
                    rows.append(run_case(p,other,p.evaluate('qa.me.team'),delay,out))
                for p in tabs:
                    p.close()
                assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        worldRevision=receipt['worlds']['depot'],chrome=browser.version,reference=reference,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve(),args.reference)
    save(args.out/'summary.json',report)
    print(verify(report,args.out))
