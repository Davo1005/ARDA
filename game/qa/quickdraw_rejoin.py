"""Exercise a real seat return and rifle reload with delayed snapshots and late worker replies."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from frontline_load_check import register
from lastseat_browser import DEFAULT, SETTINGS
from shoulder_room import WATCH, WORLD, digest, focus, wait
from verify_web_package import environment, local_game, require

DELAY = 160
PAIR = """qa.state?.phase==='playing' && qa.state.activeCount===2 &&
    qa.state.heldCount===0 && qa.me && qa.peer"""
SEAT = """()=>[qa.state.roundId,qa.state.matchId,qa.me.id,qa.me.team,
          qa.peer.id,qa.peer.team,qa.welcome.returnProof]"""

# WATCH defers the original, ordered inbound messages. On the immediate path
# hold actual rifle worker responses until the knife is in the player's hand.
INIT = """()=>{
  Object.assign(qa,{cues:[],pending:[],work:[],responses:0,invalid:0,split:0,changes:[],
    hold:sessionStorage.getItem('qa.late')==='1',late:[],traces:[],draws:[],surfaceRefs:[]});
  addEventListener('prism:audio-cue',({detail:e})=>{
    if(e.cue==='pulse'||e.cue==='long-reload-complete')
      qa.cues.push([e.cue,e.slot,e.pulseSequence]);
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        const f=JSON.parse(e.data);
        if(f.type==='welcome')qa.welcome=f;
        if(f.type==='state')qa.state=f;
      });
    }
  };
  window.Worker=class extends Worker{
    constructor(url,...args){
      super(url,...args);
      if(!new URL(url,location.href).pathname.endsWith('/reload-worker.js'))return;
      const post=this.postMessage.bind(this);
      this.postMessage=(data,...rest)=>{
        qa.work.push(data.slot);
        return post(data,...rest);
      };
      this.addEventListener('message',e=>{
        if(qa.hold){
          e.stopImmediatePropagation();
          const start=performance.now();
          const copy=new MessageEvent('message',{data:e.data});
          qa.lastHeldAt=start;
          qa.pending.push(()=>{
            qa.late.push({slot:qa.me.activeSlot,ms:Math.round(performance.now()-start)});
            this.dispatchEvent(copy);
          });
        }else qa.responses++;
      });
    }
  };
  qa.deliver=()=>{
    qa.hold=false;
    for(const fn of qa.pending.splice(0))fn();
  };
  addEventListener('keydown',e=>{
    if(e.code==='KeyR'&&qa.firstAt&&qa.rMs===undefined){
      qa.rMs=Math.round(performance.now()-qa.firstAt);
      const m=qa.me.longAmmo;
      qa.ammoAtPress=[m.loaded,m.reserve,m.reloadCompletedSequence];
    }
  },true);
}"""

TRACK = """async()=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const draw=HeldDeviceView.prototype.draw,render=ArenaView.prototype.render;
  let painted;
  const frame=HeldDeviceView.prototype.frame;
  HeldDeviceView.prototype.frame=function(ctx,player,...args){
    const start=performance.now();
    const value=frame.call(this,ctx,player,...args);
    if(ctx.canvas.id==='arena-view'&&value?.sprite?.gun)
      qa.firstEquipMs??=+(performance.now()-start).toFixed(2);
    return value;
  };
  const refs=new Map();
  const identify=node=>{
    if(!refs.has(node)){
      refs.set(node,refs.size);
      qa.surfaceRefs.push(node);
    }
    return refs.get(node);
  };
  HeldDeviceView.prototype.draw=function(ctx,player,...args){
    if(ctx.canvas.id!=='arena-view')return draw.call(this,ctx,player,...args);
    const original=ctx.drawImage;
    const sources=[];
    ctx.drawImage=function(surface,...rest){
      sources.push(surface);
      return original.call(this,surface,...rest);
    };
    const t=performance.now();
    try{return draw.call(this,ctx,player,...args)}
    finally{
      ctx.drawImage=original;
      const ms=+(performance.now()-t).toFixed(2);
      const slot=player.activeSlot;
      const ids=sources.map(identify);
      if(sources.length===3){
        qa.split++;
        qa.firstSplitMs??=ms;
        if(!player.longAmmo?.reloading||slot===35)qa.invalid++;
      }else if(sources.length!==1)qa.invalid++;
      painted={slot,ids};
      const last=qa.draws.at(-1);
      if(!last||last.slot!==slot||String(last.ids)!==String(ids)){
        qa.draws.push(painted);
        const ammo=player.longAmmo;
        qa.changes.push({slot,ids,at:Math.round(t),
          frame:qa.frames,packets:qa.received,reloading:!!ammo?.reloading,
          remaining:ammo?.reloadRemainingMs,loaded:ammo?.loaded});
      }
    }
  };
  ArenaView.prototype.render=function(me,all,yaw,now,active,...rest){
    painted=null;
    const value=render.call(this,me,all,yaw,now,active,...rest);
    if(!active||this.canvas.id!=='arena-view'||!qa.me)return value;
    qa.firstAt??=performance.now();
    qa.frames++;
    if(!painted||painted.slot!==me.activeSlot||qa.signature(me)!==qa.signature(qa.me))qa.invalid++;
    for(const shot of this.longEmitterFeedback.shots)
      if(!qa.traces.includes(shot.pulseSequence))qa.traces.push(shot.pulseSequence);
    qa.shown=painted;
    const m=me.longAmmo;
    const tag=me.activeSlot===35?(qa.late.length?'lateBlade':'blade'):
      m?.reloading&&painted?.ids.length===3&&m.reloadRemainingMs<.77*m.reloadDurationMs?'reload':
      m?.loaded===12&&!m.reloading?'loaded':null;
    if(tag&&!qa.photos[tag]){
      const c=document.createElement('canvas');
      c.width=this.canvas.width;c.height=this.canvas.height;
      c.getContext('2d').drawImage(this.canvas,0,0);
      qa.photos[tag]=c;
    }
    return value;
  };
}"""

# Do the readbacks after the timing samples. Hash the actual submitted images
# so a late callback cannot silently swap a rifle into the knife view.
REPORT = """async()=>{
  const hashes=[];
  for(const image of qa.surfaceRefs){
    const c=document.createElement('canvas');
    c.width=image.width;c.height=image.height;
    const g=c.getContext('2d');
    g.drawImage(image,0,0);
    const hash=await crypto.subtle.digest('SHA-256',g.getImageData(0,0,c.width,c.height).data);
    hashes.push(Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join(''));
  }
  const {frames,invalid,draws,split,work,responses,firstSplitMs,rMs,late,cues,traces,received}=qa;
  return {frames,invalid,draws,split,work,responses,firstSplitMs,rMs,late,cues,traces,received,hashes,
          firstEquipMs:qa.firstEquipMs,
          minLag:Math.min(...qa.lag),maxLag:Math.max(...qa.lag)};
}"""


def seat(browser,url,room,alias,errors):
    page=browser.new_page(viewport={'width':1360,'height':850})
    page.set_default_timeout(9000)
    page.on('pageerror',lambda _:errors.append('page'))
    page.on('response',lambda r:errors.append('server') if r.status>=500 else None)
    register(page,url)
    page.add_init_script(f'({WATCH})({DELAY});({INIT})()')
    page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    skip(page)
    expect(page.locator('#world')).to_have_value(WORLD)
    page.locator('#player-name').fill(alias)
    # A recognized room code hides the guest's settings as soon as it resolves.
    page.locator('#team-size').select_option('1')
    page.locator('#room-code').fill(room)
    page.locator('#join').click()
    if alias=='Cloud':
        expect(page.locator('#inspect-waiting')).to_be_visible()
    return page


def skip(page):
    if page.locator('#arda-intro-skip').is_visible():
        page.locator('#arda-intro-skip').click()


def select(p,slot):
    focus(p)
    if slot==19:
        p.keyboard.press('1')
    else:
        p.locator('#loadout-toggle').click()
        p.locator('#loadout-options [data-slot="33"]').click()
    wait(p,f'qa.me.activeSlot==={slot}&&qa.me.weaponReady')
    focus(p)


def ammo(p,who='me'):
    return p.evaluate("""k=>{
      const m=qa[k].longAmmo;
      return [m.loaded,m.reserve,m.reloadCompletedSequence];
    }""",who)


def trial(actor,peer,slot,immediate,out,revision):
    select(actor,slot)
    old=actor.evaluate(SEAT)
    team=old[3]
    label=f'{team}-{slot}-'+('immediate' if immediate else 'delayed')
    print(label,'readied',flush=True)
    observer=peer.evaluate(SEAT)
    seq=actor.evaluate('qa.me.pulseSequence')+1
    loaded,reserve,completed=ammo(actor)
    assert loaded==12
    cue=['pulse',slot,seq]
    done=['long-reload-complete',slot,seq]
    previous=peer.evaluate('qa.cues.length')
    actor.keyboard.press('Space')
    wait(actor,f'qa.me.pulseSequence==={seq}&&qa.me.weaponReady')
    wait(peer,f'qa.peer.pulseSequence==={seq}&&qa.cues.length>{previous}')
    assert peer.evaluate('qa.cues.at(-1)')==cue
    actor.keyboard.press('r')
    wait(actor,'qa.me.longAmmo.reloading')
    actor.evaluate("hold=>sessionStorage.setItem('qa.late',hold?'1':'0')",immediate)
    actor.reload(wait_until='domcontentloaded')
    skip(actor)
    wait(peer,'qa.state.heldCount===1&&qa.state.activeCount===1')
    actor.evaluate(TRACK)
    # Bring the tab forward before timing starts. Avoid several Playwright
    # round trips between the first frame and the trusted keydown. The
    # capture listener records the magazine at that exact keydown.
    actor.bring_to_front()
    actor.locator('#reconnect-game').click()
    wait(actor,PAIR+'''&&qa.shown&&(()=>{
        if(document.querySelector('#resume').getClientRects().length)return false;
        const canvas=document.querySelector('#arena-view');
        canvas.focus();
        return document.activeElement===canvas;
    })()''')
    if not immediate:
        actor.wait_for_timeout(1000)
    actor.keyboard.press('r')
    current=actor.evaluate('qa.ammoAtPress')
    wait(actor,'qa.photos.reload')
    print(label,'reloading',actor.evaluate('[qa.rMs,qa.firstSplitMs,qa.work,qa.pending.length]'),flush=True)
    wait(peer,'qa.peer.longAmmo.reloading')
    assert current==[11,reserve,completed]
    assert actor.evaluate(SETTINGS)==DEFAULT
    returned=actor.evaluate(SEAT)
    assert old[:-1]==returned[:-1] and old[-1]!=returned[-1] and actor.evaluate('qa.welcome.returned')
    assert actor.evaluate('qa.revision')==revision and peer.evaluate(SEAT)==observer
    actor.keyboard.press('k')
    wait(actor,'qa.photos.blade')
    wait(peer,'qa.peer.activeSlot===35')
    if immediate:
        # The renderer might finish late under load. Measure the required
        # half-second hold from the actual reply, independently of switching.
        wait(actor,'qa.pending.length>0 && performance.now()-qa.lastHeldAt>=500')
        actor.evaluate('qa.deliver()')
        wait(actor,'qa.photos.lateBlade')
    actor.wait_for_timeout(350)
    assert actor.evaluate('qa.me.activeSlot===35&&qa.shown.slot===35&&qa.cues.length===0')
    assert peer.evaluate('qa.cues.length')==previous+1
    select(actor,slot)
    wait(peer,f'qa.peer.activeSlot==={slot}')
    assert ammo(actor)==ammo(peer,'peer')==current
    actor.keyboard.press('r')
    wait(peer,'qa.peer.longAmmo.reloading')
    wait(actor,'qa.photos.loaded&&qa.cues.length>0')
    wait(peer,f'qa.cues.length>{previous+1}')
    actor.wait_for_timeout(170)
    final=ammo(actor)
    assert final==ammo(peer,'peer')==[12,reserve-1,completed+1]
    assert peer.evaluate('n=>qa.cues.slice(n)',previous)==[cue,done]
    report=actor.evaluate(REPORT)
    print(label,report['draws'],report['cues'],report['traces'],report['invalid'],flush=True)
    assert report['cues']==[done] and not report['traces'] and report['invalid']==0
    assert report['split']>0 and report['responses']>0
    assert bool(report['late'])==immediate and all(r['slot']==35 for r in report['late'])
    assert actor.evaluate('qa.me.pulseSequence')==peer.evaluate('qa.peer.pulseSequence')==seq
    assert report['firstEquipMs']>=0 and report['firstSplitMs']>=0
    assert report['minLag']>=DELAY-2
    if immediate:
        assert report['rMs']<DELAY and all(r['ms']>=500 for r in report['late'])
    else:
        assert report['rMs']>=1000
    expected=[(slot,[0]),(slot,[1,2,3]),(35,[4]),(slot,[0]),(slot,[1,2,3]),(slot,[0])]
    if [(d['slot'],d['ids']) for d in report['draws']]!=expected:
        # Capture only render diagnostics. Never persist room or seat credentials.
        transitions=actor.evaluate('qa.changes')
        details=dict(label=label,delayMs=DELAY,transitions=transitions,expected=expected)
        (out/(label+'-mismatch.json')).write_text(json.dumps(details,indent=2)+'\n',encoding='utf8')
        raise AssertionError((label,transitions))
    assert len(report['hashes'])==len(set(report['hashes']))==5
    assert actor.evaluate(SETTINGS)==DEFAULT
    raw=actor.evaluate("""Object.entries(qa.photos).map(
        ([k,v])=>[k,v.toDataURL('image/webp',.92).split(',')[1]])""")
    images={}
    for name,data in raw:
        f=out/(label+'-'+name+'.webp')
        f.write_bytes(b64decode(data))
        images[f.name]=digest(f)
    return dict(label=label,team=team,slot=slot,immediate=immediate,images=images,ammo=[current,final],
        observerCues=[cue,done],sameSeat=True,sameRound=True,rotatedProof=True,**report)


def exercise(browser,url,out,receipt):
    errors=[]
    room='QD-'+token_hex(4)
    a,b=[seat(browser,url,room,alias,errors) for alias in ('Cloud','Copper')]
    for p in (a,b):
        wait(p,PAIR)
    rows=[]
    for slot in (19,33):
        for actor,peer in [(a,b),(b,a)]:
            for immediate in (True,False):
                rows.append(trial(actor,peer,slot,immediate,out,receipt['worlds'][WORLD]))
                assert not errors
    for i in range(0,8,2):
        assert rows[i]['hashes']==rows[i+1]['hashes']
    # Knife art is independent of the rifle. Only the glove colour varies.
    assert rows[0]['hashes'][4]==rows[4]['hashes'][4]!=rows[2]['hashes'][4]==rows[6]['hashes'][4]
    file=out/'comparison.webp'
    sheet(browser,rows,file,out,receipt['commit'][:12])
    return dict(rows=rows,delayMs=DELAY,comparison=digest(file),soundSettings=DEFAULT)


SHEET = """async ({rows,commit,images})=>{
  const c=document.createElement('canvas'),g=c.getContext('2d');
  c.width=1496;c.height=1220;
  g.fillStyle='#0f1c24';g.fillRect(0,0,c.width,c.height);
  const label=(caption,x,y,px,ink,weight=600)=>{
    g.font=weight+' '+px+'px "Segoe UI",Arial,sans-serif';
    g.fillStyle=ink;g.fillText(caption,x,y);
  };
  const duration=value=>value<.1?'<0.1 ms':value.toFixed(1)+' ms';
  label('ARDA    /    HARBOR     •     LIVE 1v1      /      '+commit,28,36,17,'#8ed6db');
  label('Reload after returning to a match',28,84,36,'#f5f6ef',700);
  label('160 ms added to incoming messages',1130,82,18,'#c0cbd2');
  for(const [i,caption] of ['Immediate reload','Late reply during knife draw','Reload after one second'].entries())
    label(caption,28+i*485,133,23,'#f5f6ef',700);
  for(let i=0;i<4;i++){
    const immediate=rows[2*i], delayed=rows[2*i+1];
    const name=immediate.slot===19?'M4A4':'AK-47';
    const team=immediate.team==='cyan'?'Cyan':'Amber';
    const labels=[name+'   /   '+team+'      '+duration(immediate.firstSplitMs),
                  'Worker reply held '+immediate.late[0].ms+' ms',
                  name+'   /   '+team+'      '+duration(delayed.firstSplitMs)];
    for(let j=0;j<3;j++){
      const x=28+485*j,y=169+i*251;
      const image=new Image();
      image.src='data:image/webp;base64,'+images[i*3+j];
      await image.decode();
      const w=image.width,h=image.height;
      const scale=Math.min(465/(w*.69),210/(h*.69));
      const dw=.69*w*scale,dh=.69*h*scale;
      label(labels[j],x,y,18,team==='Cyan'?'#9dd9e8':'#fdc482');
      g.drawImage(image,w*.31,h*.31,w*.69,h*.69,x+(465-dw)/2,y+9,dw,dh);
    }
  }
  label('First split draw time in Chrome. The delayed reply never replaced the knife. Both clients agreed on ammo and a single completion.',
        28,1194,18,'#c3cfd6',500);
  return c.toDataURL('image/webp',.94).split(',')[1];
}"""


def sheet(browser,rows,file,out,commit):
    images=[]
    for row in rows:
        for action in (['reload','lateBlade'] if row['immediate'] else ['reload']):
            picture=out/(row['label']+'-'+action+'.webp')
            assert digest(picture)==row['images'][picture.name]
            images.append(b64encode(picture.read_bytes()).decode())
    page=browser.new_page()
    data=page.evaluate(SHEET,dict(rows=rows,commit=commit,images=images))
    file.write_bytes(b64decode(data))
    page.close()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    args = parser.parse_args()
    game = args.game.resolve()
    out = args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output directory')
    receipt = json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        h,name = line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==h
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            report = exercise(browser,f'http://127.0.0.1:{server.port}',out,receipt)
            report.update(world=WORLD,chrome=browser.version,commit=receipt['commit'],archiveSha256=receipt['sha256'])
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
