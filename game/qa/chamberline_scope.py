"""Real touch AWP fire and reload before a delayed receipt, with the scope latched."""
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
from roundtrip_series import TEAMS,digest,focus,join
from verify_web_package import environment,hashes,local_game

SIZE=(640,320)


WATCH="""async team=>{
  const {ArenaView}=await import("/arena.js");
  const el=id=>document.getElementById(id),button=el('reload-device');
  const q=window.volley={commands:[],events:[],cues:[],edges:[],errors:0,held:0};
  q.disabled=()=>button.getAttribute('aria-disabled')==='true';
  let stage='fire',state=audit.state,active=true,last;
  q.checks=[];q.projections=[];q.frames=0;
  // OBSERVE populated optic.last from the renderer and real reticle path.
  // Watch every frame between toggles as well as the saved screenshots.
  const render=ArenaView.prototype.render;
  ArenaView.prototype.render=function(p,others,yaw,t,playing){
    const result=render.apply(this,arguments);
    if(!active||!playing||p.team!==team||this.canvas!==el('arena-view'))return result;
    const {size:[w,h],focal,cross,draws}=optic.last;
    const scoped=el('stage').hasAttribute('data-scoped');
    if(this.scoped!==scoped||focal!==Math.min(w*.77,h*1.25)*(scoped?3:1)||
       cross.length!==(scoped?4:0)||draws!==Number(!scoped)||p.activeSlot!==27)q.errors++;
    if(q.projections.at(-1)!==scoped)q.projections.push(scoped);
    q.frames++;
    return result;
  };
  q.mark=name=>stage=name;
  q.view=()=>{
    const {slot,sequence,size:[w,h],focal,cross,draws}=optic.last;
    const flag=el('stage').hasAttribute('data-scoped');
    if(slot!==27||!el('touch-scope').checkVisibility()||
       el('touch-scope').getAttribute('aria-pressed')!==String(flag)||
       document.activeElement!==el('arena-view')||!el('released').hidden)q.errors++;
    const x=w/2,y=h/2,r=Math.min(w,h)*.47;
    const expected=flag?[[x-r,y],[x+r,y],[x,y-r],[x,y+r]]:[];
    if(JSON.stringify(cross)!==JSON.stringify(expected))q.errors++;
    const m=audit.me.longAmmo;
    if(!button.textContent.includes(m.loaded+'/5 +'+m.reserve))q.errors++;
    return [sequence,flag,Math.round(100*focal/Math.min(w*.77,h*1.25)),cross.length,draws,
            m.loaded,m.reserve,m.reloading,q.disabled()];
  };
  const observe=s=>{
    if(!active)return;
    last=performance.now();
    const p=s.players.find(x=>x.team===team),m=p.longAmmo;
    if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||s.players.some(x=>x.isBot)||
       p.activeSlot!==27||m.automatic||m.reloadDurationMs!==1780||m.cadenceMs!==820)q.errors++;
    const row=[p.pulseSequence,m.loaded,m.reserve,m.reloading,m.reloadStartedSequence,m.reloadCompletedSequence];
    if(JSON.stringify(q.edges.at(-1))!==JSON.stringify(row))q.edges.push(row);
  };
  observe(state);
  Object.defineProperty(audit,'state',{get(){return state},set(s){state=s;observe(s)},configurable:true});
  const sample=()=>{
    const m=audit.me.longAmmo;
    if(!button.textContent.includes(m.loaded+'/5 +'+m.reserve))q.errors++;
    q.checks.push([stage,Math.floor(performance.now()-last),q.disabled(),m.loaded,m.reserve,
      el('control-hint').textContent.includes('Connection delayed')]);
  };
  for(const type of ['pointerdown','pointerup','pointercancel'])addEventListener(type,e=>{
    if(!active)return;
    if(!e.isTrusted||e.pointerType!=='touch')q.errors++;
    q.held+=type==='pointerdown'?1:-1;
    const id=e.target.closest('button')?.id;
    q.events.push([type,id,e.isPrimary]);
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
    ArenaView.prototype.render=render;
    Object.defineProperty(audit,'state',{value:state,writable:true,configurable:true});
    const {commands,events,cues,edges,errors,held,checks,frames,projections}=q;
    return {commands,events,cues,edges,errors,held,checks,frames,projections};
  };
}"""


