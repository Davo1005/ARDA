"""Sprint, fire and reload with two real touch contacts while an M4A4 receipt is delayed."""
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
from changeover_tabs import picture
from coldframe_respawn import PHOTO
from lastseat_browser import DEFAULT,SETTINGS
from roundtrip_series import TEAMS,digest,focus,join
from verify_web_package import environment,hashes,local_game

SIZE=(640,320)


WATCH="""team=>{
  const el=id=>document.getElementById(id),button=el('reload-device'),pad=el('touch-stick');
  const q=audit.test={arrived:null,commands:[],events:[],cues:[],ammo:[],motion:[],errors:0,held:0};
  let state=audit.state,active=true,origin,last;
  const record=(rows,row)=>{
    if(JSON.stringify(row)!==JSON.stringify(rows.at(-1)))rows.push(row);
  };
  const observe=s=>{
    if(!active)return;
    last=performance.now();
    const p=s.players.find(x=>x.team===team),m=p.longAmmo;
    if(s.phase!=='playing'||s.roomConfig.world!=='cape-town'||s.activeCount!==2||
       s.heldCount||s.players.some(x=>x.isBot)||p.activeSlot!==19||!m.automatic)q.errors++;
    origin??=p;
    q.travel=Math.round(1000*Math.hypot(p.x-origin.x,p.z-origin.z));
    record(q.motion,[p.sprinting,p.crouching]);
    record(q.ammo,[p.pulseSequence,m.loaded,m.reserve,m.reloading,m.reloadStartedSequence,m.reloadCompletedSequence]);
  };
  observe(state);
  Object.defineProperty(audit,'state',{get(){return state},set(s){state=s;observe(s)},configurable:true});
  q.delay=()=>performance.now()-last;
  q.controls=()=>[q.held,pad.hasAttribute('data-moving'),pad.hasAttribute('data-running'),
      document.activeElement.id==='arena-view',el('released').hidden];
  q.display=()=>{
    const m=audit.me.longAmmo;
    if(!button.textContent.includes(m.loaded+'/12 +'+m.reserve))q.errors++;
    return [m.loaded,m.reserve,m.reloading,button.getAttribute('aria-disabled')==='true'];
  };
  for(const type of ['pointerdown','pointerup','pointercancel'])addEventListener(type,e=>{
    if(!active)return;
    if(!e.isTrusted||e.pointerType!=='touch')q.errors++;
    q.held+=type==='pointerdown'?1:-1;
    const id=e.target.closest('button,#touch-stick')?.id;
    q.events.push([type,id,e.isPrimary]);
    if(type==='pointerdown'&&id==='reload-device')
      q.beforeReload=[Math.floor(q.delay()),...q.display(),...q.controls()];
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(active)q.cues.push([d.cue,d.slot,d.pulseSequence,d.actorId===audit.id,d.volume]);
  });
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const c=JSON.parse(raw);
    if(active){
      if(c.type==='input'){
        if(c.crouch)q.errors++;
        record(q.commands,[c.type,c.strafe,c.sprint,c.forward]);
      }else q.commands.push([c.type,c.seenSlot,audit.pausedIn,pad.hasAttribute('data-running')]);
    }
    return send.apply(this,arguments);
  };
  q.done=()=>{
    active=false;
    WebSocket.prototype.send=send;
    Object.defineProperty(audit,'state',{value:state,writable:true,configurable:true});
    const {commands,events,cues,ammo,motion,travel,errors,held,beforeReload}=q;
    return {commands,events,cues,ammo,motion,travel,errors,held,beforeReload};
  };
}"""


