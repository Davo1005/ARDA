"""Audit actual compact match HUDs and reachable equipment on isolated Chrome clients."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
from frontdoor_lobby import member, lobby, choose, menu
from verify_web_package import local_game, environment, require

SIZES=((360,780),(568,320),(320,568),(780,360),(390,844),(844,390))
MODES=('zone-control','relay-run','gun-game','casual')
READ="""()=>{
 const boxes={},bad=[],seen={};
 const controls=['#leave','#use-device','#reload-device','#loadout-toggle','#team-beacon'];
 const hud=['.hud-room','.scoreboard','#zone-hud','#series-score','#loadout','.player-tag','.pulse-status'];
 const canvas=document.querySelector('#arena-view').getBoundingClientRect();
 const rack=document.querySelector('#loadout-options');
 const visible=e=>!!e?.getClientRects().length;
 const open=visible(rack);
 if(!open)hud.push('#aim');
 const get=sel=>document.querySelector(sel);
 for(const sel of ['#arena-view',...hud,...controls]){
   const el=get(sel);
   if(!visible(el))continue;
   const {left:x,top:y,right:r,bottom:b,width:w,height:h}=el.getBoundingClientRect();
   boxes[sel]=[x,y,r,b].map(Math.round);
   if(x<-.5||y<-.5||r>innerWidth+.5||b>innerHeight+.5)bad.push('outside '+sel);
   if(hud.includes(sel)&&(x<canvas.left-1||r>canvas.right+1||y<canvas.top-1||b>canvas.bottom+1))bad.push('clipped '+sel);
   if(controls.includes(sel)&&!el.contains(document.elementFromPoint(x+w/2,y+h/2)))bad.push('blocked '+sel);
   if((sel==='#zone-hud'||sel==='#loadout')&&
     (el.scrollWidth>el.clientWidth+1||el.scrollHeight>el.clientHeight+1))bad.push('overflow '+sel);
   if(hud.includes(sel)||sel==='#leave'){
     for(const [key,[a,c,d,e]] of Object.entries(seen))
       if(Math.min(d,r)-Math.max(a,x)>1&&Math.min(e,b)-Math.max(c,y)>1)bad.push(key+' / '+sel);
     seen[sel]=[x,y,r,b];
   }
 }
 for(const key of ['#clock','#gun-stage','#cyan-score','#amber-score']){
   const el=get(key);
   if(!visible(el))continue;
   const rect=el.getBoundingClientRect(),score=get('.scoreboard').getBoundingClientRect();
   if(rect.top<score.top||rect.left<score.left||rect.bottom>score.bottom||rect.right>score.right)bad.push('clipped '+key);
 }
 const z=get('#zone-hud');
 const objective=visible(z)?z.innerText:null;
 const ladder=visible(get('#gun-stage'))?get('#gun-stage').textContent:null;
 const score=['#cyan-score','#amber-score'].map(s=>get(s).textContent);
 const seats=[];
 if(open){
   if(rack.clientHeight<36)bad.push('short rack');
   const old=rack.scrollTop;
   for(const button of rack.querySelectorAll('button[data-slot]')){
     const before=button.getBoundingClientRect(),clip=rack.getBoundingClientRect();
     rack.scrollTop+=before.top-clip.top-(clip.height-before.height)/2;
     const rect=button.getBoundingClientRect();
     const hit=button.contains(document.elementFromPoint(rect.x+rect.width/2,rect.y+rect.height/2));
     if(hit&&rect.width>=40&&rect.height>=40&&rect.top>=clip.top-1&&rect.bottom<=clip.bottom+1)
       seats.push(Number(button.dataset.slot));
   }
   rack.scrollTop=old;
   if(seats.length!==21)bad.push('reachable 40px targets '+seats.length);
 }
 return {boxes,bad,open,seats,objective,score,ladder,team:side,mode:scene.mode,
         world:scene.world,active:scene.active,width:innerWidth,height:innerHeight,scroll:scrollY};
}"""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def sample(page, out, mode, width, height):
    row=page.evaluate(READ)
    assert row['mode']==mode and row['active']==2
    assert row['width']==width and row['height']==height
    assert bool(row['objective'])==(mode in MODES[:2])
    assert bool(row['ladder'])==(mode=='gun-game')
    assert row['score']==['0','0']
    label=f"{mode}-{row['team']}-{width}-"+('open' if row['open'] else 'closed')
    row['label']=label
    if row['team']=='cyan' and width in (360,568):
        file=out/(label+'.png')
        page.screenshot(path=file,mask=[page.locator('#room-display')],mask_color='#263440')
        row['image']=digest(file)
    print(label,row['bad'],flush=True)
    return row


def play(browser, url, out, modes=MODES):
    rows=[]
    errors=[]
    pages=[member(browser,url,errors,True) for _ in range(2)]
    for mode in modes:
        room='QA-'+token_hex(3)
        for index,page in enumerate(pages):
            page.set_viewport_size(dict(width=390,height=844))
            page.goto(url+'/?world=tokyo',wait_until='domcontentloaded')
            lobby(page)
            page.locator('#player-name').fill(('Flint','Harbor')[index])
            page.locator('#team-size').select_option('1')
            choose(page,True,mode)
            menu(page,True,False)
            page.locator('#room-code').fill(room)
            if index:
                page.locator('#arda-room-settings').wait_for(state='hidden')
            page.locator('#join').tap()
            page.wait_for_function('m=>window.scene?.mode===m',arg=mode)
        for page in pages:
            page.bring_to_front()
            page.wait_for_function("scene.phase==='playing'&&scene.active===2")
            for width,height in SIZES:
                page.set_viewport_size(dict(width=width,height=height))
                page.evaluate('()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done())))')
                toggle=page.locator('#loadout-toggle')
                assert toggle.is_visible()==(mode!='gun-game')
                row=sample(page,out,mode,width,height)
                assert not row['open']
                rows.append(row)
                if mode!='gun-game':
                    toggle.tap()
                    page.locator('#loadout-options').wait_for(state='visible')
                    opened=sample(page,out,mode,width,height)
                    assert opened['open']
                    rows.append(opened)
                    toggle.tap()
                    page.locator('#loadout-options').wait_for(state='hidden')
                    assert page.evaluate('scrollY')==row['scroll']
        assert not errors,errors
        for page in pages:
            page.locator('#leave').tap()
            page.locator('#join').wait_for(state='visible')
    for page in pages:
        page.context.close()
    return rows


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output folder')
    record=json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==record['inventorySha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        expected,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==expected
    out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            rows=play(browser,f'http://127.0.0.1:{server.port}',out)
            data=dict(commit=record['commit'],archiveSha256=record['sha256'],chrome=browser.version,
                      reference=args.reference,rows=rows,failures=sum(bool(row['bad']) for row in rows))
    (out/'results.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
    assert len(rows)==84 and bool(data['failures'])==args.reference


if __name__=='__main__':
    main()
