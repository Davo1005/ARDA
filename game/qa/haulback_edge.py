"""Replay Cloudbell turn masks against uncut, carved and inlaid hall surfaces."""
import gzip
import hashlib
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright
from coalclay_motion_check import OPEN, write, load
from wildleaf_visibility import probe_path, local_views, VIEWS

WORLD = "cloudbell-conservatory"
HALL = "cloudbell-glass-seed-hall"
OLD = Path("game/verification/arda-worlds")
EXPERIMENT = """    // Retain the large floor triangles under the inlay. The brass and glass
    // sit 3 mm into the 6 mm joint between the tile and grout surfaces.
    if(f.material==="seedTile"){
      const insert={vertices:hall.vertices.slice(0,4),faces:[f]};
      paint(insert,f,0,2,marks);
      for(const patch of insert.faces){
        if(patch.material==="seedTile")continue;
        face(hall,patch.material,patch.indices.map(i=>{
          const [x,y,z]=insert.vertices[i];
          return [x,y+.003,z];
        }));
      }
    }"""
TRIAL = """async ([world,id,q,src])=>{
  const scene=view.scene,hall=scene.meshes.find(m=>m.id===id);
  const base={...hall,faces:hall.floorFaces,vertices:hall.vertices.slice(0,1+Math.max(...hall.floorFaces.flatMap(f=>f.indices)))};
  let m=hall;
  if(src==='old') m=base;
  else if(src){
    const js=src.replace('"../../depot/geometry.js"',JSON.stringify(location.origin+'/assets/depot/geometry.js'))+'\\nexport {tiles};';
    const url=URL.createObjectURL(new Blob([js],{type:"text/javascript"}));
    const mod=await import(url); URL.revokeObjectURL(url);
    const models=[base];mod.tiles(models);m=models[0];
  }
  view.depot.setScene({...scene,meshes:scene.meshes.map(b=>b.id===id?m:b)},world);
  return {faces:m.faces.length,rows:Object.fromEntries(Object.entries(q).map(([k,p])=>[k,stepSample(p).v]))};
}"""


PROBE = """  window.alphaFingerprint=async q=>{
    const {mask,control}=alphaAt(q),box=control.box,packed=[];
    for(let i=0;i<mask.length/4;i++){
      const a=mask[4*i+3];
      if(a) packed.push(256*(box[0]+i%box[2]+width*(box[1]+Math.floor(i/box[2])))+a);
    }
    const hash=await crypto.subtle.digest('SHA-256',new Uint32Array(packed));
    return Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('');
  };
  window.stepPhoto="""

