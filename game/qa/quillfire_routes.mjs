import {indexScene} from './ParallaxArrivals/scene_segments.mjs';
import {readFileSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const [game,dest,mode]=process.argv.slice(2);
const root=pathToFileURL(game+'/wwwroot/assets/');
const load=path=>import(new URL(path,root));
const read=path=>JSON.parse(readFileSync(path));
const save=(name,data)=>writeFileSync(dest+'/'+name+'.json',JSON.stringify(data)+'\n');
const {markedKiln}=await load("worlds/gyumri/rekindle.js");
const badge=markedKiln(),quads=[];
for(const [id,f] of badge.faces.entries())if(f.material==='rkNick'){
  assert.equal(f.indices.length,4);
  const pts=f.indices.map(i=>badge.vertices[i]);
  quads.push({id,pts,centre:[0,1,2].map(a=>pts.reduce((sum,x)=>sum+x[a],0)/4)});
}
assert.equal(quads.length,3);
if(mode==='targets'){
  save('pins',quads.map(f=>f.centre));
  process.exit(0);
}
const {worldScene}=await load("worlds/gyumri/scene.js");
const {dressSector}=await load('frontline-art.js');
const map=read(new URL('maps/gyumri.json',root));
const line=read(new URL('frontlines.json',root)).gyumri;
const scene=dressSector(worldScene,{...map,world:'gyumri',blocks:[...map.blocks,...line.cover],
  walkSurfaces:[...(map.walkSurfaces??[]),...line.walkSurfaces]});
const index=indexScene(scene);
const results=[];
for(const trial of read(dest+'/deck.json').legs)for(const pose of trial.stops){
  const {x,z,yaw,eye}=pose;
  function project([X,Y,Z]){
    const depth=(X-x)*Math.sin(yaw)+(Z-z)*Math.cos(yaw);
    return [562.5*((X-x)*Math.cos(yaw)-(Z-z)*Math.sin(yaw))/depth,562.5*(eye-Y)/depth];
  }
  for(const [i,q] of quads.entries()){
    const eyePt=[x,eye,z];
    const end=q.centre.map((v,j)=>v+(v-eyePt[j])*.003);
    const hit=index.cast(eyePt,end)[0];
    assert(hit,'no mesh');
    const points=q.pts.map(project);
    const lens=points.map(([x,y],j)=>{
      const [u,v]=points[(j+1)%4];
      return Math.hypot(u-x,v-y);
    });
    const area=Math.abs(points.reduce((a,[x,y],j)=>{
      const [u,v]=points[(j+1)%4];return a+x*v-u*y;
    },0))/2;
    const width=area/Math.max(...lens);
    const cp=project(q.centre);
    assert(Math.abs(cp[0]-pose.pins[i].sx)<1e-7 && Math.abs(cp[1]-pose.pins[i].sy)<1e-7);
    results.push({team:trial.team,low:trial.crouch,view:pose.view,side:pose.side,ahead:pose.ahead,
       index:i,angle:cp,projectedPx:area,width,first:hit.slice(0,3),
       exposed:hit[0]===badge.id&&hit[1]===q.id&&hit[2]==='rkNick'});
  }
}
save('lines',{quads,results});
console.log(results.length,'lines',results.filter(p=>!p.exposed).length,'without a direct centre');
