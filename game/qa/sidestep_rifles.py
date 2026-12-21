"""Render fixed first-person and profile views from the two installed packages."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import base64
import json

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN
from prismline_art import LOAD
import verify_web_package as package

JS="""async ({world,painted,slots})=>{
 const {HeldDeviceView}=await import('/loadout-view.js');
 const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
 const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
 const {devicePortrait}=await import('/assets/loadout/ui/device-portrait.js');
 const {selectedProp}=await import('/loadout-model.js');
 const h=810,w=1440,c=document.createElement('canvas'),ctx=c.getContext('2d');
 c.width=w;c.height=h;
 const sheet=document.createElement('canvas'),s=sheet.getContext('2d');
 sheet.width=1440;sheet.height=890;
 const v=new HeldDeviceView(),results={};
 const viewer={id:'C1',team:'cyan',modelId:'fitter',spawnSequence:1,x:-15,y:0,z:-8,
   yaw:Math.PI/2,pulseSequence:0,landingSequence:0,grounded:true,lastLongUse:null,
   longAmmo:{capacity:12,loaded:9,reserve:32,reloading:false,reloadRemainingMs:0,reloadDurationMs:1000}};
 if(world){
    view.canvas.style.cssText='width:1440px;height:810px;display:block';
    view.render(viewer,[],viewer.yaw,1000,false,[],[],[],null);
 }
 for(const [i,slot] of slots.entries()){
   const tile=playableTiles.find(t=>t.slot===slot),key=tile.key,id=painted?finishFamily(key).finishes[0].id:key+'-base';
   const p={...viewer,activeSlot:slot,activeSkinId:id,deviceKey:key};
   v.observe(null,0);
   if(world)ctx.drawImage(view.canvas,0,0,w,h);
   else{ctx.fillStyle='#888681';ctx.fillRect(0,0,w,h)}
   const kick=v.observe(p,10),f=v.frame(ctx,p,10,1,kick);
   v.draw(ctx,p,10,1,kick,f);
   results[slot]=c.toDataURL('image/webp',.99);
   const art=selectedProp(slot,id,0),preview=devicePortrait(art,704,360);
   const card=document.createElement('canvas');
   card.width=704;card.height=360;
   card.getContext('2d').putImageData(new ImageData(preview.pixels,704,360),0,0);
   s.fillStyle='#202931';s.fillRect(i*720,0,720,890);
   s.drawImage(c,720,328,720,482,i*720,0,720,482);
   s.fillStyle='#deb672';s.font='bold 19px Segoe UI';s.fillText(tile.name+'     /     '+(painted?id:'BASE'),i*720+22,517);
   s.fillStyle='#a5a5a0';s.fillRect(i*720+8,529,704,360);
   s.drawImage(card,i*720+8,529);
   results[slot+'Info']={name:tile.name,vertices:art.mesh.vertices.length,faces:art.mesh.faces.length,tip:f.sprite.longTip};
 }
 results['sheet']=sheet.toDataURL('image/webp',.99);
 return results;
}"""

def capture(browser, game, out, proof, slots=(33,19)):
    receipt = json.loads(proof.read_bytes())
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        expected, name = line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game)
        assert sha256((game/name).read_bytes()).hexdigest()==expected
    assert sha256((game/'SHA256SUMS').read_bytes()).hexdigest()==receipt['inventorySha256']
    out.mkdir(exist_ok=False, parents=True)
    data=dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
              world="gyumri",revision=receipt['worlds']['gyumri'],art={},images={})
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        with package.local_game(work,game,package.environment(work)) as server:
            for label in ('base','painted'):
                page=browser.new_page(viewport=dict(width=1440,height=810))
                page.goto(f'http://127.0.0.1:{server.port}/health')
                page.evaluate(OPEN)
                assert page.evaluate(LOAD,'gyumri')==data['revision']
                result=page.evaluate(JS, dict(world=True,painted=label=='painted',slots=slots))
                for slot in map(str, slots):
                    model=result.pop(slot+'Info')
                    if label=='base':
                        assert model['faces']<=1400
                    data['art'][label+'-'+slot]=model
                for name,image in result.items():
                    assert name in ('sheet',*map(str, slots)) and image.startswith('data:image/webp;base64,')
                    path=out/(label+'-'+name+'.webp')
                    raw=base64.b64decode(image.split(',')[1],validate=True)
                    path.write_bytes(raw)
                    data['images'][path.name]=sha256(raw).hexdigest()
                page.close()
    (out/'rifles.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
    return data


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('old',type=Path)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--checkpoint',choices=('sidestep','lockback','sable','hinge','keyslot','tumbler','ratchet'),default='sidestep')
    args=parser.parse_args()
    previous,slots={
        'sidestep':('eyepiece',(33,19)),
        'lockback':('sidestep',(22,29)),
        'sable':('lockback',(24,23)),
        'hinge':('sable',(18,31)),
        'keyslot':('hinge',(25,26)),
        'tumbler':('keyslot',(32,21)),
        'ratchet':('tumbler',(28,34)),
    }[args.checkpoint]
    proofs=Path(__file__).resolve().parents[1]/'verification/arda-worlds'
    package.require(__debug__ and not args.out.exists(),'Use assertions and fresh outputs')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        old=capture(browser,args.old.resolve(),args.out/'before',proofs/previous/'player.json',slots)
        new=capture(browser,args.game.resolve(),args.out/'after',proofs/args.checkpoint/'player.json',slots)
        assert old['revision']==new['revision']
        for key,model in new['art'].items():
            original=old['art'][key]
            assert model['name']==original['name'] and model['tip']==original['tip']
            if key.startswith('painted'):
                base=key.replace('painted','base')
                if args.checkpoint=='hinge':
                    from lockback_check import verify_pistol_mesh
                    verify_pistol_mesh(model['name'],old['art'][base],original,new['art'][base],model)
                elif args.checkpoint=='sable' and key=='painted-23':
                    # The Desert Eagle finish clips its artwork against the triangles
                    # of the new compound slide. Pin the complete meshes on both sides.
                    assert (original['faces'],model['faces'])==(1841,2343)
                    assert (original['vertices'],model['vertices'])==(7521,9571)
                else:
                    assert model['faces']-new['art'][base]['faces']==original['faces']-old['art'][base]['faces']
        assert all(digest!=old['images'][name] for name,digest in new['images'].items())
        print('Verified', *(new['art'][f'base-{i}']['name'] for i in slots), 'base and painted, in both player packages.')
