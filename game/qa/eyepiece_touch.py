"""Exercise AWP aiming, rotation and firing by touch on a private Harbor server."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
import json
import math
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from carryover_scope import OBSERVE
from deckview_rotate import PAIR, SEAT, WORLD, digest, join, rotate, wait
from lastseat_browser import DEFAULT, SETTINGS
from verify_web_package import environment, local_game, require

PORTRAIT=(320,568)
LANDSCAPE=PORTRAIT[::-1]

# OBSERVE reads real camera projection and canvas paths. These listeners only
# count native input, never send game commands or change the camera.
INPUT="""()=>{
  qa.actions=[];qa.scopeTaps=[];qa.scopeEquips=[];qa.blur=0;
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const command=JSON.parse(raw);
    if(command.type==='equip')qa.scopeEquips.push(command.slot);
    return send.call(this,raw);
  };
  addEventListener('pointerup',e=>{
    const b=e.target.closest('button');
    const id=b?.dataset.slot||b?.id;
    if(!id || e.pointerType!=='touch')return;
    if(!e.isTrusted)throw Error('untrusted touch');
    qa.scopeTaps.push(id);
  },true);
  qa.drags=[];
  const target=document.querySelector('#arena-view');
  let start;
  target.addEventListener('pointerdown',e=>{
    if(e.isTrusted&&e.pointerType==='touch')start=e.clientX;
  });
  target.addEventListener('pointerup',e=>{
    if(e.isTrusted&&e.pointerType==='touch')qa.drags.push(Math.round(e.clientX-start));
  });
  document.querySelector('#arena-view').addEventListener('blur',e=>{
    if(e.isTrusted)qa.blur++;
  });
  addEventListener('click',e=>{
    const b=e.target.closest('button');
    const id=b?.dataset.slot||b?.id;
    if(['touch-scope','use-device','reload-device','loadout-toggle','leave','resume','19','27'].includes(id)){
      if(!e.isTrusted)throw Error('untrusted action');
      qa.actions.push(id);
    }
  },true);
}"""

READ="""()=>{
  const get=s=>document.querySelector(s);
  const e=get('#touch-scope'),enabled=!!e?.checkVisibility();
  const stage=get('#stage').hasAttribute('data-scoped');
  const {draws,slot,sequence,size:[w,h],focal,cross,renderer}=optic.last;
  const x=w/2,y=h/2,r=Math.min(w,h)*.47;
  const expected=stage?[[x-r,y],[x+r,y],[x,y-r],[x,y+r]]:[];
  const mag=stage?3:1;
  const fit={},blocked=[],outside=[],cover=[];
  const badge=get('.player-tag'),status=get('#pulse-status');
  const tag=badge.getBoundingClientRect(),hint=status.getBoundingClientRect();
  const overlap=badge.checkVisibility()&&status.checkVisibility()&&
    Math.min(tag.bottom,hint.bottom)>Math.max(tag.top,hint.top)
    ?Math.max(0,Math.min(tag.right,hint.right)-Math.max(tag.left,hint.left)):0;
  const arena=get('#arena-view').getBoundingClientRect();
  const cx=arena.x+arena.width/2,cy=arena.y+arena.height/2;
  for(const id of ['arena-view','pulse-status','touch-scope','use-device','reload-device',
                    'loadout-toggle','leave','team-beacon']){
    const el=get('#'+id);
    if(!el?.checkVisibility())continue;
    const b=el.getBoundingClientRect();
    fit[id]=[b.left,b.top,b.width,b.height].map(Math.round);
    if(!b.width||!b.height||b.left<-.5||b.top<-.5||b.bottom>innerHeight+.5||b.right>innerWidth+.5)
      outside.push(id);
    if(el.tagName==='BUTTON'&&!el.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)))
      blocked.push(id);
  }
  for(const id of ['.scoreboard','#loadout','#pulse-status','.player-tag','.hud-room','#round-start']){
    const el=get(id),b=el.getBoundingClientRect();
    if(el.checkVisibility()&&b.left<cx&&b.right>cx&&b.top<cy&&b.bottom>cy)cover.push(id);
  }
  return {slot,sequence,draws,renderer,stage,enabled,pressed:e?.getAttribute('aria-pressed')??null,
          button:enabled?e.textContent.trim():null,tag:get('#pulse-status').textContent,
          hint:get('#control-hint').textContent,mag,focal,cross,size:[w,h],viewport:[innerWidth,innerHeight],
          projection:focal===Math.min(.77*w,1.25*h)*mag,
          reticle:JSON.stringify(cross)===JSON.stringify(expected),
          fit,blocked,outside,cover,overlap:+overlap.toFixed(2),
          tagVisible:badge.checkVisibility(),scroll:scrollY,ammo:qa.ammo(qa.me)};
}"""


def angular(value):
    return math.remainder(value,math.tau)


def swipe(page,peer,session,scoped,replication):
    # Confirm the same real input traversed the canvas, renderer and server.
    # Two opposing sweeps return the user to the original heading.
    canvas=page.locator('#arena-view')
    box=canvas.bounding_box()
    cx=round(box['x']+box['width']/2)
    cy=round(box['y']+box['height']/2)
    assert page.evaluate("""([x,y])=>[-42,0,42].every(dx=>
        document.elementFromPoint(x+dx,y)?.id==='arena-view')""",[cx,cy])
    # A busy renderer can deliver the first snapshot before the first frame.
    page.wait_for_function('Number.isFinite(optic.last?.yaw)')
    start=page.evaluate('optic.last.yaw')
    seen=peer.evaluate('qa.peer.yaw')
    scroll=page.evaluate('scrollY')
    deltas=[]
    for sign in (1,-1):
        before=page.evaluate('optic.last.yaw')
        count=page.evaluate('qa.drags.length')
        for i in range(7):
            point=dict(id=1,x=cx+sign*(14*i-42),y=cy)
            session.send('Input.dispatchTouchEvent',dict(
                type='touchStart' if not i else 'touchMove',touchPoints=[point]))
        session.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
        page.wait_for_function('n=>qa.drags.length>n',arg=count,timeout=1800)
        page.wait_for_timeout(125)
        dx=page.evaluate('qa.drags.at(-1)')
        yaw=page.evaluate('optic.last.yaw')
        peer.wait_for_function("""angle=>{
            const d=qa.peer.yaw-angle;
            return Math.abs(Math.atan2(Math.sin(d),Math.cos(d)))<.002;
        }""",arg=yaw,timeout=1800)
        remote=peer.evaluate('qa.peer.yaw')
        change=angular(yaw-before)
        print('swipe',scoped,dx,round(change,5),round(angular(remote-yaw),5),flush=True)
        assert dx==84*sign and change*sign>0
        assert abs(angular(remote-yaw))<.002
        replication.append(round(abs(angular(remote-yaw)),6))
        assert page.evaluate('scrollY')==scroll
        assert bool(page.locator('#stage[data-scoped]').count())==scoped
        deltas.append(round(change,6))
    assert abs(angular(yaw-start))<.002 and abs(angular(remote-seen))<.002
    return deltas


def exercise(browser,url,out,record,reference,side):
    errors=[]
    room='EP-'+token_hex(4)
    start=(PORTRAIT,LANDSCAPE)[side]
    pages=[join(browser,url,room,name,errors,start) for name in ('Cloud','Copper')]
    actor,peer=pages[side],pages[1-side]
    actor.bring_to_front()
    for p in pages:
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==record['worlds'][WORLD]
    actor.evaluate(OBSERVE)
    actor.evaluate(INPUT)
    seat=actor.evaluate(SEAT)
    observer=peer.evaluate(SEAT)
    team=seat[3]
    prefix=team+'-'
    photos={}
    steps={}
    origin=actor.evaluate('qa.me.pulseSequence')
    cues=peer.evaluate('qa.cues.length')
    drags={}
    errors_rad=[]
    session=actor.context.new_cdp_session(actor)

    def tap(id):
        pt=actor.evaluate("""id=>{
          const e=document.getElementById(id),r=e.getBoundingClientRect();
          const x=r.left+r.width/2,y=r.top+r.height/2;
          return e.contains(document.elementFromPoint(x,y))?[x,y]:null;
        }""",id)
        assert pt,(team,id,'blocked tap')
        was_scoped=actor.locator('#stage[data-scoped]').count()>0
        actor.touchscreen.tap(*pt)
        if id=='touch-scope':
            # The game waits 80 ms when a swipe suppresses Chrome’s click.
            actor.wait_for_function("old=>document.querySelector('#stage').hasAttribute('data-scoped')!==old",
                                    arg=was_scoped,timeout=600)

    def equipped(slot):
        tap('loadout-toggle')
        expect(actor.locator('#loadout-options')).to_be_visible()
        actor.wait_for_timeout(100)
        actor.locator(f'#loadout-options [data-slot="{slot}"]').tap()
        wait(actor,f'qa.me.activeSlot==={slot}&&qa.me.weaponReady')
        wait(peer,f'qa.peer.activeSlot==={slot}')
        expect(actor.locator('#loadout-options')).to_be_hidden()
        actor.wait_for_timeout(210)

    def sample(name,scoped,shot=False):
        actor.evaluate('()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok())))')
        state=actor.evaluate(READ)
        steps[name]=state
        if shot:
            img=out/(prefix+name+'.png')
            actor.screenshot(path=img,mask=[actor.locator('#room-display')],mask_color='#303e49')
            photos[img.name]=digest(img)
        print(team,name,state['tag'],state['mag'],'x',state['pressed'],state['outside'],
              state['blocked'],state['cover'],state['overlap'],state['ammo'],flush=True)
        assert state['stage']==scoped and state['projection'] and state['reticle']
        assert state['draws']==int(not scoped)
        shown=not reference and state['slot']==27
        assert state['enabled']==shown
        if shown:
            assert state['pressed']==str(scoped).lower()
            assert 'right mouse' not in state['tag'].lower()
        if not reference:
            assert not state['outside'] and not state['blocked'] and not state['cover']
            assert not state['overlap']
        return state

    def turn():
        dest=LANDSCAPE if actor.viewport_size['width']==PORTRAIT[0] else PORTRAIT
        rotate(actor,dest)
        return str(dest[0])

    sample('rifle',False)
    if not reference:
        drags['rifle']=swipe(actor,peer,session,False,errors_rad)
    equipped(27)
    initial=actor.evaluate('qa.ammo(qa.me)')
    assert initial==peer.evaluate('qa.ammo(qa.peer)') and initial[2]==origin
    width=str(start[0])
    sample('ready-'+width,False,True)
    if not reference:
        drags['normal']=swipe(actor,peer,session,False,errors_rad)
        tap('touch-scope')
        sample('lens-'+width,True,True)
        drags['scope']=swipe(actor,peer,session,True,errors_rad)
        for i in (0,1):
            assert abs(drags['rifle'][i]-drags['normal'][i])<.002
            assert abs(drags['scope'][i]*3-drags['normal'][i])<.002
    width=turn()
    if not reference:
        sample('lens-'+width,True,True)
        tap('touch-scope')
    sample('ready-'+width,False,True)
    if not reference:
        tap('touch-scope')
        sample('again',True)
        prior=actor.evaluate('qa.blur')
        actor.keyboard.press('Tab')
        wait(actor,'!document.querySelector("#stage").hasAttribute("data-scoped")')
        assert actor.evaluate('qa.blur')>prior
        expect(actor.locator('#released')).to_be_visible()
        tap('resume')
        sample('resume',False)
        tap('touch-scope')
        sample('before-switch',True)
    equipped(19)
    sample('switched',False)
    equipped(27)
    sample('returned',False)
    assert actor.evaluate('qa.ammo(qa.me)')==initial and peer.evaluate('qa.cues.length')==cues
    if not reference:
        tap('touch-scope')
        sample('aim',True)
    tap('use-device')
    wait(actor,f'qa.me.pulseSequence==={origin+1}')
    wait(peer,f'qa.peer.pulseSequence==={origin+1}')
    spent=[initial[0]-1,initial[1],origin+1]
    assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')==spent
    shot_scope=actor.locator('#stage[data-scoped]').count()==1
    sample('fired',not reference,True)
    wait(actor,'qa.me.weaponReady')
    tap('reload-device')
    wait(actor,'qa.me.longAmmo.reloading')
    wait(peer,'qa.peer.longAmmo.reloading')
    sample('reloading',not reference)
    wait(actor,'!qa.me.longAmmo.reloading')
    wait(peer,'!qa.peer.longAmmo.reloading')
    actor.wait_for_timeout(180)
    final=[initial[0],initial[1]-1,origin+1]
    assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')==final
    assert peer.evaluate('n=>qa.cues.slice(n)',cues)==['pulse','long-reload-complete']
    assert actor.evaluate(SEAT)==seat and peer.evaluate(SEAT)==observer
    assert actor.evaluate(SETTINGS)==peer.evaluate(SETTINGS)==DEFAULT
    sample('before-leave',not reference)
    tap('leave')
    expect(actor.locator('#match')).to_be_hidden()
    assert not actor.locator('#stage[data-scoped]').count() and not actor.locator('#touch-scope').is_visible()
    actions=actor.evaluate('qa.actions')
    taps=actor.evaluate('qa.scopeTaps')
    equips=actor.evaluate('qa.scopeEquips')
    assert equips==[27,19,27]
    assert taps.count('use-device')==taps.count('reload-device')==taps.count('leave')==1
    assert taps.count('touch-scope')==(0 if reference else 5)
    assert taps.count('loadout-toggle')==3 and taps.count('27')==2 and taps.count('19')==1
    # A compatibility click is optional for touch controls. Each real tap
    # must have exactly one observed effect above and at most one click.
    assert actions.count('leave')==1
    assert all(actions.count(key)<=taps.count(key) for key in actions)
    assert actor.evaluate('qa.welcomes===1&&!qa.pressed.size') and not errors
    for p in pages:
        p.context.close()
    return dict(team=team,steps=steps,images=photos,actions=actions,taps=taps,equips=equips,ammo=[initial,spent,final],
                scopedAfterFire=shot_scope,swipes=drags,peerErrorRad=errors_rad,
                observerCues=['pulse','long-reload-complete'],sameSeat=True,sameRound=True,leftUnscoped=True)


SHEET="""async ({old,current,images,angles,overlap})=>{
  const c=document.createElement('canvas'),g=c.getContext('2d');
  c.width=1790;c.height=1146;
  g.fillStyle='#0c1820';g.fillRect(0,0,c.width,c.height);
  const label=(x,y,value,size,tint='#f5f5eb')=>{
    g.font='600 '+size+'px "Segoe UI",Arial,sans-serif';
    g.fillStyle=tint;g.fillText(value,x,y);
  };
  const cyan='#9fdde8',amber='#ffcb8f';
  label(24,33,'ARDA    /    HARBOR   1v1     •     '+old+'    →    '+current,18,cyan);
  label(24,79,'Aiming the AWP by touch',38);
  for(const [i,heading] of ['Before    /    Mouse hint','After    /    Touch controls','After    /    3× scope'].entries()){
    label(24+341*i,122,heading,20,cyan);
    label(24+587*i,751,heading,20,amber);
  }
  label(1085,192,'Equal 84 px swipes',29);
  label(1085,245,'View',18,cyan);
  label(1330,245,'1× yaw',18,cyan);label(1537,245,'3× yaw',18,cyan);
  for(const [i,name] of ['320 × 568','568 × 320'].entries()){
    const y=285+i*44;
    label(1085,y,name,21);
    label(1330,y,angles[i][0].toFixed(5)+' rad',21);
    label(1537,y,angles[i][1].toFixed(5)+' rad',21);
  }
  label(1085,412,'Portrait hint overlap',27);
  label(1085,457,'Cyan     '+overlap[0]+' px    →    0 px',21,cyan);
  label(1085,493,'Amber   '+overlap[1]+' px    →    0 px',21,amber);
  label(1085,570,'Two live matches',27);
  label(1085,611,'The lens stayed open through rotation, firing and reload.',19);
  label(1085,646,'Each opponent saw one shot and one completed reload.',19);
  for(const {x,y,image} of images){
    const img=new Image();
    img.src='data:image/png;base64,'+image;await img.decode();
    g.drawImage(img,x,y);
  }
  label(24,1124,'Chrome touch emulation. Room codes are masked. The top row shows Cyan in portrait and the bottom row shows Amber in landscape.',18,'#becfd8');
  return c.toDataURL('image/webp',.95).split(',')[1];
}"""


def compare(browser,baseline,out,report):
    old=json.loads((baseline/'summary.json').read_bytes())
    assert old['reference'] and old['world']==report['world'] and not report['reference']
    images=[]
    angles=[]
    overlap=[]
    for i,(team,width) in enumerate([('cyan',320),('amber',568)]):
        before=next(r for r in old['rows'] if r['team']==team)
        after=next(r for r in report['rows'] if r['team']==team)
        assert before['ammo']==after['ammo']
        overlap.append(before['steps']['ready-320']['overlap'])
        angles.append([abs(after['swipes'][v][0]) for v in ('normal','scope')])
        for j,(src,row,mode) in enumerate([(baseline,before,'ready'),(out,after,'ready'),(out,after,'lens')]):
            file=src/f'{team}-{mode}-{width}.png'
            assert digest(file)==row['images'][file.name]
            images.append(dict(image=b64encode(file.read_bytes()).decode(),
                               x=24+(587 if i else 341)*j,y=766 if i else 137))
    page=browser.new_page()
    body=page.evaluate(SHEET,dict(old=old['commit'][:12],current=report['commit'][:12],
                                  images=images,angles=angles,overlap=overlap))
    page.close()
    file=out/'comparison.webp'
    file.write_bytes(b64decode(body))
    report.update(beforeCommit=old['commit'],comparison=digest(file))


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--reference',action='store_true')
    parser.add_argument('--before',type=Path)
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output folder')
    require(not args.before or args.before.resolve()!=out,'Keep baseline separate')
    record=json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==record['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==record['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        expected,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==expected
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            rows=[exercise(browser,f'http://127.0.0.1:{server.port}',out,record,args.reference,i) for i in (0,1)]
            assert {row['team'] for row in rows}=={'cyan','amber'}
            data=dict(commit=record['commit'],archiveSha256=record['sha256'],chrome=browser.version,
                      rows=rows,reference=args.reference,world=WORLD,sound=DEFAULT)
            if args.before:
                compare(browser,args.before.resolve(),out,data)
    (out/'summary.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
