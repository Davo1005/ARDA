"""Verify AWP button chords, sprint exits and live swaps against a moving Harbor peer."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from carryover_scope import OBSERVE
from frontline_load_check import register
from shoulder_room import WATCH, WORLD, digest, focus, move, wait
from verify_web_package import environment, local_game, require


# Record input edges and rendered frames, leaving the real game and wire data intact.
TRACK = """async () => {
  const {ArenaView}=await import('/arena.js');
  const draw=ArenaView.prototype.render;
  qa.events=[];
  qa.invalid=0;
  for(const kind of ['pointerup','pointerdown','mouseup','mousedown']){
    addEventListener(kind,e=>qa.events.push([kind,e.button,e.buttons]),true);
  }
  ArenaView.prototype.render=function(me,players,...args){
    const result=draw.call(this,me,players,...args);
    const other=players.find(p=>p.id===qa.peer?.id);
    if(!args[2]||!other||this.canvas.id!=='arena-view'||!optic.last)return result;
    const {slot,sequence,draws,cross,size:[w,h],renderer,focal,reduced}=optic.last;
    const scoped=document.querySelector('#stage').hasAttribute('data-scoped');
    const mag=scoped?3:1,x=w/2,y=h/2,r=Math.min(w,h)*.47;
    const wanted=scoped?[[x-r,y],[x+r,y],[x,y-r],[x,y+r]]:[];
    if(qa.signature(other)!==qa.source||qa.signature(me)!==qa.signature(qa.me)||
       slot!==me.activeSlot||sequence!==me.pulseSequence||draws!==Number(!scoped)||
       focal!==Math.min(.77*w,1.25*h)*mag||JSON.stringify(cross)!==JSON.stringify(wanted)||
       (scoped&&slot!==27))qa.invalid++;
    const round=n=>Math.round(n*1000)/1000;
    qa.frame={frame:++qa.frames,slot,sequence,draws,mag,focal,renderer,reduced,
      sprint:me.sprinting,peerZ:round(other.z),z:round(me.z),locked:document.pointerLockElement===this.canvas};
    if(qa.capture){
      qa.samples[qa.capture]=qa.frame;
      const copy=document.createElement('canvas');
      copy.width=w;copy.height=h;
      copy.getContext('2d').drawImage(this.canvas,0,0);
      qa.photos[qa.capture]=copy;
      qa.capture=null;
    }
    return result;
  };
}"""


def seat(browser,url,code,alias,errors):
    page=browser.new_page(viewport={'width':1360,'height':850})
    page.set_default_timeout(9000)
    page.on('pageerror',lambda _:errors.append('page'))
    page.on('response',lambda r:errors.append('server') if r.status>=500 else None)
    page.add_init_script('('+WATCH+')(0)')
    register(page,url)
    page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    if page.locator('#arda-intro-skip').is_visible():
        page.locator('#arda-intro-skip').click()
    expect(page.locator('#world')).to_have_value(WORLD)
    page.locator('#player-name').fill(alias)
    page.locator('#room-code').fill(code)
    page.locator('#team-size').select_option('1')
    page.locator('#join').click()
    if alias=='Cloud':
        expect(page.locator('#inspect-waiting')).to_be_visible()
    return page


def sample(actor,name):
    actor.evaluate('name=>{qa.capture=name}',name)
    wait(actor,'!qa.capture')
    row=actor.evaluate('name=>qa.samples[name]',name)
    print(name,row['slot'],row['mag'],row['sequence'],flush=True)
    return row


SHEET = """commit=>{
  const sheet=document.createElement('canvas'),g=sheet.getContext('2d');
  sheet.width=1392;sheet.height=1114;
  g.fillStyle='#101b23';g.fillRect(0,0,sheet.width,sheet.height);
  const text=(title,x,y,px,color)=>{
    g.font='600 '+px+'px "Segoe UI",Arial,sans-serif';g.fillStyle=color;g.fillText(title,x,y);
  };
  text('ARDA    /    HARBOR    •    LIVE 1v1    /    '+commit,26,37,18,'#93d6de');
  text('AWP    /    Scope control during overlapping clicks',26,82,32,'#f0f2f5');
  const rows=[['aim','Hold right to aim'],['released','Release right while firing'],
      ['sprint','Release both and sprint'],['reverse','Fire first, then hold right'],
      ['knife','Switch to knife while aiming'],['rifle','Switch to M4A4']];
  for(const [i,[name,title]] of rows.entries()){
    const x=26+i%2*678,y=125+Math.floor(i/2)*330;
    const src=qa.photos[name],ratio=Math.min(660/src.width,280/src.height);
    const w=src.width*ratio,h=src.height*ratio;
    text(title,x,y,19,'#f0f2f5');
    text(qa.samples[name].mag+'×',x+623,y,21,'#ffc979');
    g.drawImage(src,x+(660-w)/2,y+10+(280-h)/2,w,h);
  }
  qa.photos.comparison=sheet;
}"""


def exercise(browser,url,out,receipt,before,software=False,reduced=False):
    errors=[]
    code='PX-'+token_hex(4)
    actor,peer=[seat(browser,url,code,alias,errors) for alias in ('Cloud','Copper')]
    wait(actor,"qa.me.team==='cyan'&&qa.me.weaponReady")
    wait(peer,"qa.me.team==='amber'&&qa.me.weaponReady")
    focus(actor)
    move(actor,'d','qa.me.x>=-1.52')
    focus(peer)
    # Approach slightly off the reticle to avoid tagging the moving player.
    peer.keyboard.down('Control')
    try:
        move(peer,'a','qa.me.x>=qa.peer.x+.55')
    finally:
        peer.keyboard.up('Control')
    wait(actor,'!qa.peer.crouching')
    actor.emulate_media(reduced_motion='reduce' if reduced else 'no-preference')
    focus(actor)
    actor.locator('#loadout-toggle').click()
    actor.locator('#loadout [data-slot="27"]').click()
    wait(actor,'qa.me.activeSlot===27&&qa.me.weaponReady')
    wait(peer,'qa.peer.activeSlot===27')
    focus(actor)
    actor.evaluate(OBSERVE)
    actor.evaluate(TRACK)
    actor.locator('#arena-view').click()
    wait(actor,'qa.frame?.locked')
    actor.wait_for_timeout(320)
    mouse=actor.mouse
    keys=actor.keyboard
    opened=sample(actor,'open')
    assert opened['renderer']==('software' if software else 'webgl')
    assert opened['reduced']==reduced and actor.evaluate('qa.me.longAmmo.loaded')==5
    mouse.down(button='right')
    wait(actor,'qa.frame.mag===3')
    peer.keyboard.down('w')
    try:
        start=actor.evaluate('qa.peer.z')
        wait(actor,f'qa.frame.peerZ<{start-.25}')
        sample(actor,'aim')
        mouse.down(button='left')
        wait(actor,'qa.frame.sequence===1')
        sample(actor,'shot')
        mouse.up(button='right')
        sample(actor,'released')
        mouse.up(button='left')
        keys.down('Shift')
        keys.down('w')
        wait(actor,'qa.frame.sprint&&qa.frame.z>-6.76')
        sample(actor,'sprint')
    finally:
        keys.up('w')
        keys.up('Shift')
        peer.keyboard.up('w')
    wait(peer,'qa.peer.pulseSequence===1')
    wait(actor,'!qa.frame.sprint&&qa.me.weaponReady')
    sample(actor,'bothUp')
    # Start the second chord from a known unscoped state on both builds.
    mouse.down(button='right')
    mouse.up(button='right')
    wait(actor,'qa.frame.mag===1')
    mouse.down(button='left')
    wait(actor,'qa.frame.sequence===2')
    mouse.down(button='right')
    sample(actor,'reverse')
    mouse.up(button='left')
    sample(actor,'rightOnly')
    mouse.up(button='right')
    wait(actor,'qa.frame.mag===1&&qa.me.weaponReady')
    wait(peer,'qa.peer.pulseSequence===2')
    assert actor.evaluate('qa.me.longAmmo.loaded')==peer.evaluate('qa.peer.longAmmo.loaded')==3
    mouse.down(button='right')
    wait(actor,'qa.frame.mag===3')
    peer.keyboard.down('s')
    try:
        start=actor.evaluate('qa.peer.z')
        wait(actor,f'qa.frame.peerZ>{start+.25}')
        sample(actor,'beforeSwap')
        keys.press('k')
        wait(actor,'qa.frame.slot===35')
        sample(actor,'knife')
        wait(peer,'qa.peer.activeSlot===35')
        keys.press('1')
        wait(actor,'qa.frame.slot===19')
        sample(actor,'rifle')
        wait(peer,'qa.peer.activeSlot===19')
        mouse.up(button='right')
    finally:
        peer.keyboard.up('s')
    sample(actor,'settled')
    frames=actor.evaluate('qa.samples')
    verdict=actor.evaluate('({events:qa.events,frames:qa.frames,invalid:qa.invalid,received:qa.received})')
    assert verdict['invalid']==0 and not errors
    assert actor.evaluate('qa.revision')==peer.evaluate('qa.revision')==receipt['worlds'][WORLD]
    assert frames['sprint']['sprint'] and frames['sprint']['peerZ']<frames['aim']['peerZ']
    assert frames['rifle']['peerZ']>frames['beforeSwap']['peerZ']
    expected={'aim','shot','beforeSwap'}
    expected.update(['released','sprint','bothUp'] if before else ['reverse','rightOnly'])
    assert {k for k,v in frames.items() if v['mag']==3}==expected
    assert all(v['locked'] for v in frames.values())
    assert frames['knife']['slot']==35 and frames['rifle']['slot']==19
    assert actor.evaluate('qa.me.pulseSequence')==peer.evaluate('qa.peer.pulseSequence')==2
    assert [e[1:] for e in verdict['events'] if e[0]=='mouseup']==[
        [0,0],[2,1],[0,0],[2,0],[0,2],[2,0],[2,0]]
    images={}
    actor.evaluate(SHEET,receipt['commit'][:12])
    for key,data in actor.evaluate("""Object.entries(qa.photos).map(
        ([k,v])=>[k,v.toDataURL('image/webp',.94).split(',')[1]])"""):
        f=out/(key+'.webp')
        f.write_bytes(b64decode(data))
        images[f.name]=digest(f)
    return dict(samples=frames,images=images,before=before,ammo=[5,3],**verdict)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--before',action='store_true',help='Expect the original Breech pointer chord faults')
    parser.add_argument('--software',action='store_true',help='Exercise software world rendering')
    parser.add_argument('--reduced',action='store_true',help='Enable reduced motion')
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
                channel='chrome',args=['--mute-audio','--disable-background-networking']+(['--disable-webgl'] if args.software else [])) as browser:
            report = exercise(browser,f'http://127.0.0.1:{server.port}',out,receipt,args.before,args.software,args.reduced)
            report.update(world=WORLD,chrome=browser.version,commit=receipt['commit'],archiveSha256=receipt['sha256'])
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
