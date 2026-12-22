"""Lose focus, navigate with Tab and reclaim an AWP seat while move, aim and fire are down."""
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
from changeover_retry import DEFAULT,SETTINGS,drop,restored,seat,stamp,wait_pair
from changeover_tabs import picture
from gapreset_scope import PHOTO
from switchyard_pending import prepare
from verify_web_package import environment,hashes,local_game

RECEIPT=QA.parent/'verification/arda-worlds/harborseal/player.json'
CASES=('blur','tab','return')

WATCH="""()=>{
  const focus=()=>{
    const id=document.activeElement.id;
    return ['arena-view','resume','reconnect-game'].includes(id)?id:'other';
  };
  const scoped=()=>document.getElementById('stage').hasAttribute('data-scoped');
  let log;
  qa.start=()=>{log=qa.log={stage:'held',keys:[],buttons:[],window:[],moves:[],shots:[],cues:[]}};
  qa.stop=()=>{const result=log;log=null;return result};
  for(const type of ['blur','focus'])addEventListener(type,e=>{
    if(log&&e.target===window)log.window.push([type,e.isTrusted,document.hasFocus()]);
  },true);
  for(const type of ['keydown','keyup'])addEventListener(type,e=>{
    if(log)log.keys.push([log.stage,type,e.code,e.repeat,e.isTrusted,focus()]);
  },true);
  for(const type of ['mousedown','mouseup'])addEventListener(type,e=>{
    if(log)log.buttons.push([log.stage,type,e.button,e.isTrusted,scoped()]);
  });
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(log&&['pulse','long-reload-complete','long-empty'].includes(d.cue))
      log.cues.push([d.cue,d.slot,d.pulseSequence,d.actorId===qa.me.id]);
  });
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const m=JSON.parse(raw);
    if(log&&m.type==='input'){
      const row=[m.forward,m.strafe,!!m.sprint,!!m.crouch];
      if(log.moves.at(-1)?.slice(1).join()!==row.join())log.moves.push([log.stage,...row]);
    }
    if(log&&['pulse','reload','equip','jump'].includes(m.type))
      log.shots.push([log.stage,m.type,m.seenSlot,scoped(),focus()]);
    return send.call(this,raw);
  };
  qa.position=p=>[Math.round(p.x*1000),Math.round(p.z*1000)];
  qa.status=()=>[focus(),scoped(),document.getElementById('released').hidden];
}"""


