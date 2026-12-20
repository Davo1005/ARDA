"""Private end-cap study in two browser tabs, using the same Sunletter controls."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
from unittest.mock import patch

import foilmark_parallax as tour

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/foilmark'
PILOT = """
import {face} from "../../depot/geometry.js";

// Open the backing around the seat. Replace the coplanar rubber face with
// a bevel, then repeat the three gold triangles over three equal mirrors.
function trailEnd(m){
  const start=m.faces.length;
  function remove(material){
    const i=m.faces.findIndex(f=>f.material===material &&
      f.indices.every(i=>{const [x,y]=m.vertices[i];return x===.5&&y>.11}));
    if(i<0)throw Error("Missing mirror cap");
    return m.faces.splice(i,1)[0].indices.map(i=>m.vertices[i]);
  }
  const steel=remove("flSteel"),rubber=remove("flRubber");
  const bed=rubber.map(([x,y,z])=>[.498,.511+(y-.511)*.91,z*.92]);
  for(let i=0;i<4;i++){
    const j=(i+1)%4;
    face(m,"flSteel",[steel[i],steel[j],rubber[j],rubber[i]]);
    face(m,"flRubber",[rubber[i],rubber[j],bed[j],bed[i]]);
  }
  face(m,"slInk",bed);
  const tile=(mat,h,...points)=>face(m,mat,points.map(([x,y])=>[.498+h*.00031,.511+y/1.85,-x/.75]));
  for(const k of [-1,0,1]){
    const u=.125*k;
    tile("slGold",1,[u-.055,.028],[u+.055,.028],[u,.139]);
    tile("apBrass",1,[u-.059,-.062],[u-.031,-.125],[u+.031,-.125],[u+.059,-.062],
      [u+.031,.001],[u-.031,.001]);
    tile("apShadow",2,[u-.045,-.062],[u-.023,-.109],[u+.023,-.109],[u+.045,-.062],
      [u+.023,-.015],[u-.023,-.015]);
    tile("apFacet",3,[u-.045,-.062],[u+.023,-.015],[u-.023,-.015]);
  }
  window.trialRack={before:start,after:m.faces.length};
}
"""
INSPECT="""()=>{
  const {scene,layout}=window.sunletterView;
  const rack=scene.meshes.find(m=>m.id==='frontline-screen-2');
  const path=scene.meshes.find(m=>m.id==='parallax-alignment');
  const block=scene.instances.find(m=>m.mesh===rack.id);
  const index=layout.blocks.findIndex(b=>b.x===block.position[0]&&b.z===block.position[2]);
  if(!window.trialRack || rack.faces.some(f=>!scene.materials[f.material]))
    throw Error('Missing pilot or finish');
  return {...window.trialRack,blockIndex:index,
    trailMarkers:path.faces.filter(f=>f.material==='apPath').length};
}"""


def override(route):
    response=route.fetch()
    body=response.text()
    start='    const lens=models.find'
    assert body.count(start)==1
    route.fulfill(response=response,body=PILOT+body.replace(start,'    trailEnd(screen);\n'+start))


class Trial:
    def __init__(self,browser):
        self.browser=browser

    def new_page(self,**kwargs):
        page=self.browser.new_page(**kwargs)
        page.route('**/observatory/sunletter.js*',override)
        return page


def capture(url,out):
    out.mkdir(exist_ok=True,parents=True)
    original=json.loads((ROOT/'parallax/photos.json').read_bytes())
    with tour.sync_playwright() as pw,patch.object(tour,'TARGET',INSPECT):
        with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            results=[]
            for control in original['runs']:
                result,model=tour.capture(Trial(browser),url.rstrip('/'),out,control['width'],control['height'])
                assert result['revision']==control['revision'] and model['after']==model['before']+19
                for a,b in zip(control['frames'],result['frames'],strict=True):
                    assert all(a[k]==b[k] for k in ('camera','clue','file','step','frame'))
                    assert sha256((out/b['file']).read_bytes()).hexdigest()==b['sha256']
                results.append(result)
            info=dict(rack=model,runs=results,chrome=browser.version)
            (out/'trial.json').write_bytes((json.dumps(info,ensure_ascii=False,indent=2)+'\n').encode())
            print(model)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('url')
    ap.add_argument('--out',type=Path,default=ROOT/'mirror')
    options=ap.parse_args()
    capture(options.url,options.out)
