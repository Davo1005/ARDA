"""Check interrupted HUD touches with delayed browser clicks in two Chrome clients."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from carryover_scope import OBSERVE
from deckview_rotate import PAIR, SEAT, WORLD, digest, join, skip, wait
from lastseat_browser import DEFAULT, SETTINGS
from sidestep_motion import Fingers
from tumbler_check import verify_focus
from verify_web_package import environment, local_game, require


WATCH="""()=>{
  const q=qa,rack=document.getElementById('loadout-options');
  const name=el=>el?.dataset?.slot||el?.id||'other';
  q.begin=(suppress=false,change='')=>{
    q.audit={edges:[],slots:[],pulses:0,reloads:0,suppress,change,resetMs:null,
             origin:name(document.activeElement),focusEvents:[],transitions:[]};
  };
  q.begin();
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const m=JSON.parse(raw);
    if(m.type==='equip')q.audit.slots.push(m.slot);
    if(m.type==='pulse')q.audit.pulses++;
    if(m.type==='reload')q.audit.reloads++;
    return send.call(this,raw);
  };
  for(const type of ['touchstart','pointerdown','pointerup','click']){
    addEventListener(type,e=>{
      const target=e.target.closest('#touch-scope,#reload-device,#loadout-toggle,[data-slot]');
      if(!target)return;
      if(!e.isTrusted)throw Error('Native input required');
      const w=q.audit;
      w.edges.push([type,name(target)]);
      if(w.change==='open'&&target.id==='loadout-toggle'){
        if(type==='click')w.resetMs=performance.now()-q.up;
        return;
      }
      if(w.suppress&&type==='touchstart')e.preventDefault();
      if(type==='pointerup')q.up=performance.now();
    },{capture:true,passive:false});
  }
  // Focus a different control after the game's pointerup handler. For
  // Reload also return to the original control before the timer fires.
  addEventListener('pointerup',e=>{
    const w=q.audit;
    if(!w.change)return;
    if(w.change==='navigate'){
      location.reload();
      return;
    }
    if(w.change==='pause'||w.change==='open')return;
    const old=document.activeElement;
    const dest=document.getElementById(w.change==='back'?'team-beacon':w.change);
    dest.focus({preventScroll:true});
    if(document.activeElement===dest)w.resetMs=performance.now()-q.up;
    if(w.change==='back')old.focus({preventScroll:true});
  });
  document.addEventListener('focusin',e=>{
    if(e.isTrusted)q.audit.focusEvents.push(name(e.target));
  });
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'&&e.isTrusted&&q.audit.change==='pause')q.audit.resetMs=performance.now()-q.up;
  },true);
  document.addEventListener('visibilitychange',e=>{
    if(document.hidden && e.isTrusted && q.audit.change==='navigate'){
      sessionStorage.setItem('qa.hud-hide',JSON.stringify({hidden:true,edges:q.audit.edges,
          elapsedMs:performance.now()-q.up,transitions:q.audit.transitions}));
    }
  });
  new MutationObserver(()=>q.audit.transitions.push(document.getElementById('stage').hasAttribute('data-scoped')))
    .observe(document.getElementById('stage'),{attributes:true,attributeFilter:['data-scoped']});
  q.read=()=>({...q.audit,focus:name(document.activeElement),released:!document.getElementById('released').hidden,
      open:!rack.hidden,slot:q.me.activeSlot,held:q.pressed.size,ammo:q.ammo(q.me),
      reloading:q.me.longAmmo.reloading,cross:optic.last.cross.length,
      scoped:document.getElementById('stage').hasAttribute('data-scoped')});
}"""


def exercise(browser,url,out,record,team):
    size=(568,320) if team=='amber' else (320,568)
    errors=[]
    room='TF-'+token_hex(4)
    pages=[join(browser,url,room,name,errors,size) for name in ('Cloud','Copper')]
    actor,peer=pages if team=='cyan' else pages[::-1]
    actor.bring_to_front()
    for p in pages:
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==record['worlds'][WORLD]
    seat=actor.evaluate(SEAT)
    other=peer.evaluate(SEAT)
    assert seat[3]==team
    actor.evaluate(OBSERVE)
    actor.evaluate(WATCH)
    hand=Fingers(actor)
    images={}
    rows=[]

    def snap(tag):
        name=f'{team}-{tag}.png'
        actor.screenshot(path=out/name,mask=[actor.locator('#room-display')],mask_color='#303e49')
        images[name]=digest(out/name)

    def collect(tag):
        actor.wait_for_timeout(250)
        row=actor.evaluate('qa.read()')
        row['tag']=tag
        print(team,tag,row['slot'],row['scoped'],row['reloads'],row['released'],row['focus'],row['resetMs'],flush=True)
        assert not row['held'] and row['slot']==peer.evaluate('qa.peer.activeSlot')
        assert row['ammo']==peer.evaluate('qa.ammo(qa.peer)')
        rows.append(row)
        return row

    def open_rack():
        if not actor.locator('#loadout-options').is_visible():
            actor.evaluate('qa.begin()')
            actor.locator('#loadout-toggle').tap()
            expect(actor.locator('#loadout-options')).to_be_visible()

    def tile(slot):
        control=actor.locator(f'#loadout-options [data-slot="{slot}"]')
        control.scroll_into_view_if_needed()
        box=control.bounding_box()
        x,y=round(box['x']+box['width']/2),round(box['y']+box['height']/2)
        assert actor.evaluate('([x,y])=>document.elementFromPoint(x,y).closest("[data-slot]")?.dataset.slot',[x,y])==str(slot)
        return x,y


    def choose(slot,tag):
        open_rack()
        x,y=tile(slot)
        actor.evaluate('qa.begin(true)')
        actor.touchscreen.tap(x,y)
        wait(actor,f'qa.me.activeSlot==={slot}&&qa.me.weaponReady')
        wait(peer,f'qa.peer.activeSlot==={slot}')
        collect(tag)

    def clear_scope():
        actor.evaluate('qa.begin()')
        if actor.evaluate("document.getElementById('stage').hasAttribute('data-scoped')"):
            hand.tap('touch-scope')
            wait(actor,'!optic.last.cross.length')

    def shot():
        actor.evaluate('qa.begin()')
        count=actor.evaluate('qa.me.pulseSequence')
        hand.tap('use-device')
        wait(actor,f'qa.me.pulseSequence==={count+1}&&qa.me.weaponReady')
        wait(peer,f'qa.peer.pulseSequence==={count+1}')

    open_rack()
    x,y=tile(27)
    actor.evaluate("qa.begin(true,'loadout-toggle')")
    actor.touchscreen.tap(x,y)
    collect('tile-change')
    snap('tile-change')
    choose(26,'tile-fresh')
    choose(27,'awp')
    actor.locator('#reload-device').focus()
    actor.evaluate("qa.begin(true,'team-beacon')")
    hand.tap('touch-scope')
    collect('scope-change')
    snap('scope-change')
    clear_scope()
    actor.evaluate('qa.begin(true)')
    hand.tap('touch-scope')
    collect('scope-fresh')
    snap('scope-fresh')
    clear_scope()
    # Opening the focused rack with Enter during the delay should
    # retain the selected tile instead of resuming the old scope.
    actor.locator('#loadout-toggle').focus()
    actor.evaluate("qa.begin(true,'open')")
    hand.tap('touch-scope')
    actor.keyboard.press('Enter')
    opened=collect('open-rack')
    snap('open-rack')
    actor.evaluate('qa.begin()')
    if opened['open']:
        hand.tap('loadout-toggle')
    clear_scope()
    actor.locator('#arena-view').focus()
    actor.evaluate("qa.begin(true,'pause')")
    hand.tap('touch-scope')
    actor.keyboard.press('Escape')
    collect('pause')
    actor.locator('#resume').tap()
    actor.evaluate('qa.begin(true)')
    hand.tap('touch-scope')
    collect('unpause')
    clear_scope()
    shot()
    actor.locator('#touch-scope').focus()
    actor.evaluate("qa.begin(true,'back')")
    hand.tap('reload-device')
    previous=collect('reload-change')
    snap('reload-change')
    if previous['reloading']:
        wait(actor,'!qa.me.longAmmo.reloading&&qa.me.weaponReady')
        shot()
    actor.evaluate('qa.begin(true)')
    hand.tap('reload-device')
    collect('reload-fresh')
    wait(actor,'!qa.me.longAmmo.reloading&&qa.me.longAmmo.loaded===5')
    assert actor.evaluate(SEAT)==seat and peer.evaluate(SEAT)==other
    actor.evaluate("qa.begin(true,'navigate')")
    with actor.expect_navigation(wait_until='domcontentloaded'):
        hand.tap('touch-scope')
    hidden=actor.evaluate("JSON.parse(sessionStorage.getItem('qa.hud-hide'))")
    print(team,'visibility',hidden,flush=True)
    skip(actor)
    wait(peer,'qa.state.heldCount===1&&qa.state.activeCount===1')
    actor.locator('#reconnect-game').tap()
    wait(actor,PAIR+'&&qa.welcome.returned&&qa.me.weaponReady')
    wait(peer,PAIR)
    returned=actor.evaluate(SEAT)
    assert returned[:-1]==seat[:-1] and returned[-1]!=seat[-1] and peer.evaluate(SEAT)==other
    actor.evaluate(OBSERVE)
    actor.evaluate(WATCH)
    wait(actor,'!!optic.last')
    collect('rejoined')
    actor.evaluate('qa.begin(true)')
    hand.tap('touch-scope')
    collect('rejoined-fresh')
    snap('returned')
    assert not errors
    for p in pages:
        assert p.evaluate(SETTINGS)==DEFAULT
        p.context.close()
    return dict(team=team,viewport=size,images=images,rows=rows,visibility=hidden,sameSeat=True,rotated=True)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',required=True,type=Path)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output folder')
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
            url=f'http://127.0.0.1:{server.port}'
            trials=[exercise(browser,url,out,record,team) for team in ('amber','cyan')]
            report=dict(commit=record['commit'],archiveSha256=record['sha256'],
                        chrome=browser.version,reference=args.reference,
                        world=WORLD,teams=trials,sound=DEFAULT)
    verify_focus(report)
    raw=json.dumps(report,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|TF-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')


if __name__=='__main__':
    main()