def exercise(actor,peer,team,out):
    from sidestep_fire import center
    focus(actor)
    for p in (actor,peer):
        p.evaluate(WATCH,team)
    images={}
    def snap(tag):
        name=f'{team}-{tag}.webp'
        images[name]=picture(out,name,actor.evaluate(PHOTO))
    def both(condition):
        for p,who in ((actor,'me'),(peer,'other')):
            p.wait_for_function(condition.replace('@','audit.'+who))

    session=actor.context.new_cdp_session(actor)
    def touch(kind,*points):
        session.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=list(points)))
    try:
        rest=center(actor,'#touch-stick',1)
        stick=dict(rest,x=rest['x']+42)
        fire=center(actor,'#use-device',2)
        reload_point=center(actor,'#reload-device',2)
        touch('Start',rest)
        touch('Move',stick)
        both('@.sprinting&&audit.test.travel>=150&&@.weaponReady')
        actor.wait_for_function('audit.test.delay()<65')
        actor.evaluate('audit.pausedIn=true')
        # Only release the second finger. The primary contact remains on
        # the live stick throughout the first shot and immediate reload.
        touch('Start',stick,fire)
        touch('End',fire)
        peer.wait_for_function('audit.other.pulseSequence===1&&audit.other.sprinting',polling=8)
        actor.wait_for_function('audit.test.arrived?.[0]===1',polling=8)
        touch('Start',stick,reload_point)
        touch('End',reload_point)
        peer.wait_for_function('audit.other.longAmmo.reloading&&audit.other.sprinting',polling=8)
        ahead=peer.evaluate('audit.test.ammo.at(-1)')
        held=actor.evaluate('''()=>[audit.test.arrived,audit.test.controls(),audit.test.display(),audit.resumeIn()]''')
        actor.wait_for_function('audit.me.longAmmo.reloading&&audit.me.longAmmo.reloadRemainingMs<=930')
        during=actor.evaluate('[audit.test.controls(),audit.test.display()]')
        snap('running')
        centered=None
        if team=='amber':
            touch('Move',rest)
            both('!@.sprinting')
            centered=actor.evaluate('audit.test.controls()')
            touch('End',rest)
        else:
            touch('End',stick)
        both('!@.sprinting&&@.longAmmo.reloadCompletedSequence===1&&@.weaponReady')
        stopped=actor.evaluate('[audit.test.controls(),audit.test.display()]')
        freeze=actor.evaluate('[audit.me.x,audit.me.z]')
        actor.wait_for_timeout(520)
        drift=[]
        for p,who in ((actor,'me'),(peer,'other')):
            drift.append(p.evaluate("""([who,x,z])=>{
              const p=audit[who];
              return Math.round(1000*Math.hypot(p.x-x,p.z-z));
            }""",[who,*freeze]))
        actor.locator('#use-device').tap()
        both('@.pulseSequence===2&&@.weaponReady')
        actor.wait_for_timeout(400)
        fresh=actor.evaluate('[audit.test.controls(),audit.test.display()]')
        snap('fresh')
        client,observer=(p.evaluate('audit.test.done()') for p in (actor,peer))
        return dict(team=team,held=held,during=during,stopped=stopped,fresh=fresh,
                    ahead=ahead,centered=centered,drift=drift,actor=client,peer=observer,images=images)
    finally:
        session.detach()


