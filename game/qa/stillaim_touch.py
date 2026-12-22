"""Two mobile Chrome seats, AWP scope, a tab switch and a live change to knife."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

SIZE=[640,320]
TEAMS=('cyan','amber')
DEFAULT=[65,False,False,False]

WATCH="""()=>{
  let phase,side,q,down,lastBlur;
  const el=id=>document.getElementById(id);
  window.begin=t=>{
    phase='scope';side=t;down=new Set();
    q=window.recorded={events:[],tabs:[],cues:[],commands:[],edges:[],drags:[],ends:[],packets:0};
  };
  window.phase=p=>phase=p;
  window.halt=()=>q=null;
  addEventListener('touchend',e=>{
    if(q&&phase==='stale')q.ends.push([e.isTrusted,e.changedTouches.length,e.touches.length]);
  },true);
  const tag=e=>e.target.closest('[data-slot]')?'tile':e.target.closest('button,canvas,#touch-stick')?.id||'other';
  window.check=()=>[document.activeElement.id,!el('released').hidden,el('stage').hasAttribute('data-scoped'),
    el('touch-stick').hasAttribute('data-moving'),el('touch-stick').hasAttribute('data-running'),
    el('touch-crouch').getAttribute('aria-pressed')==='true',down.size,el('use-device').textContent,
    el('touch-scope').hidden,el('touch-scope').getAttribute('aria-pressed')];
  for(const type of ['blur','focus'])addEventListener(type,e=>{
    if(!q||e.target!==window)return;
    q.tabs.push([type,e.isTrusted,document.hasFocus(),down.size]);
    if(type==='blur'){phase='away';lastBlur=performance.now()}
    else q.awayMs=Math.round(performance.now()-lastBlur);
  },true);
  for(const type of ['pointerdown','pointerup','pointercancel','pointermove'])addEventListener(type,e=>{
    if(!q)return;
    if(!e.isTrusted||e.pointerType!=='touch')throw Error('trusted touch required');
    if(type==='pointermove'){
      if(down.has(e.pointerId)&&phase==='stale'&&!q.drags.includes(tag(e)))q.drags.push(tag(e));
      return;
    }
    if(type==='pointerdown')down.add(e.pointerId);else down.delete(e.pointerId);
    q.events.push([phase,type,tag(e)]);
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(q&&d.cue==='pulse')q.cues.push([d.slot,d.pulseSequence]);
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!q)return;
        q.packets++;
        const state=JSON.parse(e.data);
        if(!e.isTrusted||state.type!=='state'||state.phase!=='playing'||state.activeCount!==2||
            state.heldCount||state.players.some(p=>p.isBot))throw Error('unexpected roster');
        const p=state.players.find(p=>p.team===side);
        const row=[p.activeSlot,p.equipSequence,p.pulseSequence,p.longAmmo?.loaded??null,p.longAmmo?.reserve??null];
        if(JSON.stringify(q.edges.at(-1))!==JSON.stringify(row))q.edges.push(row);
      });
    }
    send(raw){
      if(q){
        const c=JSON.parse(raw);
        if(c.type==='input')q.commands.push([phase,c.forward||c.strafe||c.crouch||c.sprint?'move':'stop',!!c.sprint]);
        else q.commands.push([phase,c.type,c.slot??c.seenSlot??null]);
      }
      return super.send(raw);
    }
  };
}"""


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def exercise(actor,peer,away,cdp,out):
    from changeover_tabs import picture
    from coldframe_respawn import PHOTO
    from sidestep_fire import center
    from roundtrip_series import focus
    focus(actor)
    team=actor.evaluate('audit.me.team')
    identity='[audit.state.matchId,audit.state.roundId,audit.id,audit.me.spawnSequence]'
    original=actor.evaluate(identity)
    def both(condition):
        for page in (actor,peer):
            page.wait_for_function('team=>audit.state.players.some(p=>p.team===team&&('+condition+'))',arg=team)
    actor.locator('#round-start').wait_for(state='hidden')
    actor.locator('#loadout-toggle').tap()
    actor.locator('#loadout-options [data-slot="27"]').tap()
    both('p.activeSlot===27&&p.weaponReady')
    for page in (actor,peer):
        page.evaluate('begin',team)
        page.wait_for_function('recorded.edges.length===1')
    images,states={},{}
    def state(stage,photo=False):
        actor.evaluate("()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok())))")
        view=actor.evaluate("""()=>{
          const {slot,size:[w,h],focal,cross,draws}=optic.last;
          return [slot,Math.round(100*focal/Math.min(w*.77,h*1.25)),cross.length,draws];
        }""")
        players=[page.evaluate("""team=>{
            const p=audit.state.players.find(v=>v.team===team);
            return [p.activeSlot,p.pulseSequence,Math.round(1000*p.x),Math.round(1000*p.z),
                Math.round(1e5*p.yaw),p.sprinting,p.crouching];
        }""",team) for page in (actor,peer)]
        states[stage]=dict(view=view,controls=actor.evaluate('check()'),players=players)
        if photo:
            name=f'{team}-{stage}.webp'
            images[name]=picture(out,name,actor.evaluate(PHOTO))

    def finger(kind,*points):
        cdp.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=list(points)))

    def tap(selector,n=5):
        target=center(actor,selector,n)
        finger('Start',target)
        finger('End',target)

    actor.locator('#touch-scope').tap()
    actor.wait_for_function('check()[2] && optic.last.cross.length===4')
    stick=center(actor,'#touch-stick',1)
    finger('Start',stick)
    stick['y']-=40
    finger('Move',stick)
    actor.wait_for_function('check()[3]&&check()[4]')
    start=actor.evaluate('optic.last.yaw')
    turn=center(actor,'#arena-view',2)
    finger('Start',turn)
    for _ in range(4):
        turn['x']+=12
        finger('Move',turn)
    actor.wait_for_function("""old=>{
        const d=optic.last.yaw-old,el=document.getElementById('arena-view');
        return Math.abs(Math.atan2(Math.sin(d),Math.cos(d))-
                        48/(3*Math.min(el.clientWidth*.77,el.clientHeight*1.25)))<.002;
    }""",arg=start)
    delta=actor.evaluate("""old=>{
        const d=optic.last.yaw-old,el=document.getElementById('arena-view');
        return [Math.atan2(Math.sin(d),Math.cos(d)),Math.min(el.clientWidth*.77,el.clientHeight*1.25)];
    }""",start)
    fire=center(actor,'#use-device',3)
    finger('Start',fire)
    both('p.pulseSequence===1&&p.sprinting')
    state('held',True)
    away.bring_to_front()
    away.wait_for_timeout(750)
    actor.bring_to_front()
    actor.wait_for_function('document.hasFocus()&&check()[1]')
    both('!p.sprinting&&p.feedback===0')
    state('away')
    actor.evaluate("phase('resume')")
    # A new canvas touch resumes the player independently of three old contacts.
    target=actor.evaluate("""()=>{
        for(let x=100;x<540;x+=15)for(let y=65;y<260;y+=15)
            if(document.elementFromPoint(x,y)?.id==='arena-view')return {x,y,id:5};
        throw Error('no visible canvas');
    }""")
    finger('Start',target)
    finger('End',target)
    actor.wait_for_function('!check()[1]')
    state('resume',True)
    actor.evaluate("phase('knife')")
    tap('#loadout-toggle')
    target='#loadout-options [data-slot="35"]'
    actor.locator(target).scroll_into_view_if_needed()
    tap(target)
    both('p.activeSlot===35&&p.weaponReady')
    state('knife',True)
    actor.evaluate("phase('stale')")
    stick['y']+=76
    turn['x']-=48
    finger('Move',stick)
    finger('Move',turn)
    actor.wait_for_timeout(220)
    for pt in (turn,fire,stick):
        finger('End',pt)
    actor.wait_for_timeout(800)
    state('stale')
    actor.evaluate("phase('fresh')")
    stick=center(actor,'#touch-stick',1)
    finger('Start',stick)
    stick['y']+=40
    finger('Move',stick)
    both('p.sprinting')
    actor.wait_for_timeout(200)
    finger('End')
    both('!p.sprinting')
    actor.wait_for_timeout(300)
    both("p.expansionStatus==='needsOpponent'")
    actor.locator('#use-device').tap()
    actor.wait_for_timeout(400)
    state('strike')
    actor.evaluate("phase('again')")
    actor.locator('#loadout-toggle').tap()
    actor.locator('#loadout-options [data-slot="27"]').tap()
    both('p.activeSlot===27&&p.weaponReady')
    actor.locator('#touch-scope').tap()
    actor.wait_for_function('check()[2] && optic.last.cross.length===4')
    actor.locator('#use-device').tap()
    both('p.pulseSequence===2&&p.weaponReady&&p.feedback===0')
    actor.wait_for_timeout(200)
    state('fresh',True)
    assert actor.evaluate(identity)==original
    a,b=[p.evaluate('recorded') for p in (actor,peer)]
    for p in (actor,peer):
        p.evaluate('halt()')
    print(team,delta,a['ends'],a['packets'],b['packets'],flush=True)
    return dict(team=team,states=states,turn=delta,sameSeat=True,knifeNeedsOpponent=True,actor=a,peer=b,images=images)


def run(game,receipt,out):
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,hashes,local_game
    from focusreturn_touch import Touch
    from carryover_scope import OBSERVE
    from roundtrip_series import setup,join
    from lastseat_browser import SETTINGS
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256'] and digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(parents=True,exist_ok=False)
    errors,rows=[],[]
    with TemporaryDirectory(prefix='arda-stillaim-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            tabs=setup(Touch(browser),f'http://127.0.0.1:{server.port}',errors)
            for p in tabs:
                p.evaluate(WATCH)
                p.evaluate(OBSERVE)
            join(tabs,'casual','ST-'+token_hex(4).upper())
            for p in tabs:
                assert p.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
            for actor,peer in (tabs,tabs[::-1]):
                cdp=actor.context.new_cdp_session(actor)
                cdp.send('Emulation.setFocusEmulationEnabled',{'enabled':False})
                away=actor.context.new_page(background=True)
                rows.append(exercise(actor,peer,away,cdp,out))
                away.close()
                cdp.detach()
            for p in tabs:
                assert p.evaluate(SETTINGS)==DEFAULT
                p.context.close()
            assert not errors, len(errors)
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        inventory=receipt['inventorySha256'],server=receipt['serverSha256'],
                        mode='casual',world='depot',revision=receipt['worlds']['depot'],
                        loopbackOnly=True,sound=DEFAULT,rows=rows,viewport=SIZE)


def verify(data,folder):
    """Recheck sanitized traces and game-only pictures using only the standard library."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(folder)
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|ST-[0-9a-f]{8}',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    for key in ('archiveSha256','server','inventory','revision'):
        assert re.fullmatch('[0-9a-f]{64}',data[key])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    assert data['loopbackOnly'] and data['sound']==DEFAULT and data['viewport']==SIZE
    assert data['mode']=='casual' and data['world']=='depot'
    assert [r['team'] for r in data['rows']]==list(TEAMS)
    for row in data['rows']:
        assert row['sameSeat'] and row['knifeNeedsOpponent']
        angle,focal=row['turn']
        assert 0<focal<1000 and abs(angle-48/(3*focal))<.002
        actor,peer=row['actor'],row['peer']
        assert actor['tabs']==[['blur',True,False,3],['focus',True,True,3]] and actor['awayMs']>=730
        assert actor['ends']==[[True,1,2],[True,1,1],[True,1,0]]
        assert sorted(actor['drags'])==['arena-view','touch-stick']
        assert min(actor['packets'],peer['packets'])>=20
        assert not any(peer[k] for k in ('tabs','events','commands','ends','drags'))
        assert actor['edges']==peer['edges']==[
            [27,1,0,5,10],[27,1,1,4,10],[35,2,1,None,None],[27,3,1,4,10],[27,3,2,3,10]]
        assert actor['cues']==peer['cues']==[[27,1],[27,2]]
        def tap(phase,control):
            return [[phase,edge,control] for edge in ('pointerdown','pointerup')]
        buttons=tap('scope','touch-scope')
        buttons.extend(['scope','pointerdown',c] for c in ('touch-stick','arena-view','use-device'))
        buttons+=tap('resume','arena-view')+tap('knife','loadout-toggle')+tap('knife','tile')
        buttons.extend(['stale','pointerup',c] for c in ('arena-view','use-device','touch-stick'))
        buttons+=tap('fresh','touch-stick')+tap('fresh','use-device')
        for control in ('loadout-toggle','tile','touch-scope','use-device'):
            buttons+=tap('again',control)
        assert actor['events']==buttons
        commands=actor['commands']
        assert [c for c in commands if c[1] not in ('move','stop')]==[
            ['scope','pulse',27],['knife','equip',35],['fresh','pulse',35],
            ['again','equip',27],['again','pulse',27]]
        for phase,cmd,value in commands:
            if cmd=='move':
                assert phase in ('scope','fresh') and value
            if cmd=='stop':
                assert not value
        movement=[phase for phase,cmd,_ in commands if cmd=='move']
        assert movement[0]=='scope' and movement[-1]=='fresh'
        assert 'stop' in [cmd for phase,cmd,_ in commands if phase in ('scope','away')]
        assert 'stop' in [cmd for phase,cmd,_ in commands if phase=='fresh']
        states=row['states']
        assert set(states)=={'held','away','resume','knife','stale','strike','fresh'}
        for stage,frame in states.items():
            scoped=stage in ('held','fresh')
            running=stage=='held'
            paused=stage=='away'
            knife=stage in ('knife','stale','strike')
            contacts=3 if stage in ('held','away','resume','knife') else 0
            slot=35 if knife else 27
            assert frame['controls']==['resume' if paused else 'arena-view',paused,scoped,
                running,running,False,contacts,'Strike' if knife else 'Fire',knife,str(scoped).lower()]
            assert frame['view']==([27,300,4,0] if scoped else [slot,100,0,1])
            mine,other=frame['players']
            assert mine[:2]==other[:2]==[slot,2 if stage=='fresh' else 1]
            assert mine[4:]==other[4:]==[states['away']['players'][0][4],running,False]
            # The two moving clients can report adjacent ticks. Stationary
            # coordinates, heading and stance must match on both clients.
            if not running:
                assert mine==other
            if stage in ('resume','knife','stale'):
                assert mine[2:]==states['away']['players'][0][2:]
        x,z=states['stale']['players'][0][2:4]
        u,v=states['strike']['players'][0][2:4]
        assert (u-x)**2+(v-z)**2>200**2
        assert set(row['images'])=={f"{row['team']}-{s}.webp" for s in ('held','resume','knife','fresh')}
        for name,stamp in row['images'].items():
            file=folder/name
            assert digest(file)==stamp and file.read_bytes()[8:12]==b'WEBP'
    return dict(tabSwitches=2,delayedEnds=6,shots=4,staleShots=0,knifeMisses=2,images=8)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(report,args.out))
    (args.out/'summary.json').write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())
