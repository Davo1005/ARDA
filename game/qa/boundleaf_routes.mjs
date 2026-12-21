// Supplement fixed occupied-room edges with a millimetre contour survey.
import {readFileSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
import {indexScene} from './ParallaxArrivals/scene_segments.mjs';

const [publication,input,output]=process.argv.slice(2);
const assets=pathToFileURL(publication+'/wwwroot/assets/');
const read=path=>JSON.parse(readFileSync(path));
const world='cinder-library';
const {worldScene}=await import(new URL('worlds/'+world+'/scene.js',assets));
const {dressSector}=await import(new URL('frontline-art.js',assets));
const map=read(new URL('maps/'+world+'.json',assets));
const extra=read(new URL('frontlines.json',assets))[world];
const blocks=[...map.blocks,...extra.cover],b=blocks[15];
const scene=dressSector(worldScene,{...map,world,blocks,
  walkSurfaces:[...(map.walkSurfaces??[]),...extra.walkSurfaces]});
const {cast,count}=indexScene(scene);
const rack=read(input);
const samples={};
for(const ray of rack.rays){
  const {side,mm,shooter,low,targetLow,observer:p,rival:q}=ray;
  if(side!=='seam' && mm!==4)continue;
  const name=side+'/'+shooter+'/'+(low?'C':'S')+(targetLow?'C':'S');
  const free=samples[name]=[];
  const xAxis=['seam','east','west'].includes(side);
  const sign=['west','south'].includes(side)?-1:1;
  const origin=side==='seam'?b.x:xAxis?b.x+sign*b.w/2:b.z+sign*b.d/2;
  // Keep the original torso heights and longitudinal foot positions.
  // Translating both centres avoids the sub-2 mm walk tolerance.
  for(let i=-180;i<=180;i++){
    if(i===0 && side!=='seam')continue;
    const at=origin+sign*i*.001;
    const start=xAxis?[at,p.torsoY,p.z]:[p.x,p.torsoY,at];
    const finish=xAxis?[at,q.torsoY,q.z]:[q.x,q.torsoY,at];
    const scale=1-.45/Math.hypot(finish[0]-start[0],finish[2]-start[2]);
    const end=start.map((v,k)=>v+(finish[k]-v)*scale);
    const hit=cast(start,end)[0];
    if(side!=='seam' && i>0){
      assert(!hit,'Blocked outside '+name+' '+i);
    }else if(!hit){
      const span=free.at(-1);
      if(!span || i!==span[1]+1)free.push([i,i]);
      else span[1]=i;
    }else assert.equal(hit[0],"cinder-endpaper-marbling");
  }
}
assert.equal(Object.keys(samples).length,40);
const result={revision:rack.mapRevision,count,samples};
writeFileSync(output,JSON.stringify(result)+'\n');
const mm=rows=>rows.flat().reduce((s,[a,b])=>s+b-a+1,0);
console.log('Cinder rack gaps at each of 8 bearings and stances');
for(const part of ['east','west','north','south','seam']){
  const rows=Object.entries(samples).filter(([k])=>k.startsWith(part+'/')).map(([,r])=>r);
  console.log(part,mm(rows),'open samples',JSON.stringify(rows[0]));
}
