// Match both releases and the isolated northern inlay. The sampled strips
// cover the complete width and depth of each rack at two torso heights.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {indexScene,sub} from './ParallaxArrivals/scene_segments.mjs';

const [oldFolder,newFolder,action]=process.argv.slice(2);
const root=new URL('../verification/arda-worlds/stitchrail/',import.meta.url);
const read=p=>JSON.parse(readFileSync(new URL(p,root)));
const asset=(folder,name)=>pathToFileURL(resolve(folder,'wwwroot/assets',name));
const script=folder=>asset(folder,'worlds/cinder-library/marbling.js');
const hash=s=>createHash('sha256').update(s).digest('hex');
const mapPath='maps/cinder-library.json';
const map=JSON.parse(readFileSync(asset(newFolder,mapPath)));
assert.deepEqual(map,JSON.parse(readFileSync(asset(oldFolder,mapPath))));
const before=(await import(script(oldFolder))).buildMarbling();
const after=(await import(script(newFolder))).buildMarbling();
const prior=read('../boundleaf/fit.json');
const fixedFaces=before.faces.length-prior.addedFaces;
const fixedVertices=before.vertices.length-prior.addedVertices;
assert.equal(before.id,after.id);
// Includes every comb stroke, peg, sheet, curl and the original radio stamp.
assert.deepEqual(after.faces.slice(0,fixedFaces),before.faces.slice(0,fixedFaces));
assert.deepEqual(after.vertices.slice(0,fixedVertices),before.vertices.slice(0,fixedVertices));

const west=map.blocks.find(b=>b.id==='endpaper-west-rack');
const north=map.blocks.find(b=>b.id==='endpaper-north-rack');
const inside=(b,[x,y,z])=>Math.abs(x-b.x)<=b.w/2+1e-8 && Math.abs(z-b.z)<=b.d/2+1e-8 && y>=0 && y<=b.h;
const start=after.vertices.findIndex((p,i)=>i>=fixedVertices&&inside(west,p));
const first=after.faces.findIndex(f=>f.indices[0]>=start);
assert(start>fixedVertices&&first>fixedFaces);
let triangles=0;
for(let i=fixedFaces;i<after.faces.length;i++){
  const points=after.faces[i].indices.map(j=>{
    assert(j>=fixedVertices && (i<first)===(j<start));
    const v=after.vertices[j];
    assert(inside(i<first?north:west,v));
    return v;
  });
  for(let j=1;j<points.length-1;j++){
    const [a,b,c]=sub(points[j],points[0]),[d,e,f]=sub(points[j+1],points[0]);
    assert(Math.hypot(b*f-c*e,c*d-a*f,a*e-b*d)>1e-10);
    triangles++;
  }
}
const inlay={id:after.id,faces:after.faces.slice(0,first),vertices:after.vertices.slice(0,start)};
const source=readFileSync(script(newFolder),'utf8');
// Rebuild the intermediate file from its unchanged outer sections. Keep
// Boundleaf's original line endings for a byte-exact revision comparison.
const base=readFileSync(script(oldFolder),'utf8');
const pilot=base.slice(0,base.indexOf('// The binders hang'))+
  source.slice(source.indexOf('// A flush inlay'),source.indexOf('// The two prints'))+
  base.slice(base.indexOf('export function buildMarbling()'));
const hashes={before:hash(readFileSync(script(oldFolder))),inlay:hash(pilot),after:hash(source)};
assert.equal(hashes.before,prior.hashes.after);
assert.equal(hashes.inlay,'460bdccd72a5889c0d82049555748e96a3719ae142c79f84d476076b57548cf7');
if(action==='pilot'){
  // Output only the intermediate source to stdout for an isolated rebuild.
  process.stdout.write(pilot);
  process.exitCode=0;
}else{
  check();
}

function scan(mesh){
  const {cast}=indexScene({meshes:[mesh],instances:[
    {mesh:mesh.id,position:[0,0,0],rotationY:0,scale:[1,1,1]}
  ]});
  const report={};
  for(const id of ['endpaper-north-rack','endpaper-west-rack']){
    const {x,z,w,d}=map.blocks.find(b=>b.id===id);
    const rows=report[id]={};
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
  return report;
}

function check(){
  const oldSpan=read('../boundleaf/span.json').racks;
  const atlas=read('atlas.json').sectors['cinder-library'];
  const versions={before:atlas.before,inlay:read('inlay/timing.json').versions.after,after:atlas.after};
  const counts={},racks={};
  for(const [stage,model] of Object.entries({before,inlay,after})){
    counts[stage]={faces:model.faces.length,vertices:model.vertices.length,
      triangles:model.faces.reduce((n,f)=>n+f.indices.length-2,0)};
    racks[stage]=scan(model);
  }
  assert.deepEqual(racks.before,oldSpan);
  assert.deepEqual(racks.inlay,oldSpan);
  assert.deepEqual(racks.after[north.id],oldSpan[north.id]);
  for(const r of Object.values(racks.after[west.id]))assert.equal(r.open,0);
  const result={hashes,versions,mesh:after.id,counts,triangles,fixedFaces,fixedVertices,racks};
  if(action==='record')writeFileSync(new URL('fit.json',root),JSON.stringify(result,null,2)+'\n');
  assert.deepEqual(read('fit.json'),result);
  console.log(counts,'Both racks clear of gaps in final span scan.');
}
