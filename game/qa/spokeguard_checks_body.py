"""Check torso visibility with bystanders at each of the 200 workshop centre shots."""
import json
import math
from pathlib import Path
from sys import argv

from goldspoke_checks_crossfire import MASK, OPEN, LOAD, PAIRS, sync_playwright, write


SOFTWARE = """async () => {
  const {SoftwareWorld}=await import('/world-renderer.js');
  const {worldTriangles}=await import('/depot-renderer.js');
  const ctx=document.createElement("canvas").getContext("2d");
  ctx.canvas.width=360; ctx.canvas.height=204;
  const sw=new SoftwareWorld(worldTriangles(view.scene,"montreal"));
  window.measureBody=({camera,others,target})=>{
    const paint=actors=>sw.draw(ctx,camera,actors,camera.yaw,4500,255,boardingEyeHeight(camera),[],view.floorAt.heightAt);
    paint(others);
    const occupied=sw.depth.slice();
    paint([...others,target]);
    let count=0;
    for(let i=0;i<occupied.length;i++) if(sw.depth[i]>occupied[i]) count++;
    return count;
  };
}"""


def run(url,root,stage):
    shots=json.loads((root/f"{stage}-damage.json").read_bytes())
    rows={}
    def suppress(route):
        response=route.fetch()
        src=response.text()
        original="base.faces.concat(faces)"
        assert src.count(original)==1
        # Drop the hand attachment only. Keep the full animated arm and the vest.
        change="item===prop?(window.hiddenProps=(window.hiddenProps||0)+1,base.faces):"+original
        route.fulfill(response=response,body=src.replace(original,change))
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.route('**/loadout-model.js*',suppress)
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        info=page.evaluate(LOAD,'montreal')
        assert info['revision']==shots['mapRevision']
        page.evaluate(SOFTWARE)
        for key,outcomes in shots['local'].items():
            group,i,target,stance=key.split('/')
            if group not in ('stand','bench'): continue
            observer,rival=('c1','a1') if target=='a' else ('a1','c1')
            actors={team[0]+str(i+1):dict(**p,team=team,id=team[0]+str(i+1),modelId='wayfinder',
                grounded=True,crouching=False,y=0,walkAmount=0,walkPhase=0,activeSlot=19)
                for team,spawns in info['spawns'].items() for i,p in enumerate(spawns)}
            for seat,(x,z) in zip(('c1','a1'),PAIRS[group+'/'+i],strict=True):
                actors[seat].update(x=x,z=z)
            camera,actor=actors.pop(observer),actors.pop(rival)
            camera.update(yaw=math.atan2(actor['x']-camera['x'],actor['z']-camera['z']),crouching=stance[0]=='C')
            actor['crouching']=stance[1]=='C'
            params=dict(camera=camera,target=actor,others=list(actors.values()))
            counts=[page.evaluate(MASK,dict(**params,smooth=setting)) for setting in (False,True)]
            canvas=page.evaluate('data=>measureBody(data)',params)
            rows[key]=dict(ordinary=counts[0],smooth=counts[1],canvas=canvas)
            if outcomes[8]=='*':
                assert min([*counts[0],*counts[1],canvas])>0,key
        assert page.evaluate('window.hiddenProps')>0 and len(rows)==200
    write(root/f'{stage}-body.json',dict(revision=info['revision'],rows=rows))
    print('200 body-only workshop probes',stage)


if __name__=='__main__':
    run(argv[1],Path(argv[2]),argv[3])