def exercise(actor,peer,away,out):
    from carryover_scope import OBSERVE
    from eyepiece_touch import READ
    actor.bring_to_front()
    if actor.locator('#resume').is_visible():
        actor.locator('#resume').press('Enter')
    actor.evaluate(OBSERVE)
    actor.locator('#loadout-toggle').press('Enter')
    actor.locator('#loadout-options [data-slot="27"]').press('Enter')
    actor.wait_for_function("qa.me.activeSlot===27&&qa.me.weaponReady&&optic.last?.slot===27")
    peer.wait_for_function("qa.peer.activeSlot===27&&qa.peer.weaponReady")
    team=actor.evaluate('qa.me.team')
    keys=actor.keyboard
    actor.mouse.move(680,420)
    images={}

    def both(expr):
        actor.wait_for_function(expr.replace('@','qa.me'))
        peer.wait_for_function(expr.replace('@','qa.peer'))

    def case(kind):
        print(team,kind,flush=True)
        actor.locator('#arena-view').focus()
        if kind=='return':
            keys.press('r')
            both('@.longAmmo.reloadCompletedSequence===1&&@.weaponReady')
            actor.wait_for_timeout(300)
        old,other=seat(actor),seat(peer)
        ammo=actor.evaluate('qa.ammo(qa.me)')
        assert ammo==peer.evaluate('qa.ammo(qa.peer)')
        for p in (actor,peer):
            p.evaluate('qa.start()')
        views={}

        def snap(tag,photo=True):
            actor.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))")
            f=actor.evaluate(READ)
            v=actor.evaluate("""()=>({ui:qa.status(),ammo:qa.ammo(qa.me),running:qa.me.sprinting,
                pos:qa.position(qa.me),tick:qa.state.inputTimeMs,slot:qa.me.activeSlot})""")
            v['lens']=[f[k] for k in ('mag','projection','reticle','draws')]
            assert v['ammo']==peer.evaluate('qa.ammo(qa.peer)')
            if tag in ('after','still'):
                assert v['pos']==peer.evaluate('qa.position(qa.peer)')
            views[tag]=v
            if photo:
                name=f'{team}-{kind}-{tag}.webp'
                images[name]=picture(out,name,actor.evaluate(PHOTO))

        def aim():
            actor.mouse.down(button='right')
            actor.wait_for_function('optic.last?.cross.length===4')

        aim()
        sprint=kind!='tab'
        key='d' if sprint else 'a'
        if sprint:
            keys.down('Shift')
        keys.down(key)
        both('@.sprinting' if sprint else "@.longAmmo.accuracy==='moving'")
        keys.down('Space')
        both(f'@.pulseSequence==={ammo[2]+1}')
        snap('before')
        actor.evaluate("qa.log.stage='away'")
        if kind=='blur':
            away.bring_to_front()
            away.wait_for_timeout(520)
            actor.bring_to_front()
            actor.wait_for_function("document.hasFocus()&&qa.status()[0]==='resume'")
        elif kind=='tab':
            keys.press('Tab')
            actor.wait_for_function("document.activeElement.id!=='arena-view'&&!qa.status()[1]")
        else:
            drop(actor,peer)
        lost=actor.evaluate('qa.status()')
        if kind=='return':
            actor.locator('#reconnect-game').press('Enter')
            restored(actor,peer,old,other)
        else:
            if kind=='tab' and lost[0]!='resume':
                keys.press('Escape')
            actor.wait_for_function("qa.status()[0]==='resume'")
            keys.press('Enter')
            assert seat(actor)==old and seat(peer)==other
        actor.wait_for_function("qa.status()[0]==='arena-view'&&qa.status()[2]&&!qa.status()[1]")
        both('!@.sprinting&&@.weaponReady')
        actor.wait_for_timeout(340)
        snap('after')
        # Chrome repeats while the original physical keys remain down.
        actor.evaluate("qa.log.stage='repeat'")
        keys.down(key)
        keys.down('Space')
        actor.wait_for_timeout(430)
        keys.up('Space')
        keys.up(key)
        if sprint:
            keys.up('Shift')
        actor.mouse.up(button='right')
        actor.wait_for_timeout(245)
        snap('still',False)
        actor.evaluate("qa.log.stage='fresh'")
        aim()
        keys.press('Space')
        both(f'@.pulseSequence==={ammo[2]+2}&&@.weaponReady')
        snap('fresh')
        actor.mouse.up(button='right')
        actor.wait_for_function('optic.last.cross.length===0')
        client,observer=[p.evaluate('qa.stop()') for p in (actor,peer)]
        return dict(kind=kind,initial=ammo,lost=lost,views=views,actor=client,observer=observer,
                    sameSeats=True,rotated=kind=='return')

    return dict(team=team,cases=[case(k) for k in CASES],images=images)


