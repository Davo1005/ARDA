"""Exercise disabled and available touch reload around the first delayed M4A4 receipt."""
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
from lastseat_browser import DEFAULT,SETTINGS
from roundtrip_series import TEAMS,digest,focus,join
from verify_web_package import environment,hashes,local_game

SIZE=(640,320)


WATCH="""team=>{
  const el=id=>document.getElementById(id),button=el('reload-device');
  const q=window.volley={commands:[],events:[],cues:[],edges:[],errors:0,held:0};
  q.disabled=()=>button.getAttribute('aria-disabled')==='true';
  let stage='fire',state=audit.state,active=true,last;
  q.checks=[];
  q.mark=name=>stage=name;
  const observe=s=>{
    if(!active)return;
    last=performance.now();
    const p=s.players.find(x=>x.team===team),m=p.longAmmo;
    if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||s.players.some(x=>x.isBot)||
       p.activeSlot!==19||!m.automatic||m.reloadDurationMs!==1200)q.errors++;
    const row=[p.pulseSequence,m.loaded,m.reserve,m.reloading,m.reloadStartedSequence,m.reloadCompletedSequence];
    if(JSON.stringify(q.edges.at(-1))!==JSON.stringify(row))q.edges.push(row);
  };
  observe(state);
  Object.defineProperty(audit,'state',{get(){return state},set(s){state=s;observe(s)},configurable:true});
  const sample=()=>{
    const m=audit.me.longAmmo;
    if(!button.textContent.includes(m.loaded+'/12 +'+m.reserve))q.errors++;
    q.checks.push([stage,Math.floor(performance.now()-last),q.disabled(),m.loaded,m.reserve,
      el('control-hint').textContent.includes('Connection delayed')]);
  };
  addEventListener('keydown',e=>{
    if(active&&e.code==='KeyR'){
      if(!e.isTrusted||e.repeat)q.errors++;
      sample();
    }
  },true);
  for(const type of ['pointerdown','pointerup','pointercancel'])addEventListener(type,e=>{
    if(!active)return;
    if(!e.isTrusted||e.pointerType!=='touch')q.errors++;
    q.held+=type==='pointerdown'?1:-1;
    const id=e.target.closest('button')?.id;
    q.events.push([stage,type,id]);
    if(type==='pointerdown'&&id==='reload-device')sample();
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(active)q.cues.push([d.cue,d.slot,d.pulseSequence]);
  });
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const c=JSON.parse(raw);
    if(active){
      if(c.type==='input'){
        if(c.strafe||c.forward||c.sprint||c.crouch)q.errors++;
      }else q.commands.push([stage,c.type,c.seenSlot,audit.pausedIn]);
    }
    return send.apply(this,arguments);
  };
  q.done=()=>{
    active=false;
    WebSocket.prototype.send=send;
    Object.defineProperty(audit,'state',{value:state,writable:true,configurable:true});
    const {commands,events,cues,edges,errors,held,checks}=q;
    return {commands,events,cues,edges,errors,held,checks};
  };
}"""


def exercise(actor,peer,team):
    from sidestep_fire import center
    focus(actor)
    for p in (actor,peer):
        p.evaluate(WATCH,team)
    actor.wait_for_function('audit.me.weaponReady&&volley.disabled()')
    session=actor.context.new_cdp_session(actor)
    def down():
        session.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[center(actor,'#reload-device',1)]))
    def up():
        session.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
    def reload_touch(stage):
        actor.evaluate('volley.mark',stage)
        down()
        up()
    def fire(stage):
        actor.evaluate('volley.mark',stage)
        actor.locator('#use-device').tap()
    def await_shot(n):
        for p,who in ((actor,'me'),(peer,'other')):
            p.wait_for_function('n=>audit.'+who+'.pulseSequence===n&&audit.'+who+'.weaponReady',arg=n)
    def finish_reload(n):
        for p in (actor,peer):
            p.wait_for_function('n=>volley.edges.at(-1)[5]===n',arg=n)
    def sent():
        return actor.evaluate("volley.commands.filter(r=>r[1]==='reload').length")
    def flush(stage):
        return actor.evaluate("""s=>{
            const m=audit.me.longAmmo;
            const before=[m.loaded,m.reserve,m.reloading];
            volley.mark(s);
            return [before,audit.resumeIn()];
        }""",stage)
    try:
        reload_touch('full')
        actor.wait_for_timeout(110)
        assert sent()==0
        actor.evaluate('audit.pausedIn=true')
        fire('fire')
        peer.wait_for_function('audit.other.pulseSequence===1')
        assert actor.evaluate('audit.me.longAmmo.loaded===12')
        reload_touch('early')
        actor.wait_for_timeout(105)
        early=sent()
        if early:
            peer.wait_for_function('audit.other.longAmmo.reloading')
        first=flush('flush')
        if not early:
            actor.wait_for_function('audit.me.pulseSequence===1&&!volley.disabled()')
            reload_touch('available')
        actor.wait_for_function('audit.me.longAmmo.reloading')
        reload_touch('busy')
        finish_reload(1)
        fire('fresh')
        await_shot(2)
        actor.wait_for_timeout(320)
        assert actor.evaluate('!volley.disabled()&&audit.me.longAmmo.loaded===11')

        # The second pause starts with a known spent round and a valid reload.
        # Compare keyboard and touch in the same stale window before flushing.
        actor.evaluate('audit.pausedIn=true')
        actor.wait_for_function("document.getElementById('control-hint').textContent.includes('Connection delayed')")
        actor.wait_for_timeout(150)
        actor.evaluate("volley.mark('key')")
        actor.keyboard.press('r')
        actor.wait_for_timeout(100)
        assert sent()==1
        reload_touch('stale')
        actor.wait_for_timeout(130)
        stale=sent()-1
        if stale:
            peer.wait_for_function('audit.other.longAmmo.reloading')
        second=flush('restore')
        if not stale:
            actor.wait_for_function('!volley.disabled()')
            reload_touch('restored')
        finish_reload(2)
        fire('last')
        await_shot(3)
        actor.wait_for_timeout(350)
        assert actor.evaluate('document.activeElement.id==="arena-view"&&!volley.disabled()')
        client,observer=(p.evaluate('volley.done()') for p in (actor,peer))
        print(team,client['commands'],client['checks'],flush=True)
        return dict(team=team,first=first,second=second,early=early,stale=stale,
                    actor=client,peer=observer)
    finally:
        session.detach()


