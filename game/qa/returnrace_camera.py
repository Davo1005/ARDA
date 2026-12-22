"""Test a real sprinting M4A4 disconnect, duplicate Return and late old-socket events."""
from argparse import ArgumentParser
from hashlib import sha256
from math import cos,sin,hypot
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory
from time import monotonic

# Install after the passive WebSocket recorder. It sees all server events.
# Only defer delivery to the game's listener, preserving each real event and
# its original socket as currentTarget. Never send an artificial room packet.
EARLY="""()=>{
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      // Install first so a late event reaches only the original game callback.
      this.addEventListener('message',e=>{
        if(window.returnLate===e){
          e.stopImmediatePropagation();
          window.returnApply(this,e);
        }
      });
    }
  }
}"""

WATCH="""async()=>{
  const {GameAudio}=await import('/game-audio.js');
  let state=qa.state,log,team,local,source,pending,after;
  const pos=p=>[Math.round(p.x*10000),Math.round(p.z*10000)];
  const sample=s=>{
    const p=s.players.find(p=>p.team===team);
    const count=[s.activeCount,s.heldCount];
    if(String(log.counts.at(-1))!==String(count))log.counts.push(count);
    if(!p||s.heldCount)return;
    if(s.phase!=='playing'||p.activeSlot!==19||s.players.some(m=>m.isBot)||!p.grounded)log.errors++;
    if(after&&p.pulseSequence===2){
      if(p.sprinting||p.crouching||p.longAmmo.loaded!==10||p.longAmmo.reserve!==24)log.errors++;
      log.trace.push([s.inputTimeMs,...pos(p),p.longAmmo.accuracy,Math.round(p.feedback*1000)]);
    }
  };
  Object.defineProperty(qa,'state',{get:()=>state,set:s=>{
    state=s;
    if(log){
      if(!local&&s.heldCount)after=true;
      sample(s);
    }
  }});
  const update=GameAudio.prototype.update;
  GameAudio.prototype.update=function(s,...args){
    if(log){
      log.applied++;
      // The passive socket recorder may already see shot two while it is
      // queued. Compare the HUD with the last state the client processed.
      if(local)qa.presented=s.players.find(p=>p.team===team);
    }
    return update.call(this,s,...args);
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      const add=this.addEventListener.bind(this);
      this.addEventListener=(type,fn,...opts)=>{
        if(type!=='message')return add(type,fn,...opts);
        return add(type,e=>{
          if(log&&local&&this===source){
            const s=JSON.parse(e.data);
            if(s.type==='state'){
              const p=s.players.find(p=>p.team===team);
              if(p?.pulseSequence===2){
                if(!e.isTrusted||!p.sprinting||p.longAmmo.loaded!==10)log.errors++;
                window.returnApply=(old,packet)=>{
                  if(packet.currentTarget!==source||old!==source||source===qa.socket||
                     source.readyState!==3)log.errors++;
                  log.late++;
                  fn.call(old,packet);
                };
                pending.push(e);
                log.deferred++;
                return;
              }
            }
          }
          if(log&&local&&this!==source&&JSON.parse(e.data).type==='welcome')after=true;
          fn.call(this,e);
        },...opts);
      };
    }
    send(raw){
      if(log){
        const m=JSON.parse(raw);
        if(m.type==='input'){
          if(m.forward||m.strafe||m.crouch||m.sprint){
            if(after)log.activeAfter++;
            if(m.strafe===1&&m.sprint)log.sprints++;
          }
        }else log.commands.push([m.type,after]);
      }
      return super.send(raw);
    }
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(log&&['pulse','long-empty','long-reload-complete'].includes(d.cue))
      log.cues.push([d.cue,d.slot,d.pulseSequence,d.actorId===qa.me.id]);
  });
  addEventListener('pointerdown',e=>{
    if(!log)return;
    const b=document.getElementById('reconnect-game'),r=b.getBoundingClientRect();
    if(e.clientX>=r.x&&e.clientX<r.right&&e.clientY>=r.y&&e.clientY<r.bottom)
      log.presses.push([e.isTrusted,b.disabled]);
  },true);
  qa.begin=([t,actor])=>{
    team=t;local=actor;source=qa.socket;pending=[];after=false;
    log=qa.trial={trace:[],counts:[],commands:[],cues:[],presses:[],errors:0,activeAfter:0,
                  applied:0,late:0,deferred:0,sprints:0};
    sample(state);
  };
  qa.drain=()=>{
    const current=log.applied,now=qa.state.inputTimeMs;
    const button=document.getElementById('reload-device'),before=button.textContent;
    const delays=[];
    for(const e of pending.splice(0)){
      delays.push(now-JSON.parse(e.data).inputTimeMs);
      window.returnLate=e;
      source.dispatchEvent(e);
      window.returnLate=null;
    }
    return {delays,applied:log.applied-current,sameHud:before===button.textContent};
  };
  qa.finish=()=>{const out=log;log=null;return out};
}"""