def verify(report,folder):
    """Verify native control edges, ammunition, both cue logs and saved canvases offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|FS-[0-9a-f]{8}',json.dumps(report),re.I)
    assert report['loopbackOnly'] and report['sound']==DEFAULT and report['world']=='harbor'
    assert re.fullmatch('[0-9a-f]{40}',report['commit'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',report['chrome'])
    for key in ('archiveSha256','serverSha256','inventorySha256','worldRevision'):
        assert re.fullmatch('[0-9a-f]{64}',report[key])
    assert [r['team'] for r in report['rows']]==['cyan','amber']
    for r in report['rows']:
        assert [c['kind'] for c in r['cases']]==list(CASES)
        names=set()
        for c,initial in zip(r['cases'],([5,10,0],[3,10,2],[5,6,4])):
            kind=c['kind']
            assert c['sameSeats'] and c['rotated']==(kind=='return')
            assert c['initial']==initial
            loaded,reserve,n=initial
            a,b=c['actor'],c['observer']
            assert not any(b[k] for k in ('keys','buttons','moves','shots','window'))
            assert a['window']==([['blur',True,False],['focus',True,True]] if kind=='blur' else [])
            assert c['lost']=={'tab':['other',False,False],'blur':['resume',False,False],
                              'return':['reconnect-game',False,True]}[kind]
            assert a['shots']==[[stage,'pulse',27,True,'arena-view'] for stage in ('held','fresh')]
            for log,local in [(a,True),(b,False)]:
                assert log['cues']==[['pulse',27,n+i,local] for i in (1,2)]
            assert a['buttons']==[['held','mousedown',2,True,True],['repeat','mouseup',2,True,False],
                                  ['fresh','mousedown',2,True,True],['fresh','mouseup',2,True,False]]
            sprint=kind!='tab'
            keys=['ShiftLeft','KeyD','Space'] if sprint else ['KeyA','Space']
            assert a['keys'][:len(keys)]==[['held','keydown',k,False,True,'arena-view'] for k in keys]
            lost=[e for e in a['keys'] if e[0]=='away']
            assert all(e[4] and not e[3] for e in lost)
            actions=['Tab','Escape','Enter'] if kind=='tab' else ['Enter']
            assert [e[1:3] for e in lost]==[[t,k] for k in actions for t in ('keydown','keyup')]
            assert lost[-2][-1]==('reconnect-game' if kind=='return' else 'resume')
            assert a['keys'][len(keys)+len(lost):]==(
                [['repeat','keydown',k,True,True,'arena-view'] for k in keys[-2:]]+
                [['repeat','keyup',k,False,True,'arena-view'] for k in reversed(keys)]+
                [['fresh',t,'Space',False,True,'arena-view'] for t in ('keydown','keyup')])
            expected=[['held',0,0,True,False]] if sprint else []
            assert a['moves']==expected+[['held',0,1 if sprint else -1,sprint,False],
                                         ['away',0,0,False,False]]
            views=c['views']
            assert set(views)=={'before','after','still','fresh'}
            assert views['still']['tick']-views['after']['tick']>=500
            assert views['still']['pos']==views['after']['pos']
            for tag,v in views.items():
                aimed=tag in ('before','fresh')
                shots=2 if tag=='fresh' else 1
                assert v['ammo']==[loaded-shots,reserve,n+shots]
                assert v['slot']==27 and v['running']==(sprint and tag=='before')
                assert v['lens']==([3,True,True,0] if aimed else [1,True,True,1])
                assert v['ui']==['arena-view',aimed,True]
            names.update(f"{r['team']}-{kind}-{t}.webp" for t in ('before','after','fresh'))
        assert set(r['images'])==names
        for name,digest in r['images'].items():
            path=Path(folder)/name
            assert stamp(path)==digest and path.read_bytes()[8:12]==b'WEBP'
    return dict(windowBlur=2,tabKey=2,returns=2,shots=12,fresh=6,staleShots=0,images=18)


def run(game,out,receipt_path=RECEIPT):
    from playwright.sync_api import sync_playwright
    receipt=json.loads(receipt_path.read_bytes())
    inv=game/'SHA256SUMS'
    assert stamp(inv)==receipt['inventorySha256']
    assert stamp(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inv.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    errors=[]
    with TemporaryDirectory(prefix='arda-focus-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            class Pages:
                def new_page(self,**options):
                    return browser.new_context(**options).new_page()

            url=f'http://127.0.0.1:{server.port}'
            room='FS-'+token_hex(4).upper()
            tabs=[]
            for name in ('Cloud','Copper'):
                p=prepare(Pages(),url,name,room,errors)
                p.evaluate(WATCH)
                p.locator('#join').press('Enter')
                if not tabs:
                    p.locator('#inspect-waiting').wait_for(state='visible')
                tabs.append(p)
            wait_pair(*tabs)
            rows=[]
            for actor,peer in (tabs,tabs[::-1]):
                assert actor.evaluate('qa.first.revision')==receipt['worlds']['harbor']
                cdp=actor.context.new_cdp_session(actor)
                cdp.send('Emulation.setFocusEmulationEnabled',{'enabled':False})
                away=actor.context.new_page(background=True)
                rows.append(exercise(actor,peer,away,out))
                away.close()
                cdp.detach()
            for p in tabs:
                assert p.evaluate(SETTINGS)==DEFAULT
                p.context.close()
            assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        serverSha256=receipt['serverSha256'],inventorySha256=receipt['inventorySha256'],
                        world='harbor',worldRevision=receipt['worlds']['harbor'],loopbackOnly=True,
                        sound=DEFAULT,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('player','out'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--receipt',type=Path,default=RECEIPT)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.player.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    try:
        report=run(args.player.resolve(),args.out.resolve(),args.receipt)
        print(verify(report,args.out))
        (args.out/'summary.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    except Exception as error:
        frames=[f'{Path(f.filename).name}:{f.lineno}' for f in traceback.extract_tb(error.__traceback__)
                if Path(f.filename).parent==QA]
        sys.exit(f'Focus check failed ({type(error).__name__}) at {" > ".join(frames)}')