def verify(data,folder):
    """Check both clients, touch order and canvas images offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert not re.search(r'https?://|wss?://|@|profileId|password|token|127[.]0[.]0[.]1',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{64}',data['inventorySha256'])
    assert re.fullmatch('[0-9a-f]{64}',data['revision']) and data['world']=='cape-town'
    assert data['mode']=='casual' and data['sound']==DEFAULT and data['loopbackOnly']
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome']) and data['viewport']==list(SIZE)
    assert len(data['rows'])==2
    ammo=[[0,12,24,False,0,0],[1,11,24,False,0,0],[1,11,24,True,1,0],
          [1,12,23,False,1,1],[2,11,23,False,1,1]]
    # Contacts, joystick movement, sprint, canvas focus and resume overlay hidden.
    running=[1,True,True,True,True]
    stopped=[0,False,False,True,True]
    def tap(name,primary):
        return [[kind,name,primary] for kind in ('pointerdown','pointerup')]
    down,up=tap('touch-stick',True)
    contacts=[down]+tap('use-device',False)+tap('reload-device',False)+[up]+tap('use-device',True)
    for team,row in zip(TEAMS,data['rows']):
        assert row['team']==team and row['ahead']==ammo[2]
        # At reload the sender still displays the full magazine, even as
        # the observer sees the spent round. Check that no count is predicted.
        held=row['held']
        assert held[:3]==[[1,19,11],running,[12,24,False,True]] and held[3]>=2
        assert row['during']==[running,[11,24,True,True]]
        assert row['centered']==([1,False,False,True,True] if team=='amber' else None)
        assert row['stopped']==[stopped,[12,23,False,True]] and row['drift']==[0,0]
        assert row['fresh']==[stopped,[11,23,False,False]]
        actor,peer=row['actor'],row['peer']
        assert actor['travel']==peer['travel']>=150
        for log,local in ((actor,True),(peer,False)):
            assert log['ammo']==ammo and log['errors']==log['held']==0
            assert log['motion']==[[False,False],[True,False],[False,False]]
            assert log['cues']==[['pulse',19,1,local,.65],['long-reload-complete',19,1,local,.65],
                                 ['pulse',19,2,local,.65]]
        assert peer['events']==peer['commands']==[] and peer['beforeReload'] is None
        assert actor['events']==contacts
        check=actor['beforeReload']
        assert 0<=check[0]<500 and check[1:]==[12,24,False,False,2,True,True,True,True]
        commands=actor['commands']
        assert commands[0][0]=='input' and commands[-2:]==[['input',0,False,0],['pulse',19,False,False]]
        assert [c for c in commands if c[0]!='input']==[
            ['pulse',19,True,True],['reload',19,True,True],['pulse',19,False,False]]
        # Periodic input refreshes may interleave with shots. A rounded
        # stick centre can contribute a tiny forward component while running.
        for cmd in commands[:-2]:
            if cmd[0]=='input':
                assert cmd[1:3]==[1,True] and abs(cmd[3])<=.02
        assert set(row['images'])=={f'{team}-{tag}.webp' for tag in ('running','fresh')}
        for name,expected in row['images'].items():
            path=Path(folder)/name
            assert path.read_bytes()[8:12]==b'WEBP' and digest(path)==expected
    return dict(teams=2,shots=4,earlyReloads=2,duplicateCues=0,driftMm=0,images=4)


def run(game,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    stamp=digest(inventory)
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=stamp)
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-runningfire-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            errors,rows=[],[]
            from safestop_browser import DRIVER,register
            from volleydelay_cancel import INBOUND
            from playwright.sync_api import expect
            expect.set_options(timeout=9000)
            tabs=[]
            for alias in ('Copper','Willow'):
                p=browser.new_page(viewport=dict(width=SIZE[0],height=SIZE[1]),is_mobile=True,has_touch=True)
                p.set_default_timeout(9000)
                p.on('pageerror',lambda _:errors.append('page'))
                register(p,url)
                p.goto(url+'/?world=cape-town',wait_until='domcontentloaded')
                if p.locator('#arda-intro-skip').is_visible():
                    p.locator('#arda-intro-skip').click()
                p.locator('#player-name').fill(alias)
                p.evaluate(INBOUND)
                p.evaluate(DRIVER)
                tabs.append(p)
            join(tabs,'casual','RF-'+token_hex(4).upper())
            revision=tabs[0].evaluate('audit.state.mapRevision')
            for i,p in enumerate(tabs):
                assert p.evaluate('audit.state.mapRevision')==revision
                assert p.evaluate('audit.me.team')==TEAMS[i]
                rows.append(exercise(p,tabs[1-i],TEAMS[i],out))
            for p in tabs:
                assert p.evaluate(SETTINGS)==DEFAULT
                p.context.close()
            assert not errors
            return dict(chrome=browser.version,
                        mode='casual',world='cape-town',revision=revision,
                        loopbackOnly=True,sound=DEFAULT,rows=rows,inventorySha256=stamp,viewport=list(SIZE))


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
        sys.exit(f'Running touch failed ({type(error).__name__}) at {" > ".join(frames)}')
