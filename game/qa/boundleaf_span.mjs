// Scan the complete width and depth of each rack, including the spaces
// between test strips. This is geometry sampling, not a server damage test.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {indexScene} from './ParallaxArrivals/scene_segments.mjs';

const [folder,action]=process.argv.slice(2);
const assets=pathToFileURL(resolve(folder,'wwwroot/assets')+'/');
const map=JSON.parse(readFileSync(new URL('maps/cinder-library.json',assets)));
const src=new URL('worlds/cinder-library/marbling.js',assets);
const mesh=(await import(src)).buildMarbling();
const {cast}=indexScene({meshes:[mesh],instances:[
  {mesh:mesh.id,position:[0,0,0],rotationY:0,scale:[1,1,1]}
]});
const report={marbling:createHash('sha256').update(readFileSync(src)).digest('hex'),racks:{}};
for(const id of ['endpaper-north-rack','endpaper-west-rack']){
  const {x,z,w,d}=map.blocks.find(b=>b.id===id);
  const rows=report.racks[id]={};
  for(const height of [1.21,.83])for(const axis of ['width','depth']){
    const width=axis==='width',n=Math.round(1000*(width?w:d));
    const gaps=[];
    let open=0;
    for(let i=0;i<n;i++){
      const shift=(i+.5-n/2)*.001;
      const point=s=>width?[x+shift,height,z+s*(d/2+.55)]:[x+s*(w/2+.55),height,z+shift];
      const a=point(-1),b=point(1);
      const hits=cast(a,b);
      assert.equal(Boolean(hits.length),Boolean(cast(b,a).length));
      if(hits.length)continue;
      const start=i-n/2;
      if(gaps.at(-1)?.[1]===start)gaps.at(-1)[1]++;
      else gaps.push([start,start+1]);
      open++;
    }
    rows[axis+'-'+height]={rays:n,open,gaps};
  }
}
const dest=new URL('../verification/arda-worlds/boundleaf/span.json',import.meta.url);
if(action==='record')writeFileSync(dest,JSON.stringify(report,null,2)+'\n');
assert.deepEqual(JSON.parse(readFileSync(dest)),report);
console.log(JSON.stringify(report.racks));
