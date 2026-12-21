"""Hold one real identity response across a live room's seat expiration."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory
from time import monotonic

sys.path.insert(0,str(Path(__file__).resolve().parent))
from changeover_retry import DEFAULT, SETTINGS, OBSERVE, PROOF, PAIR, HELD, seat, stamp, ui, wait_pair

FREE = "qa.state?.activeCount===1&&qa.state.heldCount===0&&qa.state.phase==='waiting'"


# Take the endpoint response through Playwright. This page observer only
# records application events, including the first actual foreground submit.
HANDS = """async()=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const draw=HeldDeviceView.prototype.draw,render=ArenaView.prototype.render;
  const log=qa.hand={frames:0,wrong:0};
  let count=null,first;
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,motion,frame){
    if(count===null||ctx.canvas.id!=='arena-view')return draw.apply(this,arguments);
    const source=frame?.sprite,image=ctx.drawImage;
    ctx.drawImage=function(surface,...rest){
      count++;
      if(!source?.gun||surface!==source.surface||p.activeSlot!==19)log.wrong++;
      first??={surface,scale:source?.scale,team:p.team,skin:skinForPlayerDevice(p)};
      if(first.surface!==surface)log.wrong++;
      return image.call(this,surface,...rest);
    };
    try{return draw.apply(this,arguments)}
    finally{ctx.drawImage=image}
  };
  ArenaView.prototype.render=function(me,players,yaw,t,active,...rest){
    if(!active||this.canvas.id!=='arena-view'||qa.state?.phase!=='playing')return render.apply(this,arguments);
    count=0;
    const result=render.apply(this,arguments);
    if(count!==1||this.scoped||me.activeSlot!==19)log.wrong++;
    log.frames++;
    log.first??=[me.activeSlot,...qa.ammo(me)];
    count=null;
    return result;
  };
  qa.picture=async()=>{
    const hash=async c=>{
      const bytes=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
      const digest=await crypto.subtle.digest('SHA-256',bytes);
      return [...new Uint8Array(digest)].map(n=>n.toString(16).padStart(2,'0')).join('');
    };
    const {surface,scale,team,skin}=first;
    const expected=heldFirearm(selectedProp(19,skin),19,team,scale).surface;
    return {...log,actual:await hash(surface),reference:await hash(expected)};
  };
}"""


def page(browser,url,alias,errors):
    from frontline_load_check import register
    from foyer_room import WATCH, WORLD, skip
    p=browser.new_page(viewport=dict(width=1360,height=850))
    p.set_default_timeout(9000)
    p.on('pageerror',lambda _:errors.append('page'))
    p.on('response',lambda r:errors.append('server') if r.status>=500 else None)
    register(p,url)
    p.add_init_script(f'({WATCH})(false);({OBSERVE})()')
    p.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    skip(p)
    p.locator('#player-name').fill(alias)
    p.locator('#team-size').select_option('1')
    assert p.evaluate(SETTINGS)==DEFAULT
    return p


def join(p,room):
    p.locator('#room-code').fill(room)
    p.locator('#join').click()


def trial(browser,url,side,revision):
    from shoulder_room import focus
    errors=[]
    room='EX-'+token_hex(4)
    pages=[page(browser,url,name,errors) for name in ('Cloud','Copper')]
    actor,observer=pages[side],pages[1-side]
    replacement=page(browser,url,'Rowan',errors) if side else None
    join(pages[0],room)
    pages[0].locator('#inspect-waiting').wait_for(state='visible')
    join(pages[1],room)
    wait_pair(actor,observer)
    focus(actor)
    actor.locator('#round-start').wait_for(state='hidden')
    actor.locator('#loadout-toggle').click()
    actor.locator('#loadout-options [data-slot="27"]').click()
    actor.wait_for_function('qa.me.activeSlot===27&&qa.me.weaponReady')
    actor.keyboard.press('Space')
    actor.wait_for_function('qa.me.pulseSequence===1&&qa.me.weaponReady')
    observer.wait_for_function('qa.peer.pulseSequence===1&&qa.peer.activeSlot===27')
    old,other=seat(actor),seat(observer)
    team=old[3]
    assert actor.evaluate(PROOF)==old[-1] and actor.evaluate('qa.first.revision')==revision
    window=actor.evaluate('qa.welcome.returnWindowSeconds')
    assert window==30
    initial=actor.evaluate('qa.ammo(qa.me)')
    assert initial==observer.evaluate('qa.ammo(qa.peer)')
    print(team,'dropping seat',initial,flush=True)
    start=monotonic()

    def now():
        return round((monotonic()-start)*1000)

    def at(target):
        actor.wait_for_timeout(max(0,target-now()))

    actor.evaluate('qa.socket.close(1000)')
    observer.wait_for_function(HELD)
    held=now()
    actor.wait_for_function('qa.read().enabled&&qa.read().joinReady')
    actor.evaluate(HANDS)
    # Start late within the 30s hold. The actual 8s AbortSignal stays enabled.
    at(26000)
    assert observer.evaluate(HELD) and actor.evaluate(PROOF)==old[-1]
    routes=[]
    actor.route('**/api/identity/me',lambda route:routes.append(route),times=1)
    before=ui(actor)
    actor.locator('#reconnect-game').click()
    assert actor.evaluate('qa.clicks.at(-1)')==['reconnect-game',True,1]
    actor.wait_for_function('qa.read().status==="pending"')
    while not routes and now()<27500:
        actor.wait_for_timeout(15)
    route,=routes
    requested=now()
    response=route.fetch()
    assert response.status==200 and response.json()['verified']
    actor.wait_for_function('!qa.read().enabled')
    assert observer.evaluate(HELD)
    observer.wait_for_function(FREE,timeout=6200)
    expired=now()
    if replacement:
        join(replacement,room)
        wait_pair(replacement,observer)
        assert replacement.evaluate('qa.me.team')==team
    at(31500)
    pending=ui(actor)
    assert pending['identity']==before['identity']+1 and pending['opens']==before['opens']
    assert pending['status']=='pending' and not pending['enabled'] and actor.evaluate(PROOF)==old[-1]
    released=now()
    route.fulfill(response=response)
    print(team,'identity released',requested,expired,released,flush=True)
    actor.wait_for_function('qa.opens===2')
    refused=None
    if replacement:
        actor.wait_for_function('qa.read().joinReady&&qa.socket.readyState===3')
        refused=actor.evaluate("""()=>{
          const status=document.querySelector('#reconnect-status');
          return {full:/no open seat/i.test(status.textContent),visible:status.checkVisibility(),
                  hidden:document.querySelector('#reconnect-game').hidden,canPlay:qa.read().joinReady};
        }""")
        refused['cleared']=actor.evaluate(PROOF) is None
        print(team,'seat taken',refused,flush=True)
        assert observer.evaluate(PAIR)
        replacement.locator('#leave').click()
        observer.wait_for_function(FREE)
        actor.bring_to_front()
        actor.locator('#join').click()
        actor.wait_for_function('qa.opens===3')
    actor.wait_for_function('qa.hand.frames>=5')
    wait_pair(actor,observer)
    actor.wait_for_timeout(390)
    current,peer=seat(actor),seat(observer)
    assert current[2]!=old[2] and current[3]==old[3] and current[4:6]==old[4:6]
    assert current[2]==peer[4] and peer[2]==other[2] and peer[-1]==other[-1]
    assert current[:2]==peer[:2] and current[:2]!=old[:2]
    assert current[-1]!=old[-1] and current[-1]==actor.evaluate(PROOF)
    announcement=actor.evaluate("""()=>{
      const a=document.querySelector('#announcer').textContent;
      return /Reconnected/i.test(a)?'reconnected':/Round started/i.test(a)?'new-round':'other';
    }""")
    status=ui(actor)
    returned=actor.evaluate('qa.welcome.returned')
    fresh=actor.evaluate('qa.ammo(qa.me)')
    assert fresh==observer.evaluate('qa.ammo(qa.peer)')
    assert actor.evaluate('qa.actions')==['equip','pulse']
    focus(actor)
    actor.keyboard.press('Space')
    actor.wait_for_function('qa.me.pulseSequence===1&&qa.me.weaponReady')
    observer.wait_for_function('qa.peer.pulseSequence===1')
    actor.wait_for_timeout(200)
    final=actor.evaluate('qa.ammo(qa.me)')
    assert final==observer.evaluate('qa.ammo(qa.peer)')
    hand=actor.evaluate('qa.picture()')
    cues=[p.evaluate('qa.cues') for p in (actor,observer)]
    commands=[p.evaluate('qa.actions') for p in (actor,observer)]
    print(team,announcement,returned,status,cues,commands,hand,flush=True)
    actor.locator('#leave').click()
    observer.wait_for_function(FREE)
    observer.locator('#leave').click()
    for p in pages+([replacement] if replacement else []):
        assert p.evaluate(SETTINGS)==DEFAULT and p.evaluate(PROOF) is None
        p.context.close()
    assert not errors,errors
    return dict(team=team,window=window,held=held,requested=requested,expired=expired,released=released,
                response=response.status,retained=True,refused=refused,announcement=announcement,
                returned=returned,status=status,newSeat=True,newRound=True,observerUnchanged=True,
                proofRotated=True,ammo=[initial,fresh,final],commands=commands,cues=cues,hand=hand)


def verify(data,folder):
    assert data['world']=='harbor' and data['sound']==DEFAULT
    assert [r['team'] for r in data['rows']]==['cyan','amber']
    frames=0
    for index,r in enumerate(data['rows']):
        assert r['window']==30 and r['response']==200 and r['retained']
        assert 0<=r['held']<26000<=r['requested']<r['expired']<=r['released']
        assert r['expired']>=30000 and r['released']>=31500
        assert 0<r['released']-r['requested']<8000
        assert r['newSeat'] and r['newRound'] and r['observerUnchanged'] and r['proofRotated']
        assert r['returned'] is False and r['announcement']=='new-round'
        if index:
            assert r['refused']==dict(full=True,visible=True,hidden=True,canPlay=True,cleared=True)
        else:
            assert r['refused'] is None
        status=r['status']
        assert status['status']==status['error']=='clear' and not status['enabled']
        assert status['actions']==2 and status['clicks']==status['opens']==2+index
        assert r['commands']==[['equip','pulse','pulse'],[]]
        assert r['ammo']==[[4,10,1],[12,24,0],[11,24,1]]
        assert r['cues']==[['pulse','pulse']]*2
        hand=r['hand']
        assert hand['frames']>=5 and hand['wrong']==0 and hand['first']==[19,12,24,0]
        assert hand['actual']==hand['reference'] and len(hand['actual'])==64
        frames+=hand['frames']
    return dict(expirations=2,freshSeats=2,taken=1,ordinaryJoins=1,shots=4,frames=frames)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    from foyer_room import WORLD
    from verify_web_package import environment,local_game,hashes
    assert stamp(game/'SHA256SUMS')==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in (game/'SHA256SUMS').read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            revision=receipt['worlds'][WORLD]
            rows=[trial(browser,url,side,revision) for side in (0,1)]
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'],chrome=browser.version,
                        world=WORLD,worldRevision=revision,sound=DEFAULT,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    result=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(result,args.out))
    (args.out/'summary.json').write_text(json.dumps(result,separators=(',',':'))+'\n','utf8')
