"""Rotate real touch clients during a shot, a reload and a weapon selection in one live round."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from frontline_load_check import register
from lastseat_browser import DEFAULT, SETTINGS
from turnback_room import HUD, PAIR, SEAT, WATCH, WORLD, digest, skip, wait
from verify_web_package import environment, local_game, require

PHONES=((320,568),(360,780))

INPUT="""()=>{
  qa.trusted=[];
  qa.pressed=new Set();
  qa.rotation=[];
  qa.welcomes=0;
  qa.touch=matchMedia('(pointer:coarse)').matches;
  addEventListener('pointerdown',e=>qa.pressed.add(e.pointerId),true);
  for(const type of ['pointerup','pointercancel'])
    addEventListener(type,e=>qa.pressed.delete(e.pointerId),true);
  addEventListener('click',e=>{
    const b=e.target.closest('button');
    const id=b?.dataset.slot==='19'?'tile-19':b?.id;
    if(!['use-device','reload-device','loadout-toggle','tile-19'].includes(id))return;
    if(!e.isTrusted)throw Error('untrusted activation');
    qa.trusted.push(id);
    qa.tapAt=performance.now();
  },true);
  screen.orientation.addEventListener('change',()=>{
    qa.rotation.push({type:screen.orientation.type,afterTapMs:Math.round(performance.now()-qa.tapAt),
      reload:!!qa.me?.longAmmo.reloading,rack:!document.querySelector('#loadout-options')?.hidden,
      fired:['Hit','Fired'].includes(document.querySelector('#pulse-status')?.textContent)});
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{if(JSON.parse(e.data).type==='welcome')qa.welcomes++});
    }
  };
}"""

OBSERVE="""()=>{
  const q=s=>document.querySelector(s);
  const box=s=>q(s).getBoundingClientRect();
  const aim=box('#aim'),cx=aim.x+aim.width/2,cy=aim.y+aim.height/2;
  const overlaps=[];
  for(const s of ['#loadout','.scoreboard','.hud-room','#round-start','.player-tag','#pulse-status']){
    const r=box(s);
    if(q(s).checkVisibility()&&r.left<=cx&&r.right>=cx&&r.top<=cy&&r.bottom>=cy)overlaps.push(s);
  }
  const rack=q('#loadout-options');
  const options=rack.getBoundingClientRect();
  const buttons=[...rack.querySelectorAll('[data-slot]')].filter(t=>{
    const r=t.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;
    return t.contains(document.elementFromPoint(x,y));
  });
  const selected=buttons.some(t=>t.getAttribute('aria-pressed')==='true');
  const whole=buttons.filter(t=>{
    const r=t.getBoundingClientRect();
    return r.top>=options.top-1&&r.bottom<=options.bottom+1;
  }).length;
  return {viewport:[innerWidth,innerHeight],screen:[screen.width,screen.height],
    type:screen.orientation.type,landscape:matchMedia('(orientation:landscape)').matches,
    touch:qa.touch,overlaps,pressed:qa.pressed.size,options:!rack.hidden,tiles:buttons.length,whole,selected,
    rackHeight:Math.round(options.height),released:!q('#released').hidden,
    ammo:qa.ammo(qa.me),reload:qa.me.longAmmo.reloading};
}"""


def join(browser,url,room,alias,errors,size):
    page=browser.new_page(viewport={'width':size[0],'height':size[1]},is_mobile=True,has_touch=True)
    page.set_default_timeout(9500)
    page.on('pageerror',lambda _:errors.append('page'))
    page.on('response',lambda r:errors.append('server') if r.status>=500 else None)
    register(page,url)
    page.add_init_script(f'({WATCH})(false);({INPUT})()')
    page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    skip(page)
    expect(page.locator('#world')).to_have_value(WORLD)
    page.locator('#player-name').fill(alias)
    # Once the guest's room lookup completes, the host owns the size
    # and this field disappears. Pick the size before entering the code.
    page.locator('#team-size').select_option('1')
    page.locator('#room-code').fill(room)
    page.locator('#join').tap()
    if alias=='Cloud':
        expect(page.locator('#inspect-waiting')).to_be_visible()
    return page


def rotate(page,size):
    page.set_viewport_size({'width':size[0],'height':size[1]})
    page.wait_for_function('([w,h])=>innerWidth===w&&innerHeight===h',arg=list(size))
    page.evaluate('()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok())))')


def exercise_turn(actor,peer,start,out):
    actor.bring_to_front()
    wait(actor,PAIR+'&&qa.me.weaponReady')
    other=start[::-1]
    if actor.viewport_size['width']!=start[0]:
        rotate(actor,start)
    seat=actor.evaluate(SEAT)
    opponent=peer.evaluate(SEAT)
    team=seat[3]
    label=f'{team}-{start[0]}'
    pictures={}
    scroll=[]
    steps={}
    before=actor.evaluate('qa.ammo(qa.me)')
    seq=before[2]+1
    offset=peer.evaluate('qa.cues.length')
    at=actor.evaluate('qa.trusted.length')
    events=actor.evaluate('qa.rotation.length')

    def capture(key):
        state=dict(**actor.evaluate(HUD),**actor.evaluate(OBSERVE))
        steps[key]=state
        assert state['touch'] and state['pressed']==0 and not state['released']
        expected=other if key in ('shot','rack','closed') else start
        assert state['screen']==state['viewport']==list(expected)
        assert state['landscape']==(expected[0]>expected[1])
        assert state['type'].startswith('landscape' if state['landscape'] else 'portrait')
        if key in ('shot','reload','rack','closed'):
            image=out/(label+'-'+key+'.png')
            actor.screenshot(path=image,mask=[actor.locator('#room-display')],mask_color='#303e49')
            pictures[image.name]=digest(image)
        if state['outside'] or state['blocked'] or (state['options'] and not state['tiles']):
            print(label,key,state['outside'],state['blocked'],'tiles',state['tiles'],flush=True)
        return state

    def tap(id):
        selector='#'+id
        point=actor.evaluate("""s=>{
          const e=document.querySelector(s),r=e.getBoundingClientRect();
          const x=r.x+r.width/2,y=r.y+r.height/2;
          return e.contains(document.elementFromPoint(x,y))?[x,y]:null;
        }""",selector)
        if point:
            actor.touchscreen.tap(*point)
        else:
            scroll.append(id)
            actor.locator(selector).tap(timeout=2400)

    capture('start')
    tap('use-device')
    # Let the server accept the shot before turning, while the HUD still
    # shows recoil. Input and all network messages follow the normal path.
    wait(actor,f"""qa.me.pulseSequence==={seq}&&
        ['Fired','Hit'].includes(document.querySelector('#pulse-status').textContent)""")
    rotate(actor,other)
    wait(actor,f'qa.me.pulseSequence==={seq}&&qa.me.longAmmo.loaded===11')
    wait(peer,f'qa.peer.pulseSequence==={seq}&&qa.peer.longAmmo.loaded===11')
    capture('shot')
    tap('reload-device')
    wait(actor,'qa.me.longAmmo.reloading')
    rotate(actor,start)
    wait(peer,'qa.peer.longAmmo.reloading')
    assert capture('reload')['reload']
    wait(actor,'qa.me.longAmmo.loaded===12&&!qa.me.longAmmo.reloading')
    wait(peer,'qa.peer.longAmmo.loaded===12&&!qa.peer.longAmmo.reloading')
    tap('loadout-toggle')
    expect(actor.locator('#loadout-options')).to_be_visible()
    capture('open')
    rotate(actor,other)
    assert capture('rack')['options']
    tap('loadout-toggle')
    expect(actor.locator('#loadout-options')).to_be_hidden()
    capture('closed')
    # Opening again brings the selected M4A4 into view if there is enough
    # space. Use its actual screen coordinate, with no automatic scrolling.
    tap('loadout-toggle')
    expect(actor.locator('#loadout-options')).to_be_visible()
    visible=actor.evaluate(OBSERVE)['selected']
    if visible:
        slot=actor.locator('#loadout-options [data-slot="19"]').bounding_box()
        actor.touchscreen.tap(slot['x']+slot['width']/2,slot['y']+slot['height']/2)
    else:
        tap('loadout-toggle')
    expect(actor.locator('#loadout-options')).to_be_hidden()
    actor.wait_for_timeout(150)
    final=[12,before[1]-1,seq]
    assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')==final
    assert peer.evaluate('i=>qa.cues.slice(i)',offset)==['pulse','long-reload-complete']
    assert actor.evaluate(SEAT)==seat and peer.evaluate(SEAT)==opponent
    assert actor.evaluate('qa.welcomes===1&&!qa.pressed.size&&!qa.me.longAmmo.reloading')
    assert actor.evaluate(SETTINGS)==DEFAULT
    trusted=actor.evaluate('i=>qa.trusted.slice(i)',at)
    assert trusted==['use-device','reload-device','loadout-toggle','loadout-toggle',
                     'loadout-toggle','tile-19' if visible else 'loadout-toggle']
    turns=actor.evaluate('i=>qa.rotation.slice(i)',events)
    assert len(turns)==3 and turns[0]['fired'] and turns[1]['reload'] and turns[2]['rack']
    print(label,'turns',len(turns),'scroll',scroll,'ammo',final,'selected',visible,flush=True)
    return dict(label=label,team=team,steps=steps,before=before,after=final,
                turns=turns,trusted=trusted,selectedTap=visible,scrollFallback=scroll,images=pictures)


def run(browser,url,out,receipt):
    errors=[]
    rows=[]
    for size in PHONES:
        room='DV-'+token_hex(4)
        a,b=[join(browser,url,room,alias,errors,size) for alias in ('Cloud','Copper')]
        for page in (a,b):
            wait(page,PAIR)
            assert page.evaluate('qa.first.revision')==receipt['worlds'][WORLD]
        for actor,peer in [(a,b),(b,a)]:
            for start in (size,size[::-1]):
                rows.append(exercise_turn(actor,peer,start,out))
                assert not errors
        a.close()
        b.close()
    assert len(rows)==8 and len({r['label'] for r in rows})==8
    steps=[s for r in rows for s in r['steps'].values()]
    return dict(rows=rows,world=WORLD,liveRooms=2,sameSeatRoundAndMatch=True,
                acceptedShots=8,reloads=8,sound=DEFAULT,orientationChanges=sum(len(r['turns']) for r in rows),
                selectedTaps=sum(r['selectedTap'] for r in rows),
                clipped=sum(bool(s['outside'] or s['blocked']) for s in steps),
                noVisibleTile=sum(s['options'] and not s['tiles'] for s in steps),
                obscuredSight=sum(not s['options'] and bool(s['overlaps']) for s in steps),
                scrollFallbacks=sum(len(r['scrollFallback']) for r in rows))


SHEET="""async ({old,current,images})=>{
  const c=document.createElement('canvas'),g=c.getContext('2d');
  c.width=1600;c.height=1400;
  g.fillStyle='#0c1820';g.fillRect(0,0,c.width,c.height);
  const label=(x,y,value,size,tint='#f2f3ee')=>{
    g.font='600 '+size+'px "Segoe UI",Arial,sans-serif';
    g.fillStyle=tint;g.fillText(value,x,y);
  };
  const aqua='#9bd7e5',amber='#efc892';
  label(25,35,'ARDA    /    HARBOR    /    1v1     •     '+old.commit+'    →    '+current.commit,18,aqua);
  label(25,85,'Turning the phone during a live round',39);
  label(25,128,'Before   /   Open loadout   ·   568 × 320',20,aqua);
  label(615,128,'After   /   Open loadout   ·   568 × 320',20,aqua);
  label(1210,174,'Landscape weapon list',23);
  label(1210,211,old.height+' px    →    '+current.height+' px high',21,aqua);
  label(1210,244,old.buttons+'    →    '+current.buttons+' full buttons in view',19);
  label(1210,318,'Both teams in two rooms',23);
  label(1210,355,'24 turns without reconnecting',19,aqua);
  label(1210,390,'8 shots and 8 completed reloads',19);
  label(1210,426,'Clipped views    '+old.clip+'    →    '+current.clip+' of 48',19);
  label(25,519,'Before   /   Reload   ·   360 × 780',19,amber);
  label(403,519,'After   /   Reload   ·   360 × 780',19,amber);
  label(792,519,'Before   /   Returning to landscape   ·   780 × 360',19,amber);
  label(792,939,'After   /   Returning to landscape   ·   780 × 360',19,amber);
  for(const {x,y,data} of images){
    const img=new Image();
    img.src='data:image/png;base64,'+data;await img.decode();
    g.drawImage(img,x,y);
  }
  label(25,1366,'Chrome touch emulation with two live players. Room codes are masked. Each rotation happened during firing, a reload or weapon selection.',18,'#bed0d9');
  return c.toDataURL('image/webp',.95).split(',')[1];
}"""


def compare(browser,report,out,before):
    baseline=json.loads((before/'summary.json').read_bytes())
    assert baseline['world']==report['world'] and len(baseline['rows'])==len(report['rows'])==8
    payload={'images':[]}
    for key,source,folder in [('old',baseline,before),('current',report,out)]:
        rows={r['label']:r for r in source['rows']}
        rack=rows['cyan-320']['steps']['rack']
        curr=key=='current'
        payload[key]=dict(commit=source['commit'][:12],height=rack['rackHeight'],
                          buttons=rack['whole'],clip=source['clipped'])
        for ref,stage,x,y in [('cyan-320','rack',615 if curr else 25,143),
                              ('amber-360','reload',403 if curr else 25,534),
                              ('amber-780','reload',792,954 if curr else 534)]:
            name=f'{ref}-{stage}.png'
            path=folder/name
            assert digest(path)==rows[ref]['images'][name]
            payload['images'].append(dict(x=x,y=y,data=b64encode(path.read_bytes()).decode()))
    page=browser.new_page()
    data=page.evaluate(SHEET,payload)
    page.close()
    file=out/'comparison.webp'
    file.write_bytes(b64decode(data))
    report.update(beforeCommit=baseline['commit'],comparison=digest(file))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--fit',action='store_true',help='Require visible controls without scrolling')
    parser.add_argument('--before',type=Path,help='Baseline for the masked viewport sheet')
    args = parser.parse_args()
    game = args.game.resolve()
    out = args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output directory')
    require(not args.before or args.before.resolve()!=out,'Keep previous captures separate')
    receipt = json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        h,name = line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==h
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            report = run(browser,f'http://127.0.0.1:{server.port}',out,receipt)
            report.update(world=WORLD,chrome=browser.version,commit=receipt['commit'],archiveSha256=receipt['sha256'])
            if args.before:
                compare(browser,report,out,args.before.resolve())
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    if args.fit:
        assert not any(report[key] for key in ('clipped','noVisibleTile','obscuredSight','scrollFallbacks'))
        assert report['selectedTaps']==8
        assert all(s['whole'] and s['selected'] for r in report['rows']
                   for s in r['steps'].values() if s['options'])


if __name__=="__main__":
    main()