def trial(actor,peer,team,out):
    from changeover_retry import PROOF,HELD,drop,restored,seat,ui,delta,wait_pair
    from changeover_tabs import picture
    from runningfire_pace import PHOTO
    from roundtrip_series import focus
    from lastseat_browser import SETTINGS,DEFAULT
    wait_pair(actor,peer)
    focus(actor)
    actor.locator('#round-start').wait_for(state='hidden')
    old,other=seat(actor),seat(peer)
    assert old[3]==team and actor.evaluate(PROOF)==old[-1]
    for p in (actor,peer):
        p.evaluate('args=>qa.begin(args)',[team,p==actor])
    views,images={},{}
    keys=actor.keyboard

    def both(expr):
        for page,role in ((actor,'me'),(peer,'peer')):
            page.wait_for_function(expr.replace('@','qa.'+role),polling=8)

    def snap(tag):
        views[tag]=actor.evaluate("""()=>{
          const m=qa.presented,a=m.longAmmo,b=document.getElementById('reload-device');
          return [m.pulseSequence,a.loaded,a.reserve,m.sprinting,a.accuracy,
                  b.textContent.includes(a.loaded+'/12 +'+a.reserve),document.activeElement.id==='arena-view'];
        }""")
        name=f'{team}-{tag}.webp'
        images[name]=picture(out,name,actor.evaluate(PHOTO))

    both('@.activeSlot===19&&@.weaponReady')
    keys.down('Shift')
    keys.down('d')
    both("@.sprinting&&@.longAmmo.accuracy==='sprinting'")
    actor.wait_for_timeout(300)
    keys.down('Space')
    actor.wait_for_function('qa.presented?.pulseSequence===1',polling=8)
    peer.wait_for_function('qa.peer.pulseSequence>=1',polling=8)
    actor.evaluate("()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok())))")
    snap('before')
    actor.wait_for_function('qa.trial.deferred>=2',polling=8)
    peer.wait_for_function('qa.peer.pulseSequence===2&&qa.peer.sprinting',polling=8)
    yaw=peer.evaluate('qa.peer.yaw')
    start=monotonic()
    drop(actor,peer)
    assert actor.evaluate(PROOF)==old[-1]
    before=ui(actor)
    routes=[]
    actor.route('**/api/identity/me',lambda route:routes.append(route),times=1)
    button=actor.locator('#reconnect-game')
    button.click()
    actor.wait_for_function("qa.read().status==='pending'&&!qa.read().enabled")
    while not routes and monotonic()-start<5:
        actor.wait_for_timeout(15)
    route,=routes
    response=route.fetch()
    assert response.status==200 and response.json()['verified']
    # Pending status can move the disabled button while the identity
    # response is held. Aim the second physical press at its settled box.
    button.element_handle().wait_for_element_state('stable')
    assert button.is_disabled()
    box=button.bounding_box()
    actor.mouse.click(box['x']+box['width']/2,box['y']+box['height']/2)
    actor.wait_for_timeout(820)
    assert peer.evaluate(HELD) and actor.evaluate(PROOF)==old[-1]
    pending=delta(before,ui(actor))
    route.fulfill(response=response)
    restored(actor,peer,old,other)
    back=delta(before,ui(actor))
    ms=round((monotonic()-start)*1000)
    both("@.longAmmo.accuracy==='steady'&&@.weaponReady")
    actor.wait_for_timeout(430)
    snap('after')
    # Physical keys have stayed down since before transport loss. Repeats
    # must not restart either action until the player releases and presses.
    keys.down('d')
    keys.down('Space')
    actor.wait_for_timeout(430)
    keys.up('Space')
    keys.up('d')
    keys.up('Shift')
    both('@.pulseSequence===2&&!@.sprinting')
    keys.press('Space')
    both('@.pulseSequence===3&&@.weaponReady')
    stale=actor.evaluate('qa.drain()')
    actor.wait_for_timeout(300)
    snap('fresh')
    for page in (actor,peer):
        assert page.evaluate(SETTINGS)==DEFAULT
    assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')
    client,observer=[p.evaluate('qa.finish()') for p in (actor,peer)]
    return dict(team=team,views=views,images=images,actor=client,peer=observer,yaw=yaw,
                returnedMs=ms,pending=pending,back=back,late=stale,sameSeats=True,rotated=True)


