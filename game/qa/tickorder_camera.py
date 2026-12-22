"""Record genuine ordered equip and fire receipts on two browsers in Yerevan."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

BURSTS=8
TAGS=('before','knife','loading','after')

# The browser emits the commands. No transport queue, timestamp override or
# fabricated state. Compare the WebSocket state stream to the game's consumer.
WATCH="""async actor=>{
  const {GameAudio}=await import('/game-audio.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {ArenaView}=await import('/arena.js');
  const q=window.order={changes:[],applied:[],cues:[],commands:[],keys:[],renders:[],
                        views:{},errors:0,frames:0,packets:0,updates:0};
  const start=performance.now(),elapsed=()=>Math.round((performance.now()-start)*10);
  let state=audit.state;
  const runner=s=>s.players.find(p=>p.team==='amber');
  const home=runner(state);
  const sample=(rows,s)=>{
    const p=runner(s),a=p.longAmmo;
    if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||s.players.some(p=>p.isBot)||
       p.id!==home.id||p.spawnSequence!==home.spawnSequence||p.sprinting||p.crouching||
       (a&&a.emptySequence))q.errors++;
    const row=[p.activeSlot,p.equipSequence,p.pulseSequence,a?.loaded??null,a?.reserve??null,
               !!a?.reloading,a?.reloadStartedSequence??null,a?.reloadCompletedSequence??null];
    if(String(rows.at(-1)?.slice(1))!==String(row)){
      if(actor&&rows===q.changes&&rows.length>=2&&rows.at(-1)[0]===s.inputTimeMs)
        q.tieIndex??=rows.length;
      rows.push([s.inputTimeMs,...row]);
    }
  };
  sample(q.changes,state);
  sample(q.applied,state);
  Object.defineProperty(audit,'state',{get:()=>state,configurable:true,set(s){
    state=s;q.packets++;sample(q.changes,s);
  }});
  const update=GameAudio.prototype.update;
  GameAudio.prototype.update=function(s,...args){
    q.updates++;
    sample(q.applied,s);
    return update.call(this,s,...args);
  };
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const m=JSON.parse(raw);
    if(m.type!=='input')q.commands.push([m.type,m.slot??m.seenSlot,m.seenEquip??null]);
    return send.call(this,raw);
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(d.actorId===home.id)q.cues.push([d.cue,d.slot,d.pulseSequence,d.listenerId===home.id]);
  });
  addEventListener('keydown',e=>{
    if(e.repeat||!e.isTrusted||e.target.id!=='arena-view')q.errors++;
    q.keys.push(e.code);
  },true);
  if(actor){
    let hand=null;
    const draw=HeldDeviceView.prototype.draw,render=ArenaView.prototype.render;
    const frame=HeldDeviceView.prototype.frame;
    HeldDeviceView.prototype.frame=function(ctx,p,...rest){
      const f=frame.call(this,ctx,p,...rest);
      if(ctx.canvas.id==='arena-view'){
        const s=f?.sprite;
        if(!s?.surface?.width||(p.activeSlot===19?!s.gun:!s.blade))q.errors++;
      }
      return f;
    };
    HeldDeviceView.prototype.draw=function(ctx,p,...rest){
      if(ctx.canvas.id!=='arena-view')return draw.call(this,ctx,p,...rest);
      const image=ctx.drawImage;
      hand=[p.activeSlot,0];
      ctx.drawImage=function(...args){hand[1]++;return image.apply(this,args)};
      try{return draw.call(this,ctx,p,...rest)}
      finally{ctx.drawImage=image}
    };
    ArenaView.prototype.render=function(p,others,yaw,t,active,...rest){
      hand=null;
      const result=render.call(this,p,others,yaw,t,active,...rest);
      if(active&&this.canvas.id==='arena-view'){
        if(!hand||hand[0]!==p.activeSlot||!hand[1]||p.equipSequence!==audit.me.equipSequence)q.errors++;
        q.frames++;
        const row=[p.activeSlot,p.equipSequence,p.pulseSequence,!!p.longAmmo?.reloading];
        if(String(q.renders.at(-1)?.slice(3))!==String(row))
          q.renders.push([elapsed(),state.inputTimeMs,q.frames,...row]);
        q.last=[elapsed(),state.inputTimeMs,q.frames,...row];
        if(q.tieIndex&&!q.paired)q.paired=q.capture('paired');
      }
      return result;
    };
    q.capture=label=>{
      const src=document.getElementById('arena-view'),dst=document.createElement('canvas');
      dst.width=860;dst.height=Math.round(860*src.height/src.width);
      dst.getContext('2d').drawImage(src,0,0,dst.width,dst.height);
      q.views[label]=q.last;
      return dst.toDataURL('image/webp',.9).split(',')[1];
    };
  }
  q.report=()=>{
    const {changes,applied,cues,commands,keys,renders,views,errors,frames,packets,updates}=q;
    return {changes,applied,cues,commands,keys,renders,views,errors,frames,packets,updates};
  };
}"""


def exercise(actor,peer,out):
    from changeover_tabs import picture
    from roundtrip_series import focus
    from lastseat_browser import SETTINGS,DEFAULT

    focus(actor)
    assert actor.evaluate('audit.me.team')==peer.evaluate('audit.other.team')=='amber'
    for page in (actor,peer):
        page.evaluate(WATCH,page==actor)
    keys=actor.keyboard
    images={}

    def capture(tag):
        name=tag+'.webp'
        raw=actor.evaluate('label=>order.capture(label)',tag)
        images[name]=picture(out,name,raw)

    def wait(condition):
        for page,role in ((actor,'me'),(peer,'other')):
            page.wait_for_function(condition.replace('@','audit.'+role),polling=8)

    actor.wait_for_function('order.last?.[3]===19')
    capture('before')
    keys.press('k')
    actor.wait_for_function('order.last?.[3]===35')
    actor.wait_for_timeout(170)
    capture('knife')
    keys.press('1')
    wait('@.equipSequence===2 && @.activeSlot===19')
    # Each chord uses two trusted keyboard downs. Wait for authoritative
    # re-equip before firing so a stale seenEquip cannot invalidate the shot.
    for n in range(1,BURSTS+1):
        keys.press('k+1')
        wait(f'@.equipSequence==={2*n+2} && @.activeSlot===19')
        keys.press('Space+r')
        wait('@.longAmmo.reloading')
        if n==1:
            actor.wait_for_timeout(420)
            capture('loading')
        wait(f'@.longAmmo.reloadCompletedSequence==={n} && @.weaponReady')
    keys.press('Space')
    wait(f'@.pulseSequence==={BURSTS+1} && @.weaponReady')
    actor.wait_for_timeout(145)
    capture('after')
    paired=actor.evaluate('order.paired')
    if paired and out:
        images['paired.webp']=picture(out,'paired.webp',paired)
    for page in (actor,peer):
        assert page.evaluate(SETTINGS)==DEFAULT
    return dict(actor=actor.evaluate('order.report()'),peer=peer.evaluate('order.report()'),images=images)


def verify(data,folder):
    """Check ordered state changes, actual game audio events and drawn frames offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['world']=='yerevan' and data['team']=='amber' and data['errors']==0
    assert data['sound']==[65,False,False,False]
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    for key in ('serverSha256','archiveSha256','inventorySha256','revision'):
        assert re.fullmatch('[0-9a-f]{64}',data[key])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    a,b=data['actor'],data['peer']
    assert a['changes'][1:]==b['changes'][1:]
    swap=[['equip',35,None],['equip',19,None]]
    commands=swap[:]
    events=[['swap',35,0],['swap',19,0]]
    # Slot, equip count, shot count, remaining rounds, reserve, reload flag,
    # reload starts and reload completions. Knife states carry no magazine.
    expected=[[19,0,0,12,24,False,0,0],[35,1,0,None,None,False,None,None],[19,2,0,12,24,False,0,0]]
    for n in range(BURSTS):
        e=4+2*n
        expected.extend([[35,e-1,n,None,None,False,None,None],[19,e,n,12,24-n,False,n,n],
                         [19,e,n+1,11,24-n,False,n,n],[19,e,n+1,11,24-n,True,n+1,n],
                         [19,e,n+1,12,23-n,False,n+1,n+1]])
        commands+=swap+[['pulse',19,e],['reload',19,e]]
        events+=[['swap',35,n],['swap',19,n],['pulse',19,n+1],['long-reload-complete',19,n+1]]
    expected.append([19,e,BURSTS+1,11,24-BURSTS,False,BURSTS,BURSTS])
    assert a['keys']==['KeyK','Digit1']+['KeyK','Digit1','Space','KeyR']*BURSTS+['Space']
    assert a['commands']==commands+[['pulse',19,e]]
    events.append(['pulse',19,BURSTS+1])
    assert not any(b[k] for k in ('commands','keys','renders','views','frames'))
    for log,local in [(a,True),(b,False)]:
        assert log['changes']==log['applied'] and log['errors']==0
        assert log['packets']==log['updates']>=len(expected)-1
        assert [row[1:] for row in log['changes']]==expected
        assert log['cues']==[event+[local] for event in events]
    changes=a['changes']
    stamps=[r[0] for r in changes]
    assert stamps==sorted(stamps)
    ties=[j for j in range(2,len(stamps)) if stamps[j]==stamps[j-1]]
    # A paint can skip several intermediate swaps. It must draw the latest
    # observed hand without regressing. Frame times use tenths of a millisecond.
    states=[s[:3]+[s[5]] for s in expected]
    renders=a['renders']
    assert renders[0][3:]==states[0] and renders[-1][3:]==states[-1]
    for prev,current in zip(renders,renders[1:]):
        assert prev[0]<=current[0] and prev[1]<=current[1] and prev[2]<current[2]<=a['frames']
    # The last-shot and finished-reload poses can share a label. Restrict
    # each to its own packet interval while allowing both ends of a tied tick.
    cursor=-1
    for frame in renders:
        choices=[j for j in range(cursor+1,len(states)) if states[j]==frame[3:] and
                 stamps[j]<=frame[1] and (j+1==len(stamps) or frame[1]<=stamps[j+1])]
        assert choices
        cursor=choices[0]
    views=a['views']
    assert set(views)==set(TAGS)|({'paired'} if ties else set())
    for label,index in zip(TAGS,(0,1,6,-1)):
        assert views[label][3:]==states[index]
    if ties:
        assert views['paired'][1]>=stamps[ties[0]]
        assert views['paired'][3:] in states[ties[0]:]
    assert set(data['images'])=={tag+'.webp' for tag in views}
    for label,view in views.items():
        frame=max((r for r in renders if r[2]<=view[2]),key=lambda r:r[2])
        assert frame[3:]==view[3:] and frame[0]<=view[0] and frame[1]<=view[1] and view[2]<=a['frames']
        name=label+'.webp'
        raw=(Path(folder)/name).read_bytes()
        assert raw[:4]==b'RIFF' and raw[8:12]==b'WEBP' and sha256(raw).hexdigest()==data['images'][name]
    return dict(changes=len(expected)-1,pairedStamps=[stamps[j] for j in ties],
                shots=BURSTS+1,reloads=BURSTS,cuesPerClient=len(events),
                frames=a['frames'],images=len(views))


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright,expect
    from verify_web_package import local_game,environment,hashes
    from lastseat_browser import DEFAULT
    from safestop_browser import DRIVER,register
    from roundtrip_series import join

    inventory=game/'SHA256SUMS'
    stamp=sha256(inventory.read_bytes()).hexdigest()
    expected={s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    assert stamp==receipt['inventorySha256'] and expected['PrismYard.Server.dll']==receipt['serverSha256']
    assert hashes(game)==dict(expected,SHA256SUMS=stamp)
    out.mkdir(parents=True)
    revision=receipt['worlds']['yerevan']
    errors,tabs=[],[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw,pw.chromium.launch(
            channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
        expect.set_options(timeout=9000)
        work=Path(tmp)
        with local_game(work,game.resolve(),environment(work)) as host:
            url=f'http://127.0.0.1:{host.port}'
            for name in ('Copper','Willow'):
                page=browser.new_page(viewport=dict(width=1320,height=800))
                page.set_default_timeout(9000)
                page.on('pageerror',lambda _:errors.append('page'))
                register(page,url)
                page.goto(url+'/?world=yerevan',wait_until='domcontentloaded')
                if page.locator('#arda-intro-skip').is_visible():
                    page.locator('#arda-intro-skip').click()
                page.locator('#player-name').fill(name)
                page.evaluate(DRIVER)
                tabs.append(page)
            join(tabs,'casual','TC-'+token_hex(4).upper())
            for page in tabs:
                assert page.evaluate('[audit.state.roomConfig.world,audit.state.mapRevision]')==['yerevan',revision]
            result=exercise(tabs[1],tabs[0],out)
            return dict(chrome=browser.version,inventorySha256=stamp,serverSha256=receipt['serverSha256'],
                        commit=receipt['commit'],archiveSha256=receipt['sha256'],world='yerevan',team='amber',
                        revision=revision,errors=len(errors),sound=DEFAULT,**result)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory outside the game.')
    receipt=args.receipt or args.game.parent/'boxed/player/verification.json'
    data=run(args.game,json.loads(receipt.read_bytes()),args.out)
    (args.out/'summary.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print(verify(data,args.out))