def verify(data,folder,fixed=False):
    """Check both receipt orders offline. A fixed client accepts early, rejects stale."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert not re.search(r'https?://|wss?://|@|profileId|password|token|127[.]0[.]0[.]1',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{64}',data['inventorySha256'])
    assert re.fullmatch('[0-9a-f]{64}',data['revision']) and data['world']=='depot'
    assert data['mode']=='casual' and data['sound']==DEFAULT and data['loopbackOnly']
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome']) and data['viewport']==list(SIZE)
    assert data['fixed'] is fixed and len(data['rows'])==2
    edges=[[0,12,24,False,0,0],[1,11,24,False,0,0],[1,11,24,True,1,0],
           [1,12,23,False,1,1],[2,11,23,False,1,1],[2,11,23,True,2,1],
           [2,12,22,False,2,2],[3,11,22,False,2,2]]
    cues=[['pulse',19,1],['long-reload-complete',19,1],['pulse',19,2],
          ['long-reload-complete',19,2],['pulse',19,3]]
    for team,row in zip(TEAMS,data['rows']):
        assert row['team']==team and row['early']==int(fixed) and row['stale']==int(not fixed)
        assert row['first'][0]==[12,24,False] and row['first'][1]>0
        assert row['second'][0]==[11,23,False] and row['second'][1]>0
        a,b=row['actor'],row['peer']
        for client in (a,b):
            assert client['edges']==edges and client['cues']==cues
            assert client['held']==client['errors']==0
        assert not b['commands'] and not b['events'] and not b['checks']
        assert a['commands']==[['fire','pulse',19,True],
            ['early' if fixed else 'available','reload',19,fixed],['fresh','pulse',19,False],
            ['restored' if fixed else 'stale','reload',19,not fixed],['last','pulse',19,False]]
        stages=['full','fire','early']+([] if fixed else ['available'])+['busy','fresh','stale']
        stages+=(['restored'] if fixed else [])+['last']
        assert a['events']==[[s,t,'use-device' if s in ('fire','fresh','last') else 'reload-device']
                             for s in stages for t in ('pointerdown','pointerup')]
        expected=[['full',True,12,24,False],['early',not fixed,12,24,False]]
        if not fixed:
            expected.append(['available',False,11,24,False])
        expected.extend([['busy',True,11,24,False],['key',fixed,11,23,True],['stale',fixed,11,23,True]])
        if fixed:
            expected.append(['restored',False,11,23,False])
        assert [[s,*values] for s,ms,*values in a['checks']]==expected
        assert all(ms>=500 if s in ('key','stale') else 0<=ms<500 for s,ms,*_ in a['checks'])
    return dict(teams=2,shots=6,reloads=4,early=2*int(fixed),stale=2*int(not fixed))


def run(game,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    stamp=digest(inventory)
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=stamp)
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-volleydelay-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            errors,rows=[],[]
            from safestop_browser import DRIVER,register
            from playwright.sync_api import expect
            expect.set_options(timeout=9000)
            tabs=[]
            for alias in ('Copper','Willow'):
                p=browser.new_page(viewport=dict(width=SIZE[0],height=SIZE[1]),is_mobile=True,has_touch=True)
                p.set_default_timeout(9000)
                p.on('pageerror',lambda _:errors.append('page'))
                p.add_init_script('('+DRIVER+')()')
                register(p,url)
                p.goto(url+'/?world=depot',wait_until='domcontentloaded')
                if p.locator('#arda-intro-skip').is_visible():
                    p.locator('#arda-intro-skip').click()
                p.locator('#player-name').fill(alias)
                tabs.append(p)
            join(tabs,'casual','VD-'+token_hex(4).upper())
            revision=tabs[0].evaluate('audit.state.mapRevision')
            for i,p in enumerate(tabs):
                assert p.evaluate('audit.state.mapRevision')==revision
                assert p.evaluate('audit.me.team')==TEAMS[i]
                rows.append(exercise(p,tabs[1-i],TEAMS[i]))
            for p in tabs:
                assert p.evaluate(SETTINGS)==DEFAULT
                p.context.close()
            assert not errors
            return dict(chrome=browser.version,
                        mode='casual',world='depot',revision=revision,
                        loopbackOnly=True,sound=DEFAULT,rows=rows,inventorySha256=stamp,viewport=list(SIZE))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','out'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--fixed',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    try:
        report=run(args.game.resolve(),args.out.resolve())
        report['fixed']=args.fixed
        print(verify(report,args.out,fixed=args.fixed))
        (args.out/'summary.json').write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())
    except Exception as error:
        frames=[f'{Path(f.filename).name}:{f.lineno}' for f in traceback.extract_tb(error.__traceback__)
                if Path(f.filename).parent==QA]
        sys.exit(f'Volley delay failed ({type(error).__name__}) at {" > ".join(frames)}')
