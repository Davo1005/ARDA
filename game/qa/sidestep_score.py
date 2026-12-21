"""Check the full AWP lens against live scores on narrow landscape touch displays."""
from argparse import ArgumentParser
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory
import json

from playwright.sync_api import expect, sync_playwright

from eyepiece_touch import (DEFAULT, INPUT, OBSERVE, PAIR, READ, SEAT, SETTINGS, WORLD,
                            digest, join, rotate, wait)
from verify_web_package import environment, local_game, require

SIZES = [(568,320),(667,375),(740,360),(844,390)]

# Map screen-space rectangles into the lens plane. Distances are in CSS pixels
# at the current canvas scale. Negative clearance means that a painted panel
# covers the lens, even when the central crosshair remains usable.
SCORE = """()=>{
  const get=s=>document.querySelector(s);
  const rect=s=>get(s).getBoundingClientRect();
  const arena=rect('#arena-view'),[w,h]=optic.last.size;
  const x=arena.left+arena.width/2,y=arena.top+arena.height/2;
  const scaleX=arena.width/w,scaleY=arena.height/h;
  const radius=.47*Math.min(w,h);
  const boxes={},gaps={},hidden=[],clipped=[],overlap=[];
  const round=n=>Math.round(n*100)/100;
  function clearance(b) {
    const dx=Math.max(b.left-x,x-b.right,0)/scaleX;
    const dy=Math.max(b.top-y,y-b.bottom,0)/scaleY;
    return round((Math.hypot(dx,dy)-radius)*Math.min(scaleX,scaleY));
  }
  function visible(s){
    const node=get(s);
    return node?.checkVisibility({opacityProperty:true,visibilityProperty:true})&&
      rect(s).width>0&&rect(s).height>0;
  }
  function intersects(a,b) {
    return Math.min(a.right,b.right)>Math.max(a.left,b.left)+.5&&
           Math.min(a.bottom,b.bottom)>Math.max(a.top,b.top)+.5;
  }
  const rivals=['.hud-room','#loadout','#leave','#pulse-status','.player-tag',
                '#touch-stick','#touch-jump','#touch-crouch','#round-actions'];
  for(const [i,id] of rivals.entries()){
    if(!visible(id))continue;
    const b=rect(id);
    boxes[id]=[b.left,b.top,b.width,b.height].map(round);
    if(b.left<0||b.right>innerWidth||b.top<0||b.bottom>innerHeight)clipped.push(id);
    for(const other of rivals.slice(i+1))
      if(visible(other)&&intersects(b,rect(other)))overlap.push([id,other]);
  }
  for(const id of ['.scoreboard','#cyan-score','#amber-score','#clock']) {
    if(!visible(id)){hidden.push(id);continue}
    const node=get(id),b=rect(id);
    boxes[id]=[b.left,b.top,b.width,b.height].map(round);
    gaps[id]=clearance(b);
    if(b.left<0||b.right>innerWidth||b.top<0||b.bottom>innerHeight||
       node.scrollWidth>node.clientWidth+1&&node.clientWidth)clipped.push(id);
    if(id!=='.scoreboard'){
      const range=document.createRange();
      range.selectNodeContents(node);
      const text=range.getBoundingClientRect(),p=rect('.scoreboard');
      if(text.left<p.left-1||text.top<p.top-1||text.right>p.right+1||text.bottom>p.bottom+1||
         !text.width||!text.height)clipped.push(id+' text');
    }
    for(const other of rivals)if(visible(other)&&intersects(b,rect(other)))overlap.push([id,other]);
  }
  const {scores,remaining,activeCount,phase}=qa.state;
  return {screen:[innerWidth,innerHeight],lens:[round(x),round(y),round(radius)],
    boxes,gaps,hidden,clipped,overlap,score:[scores.cyan,scores.amber],
    shown:[get('#cyan-score').textContent,get('#amber-score').textContent],
    clock:get('#clock').textContent,seconds:Math.ceil(remaining),phase,activeCount,
    opening:visible('#round-start'),touch:qa.touch};
}"""


