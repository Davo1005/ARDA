"""Replay A3 tracking C8, and isolate which surface is behind C3."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from math import atan
import json

import loomshade_routes as routes

OUT=routes.OUT.parent/'edge'
# Private control. Keep the same triangles and change only the far concrete face.
WALL="""
{
  const scene = {...view.scene,meshes:view.scene.meshes.map(m=>m.id==='outer-works-S'?structuredClone(m):m)};
  const block = scene.meshes.find(m=>m.id==='outer-works-S');
  if(block.faces[9].material!=='flConcrete')throw Error('unexpected wall');
  scene.materials={...scene.materials,lsChalk:{color:'#fffaf2'}};
  block.faces[9].material='lsChalk';
  view.scene=scene;
  view.depot.setScene(scene,'opal-viaduct');
}
"""
SERIES="""async poses=>{
  const strip=document.createElement('canvas');
  strip.width=32*21;strip.height=24*4;
  const ctx=strip.getContext('2d',{willReadFrequently:true});
  const rows=[];
  for(const [i,q] of poses.entries()){
    const samples=[];
    for(const [j,exclude] of [[],['c3'],['c8'],['c3','c8']].entries()){
      const v={...q,actors:q.actors.filter(a=>!exclude.includes(a.id))};
      stepPhoto(v);
      ctx.drawImage(view.canvas,164,90,32,24,32*i,24*j,32,24);
      const data=ctx.getImageData(32*i,24*j,32,24).data;
      samples.push(data);
    }
    const series=[];
    for(let j of [0,2]){
      const diffs=[];
      for(let p=0;p<32*24;p++){
        const delta=Math.max(...[0,1,2].map(c=>Math.abs(samples[j][4*p+c]-samples[j+1][4*p+c])));
        if(delta)diffs.push([p%32+164,Math.floor(p/32)+90,delta]);
      }
      series.push(diffs);
    }
    const rgb=samples.map(m=>[...m.subarray(1600,1603)]);
    rows.push({series,rgb});
  }
  return {rows,photo:strip.toDataURL().split(',')[1]};
}"""


def capture(browser,url,stage):
    page=browser.new_page(viewport=dict(width=640,height=360))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(routes.OPEN)
    rev=page.evaluate(routes.LOAD.replace('view.art.skyline','view.art?.skyline'),'opal-viaduct')
    page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
    if stage=='chalk':
        page.evaluate(WALL)
    book=routes.read(routes.OUT/('before-edge.json.gz' if stage=='before' else 'after-edge.json.gz'))
    assert rev==book['mapRevision']
    poses=routes.samples(page,book,'c3')
    result=dict(revision=rev,records={})
    for mode in ['narrow','smooth']:
        routes.f.prepare(page,routes.MODES[mode])
        for offset in [0,-7]:
            for mark in 'AB':
                sequence=[]
                for t in range(102,123):
                    v=poses[f'c8-a3/{mark}/{t}/a3/SS/c3']
                    cam=v['camera']
                    sequence.append(dict(v,camera=dict(cam,yaw=cam['yaw']+atan(offset/(16*255)))))
                key=f'{mode}-{mark}-{abs(offset)}'
                rec=page.evaluate(SERIES,sequence)
                blob=b64decode(rec.pop('photo'))
                path=OUT/f'{stage}-{key}.png'
                if stage=='after' and (OUT/f'before-{key}.png').read_bytes()==blob:
                    path=OUT/f'before-{key}.png'
                else:
                    path.write_bytes(blob)
                result['records'][key]=dict(rec,file=path.name,sha256=sha256(blob).hexdigest())
        print(stage,mode,flush=True)
    page.close()
    return result


def verify():
    raw=OUT/'records.json.gz'
    data=routes.read(raw)
    assert data['before']['revision']!=data['after']['revision']==data['chalk']['revision']
    assert data['before']['records']==data['after']['records']
    results={}
    for stage,report in data.items():
        for key,rec in report['records'].items():
            assert sha256((OUT/rec['file']).read_bytes()).hexdigest()==rec['sha256']
            assert len(rec['rows'])==21
            focus=rec['rows'][10]
            if key.startswith('narrow') and key.endswith('-7'):
                assert focus['rgb'][:2]==[[39,54,67],[40,55,68]]
                assert focus['series'][0]==[[180,102,1]]
                if stage=='chalk':
                    assert focus['rgb'][3]!=[84,88,90]
                else:
                    assert focus['rgb'][3]==[84,88,90]
            if stage!='after':
                results.setdefault(key,{})[stage]=dict(focus=focus['rgb'],pixels=[len(r['series'][0]) for r in rec['rows']],
                    peak=[max([d[2] for d in r['series'][0]]+[0]) for r in rec['rows']],file=rec['file'])
    return dict(sha256=sha256(raw.read_bytes()).hexdigest(),results=results)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--before')
    parser.add_argument('--after')
    args=parser.parse_args()
    target=OUT/'comparison.json'
    if args.before:
        OUT.mkdir(exist_ok=True)
        data={}
        with routes.sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
            for tag in ('before','after','chalk'):
                data[tag]=capture(browser,args.before if tag=='before' else args.after,tag)
                routes.store(OUT/'records.json.gz',data)
        target.write_bytes((json.dumps(verify(),indent=2)+'\n').encode())
    assert verify()==json.loads(target.read_bytes())
    print('Two assignments, two settings, two offsets and four actor combinations at 21 ticks.')
