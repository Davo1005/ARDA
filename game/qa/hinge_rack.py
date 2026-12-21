"""Check trusted loadout taps after two aim swipes when Chrome omits the compatibility click."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
from deckview_rotate import PAIR, SEAT, WORLD, digest, join, wait
from eyepiece_touch import INPUT, LANDSCAPE, PORTRAIT, swipe
from carryover_scope import OBSERVE
from lastseat_browser import DEFAULT, SETTINGS
from verify_web_package import environment, local_game, require


WATCH="""()=>{
  const q=qa;
  q.taps=[];q.opens=[];q.picks=[];
  const rack=document.getElementById('loadout');
  new MutationObserver(()=>q.opens.push(rack.dataset.open)).observe(rack,{attributes:true,attributeFilter:['data-open']});
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const cmd=JSON.parse(raw);
    if(cmd.type==='equip')q.picks.push(cmd.slot);
    return send.call(this,raw);
  };
  // Suppress just the browser-generated mouse events to repeat an observed
  // down + up with no click. Never synthesize a gameplay event or command.
  for(const t of ['touchstart','pointerdown','pointerup','pointercancel','click']){
    rack.addEventListener(t,e=>{
      const target=e.target.closest('#loadout-toggle,[data-slot]');
      if(!target)return;
      if(!e.isTrusted)throw Error('Require browser input');
      q.taps.push([t,target.dataset.slot||target.id]);
      if(t==='touchstart' && q.withoutClick)e.preventDefault();
    },{capture:true,passive:false});
  }
}"""


def run(browser,url,out,record,side,reference):
    size=(PORTRAIT,LANDSCAPE)[side]
    room='HG-'+token_hex(4)
    errors=[]
    pages=[join(browser,url,room,alias,errors,size) for alias in ('Cloud','Copper')]
    actor,peer=pages[side],pages[1-side]
    actor.bring_to_front()
    for p in pages:
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==record['worlds'][WORLD]
    actor.evaluate(OBSERVE)
    actor.evaluate(INPUT)
    actor.evaluate(WATCH)
    session=actor.context.new_cdp_session(actor)
    seat=actor.evaluate(SEAT)
    team=seat[3]
    images={}
    samples=[]
    toggle=actor.locator('#loadout-toggle')
    options=actor.locator('#loadout-options')
    for lap,(slot,suppress) in enumerate([(18,True),(31,False),(18,True),(31,True),(18,False)]):
        replication=[]
        swipe(actor,peer,session,False,replication)
        actor.evaluate('value=>{qa.withoutClick=value;qa.taps=[];qa.opens=[];qa.picks=[]}',suppress)
        toggle.tap()
        actor.wait_for_timeout(245)
        opened=options.is_visible()
        if lap==0:
            image=out/(team+'-rack.png')
            actor.screenshot(path=image,mask=[actor.locator('#room-display')],mask_color='#303e49')
            images[image.name]=digest(image)
        if not opened:
            # Open normally so that the separate tile case is also exercised.
            actor.evaluate('qa.withoutClick=false')
            toggle.tap()
            wait(actor,"document.getElementById('loadout').dataset.open==='true'")
            actor.evaluate('qa.withoutClick=true')
        tile=actor.locator(f'#loadout-options [data-slot="{slot}"]')
        tile.scroll_into_view_if_needed()
        tile.tap()
        actor.wait_for_timeout(245)
        chosen=not options.is_visible()
        if not chosen:
            actor.evaluate('qa.withoutClick=false')
            tile.tap()
        wait(actor,f'qa.me.activeSlot==={slot}&&qa.me.weaponReady')
        wait(peer,f'qa.peer.activeSlot==={slot}')
        actor.wait_for_timeout(140)
        row=actor.evaluate("""()=>({taps:qa.taps,opens:qa.opens,picks:qa.picks,focus:document.activeElement.id,
                                   pulse:qa.me.pulseSequence,pressed:qa.pressed.size})""")
        row.update(slot=slot,suppress=suppress,opened=opened,chosen=chosen,peerErrors=replication)
        print(team,slot,suppress,opened,chosen,row['picks'],row['opens'],flush=True)
        assert opened==chosen==(not reference or not suppress)
        assert row['opens']==['true','false'] and row['picks']==[slot]
        assert not row['pulse'] and not row['pressed'] and row['focus']=='arena-view'
        for control in ('loadout-toggle',str(slot)):
            events=[t for t,key in row['taps'] if key==control]
            assert events.count('pointerdown')==events.count('pointerup')==1+int(suppress and reference)
            assert events.count('click')==int(reference or not suppress) and 'pointercancel' not in events
        assert actor.evaluate(SEAT)==seat and not errors
        samples.append(row)
    for p in pages:
        assert p.evaluate(SETTINGS)==DEFAULT
        p.context.close()
    return dict(team=team,size=size,images=images,samples=samples)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output folder')
    out.mkdir(exist_ok=False,parents=True)
    receipt=json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==receipt['inventorySha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        stamp,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==stamp
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            rows=[run(browser,f'http://127.0.0.1:{server.port}',out,receipt,i,args.reference) for i in (0,1)]
            result=dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        reference=args.reference,world=WORLD,rows=rows,sound=DEFAULT)
    (out/'summary.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