def exercise(actor,peer,team,out):
    from sidestep_fire import center
    focus(actor)
    actor.locator('#loadout-toggle').tap()
    actor.locator('#loadout-options [data-slot="27"]').tap()
    for p,who in ((actor,'me'),(peer,'other')):
        p.wait_for_function(f'audit.{who}.activeSlot===27&&audit.{who}.weaponReady')
        p.evaluate(WATCH,team)
    images={}
    views={}
    def sample(tag,save=False):
        actor.evaluate("()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok())))")
        views[tag]=actor.evaluate('volley.view()')
        if save:
            name=f'{team}-{tag}.webp'
            images[name]=picture(out,name,actor.evaluate(PHOTO))
    def zoom():
        actor.locator('#touch-scope').tap()

    sample('ready')
    zoom()
    sample('scope',True)
    together=team=='cyan'
    session=actor.context.new_cdp_session(actor)
    def start(*points):
        session.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=list(points)))
    def release():
        session.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
    # One team uses overlapping fingers, the other lifts Fire before touching
    # Reload. The peer receives the unmodified authoritative updates throughout.
    try:
        fire=center(actor,'#use-device',1)
        reload_point=center(actor,'#reload-device',2)
        actor.evaluate('audit.pausedIn=true')
        start(fire)
        if not together:
            release()
        peer.wait_for_function('audit.other.pulseSequence===1&&audit.other.longAmmo.loaded===4')
        actor.evaluate("volley.mark('reload')")
        if together:
            start(fire,reload_point)
        else:
            start(reload_point)
        release()
        peer.wait_for_function('audit.other.longAmmo.reloading')
        ahead=peer.evaluate('volley.edges.at(-1)')
        pending=actor.evaluate('volley.view()')
        queued=actor.evaluate('audit.resumeIn()')
    finally:
        session.detach()
    actor.wait_for_function('audit.me.longAmmo.reloading&&audit.me.longAmmo.reloadRemainingMs<=1350')
    sample('loading',True)
    for p in (actor,peer):
        p.wait_for_function("volley.edges.at(-1)[5]===1")
    actor.wait_for_timeout(200)
    sample('readyAgain')
    zoom()
    sample('released',True)
    zoom()
    actor.wait_for_function('optic.last.cross.length===4')
    actor.evaluate("volley.mark('fresh')")
    actor.locator('#use-device').tap()
    for p,who in ((actor,'me'),(peer,'other')):
        p.wait_for_function(f'audit.{who}.pulseSequence===2&&audit.{who}.weaponReady')
    sample('fresh',True)
    zoom()
    sample('end')
    client,observer=(p.evaluate('volley.done()') for p in (actor,peer))
    print(team,'queued',queued,'frames',client['frames'],'reload request',client['checks'][0][1],flush=True)
    return dict(team=team,together=together,queued=queued,pending=pending,ahead=ahead,views=views,
                actor=client,peer=observer,images=images)


def verify(data,folder):
    """Check both delivery paths, real reticles and the archived canvas images."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert not re.search(r'https?://|wss?://|@|profileId|password|token|127[.]0[.]0[.]1',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{64}',data['inventorySha256'])
    assert re.fullmatch('[0-9a-f]{64}',data['revision']) and data['world']=='depot'
    assert data['mode']=='casual' and data['sound']==DEFAULT and data['loopbackOnly']
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome']) and data['viewport']==list(SIZE)
    assert len(data['rows'])==2
    edges=[[0,5,10,False,0,0],[1,4,10,False,0,0],[1,4,10,True,1,0],
           [1,5,9,False,1,1],[2,4,9,False,1,1]]
    cues=[['pulse',27,1],['long-reload-complete',27,1],['pulse',27,2]]
    # Shot sequence, scope switch, focal ratio x 100, reticle vertices,
    # held weapon draws, magazine, reserve, reloading and button disabled.
    views=dict(ready=[0,False,100,0,1,5,10,False,True],
               scope=[0,True,300,4,0,5,10,False,True],
               loading=[1,True,300,4,0,4,10,True,True],
               readyAgain=[1,True,300,4,0,5,9,False,True],
               released=[1,False,100,0,1,5,9,False,True],
               fresh=[2,True,300,4,0,4,9,False,False],
               end=[2,False,100,0,1,4,9,False,False])
    def tap(name,primary=True):
        return [[kind,name,primary] for kind in ('pointerdown','pointerup')]
    scope,fire=tap('touch-scope'),tap('use-device')
    frames=0
    for team,row in zip(TEAMS,data['rows']):
        together=team=='cyan'
        assert row['team']==team and row['together']==together and row['queued']>=2
        assert row['views']==views and row['ahead']==edges[2] and row['pending']==views['scope']
        actor,peer=row['actor'],row['peer']
        for log in (actor,peer):
            assert log['edges']==edges and log['cues']==cues and log['errors']==log['held']==0
        assert not any(peer[k] for k in ('events','checks','commands','frames','projections'))
        assert actor['commands']==[['fire','pulse',27,True],['reload','reload',27,True],
                                   ['fresh','pulse',27,False]]
        reload_tap=tap('reload-device',not together)
        first=[fire[0],reload_tap[0],fire[1],reload_tap[1]] if together else fire+reload_tap
        assert actor['events']==scope+first+scope+scope+fire+scope
        assert len(actor['checks'])==1
        check=actor['checks'][0]
        assert check[0]=='reload' and 0<=check[1]<500 and check[2:]==[False,5,10,False]
        assert actor['projections']==[False,True,False,True,False] and actor['frames']>=len(views)
        frames+=actor['frames']
        assert set(row['images'])=={f'{team}-{tag}.webp' for tag in ('scope','loading','released','fresh')}
        for name,expected in row['images'].items():
            path=Path(folder)/name
            assert path.read_bytes()[8:12]==b'WEBP' and digest(path)==expected
    return dict(teams=2,shots=4,earlyReloads=2,duplicateCues=0,frames=frames,images=8)


def run(game,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    stamp=digest(inventory)
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=stamp)
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-chamberline-') as tmp,sync_playwright() as pw:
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
                p.evaluate(OBSERVE)
                tabs.append(p)
            join(tabs,'casual','CS-'+token_hex(4).upper())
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
                        mode='casual',world='depot',revision=revision,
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
        sys.exit(f'Chamberline scope failed ({type(error).__name__}) at {" > ".join(frames)}')
