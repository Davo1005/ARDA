"""Use a second finger to open the rack and equip a weapon during a live match."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from secrets import token_hex
import json

from playwright.sync_api import sync_playwright

from deckview_rotate import PAIR, SEAT, WORLD, digest, join, wait
from sidestep_motion import Fingers, point
from lastseat_browser import DEFAULT, SETTINGS
from verify_web_package import environment, local_game, require


TRACK="""()=>{
  qa.picks=[];
  qa.edges=[];
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(body){
    const m=JSON.parse(body);
    if(m.type==='equip')qa.picks.push(m.slot);
    return send.call(this,body);
  };
  for(const type of ['pointerdown','pointerup','pointercancel'])addEventListener(type,e=>{
    const b=e.target.closest('#loadout-toggle,#loadout-options [data-slot]');
    if(!b)return;
    if(!e.isTrusted || e.pointerType!=='touch')throw Error('Require real touches');
    qa.edges.push([type,b.dataset.slot||b.id,e.isPrimary]);
  },true);
}"""


def run(browser,url,out,index,size,ref,record):
    key='SC-'+token_hex(4)
    errors=[]
    pages=[join(browser,url,key,name,errors,size) for name in ['Cloud','Copper']]
    actor,peer=pages[index],pages[1-index]
    actor.bring_to_front()
    for p in pages:
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==record['worlds'][WORLD]
    seat=actor.evaluate(SEAT)
    label=seat[3]+'-'+str(size[0])
    actor.evaluate(TRACK)
    hand=Fingers(actor)
    samples=[]
    photos={}
    for speed,slot in [(0,24),(1,23)]:
        other=47-slot
        actor.keyboard.press('6' if other==23 else '7')
        wait(actor,f'qa.me.activeSlot==={other}&&qa.me.weaponReady')
        wait(peer,f'qa.peer.activeSlot==={other}')
        actor.evaluate('qa.picks=[];qa.edges=[]')
        before=actor.evaluate('qa.me.pulseSequence')
        hand.stick(speed)
        if speed:
            wait(actor,'qa.me.sprinting')
        hand.tap('loadout-toggle')
        actor.wait_for_timeout(320)
        opened=actor.locator('#loadout').get_attribute('data-open')=='true'
        image=out/f'{label}-{slot}.png'
        actor.screenshot(path=image,mask=[actor.locator('#room-display')],mask_color='#303e49')
        photos[image.name]=digest(image)
        print(label,slot,'open',opened,flush=True)
        if opened:
            tile=actor.locator(f'#loadout-options [data-slot="{slot}"]')
            tile.scroll_into_view_if_needed()
            x,y=tile.evaluate("""el=>{
              const b=el.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2;
              if(!el.contains(document.elementFromPoint(x,y)))throw Error('Tile blocked');
              return [x,y];
            }""")
            hand.event('Start',3,x,y)
            hand.event('End',3,x,y)
            wait(actor,f'qa.me.activeSlot==={slot}&&qa.me.weaponReady')
            wait(peer,f'qa.peer.activeSlot==={slot}')
        hand.event('End')
        wait(actor,'!qa.me.sprinting && !qa.pressed.size')
        actor.wait_for_timeout(180)
        observed=actor.evaluate("""()=>({slot:qa.me.activeSlot,picks:qa.picks,edges:qa.edges,
          closed:document.getElementById('loadout').dataset.open==='false',
          focus:document.activeElement.id,shots:qa.me.pulseSequence})""")
        print(label,observed,flush=True)
        assert opened!=ref and observed['closed'] and observed['shots']==before
        assert observed['slot']==peer.evaluate('qa.peer.activeSlot')==(other if ref else slot)
        assert observed['picks']==([] if ref else [slot])
        assert observed['focus']=='arena-view'
        expected=['loadout-toggle']+([] if ref else [str(slot)])
        assert observed['edges']==[[kind,key,False] for key in expected for kind in ['pointerdown','pointerup']]
        assert actor.evaluate(SEAT)==seat and not errors
        samples.append(dict(sprint=bool(speed),target=slot,opened=opened,**observed))
    for p in pages:
        assert p.evaluate(SETTINGS)==DEFAULT
        p.context.close()
    return dict(team=seat[3],size=size,samples=samples,images=photos)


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
            rows=[run(browser,f'http://127.0.0.1:{server.port}',out,i,size,args.reference,receipt)
                  for i,size in enumerate([(320,568),(568,320)])]
            result=dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        reference=args.reference,world=WORLD,rows=rows,sound=DEFAULT)
    (out/'summary.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
