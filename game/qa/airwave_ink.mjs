// Compare both halves of every print, every peg and the vat in index order.
// Usage: node game/qa/airwave_ink.mjs .local-check/nightpost-live .local-check/airwave-live
import {readFile,writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';

const source='wwwroot/assets/worlds/cinder-library/marbling.js';
const hashes={},models=[];
for(const [i,folder] of process.argv.slice(2).entries()){
  const path=resolve(folder,source);
  hashes[i?'after':'before']=createHash('sha256').update(await readFile(path)).digest('hex');
  const {buildMarbling}=await import(pathToFileURL(path));
  models.push(buildMarbling());
}
assert.equal(models.length,2);
const [a,b]=models;
assert.equal(a.id,b.id);
const first=b.faces.findIndex((f,i)=>JSON.stringify(f)!==JSON.stringify(a.faces[i]));
const start=b.faces[first].indices[0];
const addedFaces=b.faces.length-a.faces.length;
const addedVertices=b.vertices.length-a.vertices.length;
assert.equal(addedFaces,396);
assert.equal(addedVertices,1596);
assert.deepEqual(b.vertices.slice(0,start).concat(b.vertices.slice(start+addedVertices)),a.vertices);
const tail=b.faces.slice(first+addedFaces).map(f=>({
  ...f,indices:f.indices.map(index=>index-addedVertices)
}));
assert.deepEqual(b.faces.slice(0,first).concat(tail),a.faces);

// Sample the curve at every corner, edge midpoint and triangle centroid.
// Keep the raised gold inside the rack, in front of the original pigments.
let min=Infinity,max=-Infinity,count=0,triangles=0;
function check([x,y,z]){
  const u=.5-(x-4.818)/1.244,v=(1.916-y)/1.112;
  assert(u>0&&u<1&&v>0&&v<1&&z<26.78);
  const printed=26.6+.086-.042*Math.sin(v*1.5)*Math.cos(2*Math.PI*u+.72);
  const d=(z-printed)*1000;
  assert(d>0&&d<10);
  min=Math.min(min,d);
  max=Math.max(max,d);
  count++;
}
for(const {indices} of b.faces.slice(first,first+addedFaces)){
  const points=indices.map(i=>b.vertices[i]);
  points.forEach((p,i)=>{
    check(p);
    check(p.map((x,j)=>(x+points[(i+1)%points.length][j])/2));
  });
  for(let i=1;i<points.length-1;i++){
    const [a,b,c]=[points[0],points[i],points[i+1]];
    assert((b[0]-a[0])*(c[1]-a[1])>(c[0]-a[0])*(b[1]-a[1]));
    check(a.map((x,j)=>(x+b[j]+c[j])/3));
    triangles++;
  }
}
const result={hashes,mesh:b.id,originalFaces:a.faces.length,originalVertices:a.vertices.length,
  first,addedFaces,addedVertices,triangles,samples:count,minMm:+min.toFixed(5),maxMm:+max.toFixed(5)};
console.log(result);
await writeFile(new URL('../verification/arda-worlds/airwave/ink.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
