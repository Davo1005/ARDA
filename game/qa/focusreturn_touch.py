"""Narrow Chrome touch: interrupt a held joystick and fire by switching tabs, then reconnect."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory
import traceback

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from carryover_scope import OBSERVE
from changeover_tabs import picture
from coldframe_respawn import PHOTO
from lastseat_browser import DEFAULT,SETTINGS
from roundtrip_series import TEAMS,digest,focus,join,setup
from verify_web_package import environment,hashes,local_game

SIZE=(640,320)


class Touch:
    def __init__(self,browser):
        self.browser=browser

    def new_page(self,**options):
        options.update(viewport=dict(width=SIZE[0],height=SIZE[1]),has_touch=True,is_mobile=True)
        return self.browser.new_context(**options).new_page()


WATCH="""()=>{
  const el=id=>document.getElementById(id);
  let q,socket,side,phase,pointers,blurAt;
  window.drop=()=>socket.close();
  window.watch=team=>{
    side=team;phase='held';pointers=new Set();
    q=window.tabLog={commands:[],tabs:[],buttons:[],cues:[],returns:[],edges:[]};
  };
  window.fresh=()=>phase='fresh';
  window.check=()=>[document.activeElement.id,!el('released').hidden,el('stage').hasAttribute('data-scoped'),
    el('touch-stick').hasAttribute('data-moving'),el('touch-stick').hasAttribute('data-running'),
    el('touch-crouch').getAttribute('aria-pressed')==='true',pointers.size];
  for(const kind of ['blur','focus'])window.addEventListener(kind,event=>{
    if(!q||event.target!==window)return;
    q.tabs.push([kind,event.isTrusted,document.hasFocus(),pointers.size]);
    if(kind==='blur'){
      phase='paused';blurAt=performance.now();
    }else q.awayMs=Math.round(performance.now()-blurAt);
  },true);
  for(const type of ['pointerdown','pointerup','pointercancel'])addEventListener(type,event=>{
    if(!q)return;
    if(!event.isTrusted||event.pointerType!=='touch')throw Error('trusted touch required');
    if(type==='pointerdown')pointers.add(event.pointerId);else pointers.delete(event.pointerId);
    q.buttons.push([phase,type,event.target.closest('button,#touch-stick')?.id??'other']);
  },true);
  addEventListener('pointermove',e=>{
    if(q&&phase==='paused'&&e.isTrusted&&pointers.has(e.pointerId)&&e.target.id==='touch-stick')
      q.oldDrag=true;
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(q&&d.cue==='pulse')q.cues.push([d.slot,d.pulseSequence]);
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);socket=this;
      this.addEventListener('message',event=>{
        if(!q||this!==socket)return;
        const s=JSON.parse(event.data);
        if(s.type==='welcome')q.returns.push(!!s.returned);
        if(s.type!=='state'||s.activeCount!==2||s.phase!=='playing')return;
        const p=s.players.find(x=>x.team===side);
        if(!p||s.players.some(x=>x.isBot))throw Error('unexpected roster');
        const row=[p.activeSlot,p.pulseSequence,p.longAmmo.loaded,p.longAmmo.reserve];
        if(JSON.stringify(q.edges.at(-1))!==JSON.stringify(row))q.edges.push(row);
      });
    }
    send(raw){
      if(q){
        const c=JSON.parse(raw);
        if(c.type==='input'){
          const moving=!!(c.forward||c.strafe||c.sprint||c.crouch);
          q.commands.push([phase,moving?'move':'stop',!!c.sprint]);
        }else q.commands.push([phase,c.type,c.seenSlot??null]);
      }
      return super.send(raw);
    }
  };
}"""


def exercise(actor,peer,away,cdp,slot,out):
    from sidestep_fire import center
    focus(actor)
    team=actor.evaluate('audit.me.team')
    if slot==27:
        actor.locator('#loadout-toggle').tap()
        actor.locator('#loadout-options [data-slot="27"]').tap()
    for p in (actor,peer):
        p.wait_for_function("""([team,slot])=>audit.state.players.some(x=>x.team===team&&
            x.activeSlot===slot&&x.weaponReady&&x.feedback===0)""",arg=[team,slot])
        p.evaluate('watch',team)
        p.wait_for_function('tabLog.edges.length>0')
    images={}
    views=[]
    def snap(tag):
        actor.evaluate("()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok())))")
        views.append(actor.evaluate("""()=>{
          const {slot,size:[w,h],focal,cross,draws}=optic.last;
          return [slot,Math.round(100*focal/Math.min(w*.77,h*1.25)),cross.length,draws];
        }"""))
        name=f'{team}-{slot}-{tag}.webp'
        images[name]=picture(out,name,actor.evaluate(PHOTO))

    def finger(kind,*points):
        cdp.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=list(points)))

    def move(sign):
        point=center(actor,'#touch-stick',1)
        finger('Start',point)
        point['y']-=sign*40
        finger('Move',point)
        actor.wait_for_function('check()[3]&&check()[4]')
        return point

    count=actor.evaluate('audit.me.pulseSequence')
    cadence=actor.evaluate('audit.me.longAmmo.cadenceMs')
    identity='[audit.state.matchId,audit.state.roundId,audit.id,audit.me.team]'
    original=actor.evaluate(identity)
    if slot==27:
        actor.locator('#touch-scope').tap()
        actor.wait_for_function('check()[2]')
    stick=move(1)
    fire=center(actor,'#use-device',2)
    finger('Start',stick,fire)
    actor.wait_for_function('n=>audit.me.pulseSequence>=n',arg=count+(2 if slot==19 else 1))
    held=actor.evaluate('check()')
    snap('held')
    away.bring_to_front()
    away.wait_for_timeout(600)
    actor.bring_to_front()
    actor.wait_for_function('document.hasFocus()&&check()[1]')
    paused=actor.evaluate('check()')
    # Old fingers remain physically down through the tab switch. Moving
    # the old joystick must not restart either control before reconnect.
    stick['y']+=70
    finger('Move',stick,fire)
    actor.wait_for_timeout(350)
    parked=actor.evaluate('check()')
    actor.evaluate('drop()')
    actor.locator('#reconnect-game').wait_for(state='visible')
    peer.wait_for_function('audit.state.heldCount===1&&audit.state.activeCount===1')
    finger('Cancel')
    actor.locator('#reconnect-game').tap()
    for p in (actor,peer):
        p.wait_for_function("audit.state.phase==='playing'&&audit.state.activeCount===2&&!audit.state.heldCount")
    actor.wait_for_function('tabLog.returns.length&&check()[0]==="arena-view"&&audit.me.weaponReady')
    assert actor.evaluate(identity)==original
    returned=actor.evaluate('check()')
    actor.wait_for_timeout(500)
    freeze=actor.evaluate('[audit.me.x,audit.me.z,audit.me.pulseSequence]')
    distance="""([team,x,z])=>{
        const p=audit.state.players.find(p=>p.team===team);
        return Math.round(1000*Math.hypot(p.x-x,p.z-z));
    }"""
    actor.wait_for_timeout(max(650,cadence+100))
    drift=[p.evaluate(distance,[team,*freeze]) for p in (actor,peer)]
    snap('returned')
    actor.evaluate('fresh()')
    if slot==27:
        actor.locator('#touch-scope').tap()
        actor.wait_for_function('check()[2]')
    move(-1)
    for p in (actor,peer):
        p.wait_for_function("""([team,x,z])=>{
            const p=audit.state.players.find(v=>v.team===team);
            return Math.hypot(p.x-x,p.z-z)>.2;
        }""",arg=[team,*freeze])
    finger('End')
    actor.locator('#use-device').tap()
    for p in (actor,peer):
        p.wait_for_function("""([team,n])=>audit.state.players.some(x=>x.team===team&&
            x.pulseSequence>n&&x.weaponReady)""",arg=[team,freeze[2]])
    end=actor.evaluate('check()')
    snap('fresh')
    client,observer=[p.evaluate('tabLog') for p in (actor,peer)]
    print(team,slot,client.get('oldDrag'),client['awayMs'],drift,flush=True)
    return dict(team=team,slot=slot,held=held,paused=paused,returned=returned,
                end=end,drift=drift,sameSeat=True,views=views,parked=parked,actor=client,peer=observer,images=images)


def verify(report,folder):
    """Replay the checks offline with the standard library."""
    data=report
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(folder)
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|FT-[0-9a-f]{8}',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    assert re.fullmatch('[0-9a-f]{64}',data['archiveSha256'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome']) and data['loopbackOnly']
    assert data['sound']==[65,False,False,False] and len(data['rows'])==4
    assert data['world']=='depot' and data['mode']=='casual'
    assert re.fullmatch('[0-9a-f]{64}',data['revision'])
    assert data['viewport']==list(SIZE)
    shots=0
    for index,row in enumerate(data['rows']):
        team=TEAMS[index//2]
        slot=(19,27)[index%2]
        scoped=slot==27
        assert row['team']==team and row['slot']==slot and row['sameSeat']
        assert row['held']==['arena-view',False,scoped,True,True,False,2]
        assert row['paused']==row['parked']==['resume',True,False,False,False,False,2]
        assert row['returned']==['arena-view',False,False,False,False,False,0]
        assert row['end']==['arena-view',False,scoped,False,False,False,0]
        assert row['drift']==[0,0]
        plain=[slot,100,0,1]
        view=[27,300,4,0] if scoped else plain
        assert row['views']==[view,plain,view]
        a,b=row['actor'],row['peer']
        assert a['tabs']==[['blur',True,False,2],['focus',True,True,2]] and a['returns']==[True]
        assert a['oldDrag'] and a['awayMs']>=580
        assert not any(b[key] for key in ('tabs','buttons','commands','returns'))
        def tap(stage,button):
            return [[stage,action,button] for action in ('pointerdown','pointerup')]
        buttons=tap('held','touch-scope') if scoped else []
        buttons.extend([[phase,kind,button] for phase,kind in [('held','pointerdown'),('paused','pointercancel')]
                        for button in ('touch-stick','use-device')])
        buttons.extend(tap('paused','reconnect-game'))
        if scoped:
            buttons.extend(tap('fresh','touch-scope'))
        buttons.extend(tap('fresh','touch-stick')+tap('fresh','use-device'))
        assert a['buttons']==buttons
        commands=a['commands']
        assert all(phase in ('held','paused','fresh') and
                   ([command,value] in (['stop',False],['move',True],['pulse',slot]))
                   for phase,command,value in commands)
        assert all(cmd=='stop' for phase,cmd,_ in commands if phase=='paused')
        for stage in ('held','fresh'):
            stream=[cmd for phase,cmd,_ in commands if phase==stage]
            assert stream[0]=='move' and 'stop' in stream and 'move' not in stream[stream.index('stop'):]
        fresh=[cmd for phase,cmd,_ in commands if phase=='fresh']
        assert fresh.count('pulse')==1 and fresh[-1]=='pulse'
        n=sum(cmd=='pulse' for _,cmd,_ in commands)
        assert (n==2 if scoped else n>=3)
        shots+=n
        base=data['rows'][index-1]['actor']['edges'][-1][1] if scoped else 0
        size=5 if scoped else 12
        assert a['edges']==b['edges']==[[slot,base+j,size-j,2*size] for j in range(n+1)]
        assert a['cues']==b['cues']==[[slot,base+j] for j in range(1,n+1)]
        assert set(row['images'])=={f'{team}-{slot}-{tag}.webp' for tag in ('held','returned','fresh')}
        for name,expected in row['images'].items():
            path=Path(folder)/name
            assert path.read_bytes()[8:12]==b'WEBP' and digest(path)==expected
    return dict(tabSwitches=4,returns=4,shots=shots,parkedShots=0,driftMm=0,images=12)


def run(game,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    stamp=digest(inventory)
    receipts=(json.loads(path.read_bytes()) for path in (QA.parent/'verification/arda-worlds').glob('*/player.json'))
    receipt=next((r for r in receipts if r.get('inventorySha256')==stamp),None)
    assert receipt,'Match the extracted player to its verified inventory'
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-focusreturn-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            errors,rows=[],[]
            tabs=setup(Touch(browser),url,errors)
            for p in tabs:
                p.evaluate(WATCH)
                p.evaluate(OBSERVE)
            join(tabs,'casual','FT-'+token_hex(4).upper())
            for p in tabs:
                assert p.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
            for actor,peer in (tabs,tabs[::-1]):
                cdp=actor.context.new_cdp_session(actor)
                cdp.send('Emulation.setFocusEmulationEnabled',{'enabled':False})
                away=actor.context.new_page(background=True)
                for slot in (19,27):
                    rows.append(exercise(actor,peer,away,cdp,slot,out))
                away.close()
                cdp.detach()
            for p in tabs:
                assert p.evaluate(SETTINGS)==DEFAULT
                p.context.close()
            assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        mode='casual',world='depot',revision=receipt['worlds']['depot'],
                        loopbackOnly=True,sound=DEFAULT,rows=rows,viewport=list(SIZE))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    try:
        report=run(args.game.resolve(),args.out.resolve())
        print(verify(report,args.out))
        (args.out/'summary.json').write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())
    except Exception as error:
        frames=[f'{Path(f.filename).name}:{f.lineno}' for f in traceback.extract_tb(error.__traceback__)
                if Path(f.filename).parent==QA]
        sys.exit(f'Focus touch failed ({type(error).__name__}) at {" > ".join(frames)}')