def main(url, folder, work):
    work.mkdir(parents=True,exist_ok=True)
    src=(folder/f'wwwroot/assets/worlds/{WORLD}/wayfern.js').read_text('utf-8-sig')
    assert src.count('    paint(hall,f,0,2,marks);')==1
    variant=src.replace('    paint(hall,f,0,2,marks);', EXPERIMENT)
    centred=variant.replace('8+u*c-v*s,3+u*s+v*c','8+(side>0?1.30+.30*u:u)*c-v*s,3+u*s+(side>0? .62*v:v)*c')
    options={
        'carved':'', 'control':'old',
        'tileOnly':variant.replace('    }\n  }\n}\n\nfunction cabinet', '    }else paint(hall,f,0,2,marks);\n  }\n}\n\nfunction cabinet'),
        'insert':variant,
        'offset':variant.replace('3+u*s+v*c','3+u*s+(side>0? .54+.29*v:v)*c'),
        'centred':centred
    }
    for key, source in list(options.items())[2:]:
        (work/f'{key}.js').write_text(source,encoding='utf8')
    risks=load(OLD/'wayfern/checks/regression.json')['cloudbell']['masks']['detail']
    equipment=json.loads(gzip.decompress((OLD/'petal/motion/poses.json.gz').read_bytes()))
    history=json.loads(gzip.decompress((OLD/'petal/motion/samples.json.gz').read_bytes()))
    assert len(risks)==21
    assert '1.30+.30*u' in centred and len(set(options.values()))==6
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        poses = None
        results=[]
        sweep=[]
        for mode,(width,height,smooth) in VIEWS.items():
            page=browser.new_page(viewport=dict(width=width,height=height))
            page.goto(url.rstrip('/')+'/health')
            rev=page.evaluate(OPEN.replace('gyumri',WORLD))
            assert rev == load(OLD/'wayfern/checks/regression.json')['releases'][1]['mapRevision']
            page.evaluate(probe_path().read_text('utf-8-sig').replace('window.stepPhoto=',PROBE),dict(width=width,height=height,smooth=smooth))
            if poses is None:
                poses,_=local_views(page,equipment)
            keys={r['key']:r for r in risks if r['mode']==mode}
            assert all(history[mode][k]['after']['bodyHash']==v['before']['bodyHash'] for k,v in keys.items())
            for name,source in options.items():
                batch=page.evaluate(TRIAL,[WORLD,HALL,{},source])
                diff=[]
                rows=page.evaluate("async rows=>Object.fromEntries(await Promise.all(Object.entries(rows).map(async ([k,p])=>[k,await alphaFingerprint(p)])))",{k:poses[k] for k in keys})
                for k,h in rows.items():
                    if h!=keys[k]['before']['bodyHash']:
                        diff.append(k)
                    if name=='carved':
                        assert h==keys[k]['after']['bodyHash'],(k,h)
                results.append(dict(mode=mode,trial=name,faces=batch['faces'],count=len(keys),changes=diff,hashes=rows))
                print(mode,name,len(diff),flush=True)
            write(work/'findings.json',dict(revision=rev,version=browser.version,results=results,sweep=sweep))
            # The final trial is still installed. Compare the nine-site archive in
            # small batches, retaining a digest over all actor keys and all hashes.
            assert name=='centred' and len(poses)==2208
            extra=list(poses)
            current={}
            for i in range(0,len(extra),48):
                q={k:poses[k] for k in extra[i:i+48]}
                current.update(page.evaluate("async rows=>Object.fromEntries(await Promise.all(Object.entries(rows).map(async ([k,p])=>[k,await alphaFingerprint(p)])))",q))
            changes=[k for k,h in current.items() if h!=history[mode][k]['after']['bodyHash']]
            digest=hashlib.sha256(json.dumps(current,sort_keys=True).encode()).hexdigest()
            print(mode,len(extra),len(changes),changes[:8],flush=True)
            sweep.append(dict(mode=mode,trial='centred',count=len(extra),first=extra[0],last=extra[-1],changes=changes,sha256=digest))
            write(work/'findings.json',dict(revision=rev,version=browser.version,results=results,sweep=sweep))
            page.close()


def verify(work):
    """Check the complete archived evidence without launching the game or browser."""
    findings = load(work / 'findings.json')
    geometry = load(work / 'triangle.json')
    reference = load(OLD / 'wayfern/checks/regression.json')
    assert findings['revision'] == reference['releases'][1]['mapRevision']
    risks = reference['cloudbell']['masks']['detail']
    equipment = json.loads(gzip.decompress((OLD/'petal/motion/poses.json.gz').read_bytes()))
    samples = json.loads(gzip.decompress((OLD/'petal/motion/samples.json.gz').read_bytes()))
    sites = {row['id'] for row in equipment['sites']}
    totals = dict(carved=21, control=0, tileOnly=10, insert=3, offset=0, centred=0)
    counts = dict.fromkeys(totals, 0)
    assert len(findings['results']) == len(totals) * len(VIEWS)
    assert len(findings['sweep']) == len(VIEWS)
    for mode in VIEWS:
        controls = {row['key']:row for row in risks if row['mode'] == mode}
        trials = {row['trial']:row for row in findings['results'] if row['mode'] == mode}
        assert trials.keys() == totals.keys()
        for trial, row in trials.items():
            assert row['count'] == len(controls) and row['hashes'].keys() == controls.keys()
            assert row['faces'] == geometry['trials'][trial]['faces']
            changes = [k for k, h in row['hashes'].items() if h != controls[k]['before']['bodyHash']]
            assert row['changes'] == changes
            counts[trial] += len(changes)
            if trial == 'carved':
                assert all(h == controls[k]['after']['bodyHash'] for k,h in row['hashes'].items())
            else:
                assert geometry['key'] not in changes
        before = {k:r['after']['bodyHash'] for k,r in samples[mode].items() if k.split('/')[0] in sites}
        assert all(before[k] == row['before']['bodyHash'] for k,row in controls.items())
        digest = hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest()
        sweep, = [row for row in findings['sweep'] if row['mode'] == mode]
        assert sweep['trial'] == 'centred' and sweep['count'] == len(before) == 2208
        assert sweep['changes'] == [] and sweep['sha256'] == digest
    assert counts == totals
    print('Verified all 21 masks in six trials and 6,624 centred approach masks.')


if __name__ == '__main__':
    if sys.argv[1:2] == ['--verify']:
        verify(Path(sys.argv[2]))
    elif len(sys.argv) == 4:
        main(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        raise SystemExit('haulback_edge.py URL PUBLICATION WORK | --verify REPORT')