def verify(data,folder):
    """Validate ledgers, measure drift and verify every saved image offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token',json.dumps(data),re.I)
    assert data['world']=='harbor' and data['errors']==0 and data['sound']==[65,False,False,False]
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    for key in ('serverSha256','archiveSha256','inventorySha256','revision'):
        assert re.fullmatch('[0-9a-f]{64}',data[key])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    assert [row['team'] for row in data['rows']]==['cyan','amber']
    baseline=data['serverSha256']=='bec6f662ce3834f1994efd8be7f4983636f45ef6b35a3aed2883a4b6edb6cae4'
    drift=[]
    for row in data['rows']:
        assert row['sameSeats'] and row['rotated'] and 800<=row['returnedMs']<30000
        assert row['pending']==[1,0,0,1] and row['back']==[1,1,0,1]
        a,b=row['actor'],row['peer']
        assert a['presses']==[[True,False],[True,True]]
        assert a['errors']==b['errors']==a['activeAfter']==b['activeAfter']==0
        assert a['sprints']>0 and not any(b[k] for k in ('sprints','presses','commands','deferred','late'))
        assert a['counts']==[[2,0]] and b['counts']==[[2,0],[1,1],[2,0]]
        assert a['commands']==[['pulse',False],['pulse',False],['pulse',True]]
        # Shot 2 reached the peer. The shooter's held receipt must not cause
        # another sound when the original callback arrives on the closed socket.
        assert a['cues']==[['pulse',19,n,True] for n in (1,3)]
        assert b['cues']==[['pulse',19,n,False] for n in (1,2,3)]
        late=row['late']
        assert late['sameHud'] and late['applied']==0
        assert a['late']==a['deferred']==len(late['delays'])>=2 and min(late['delays'])>=800
        assert row['views']==dict(before=[1,11,24,True,'sprinting',True,True],
                                  after=[2,10,24,False,'steady',True,True],
                                  fresh=[3,9,24,False,'steady',True,True])
        # First authoritative samples after rejoin, before any new input.
        # Project world-space motion onto strafe and backward axes in mm.
        t=a['trace']
        assert t==b['trace'] and t[-1][0]-t[0][0]>=750
        assert all(v[0]<=w[0] for v,w in zip(t,t[1:]))
        assert t[-1][1:]==t[-2][1:] and t[-1][3:]==['steady',0]
        dx,dz=[(t[-1][i]-t[0][i])/10 for i in (1,2)]
        yaw=row['yaw']
        side=round(dx*cos(yaw)-dz*sin(yaw),1)
        recoil=round(-dx*sin(yaw)-dz*cos(yaw),1)
        if baseline:
            assert t[0][3]=='moving' and t[0][4]>0 and side>0 and recoil>0
        else:
            assert all(v[1:]==t[-1][1:] for v in t)
        drift.append(dict(team=row['team'],strafeMm=side,recoilMm=recoil,distanceMm=round(hypot(dx,dz),1)))
        assert set(row['images'])=={row['team']+'-'+tag+'.webp' for tag in ('before','after','fresh')}
        for name,digest in row['images'].items():
            raw=(Path(folder)/name).read_bytes()
            assert raw[:4]==b'RIFF' and raw[8:12]==b'WEBP' and sha256(raw).hexdigest()==digest
    return dict(baseline=baseline,drift=drift,returns=2,freshShots=2,
                stalePackets=sum(row['actor']['late'] for row in data['rows']),images=6)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright,expect
    from verify_web_package import local_game,environment,hashes
    from lastseat_browser import DEFAULT
    from foyer_room import WATCH as PASSIVE,skip,register
    from changeover_retry import OBSERVE
    from changeover_retry import wait_pair

    inventory=game/'SHA256SUMS'
    stamp=sha256(inventory.read_bytes()).hexdigest()
    expected={s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    assert stamp==receipt['inventorySha256'] and expected['PrismYard.Server.dll']==receipt['serverSha256']
    assert hashes(game)==dict(expected,SHA256SUMS=stamp)
    out.mkdir(parents=True)
    revision=receipt['worlds']['harbor']
    errors,tabs=[],[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw,pw.chromium.launch(
            channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
        expect.set_options(timeout=9000)
        work=Path(tmp)
        with local_game(work,game.resolve(),environment(work)) as host:
            url=f'http://127.0.0.1:{host.port}'
            room='RR-'+token_hex(4).upper()
            for name in ('Cloud','Copper'):
                p=browser.new_page(viewport=dict(width=1360,height=850))
                p.set_default_timeout(9000)
                p.on('pageerror',lambda _:errors.append('page'))
                register(p,url)
                p.add_init_script(f'({EARLY})();({PASSIVE})(false);({OBSERVE})()')
                p.goto(url+'/?world=harbor',wait_until='domcontentloaded')
                skip(p)
                p.locator('#player-name').fill(name)
                p.locator('#team-size').select_option('1')
                p.locator('#room-code').fill(room)
                p.wait_for_timeout(320)
                p.evaluate(WATCH)
                p.locator('#join').click()
                if not tabs:
                    p.locator('#inspect-waiting').wait_for(state='visible')
                tabs.append(p)
            wait_pair(*tabs)
            assert all(p.evaluate('qa.first.revision')==revision for p in tabs)
            rows=[trial(tabs[i],tabs[1-i],t,out) for i,t in enumerate(('cyan','amber'))]
            return dict(chrome=browser.version,inventorySha256=stamp,serverSha256=receipt['serverSha256'],
                        commit=receipt['commit'],archiveSha256=receipt['sha256'],world='harbor',
                        revision=revision,errors=len(errors),sound=DEFAULT,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('receipt',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory outside the game.')
    data=run(args.game,json.loads(args.receipt.read_bytes()),args.out)
    (args.out/'summary.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print(verify(data,args.out))
