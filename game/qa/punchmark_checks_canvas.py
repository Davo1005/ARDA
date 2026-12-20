"""Measure the software fallback on the same turn and step cameras as WebGL."""
import json
from pathlib import Path
from sys import argv
from quillbend_checks_masks import OPEN, SETUP_INK, sync_playwright, write

PREPARE = """async () => {
  const {SoftwareWorld}=await import('/world-renderer.js');
  const {worldTriangles}=await import('/depot-renderer.js');
  const scene=view.scene;
  const quill=scene.meshes.find(m=>m.id==='ink-quill');
  const upper=quill.faces.filter(f=>quill.vertices[f.indices[0]][1]>0);
  const raw={...scene,meshes:scene.meshes.map(m=>m===quill?{...m,faces:upper}:m)};
  const canvas=document.createElement('canvas');
  canvas.width=480;canvas.height=270;
  const ctx=canvas.getContext('2d');
  const plain=new SoftwareWorld(worldTriangles(raw,'melbourne'));
  const painted=new SoftwareWorld(worldTriangles(scene,'melbourne'));
  window.comparePaint=async config=>{
    const camera=config.camera;
    const results=[];
    for(const target of config.targets){
      const rival={...target,id:'target',modelId:config.model,y:0,yaw:config.heading,team:config.targetTeam,
        grounded:true,walkAmount:config.amount,walkPhase:config.phase,activeSlot:config.slot};
      for(const sw of [plain,painted])sw.draw(ctx,camera,[rival],camera.yaw,4500,337.5,cornerEye(camera),[],view.floorAt.heightAt);
      let ground=0,appearance=0,lost=0,gained=0,visible=0;
      const bytes=new Uint8Array(plain.depth.length);
      for(let j=0;j<bytes.length;j++){
         ground+=plain.staticDepth[j]!==painted.staticDepth[j];
         appearance+=plain.staticPixels[j]!==painted.staticPixels[j];
         const before=plain.depth[j]>plain.staticDepth[j], after=painted.depth[j]>painted.staticDepth[j];
         lost+=before&&!after;gained+=!before&&after;
         visible+=before;bytes[j]=before;
      }
      const digest=await crypto.subtle.digest('SHA-256',bytes);
      results.push({ground,appearance,lost,gained,visible,reference:Array.from(new Uint8Array(digest),
         v=>v.toString(16).padStart(2,'0')).join('')});
    }
    return results;
  };
  return {total:quill.faces.length,upper:upper.length,decals:quill.faces.filter(f=>f.decal).length};
}"""


def run(url,root,stage):
    inputs=json.loads((root/'before-masks.json').read_bytes())
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        page=chrome.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        rev=page.evaluate(SETUP_INK,[])['revision']
        faces=page.evaluate(PREPARE)
        rows={k:page.evaluate('config=>comparePaint(config)',entry['config'])
              for k,entry in inputs['results'].items() if k.startswith(('turn/','step/'))}
        stats={name:sum(r[name] for items in rows.values() for r in items)
               for name in ('ground','appearance','visible','lost','gained')}
        stats['changed']=sum(bool(r['lost'] or r['gained']) for group in rows.values() for r in group)
        stats['count']=sum(len(group) for group in rows.values())
        print(stage,rev[:12],faces,stats)
        write(root/(stage+'-canvas.json'),dict(revision=rev,faces=faces,stats=stats,rows=rows))


if __name__=='__main__':run(argv[1],Path(argv[2]),argv[3])
