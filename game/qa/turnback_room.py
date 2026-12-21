"""Test an actual Chrome touch return when the screen or equipped finish changed while away."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright
from foyer_room import PAIR, REPORT, SEAT, TRACK, WATCH, WORLD, digest, skip, wait
from frontline_load_check import register
from lastseat_browser import DEFAULT, SETTINGS
from verify_web_package import environment, local_game, require

LARGE=(1360,900)
PORTRAIT=(360,780)
FINISH=['m4a4-cable-crossing','m4a4-atlas-moth']

# Only use the disposable server's local credit simulator. The second change
# is a real inventory equip during a held seat, with the old hint unmodified.
EQUIP = """async ({skins,index})=>{
  const check=(v,label)=>{if(!v)throw Error(label)};
  check(location.hostname==='127.0.0.1','loopback required');
  const api=async (path,body)=>{
    const r=await fetch('/api/economy/'+path,{method:body?'POST':'GET',redirect:'error',
      ...(body&&{headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})});
    check(r.ok,'local simulator '+path.split('/')[0]+' '+r.status);
    return r.json();
  };
  const pricing=await api('checkout/catalog');
  const {provider,realPaymentsEnabled,pricingVersion}=pricing;
  check(provider==='local-simulator'&&realPaymentsEnabled===false,'expected local credit simulator');
  const action=x=>api('actions',{requestId:crypto.randomUUID(),...x});
  if(index===0){
    const inventory=await api('catalog');
    const prices=skins.map(s=>inventory.skins.find(k=>k.id===s&&k.equipSlot===19).price);
    const need=prices.reduce((a,b)=>a+b);
    const pack=pricing.offers.find(o=>o.sku.startsWith('topup-')&&o.units>=need);
    check(pack,'test credit pack');
    const {sku,units,usdCents}=pack;
    const order=await api('checkout',{sku,units,usdCents,pricingVersion,requestId:crypto.randomUUID()});
    check(order.provider===provider&&order.orderId&&order.sku===sku,'local simulator order');
    await api('checkout/'+encodeURIComponent(order.orderId)+'/confirm',{});
    const ids=[];
    for(const [i,skinId] of skins.entries()){
      const units=prices[i];
      const item=await action({operation:'buy-skin',sku:skinId,skinId,units,usdCents:units,pricingVersion});
      check(item.itemId&&item.skinId===skinId,'test inventory');
      ids.push(item.itemId);
    }
    sessionStorage.setItem('qa.turnback.items',JSON.stringify(ids));
  }
  const itemId=JSON.parse(sessionStorage.getItem('qa.turnback.items'))[index];
  const equipped=await action({operation:'equip',itemId,slot:19});
  return equipped.itemId===itemId&&equipped.slot===19;
}"""

# Record the saved hint and worker finish without exporting account or seat data.
AUDIT = """()=>{
  const saved=JSON.parse(sessionStorage.getItem('prism-yard.room-return.v1'));
  qa.hint=saved?.hand;
  qa.posts=[];
  window.Worker=class extends Worker{
    constructor(url,...args){
      super(url,...args);
      if(!new URL(url,location.href).pathname.endsWith('/equip-worker.js'))return;
      const post=this.postMessage.bind(this);
      this.postMessage=(data,...rest)=>{
        const {slot,team,scale,skin}=data;
        qa.posts.push({slot,team,scale,skin});
        return post(data,...rest);
      };
    }
  };
}"""

FOLLOW = """async()=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {skinForPlayerDevice}=await import('/loadout-model.js');
  const proto=HeldDeviceView.prototype,frame=proto.frame;
  qa.draws=0;
  proto.frame=function(ctx,p,...args){
    const value=frame.call(this,ctx,p,...args);
    if(ctx.canvas.id==='arena-view'&&qa.me){
      qa.draws++;
      if(!qa.initial){
        const box=ctx.canvas.getBoundingClientRect();
        qa.initial={skin:skinForPlayerDevice(p),team:p.team,
        canvas:[ctx.canvas.width,ctx.canvas.height],viewport:[innerWidth,innerHeight],
        box:[box.left,box.top,box.right,box.bottom].map(Math.round),
        touch:matchMedia('(pointer:coarse)').matches};
      }
      if(value?.sprite?.surface!==qa.surface||skinForPlayerDevice(p)!==qa.initial.skin)qa.stale=true;
    }
    return value;
  };
}"""

# Independently render exactly the authoritative finish, bypassing the sprite
# cache and the worker. A different finish at the same scale must not match.
VERIFY = """async ({skin,other,team,scale})=>{
  const {selectedProp}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const hash=async finish=>{
    const {surface}=heldFirearm(selectedProp(19,finish),19,team,scale);
    const c=document.createElement('canvas');
    c.width=surface.width;c.height=surface.height;
    const g=c.getContext('2d');
    g.drawImage(surface,0,0);
    const bytes=g.getImageData(0,0,c.width,c.height).data;
    const digest=await crypto.subtle.digest('SHA-256',bytes);
    return [...new Uint8Array(digest)].map(v=>v.toString(16).padStart(2,'0')).join('');
  };
  return {expected:await hash(skin),other:await hash(other),draws:qa.draws,
    stale:!!qa.stale,hint:qa.hint,post:qa.posts[0],initial:qa.initial};
}"""


def join(browser,url,room,alias,errors):
    page=browser.new_page(viewport=dict(width=LARGE[0],height=LARGE[1]),has_touch=True,is_mobile=True)
    page.set_default_timeout(9500)
    page.on('pageerror',lambda _:errors.append('page'))
    page.on('response',lambda r:errors.append('server') if r.status>=500 else None)
    register(page,url)
    page.add_init_script(f'({WATCH})(false);({AUDIT})()')
    page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    skip(page)
    expect(page.locator('#world')).to_have_value(WORLD)
    page.locator('#player-name').fill(alias)
    # A guest inherits the size once the lookup hides this selector.
    page.locator('#team-size').select_option('1')
    page.locator('#room-code').fill(room)
    page.locator('#join').tap()
    if alias=='Cloud':
        expect(page.locator('#inspect-waiting')).to_be_visible()
    return page


HUD = """()=>{
  const find=s=>document.querySelector(s);
  const rect=s=>find(s).getBoundingClientRect();
  const stage=rect('#stage');
  const boxes={},outside=[],blocked=[];
  for(const s of ['#arena-view','.scoreboard','#cyan-score','#amber-score','#leave',
                  '#loadout-toggle','#use-device','#reload-device']){
    const e=find(s),r=rect(s);
    const button=e.tagName==='BUTTON';
    const screen={left:0,top:0,right:innerWidth,bottom:innerHeight};
    const limits=e.closest('#stage')?[stage,screen]:[screen];
    if(!r.width||!r.height||!e.checkVisibility()||limits.some(p=>r.left<p.left-1||
       r.top<p.top-1||r.right>p.right+1||r.bottom>p.bottom+1))outside.push(s);
    const center=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
    if(button&&!e.contains(center))blocked.push(s);
    boxes[s]=[r.left,r.top,r.right,r.bottom].map(Math.round);
  }
  return {boxes,outside,blocked,scrollY};
}"""


def controls(actor,peer,ammo):
    hud=actor.evaluate(HUD)
    scroll=[]
    def tap(selector):
        bounds=actor.locator(selector).bounding_box()
        assert bounds
        x=bounds['x']+bounds['width']/2
        y=bounds['y']+bounds['height']/2
        if actor.evaluate('([s,x,y])=>document.querySelector(s).contains(document.elementFromPoint(x,y))',
                          [selector,x,y]):
            actor.touchscreen.tap(x,y)
        else:
            scroll.append(selector)
            actor.locator(selector).tap()
    wait(actor,'qa.me.weaponReady')
    tap('#loadout-toggle')
    expect(actor.locator('#loadout-options')).to_be_visible()
    tap('#loadout-toggle')
    expect(actor.locator('#loadout-options')).to_be_hidden()
    observer=peer.evaluate('qa.cues.length')
    seq=ammo[2]+1
    tap('#use-device')
    wait(actor,f'qa.me.pulseSequence==={seq}&&qa.me.longAmmo.loaded===11')
    wait(peer,f'qa.peer.pulseSequence==={seq}&&qa.peer.longAmmo.loaded===11')
    tap('#reload-device')
    wait(actor,'qa.me.longAmmo.reloading')
    wait(peer,'qa.peer.longAmmo.reloading')
    wait(actor,'qa.me.longAmmo.loaded===12&&!qa.me.longAmmo.reloading')
    wait(peer,'qa.peer.longAmmo.loaded===12&&!qa.peer.longAmmo.reloading')
    end=[12,ammo[1]-1,seq]
    assert actor.evaluate('qa.ammo(qa.me)')==end==peer.evaluate('qa.ammo(qa.peer)')
    cues=peer.evaluate('n=>qa.cues.slice(n)',observer)
    assert cues==['pulse','long-reload-complete'],cues
    return dict(hud,scrollFallback=scroll,ammoAfter=end,observerCues=cues)


def trial(actor,peer,name,size,index,change,out,revision):
    actor.bring_to_front()
    wait(actor,PAIR+'&&qa.me.weaponReady')
    before=actor.evaluate(SEAT)
    other=peer.evaluate(SEAT)
    ammo=actor.evaluate('qa.ammo(qa.me)')
    prior=peer.evaluate('qa.cues.length')
    team=before[3]
    label=team+'-'+name
    actor.reload(wait_until='domcontentloaded')
    skip(actor)
    wait(peer,'qa.state.heldCount===1&&qa.state.activeCount===1')
    actor.set_viewport_size(dict(width=size[0],height=size[1]))
    if change:
        assert actor.evaluate(EQUIP,dict(skins=FINISH,index=index))
    actor.evaluate(TRACK)
    actor.evaluate(FOLLOW)
    actor.locator('#reconnect-game').tap()
    wait(actor,PAIR+'&&qa.t.paintOpportunity&&qa.draws>=8')
    wait(peer,PAIR)
    data=actor.evaluate(REPORT)
    # The generic same-team and scale reply may still carry the old finish.
    data['sizeReply']=data.pop('earlyReply')
    scale=720 if size==LARGE else 512
    check=actor.evaluate(VERIFY,dict(skin=FINISH[index],other=FINISH[1-index],team=team,scale=scale))
    print(label,'frame',data['frameMs'],'scale',data['scale'],'hint',check.get('hint'),
          'first',check['initial'],'stable',not check['stale'],'correct',data['hash']==check['expected'],flush=True)
    after=actor.evaluate(SEAT)
    assert after[:-1]==before[:-1] and after[-1]!=before[-1] and other==peer.evaluate(SEAT)
    assert actor.evaluate('qa.welcome.returned') and actor.evaluate(SETTINGS)==DEFAULT
    assert data['first']['revision']==revision and data['first']['slot']==data['slot']==19
    assert data['submitted'] and data['visible'] and not data['cues'] and peer.evaluate('qa.cues.length')==prior
    assert data['first']['ammo']==ammo==peer.evaluate('qa.ammo(qa.peer)')
    assert data['scale']==scale and data['first']['team']==team
    assert check['initial']['touch'] and check['initial']['viewport']==list(size)
    assert check['initial']['skin']==FINISH[index] and check['initial']['team']==team
    assert data['hash']==check['expected']!=check['other'] and not check['stale']
    hint=check['hint']
    assert hint['slot']==19 and hint['skin']==FINISH[0 if change else index]
    assert hint['scale']==(720 if name=='narrow' else 512)
    assert check['post']==dict(team=team,**hint)
    assert actor.evaluate('qa.me.activeSkinId')==peer.evaluate('qa.peer.activeSkinId')==FINISH[index]
    data['matchingReply']=data['sizeReply'] and hint['skin']==FINISH[index]
    view=out/(label+'-viewport.png')
    actor.screenshot(path=view,mask=[actor.locator('#room-display')],mask_color='#303e49')
    data['view']=digest(view)
    file=out/(label+'.webp')
    file.write_bytes(b64decode(data.pop('photo')))
    data['controls']=controls(actor,peer,ammo)
    print(label,'outside',data['controls']['outside'],'scroll',data['controls']['scrollFallback'],flush=True)
    return dict(label=label,team=team,changed=change,image=digest(file),**data,**check)


def exercise(browser,url,out,receipt,portrait):
    errors=[]
    room='TB-'+token_hex(4)
    a,b=[join(browser,url,room,alias,errors) for alias in ('Cloud','Copper')]
    for p in (a,b):
        wait(p,PAIR)
        assert p.evaluate(EQUIP,dict(skins=FINISH,index=0))
        wait(p,f'qa.me.activeSkinId==="{FINISH[0]}"')
    rows=[]
    for name,size,index,change in [('narrow',portrait,0,False),('rotate',portrait[::-1],1,True),
                                   ('upright',portrait,1,False),('wide',LARGE,1,False)]:
        for actor,peer in [(a,b),(b,a)]:
            rows.append(trial(actor,peer,name,size,index,change,out,receipt['worlds'][WORLD]))
            assert not errors
    for p in (a,b):
        p.close()
    return dict(rows=rows,world=WORLD,sound=DEFAULT,sameSeatRoundAndMatch=True)


SHEET = """async ({items,from,to})=>{
  const canvas=document.createElement('canvas'),g=canvas.getContext('2d');
  canvas.width=1600;canvas.height=1818;
  g.fillStyle='#0c1720';g.fillRect(0,0,1600,1818);
  const text=(s,x,y,size,ink='#f4f3ed')=>{
    g.font='600 '+size+'px "Segoe UI", Arial, sans-serif';g.fillStyle=ink;g.fillText(s,x,y);
  };
  text('ARDA    /    HARBOR     •     TOUCH   1v1         '+from+'   →   '+to,24,32,17,'#97dbe6');
  text('Returning to a match after rotating the screen',24,76,36);
  text('Portrait 360 × 780     /     Cable Crossing',25,113,19,'#bacad4');
  text('Landscape 780 × 360     /     Atlas Moth equipped while disconnected',790,113,19,'#bacad4');
  for(const item of items){
    const img=new Image();img.src='data:image/png;base64,'+item.image;await img.decode();
    const y=item.team==='cyan'?161:997;
    const ink=item.team==='cyan'?'#9ddbef':'#ffd294';
    const top=y+(item.wide&&item.after?420:0);
    const left=item.wide?790:item.after?405:24;
    text((item.after?'After':'Before')+'    /    '+item.team,left,top-10,18,ink);
    g.drawImage(img,left,top);
  }
  text('Chrome touch emulation. Room codes are masked. Each capture precedes a loadout check, a single shot and a reload.',24,1802,16,'#bacad4');
  return canvas.toDataURL('image/webp',.94).split(',')[1];
}"""


def compare(browser,report,out,before):
    old=json.loads((before/'summary.json').read_bytes())
    assert old['world']==report['world'] and len(old['rows'])==len(report['rows'])==8
    items=[]
    for a,b in zip(old['rows'],report['rows']):
        assert a['label']==b['label'] and a['hash']==b['hash']
        if not b['label'].endswith(('rotate','narrow')):
            continue
        for row,folder,after in [(a,before,False),(b,out,True)]:
            path=folder/(b['label']+'-viewport.png')
            assert digest(path)==row['view']
            items.append(dict(team=b['team'],wide=b['changed'],after=after,
                              image=b64encode(path.read_bytes()).decode()))
    assert len(items)==8
    page=browser.new_page()
    data=page.evaluate(SHEET,{'items':items,'from':old['commit'][:12],'to':report['commit'][:12]})
    page.close()
    sheet=out/'comparison.webp'
    sheet.write_bytes(b64decode(data))
    report.update(beforeCommit=old['commit'],comparison=digest(sheet),pixelMatches=8)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--fit',action='store_true',help='Require visible controls without scrolling')
    parser.add_argument('--before',type=Path,help='Saved baseline for pixel and viewport comparison')
    parser.add_argument('--compact',action='store_true',help='Use 320 by 568 for the two phone orientations')
    args = parser.parse_args()
    if args.compact and args.before:
        parser.error('The comparison sheet needs the default viewport.')
    game = args.game.resolve()
    out = args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output directory')
    require(not args.before or args.before.resolve()!=out,'Keep the earlier captures separate')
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
            report = exercise(browser,f'http://127.0.0.1:{server.port}',out,receipt,(320,568) if args.compact else PORTRAIT)
            report.update(world=WORLD,chrome=browser.version,commit=receipt['commit'],archiveSha256=receipt['sha256'])
            if args.before:
                compare(browser,report,out,args.before.resolve())
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    if args.fit:
        assert not any(row['controls'][k] for row in report['rows']
                       for k in ('outside','blocked','scrollFallback')),'Check visible controls'


if __name__=='__main__':
    main()