def exercise(browser,url,out,record,side):
    errors=[]
    room='SS-'+token_hex(4)
    pages=[join(browser,url,room,name,errors,SIZES[0]) for name in ('Cloud','Copper')]
    actor,peer=pages[side],pages[1-side]
    actor.bring_to_front()
    for page in pages:
        wait(page,PAIR+'&&qa.me.weaponReady')
        assert page.evaluate('qa.first.revision')==record['worlds'][WORLD]
    actor.evaluate(OBSERVE)
    actor.evaluate(INPUT)
    seat=actor.evaluate(SEAT)
    other=peer.evaluate(SEAT)
    team=seat[3]
    actor.locator('#loadout-toggle').tap()
    expect(actor.locator('#loadout-options')).to_be_visible()
    actor.locator('#loadout-options [data-slot="27"]').tap()
    wait(actor,'qa.me.activeSlot===27&&qa.me.weaponReady')
    wait(peer,'qa.peer.activeSlot===27')
    actor.locator('#touch-scope').tap()
    wait(actor,'optic.last?.slot===27&&optic.last.cross.length===4')
    rows=[]
    # The transient start banner shares the score container. Capture it if
    # still present, then measure every size with the normal match clock.
    def measure(width,opening=False):
        state=actor.evaluate(READ)
        row=actor.evaluate(SCORE)
        assert state['stage'] and state['slot']==27 and state['pressed']=='true'
        assert state['mag']==3 and state['projection'] and state['reticle'] and not state['draws']
        row.update(team=team,mag=state['mag'],renderer=state['renderer'],
                   blocked=state['blocked'],outside=state['outside'],cover=state['cover'])
        frame=out/f"{team}-{width}{'-start' if opening else ''}.png"
        actor.screenshot(path=frame,mask=[actor.locator('#room-display')],mask_color='#303e49')
        row.update(image=frame.name,sha256=digest(frame))
        print(team,width,row['gaps'],row['clock'],row['clipped'],row['overlap'],flush=True)
        return row

    opening=measure(SIZES[0][0],True) if actor.locator('#round-start').is_visible() else None
    wait(actor,'document.querySelector("#round-start").hidden')
    for size in SIZES:
        rotate(actor,size)
        row=measure(size[0])
        assert row['screen']==list(size) and not row['opening']
        rows.append(row)
    assert actor.evaluate(SEAT)==seat and peer.evaluate(SEAT)==other
    assert actor.evaluate(SETTINGS)==peer.evaluate(SETTINGS)==DEFAULT
    actor.locator('#leave').tap()
    expect(actor.locator('#match')).to_be_hidden()
    assert not actor.locator('#stage[data-scoped]').count()
    actions=actor.evaluate('qa.actions')
    assert actions==['loadout-toggle','27','touch-scope','leave']
    assert actor.evaluate('qa.welcomes===1&&!qa.pressed.size') and not errors
    for page in pages:
        page.context.close()
    return dict(team=team,actions=actions,opening=opening,rows=rows,left=True)


def verify(trials,reference):
    assert sorted(t['team'] for t in trials)==['amber','cyan']
    for trial in trials:
        assert len(trial['rows'])==4 and trial['left']
        for row in trial['rows']+([trial['opening']] if trial['opening'] else []):
            if not reference:
                assert {'#touch-stick','#touch-jump','#touch-crouch'}<=row['boxes'].keys()
            assert {'.hud-room','#leave','#loadout'}<=row['boxes'].keys()
            assert row['phase']=='playing' and row['activeCount']==2 and row['touch']
            assert row['shown']==list(map(str,row['score']))
            assert row['clock']==f"{row['seconds']//60}:{row['seconds']%60:02d}"
            for issue in ('hidden','clipped','overlap','blocked','cover','outside'):
                assert not row[issue],(row['image'],issue,row[issue])
            assert (row['gaps']['.scoreboard']<0)==reference,row['image']
            if not reference:
                assert min(row['gaps'].values())>=0,row['image']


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
            trials=[exercise(browser,url,out,record,side) for side in (0,1)]
            verify(trials,args.reference)
            report=dict(commit=record['commit'],archiveSha256=record['sha256'],
                        chrome=browser.version,reference=args.reference,
                        world=WORLD,teams=trials,sound=DEFAULT)
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
