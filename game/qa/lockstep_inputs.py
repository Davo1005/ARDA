"""Press Reload across availability changes and sample the moving glove edges."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import digest

BOOT = """async () => {
  const {createTouchActions}=await import('/movement-stance.js');
  const group=createTouchActions();
  window.hits=[];
  for(const button of document.querySelectorAll('button')){
    group.bindTouchAction(button,()=>hits.push(button.id),{tapFallback:true,guardPress:button.id==='reload'});
  }
  window.block=()=>{
    const el=document.querySelector('#reload');
    el.setAttribute('aria-disabled','true');
    group.cancelButton(el);
  };
  window.allow=()=>document.querySelector('#reload').setAttribute('aria-disabled','false');
}"""

# Use the real frame transforms. Look only at opaque boundary pixels that
# reach the viewport, so intentional off-screen wrist crops still pass.
EDGES = """async ([includeFamas,includeGalil,includeMp5,includeUmp,includeMp7]) => {
  const {HeldDeviceView}=await import('/loadout-view.js');
  const rows=[];
  const edges=new WeakMap();
  function boundary(im){
    if(edges.has(im))return edges.get(im);
    const pts=[],W=im.width,H=im.height;
    const px=im.getContext('2d').getImageData(0,0,W,H).data;
    const add=(x,y)=>{if(px[(x+y*W)*4+3])pts.push([x/W,y/H])};
    for(let i=0;i<W;i++){add(i,0);add(i,H-1)}
    for(let i=1;i<H-1;i++){add(0,i);add(W-1,i)}
    edges.set(im,pts);
    return pts;
  }
  const guns=[[22,'aug',14,1320],[27,'awp',5,1780]];
  if(includeFamas)guns.push([29,'famas',15,1270]);
  if(includeGalil)guns.push([30,'galil-ar',16,1350]);
  if(includeMp5)guns.push([24,'mp5-sd',18,1100]);
  if(includeUmp)guns.push([26,'ump-45',16,1160]);
  if(includeMp7)guns.push([28,'mp7',18,1140]);
  for(const [slot,key,capacity,duration] of guns)
  for(const team of ['cyan','amber'])
  for(const [w,h,scale] of [[640,360,512],[1280,720,720]])
  for(const stance of ['walk','sprint','crouch']){
    const canvas=document.createElement('canvas');
    canvas.width=w;canvas.height=h;
    const ctx=canvas.getContext('2d');
    const view=new HeldDeviceView(),paint=ctx.drawImage.bind(ctx);
    let split=0,clipped=0,draws=0,frames=0;
    ctx.drawImage=(im,u,v,dx,dy)=>{
      draws++;
      const matrix=ctx.getTransform();
      for(const [a,b] of boundary(im)){
        const {x,y}=matrix.transformPoint({x:u+a*dx,y:v+b*dy});
        if(x>=2&&y>=2&&x<w-2&&y<h-2)clipped++;
      }
      paint(im,u,v,dx,dy);
    };
    for(let step=-1;step<=64;step++){
      const now=step===-1?0:500+duration*step/64;
      const p={id:'A',team,modelId:'fitter',activeSlot:slot,deviceKey:key,activeSkinId:key+'-base',
        spawnSequence:1,pulseSequence:0,lastLongUse:null,x:now*.005,y:0,z:0,grounded:true,
        sprinting:stance==='sprint',crouching:stance==='crouch',longAmmo:{
          capacity,loaded:4,reserve:capacity*2,reloading:step>=0,reloadDurationMs:duration,
          reloadRemainingMs:step<0?0:duration*(1-step/64),reloadStartedSequence:Number(step>=0),
          reloadCompletedSequence:0,emptySequence:0}};
      const kick=view.observe(p,now),frame=view.frame(ctx,p,now,1,kick);
      draws=0;
      ctx.clearRect(0,0,w,h);
      view.draw(ctx,p,now,1,kick,frame);
      if(frame.sprite.scale!==scale||!ctx.getTransform().isIdentity)throw Error('bad hand frame');
      if(step<0)continue;
      const layered=step/64>.03&&step/64<.91;
      if(draws!==(layered?3:1))throw Error('wrong layer count');
      split+=Number(layered);
      frames++;
    }
    rows.push({slot,team,scale,stance,frames,split,clipped});
  }
  return rows;
}"""


def buttons(page):
    page.set_content('<button id="reload">Reload</button><button id="scope">Scope</button>')
    page.evaluate(BOOT)
    reload = page.locator('#reload')
    other = page.locator('#scope')
    results = {}
    for mode in ('disabled','interrupted','fresh'):
        reload.hover()
        page.evaluate('block()' if mode == 'disabled' else 'allow()')
        page.mouse.down()
        if mode == 'interrupted':
            page.evaluate('block()')
        page.evaluate('allow()')
        page.mouse.up()
        results[mode] = page.evaluate('hits.splice(0)')
    reload.press('Space')
    reload.press('Enter')
    results['keyboard'] = page.evaluate('hits.splice(0)')
    page.evaluate("""() => {
        document.addEventListener('touchstart',e=>e.preventDefault(),{passive:false});
        document.querySelector('#reload').addEventListener('pointerup',()=>{block();allow()},{once:true});
        document.querySelector('#scope').addEventListener('pointerup',block,{once:true});
    }""")
    for trial, button in [('blockedFallback',reload),('independent',other),('freshFallback',reload)]:
        page.evaluate('allow()')
        button.tap()
        page.wait_for_timeout(160)
        results[trial] = page.evaluate('hits.splice(0)')
    return results


def verify(data, receipt, include_famas=False, include_galil=False, include_mp5=False, include_ump=False, include_mp7=False):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['commit'] == receipt['commit'] and data['archive'] == receipt['sha256']
    assert data['actions'] == dict(disabled=[], interrupted=[], fresh=['reload'], keyboard=['reload','reload'],
                                   blockedFallback=[], independent=['scope'], freshFallback=['reload'])
    slots = (22, 27, 29) if include_famas else (22, 27)
    if include_galil:
        slots += (30,)
    if include_mp5:
        slots += (24,)
    if include_ump:
        slots += (26,)
    if include_mp7:
        slots += (28,)
    assert data['edges'] == [
        dict(slot=slot, team=team, scale=scale, stance=stance, frames=65, split=57, clipped=0)
        for slot in slots for team in ('cyan', 'amber') for scale in (512, 720)
        for stance in ('walk', 'sprint', 'crouch')]
    count = len(data['edges'])
    return dict(frames=65*count, splitFrames=57*count, clipped=0, controls=7)


def capture(game, receipt, include_famas=False, include_galil=False, include_mp5=False, include_ump=False, include_mp7=False):
    from playwright.sync_api import sync_playwright
    import lockback_inputs
    from verify_web_package import environment, hashes, local_game
    inventory = game / 'SHA256SUMS'
    assert digest(inventory) == receipt['inventorySha256']
    expected = {line[66:]: line[:64] for line in inventory.read_text('utf8').splitlines()}
    expected[inventory.name] = digest(inventory)
    assert hashes(game) == expected
    with TemporaryDirectory() as folder, sync_playwright() as pw:
        temp = Path(folder)
        with local_game(temp, game, environment(temp)) as service, pw.chromium.launch(channel='chrome') as browser:
            source = (game / 'wwwroot/movement-stance.js').read_bytes()
            lockback_inputs.run(browser, source, fallback=True)
            page = browser.new_page(has_touch=True, reduced_motion='no-preference')
            page.goto(f'http://127.0.0.1:{service.port}/health')
            actions = buttons(page)
            page.goto(f'http://127.0.0.1:{service.port}/health')
            data = dict(actions=actions, edges=page.evaluate(EDGES, [include_famas, include_galil, include_mp5, include_ump, include_mp7]), chrome=browser.version,
                        commit=receipt['commit'], archive=receipt['sha256'])
    assert hashes(game) == expected
    return data


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for key in ('game','receipt','out'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--famas', action='store_true')
    parser.add_argument('--galil', action='store_true')
    parser.add_argument('--mp5', action='store_true')
    parser.add_argument('--ump', action='store_true')
    parser.add_argument('--mp7', action='store_true')
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose a fresh output outside the game.')
    receipt = json.loads(args.receipt.read_bytes())
    report = capture(args.game.resolve(), receipt, args.famas, args.galil, args.mp5, args.ump, args.mp7)
    print(verify(report, receipt, args.famas, args.galil, args.mp5, args.ump, args.mp7))
    args.out.write_bytes((json.dumps(report, indent=2)+'\n').encode())
