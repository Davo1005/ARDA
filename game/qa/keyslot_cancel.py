"""Cancel rack gestures and interrupted AWP taps on real Chrome touch clients."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from keyslot_check import verify_cancel
from playwright.sync_api import expect, sync_playwright

from carryover_scope import OBSERVE
from deckview_rotate import PAIR, SEAT, WORLD, digest, join, rotate, wait
from lastseat_browser import DEFAULT, SETTINGS
from sidestep_motion import Fingers
from verify_web_package import environment, local_game, require


WATCH="""()=>{
  const q=qa,rack=document.getElementById('loadout-options');
  const canvas=document.getElementById('arena-view');
  q.begin=(suppress=false,reset=false)=>{
    q.audit={edges:[],travelPx:0,scrollBefore:rack.scrollTop,slots:[],pulses:0,suppress,reset,resetMs:null,transitions:[]};
  };
  q.begin();
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const m=JSON.parse(raw);
    if(m.type==='equip')q.audit.slots.push(m.slot);
    if(m.type==='pulse')q.audit.pulses++;
    return send.call(this,raw);
  };
  const origins=new Map();
  for(const type of ['touchstart','pointerdown','pointermove','pointerup','pointercancel','click']){
    addEventListener(type,e=>{
      const target=e.target.closest('#touch-scope,#loadout-toggle,[data-slot]');
      if(!target)return;
      if(!e.isTrusted)throw Error('Native input required');
      const w=q.audit;
      if(type==='pointerdown')origins.set(e.pointerId,[e.clientX,e.clientY]);
      if(type==='pointermove'||type==='pointerup'){
        const start=origins.get(e.pointerId);
        if(start)w.travelPx=Math.max(w.travelPx,Math.round(Math.hypot(e.clientX-start[0],e.clientY-start[1])));
      }
      if(type==='pointerup'||type==='pointercancel')origins.delete(e.pointerId);
      if(type!=='pointermove')w.edges.push([type,target.dataset.slot||target.id,e.isPrimary??null]);
      if(w.suppress&&type==='touchstart')e.preventDefault();
    },{capture:true,passive:false});
  }
  // The actual pointerup listener runs first. Native focus loss then
  // tells the game to clear its controls before the tap timer expires.
  addEventListener('pointerup',e=>{
    const w=q.audit;
    if(!w.reset||e.target.id!=='touch-scope')return;
    if(document.activeElement!==canvas)throw Error('Arena must own focus');
    const start=performance.now();
    canvas.blur();
    if(document.activeElement!==canvas)w.resetMs=performance.now()-start;
  });
  new MutationObserver(()=>q.audit.transitions.push(document.getElementById('stage').hasAttribute('data-scoped')))
    .observe(document.getElementById('stage'),{attributes:true,attributeFilter:['data-scoped']});
  q.read=()=>({...q.audit,viewport:[innerWidth,innerHeight],top:rack.scrollTop,open:!rack.hidden,slot:q.me.activeSlot,
      held:q.pressed.size,fire:q.me.pulseSequence,cross:optic.last.cross.length,
      scoped:document.getElementById('stage').hasAttribute('data-scoped')});
}"""


def exercise(browser,url,out,record,team):
    size=(568,320) if team=='amber' else (320,568)
    errors=[]
    room='DC-'+token_hex(4)
    pages=[join(browser,url,room,name,errors,size) for name in ('Cloud','Copper')]
    actor,peer=pages if team=='cyan' else pages[::-1]
    actor.bring_to_front()
    if size[0]<size[1]:
        rotate(actor,(568,320))
    for p in pages:
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==record['worlds'][WORLD]
    seat=actor.evaluate(SEAT)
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
        print(team,tag,row['slots'],row['scoped'],row['scrollBefore'],row['top'],row['travelPx'],flush=True)
        assert not row['held'] and row['slot']==peer.evaluate('qa.peer.activeSlot')
        assert not row['fire'] and not peer.evaluate('qa.peer.pulseSequence')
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

    # The landscape list needs scrolling at 568 x 320. Each real vertical
    # swipe starts on a tile, so the browser takes over via pointercancel.
    open_rack()
    for lap,direction in enumerate((-1,1,-1,1)):
        x,y=tile(27)
        actor.evaluate('qa.begin()')
        hand.event('Start',1,x,y)
        for distance in (8,16,28,41,52):
            hand.event('Move',1,x,y+direction*distance)
        actor.wait_for_timeout(100)
        hand.event('End')
        row=collect('scroll-'+str(lap))
        assert row['open'] and row['slot']==19 and row['scrollBefore']!=row['top']
    if size[0]<size[1]:
        rotate(actor,size)
        open_rack()
    x,y=tile(27)
    snap('first')
    actor.evaluate('qa.begin()')
    hand.event('Start',1,x,y)
    hand.event('Cancel')
    collect('cancel')

    # Abort a compatibility click and drag inside the same tile. The
    # second-finger case must reject the drag even without browser scrolling.
    for secondary in (False,True):
        actor.evaluate('qa.begin(true)')
        if secondary:
            hand.event('Start',1,x-62,y)
        hand.event('Start',2,x,y)
        for dx in (9,18):
            hand.event('Move',2,x+dx,y)
        hand.event('End',2,x+17,y)
        if secondary:
            hand.event('Cancel')
        collect('secondary' if secondary else 'primary')
    snap('drag')

    for slot in (26,27):
        open_rack()
        tile(slot)
        actor.evaluate('qa.begin()')
        actor.locator(f'#loadout-options [data-slot="{slot}"]').tap()
        wait(actor,f'qa.me.activeSlot==={slot}&&qa.me.weaponReady')
        wait(peer,f'qa.peer.activeSlot==={slot}')
        collect('choose-'+str(slot))
    actor.evaluate('qa.begin(true,true)')
    hand.tap('touch-scope')
    collect('interrupt')
    snap('interrupt')
    actor.evaluate('qa.begin(true)')
    hand.tap('touch-scope')
    collect('fresh')
    snap('fresh')
    for lap in range(2):
        actor.evaluate('qa.begin()')
        hand.tap('touch-scope')
        collect('normal-'+str(lap))
    assert actor.evaluate(SEAT)==seat and not errors
    for p in pages:
        assert p.evaluate(SETTINGS)==DEFAULT
        p.context.close()
    return dict(team=team,viewport=size,images=images,rows=rows)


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
    verify_cancel(report)
    raw=json.dumps(report,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|DC-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')


if __name__=='__main__':
    main()
