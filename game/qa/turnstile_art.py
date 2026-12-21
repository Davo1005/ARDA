"""Photograph two extracted ARDA packages at the same camera and compare held and inventory views."""
from argparse import ArgumentParser
import base64
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
from frontline_render_check import OPEN
from prismline_art import LOAD
import verify_web_package as package


# Fixed Coalclay camera. Capture the actual held sprite on transparent
# canvas first, so scenery changes cannot masquerade as an updated model.
CAPTURE = """async () => {
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const {devicePortrait}=await import('/assets/loadout/ui/device-portrait.js');
  const {selectedProp}=await import('/loadout-model.js');
  const canvas=(width,height)=>Object.assign(document.createElement('canvas'),{width,height});
  const player={id:'C1',team:'cyan',modelId:'fitter',spawnSequence:1,x:-15,y:0,z:-8,
    yaw:Math.PI/2,pulseSequence:0,landingSequence:0,grounded:true,lastLongUse:null};
  view.canvas.style.cssText='width:1440px;height:810px;display:block';
  view.render(player,[],player.yaw,1000,false,[],[],[],null);
  if(view.canvas.width!==1440||view.canvas.height!==810||view.depot.gl.getError())throw Error('camera');
  const world=canvas(1440,810);
  world.getContext('2d').drawImage(view.canvas,0,0);
  const digest=async pixels=>{
    const bytes=await crypto.subtle.digest('SHA-256',pixels);
    return Array.from(new Uint8Array(bytes),x=>x.toString(16).padStart(2,'0')).join('');
  };
  const results={};
  for(const slot of [20,30]){
    const {key,name}=playableTiles.find(t=>t.slot===slot);
    for(const painted of [false,true]){
      const skin=painted?finishFamily(key).finishes[0].id:key+'-base';
      const p={...player,activeSlot:slot,activeSkinId:skin,deviceKey:key};
      const held=new HeldDeviceView(),hands=canvas(1440,810),ctx=hands.getContext('2d');
      const kick=held.observe(p,10),frame=held.frame(ctx,p,10,1,kick);
      held.draw(ctx,p,10,1,kick,frame);
      const pixels=ctx.getImageData(0,0,1440,810).data;
      let area=0;
      for(let i=3;i<pixels.length;i+=4)if(pixels[i]>=96){
        const k=i>>2,x=k%1440,y=Math.floor(k/1440);
        if((x-720)**2+(y-405)**2<100)throw Error('centre obstruction '+skin);
        area++;
      }
      const art=selectedProp(slot,skin,0),portrait=devicePortrait(art,704,360);
      if(area<9000||art.mesh.id!==(painted?skin:key)||frame.sprite.scale!==720)
        throw Error('foreground '+skin);
      const result=canvas(720,858),r=result.getContext('2d');
      r.fillStyle='#19242d';r.fillRect(0,0,720,858);
      for(const layer of [world,hands])r.drawImage(layer,720,328,720,482,0,0,720,482);
      const card=canvas(704,360);
      card.getContext('2d').putImageData(new ImageData(portrait.pixels,704,360),0,0);
      r.fillStyle='#aaa9a6';r.fillRect(8,490,704,360);
      r.drawImage(card,8,490);
      results[skin]={slot,name,area,tip:frame.sprite.longTip,faces:art.mesh.faces.length,
        held:await digest(pixels),portrait:await digest(portrait.pixels),image:result.toDataURL()};
    }
  }
  return results;
}"""

PAIR = """async ({name,skin,images})=>{
  const sheet=document.createElement('canvas'),ctx=sheet.getContext('2d');
  sheet.width=1448;sheet.height=920;
  ctx.fillStyle='#19242d';ctx.fillRect(0,0,1448,920);
  for(const [index,src] of images.entries()){
    const image=new Image();image.src=src;await image.decode();
    const x=index*728;
    ctx.drawImage(image,x,62);
    ctx.font='bold 21px Segoe UI';ctx.fillStyle=index?'#8bded1':'#ebc487';
    ctx.fillText(index?'AFTER':'BEFORE',x+22,39);
    ctx.fillStyle='#eef3f6';ctx.fillText(name,x+145,39);
    ctx.fillStyle='#afbfc9';ctx.font='17px Segoe UI';ctx.fillText(skin,x+350,39);
  }
  return sheet.toDataURL('image/webp',.98).split(',')[1];
}"""


def capture(browser, game):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        with package.local_game(root, game, package.environment(root)) as server:
            page = browser.new_page(viewport=dict(width=1440, height=810))
            page.goto(f'http://127.0.0.1:{server.port}/health')
            page.evaluate(OPEN)
            revision = page.evaluate(LOAD, 'gyumri')
            samples = page.evaluate(CAPTURE)
            page.close()
    return dict(server=package.sha((game/package.DLL).read_bytes()), revision=revision, samples=samples)


def compare(before, after, out):
    out.mkdir(parents=True, exist_ok=False)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        old, new = capture(browser, before), capture(browser, after)
        assert old['revision'] == new['revision']
        assert old['samples'].keys() == new['samples'].keys()
        assert {'galil-ar-base', 'r8-revolver-base'} <= old['samples'].keys()
        page = browser.new_page()
        for skin, a in old['samples'].items():
            b = new['samples'][skin]
            assert a['slot'] == b['slot'] and a['name'] == b['name']
            assert a['tip'] == b['tip'] and len(b['tip']) == 2, skin
            assert a['held'] != b['held'] and a['portrait'] != b['portrait'], skin
            if skin.endswith('-base'):
                assert b['faces'] <= 1400, skin
            images = [a.pop('image'), b.pop('image')]
            picture = page.evaluate(PAIR, dict(name=b['name'], skin=skin, images=images))
            (out/f'{skin}.webp').write_bytes(base64.b64decode(picture, validate=True))
            print(skin, a['area'], b['area'], 'held pixels, tip unchanged')
        for build in (old, new):
            for key in ('held', 'portrait'):
                assert len({r[key] for r in build['samples'].values()}) == 4
        report = dict(chrome=browser.version, world='gyumri', before=old, after=new)
        (out/'results.json').write_bytes((json.dumps(report, indent=2)+'\n').encode())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for key in ('before', 'after', 'out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    package.require(__debug__, 'Use Python assertions')
    compare(args.before.resolve(), args.after.resolve(), args.out.resolve())
