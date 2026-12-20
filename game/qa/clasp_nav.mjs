import {indexScene} from './ParallaxArrivals/scene_segments.mjs';
import {readFileSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const [root,dest]=process.argv.slice(2);
const base=pathToFileURL(root+'/wwwroot/assets/');
const world='gyumri';
const {worldScene}=await import(new URL('worlds/'+world+'/scene.js',base));
const {dressSector}=await import(new URL('frontline-art.js',base));
const map=JSON.parse(readFileSync(new URL('maps/'+world+'.json',base)));
const line=JSON.parse(readFileSync(new URL('frontlines.json',base)))[world];
const scene=dressSector(worldScene,{...map,world,blocks:[...map.blocks,...line.cover],
  walkSurfaces:[...(map.walkSurfaces??[]),...line.walkSurfaces]});
const index=indexScene(scene);
const read=name=>JSON.parse(readFileSync(dest+'/'+name+'.json'));

function segment(p,q) {
  const length=Math.hypot(q[0]-p[0],q[2]-p[2]);
  const end=p.map((x,k)=>x+(q[k]-x)*(1-.45/length));
  const hit=index.cast(p,end)[0];
  return hit?[...hit.slice(0,3),...hit.slice(5).map(x=>+x.toFixed(8))]:null;
}

const van=read('van').map(({origin:p,target:q,clear,height:y})=>{
  const current=segment([p.x,y,p.z],[q.x,y,q.z]);
  return {clear,current};
});
const fan=read('fan');
const hits=fan.map(row=>segment(row.slice(0,3),row.slice(3,6)));
assert.equal(hits.length,read('identity').segments);
const groups={};
for (const [i,hit] of hits.entries()){
  const [x,y,z,u,v,w,stop,side,slope,dz]=fan[i];
  const posture=val=>val<1?'low':'up';
  const k=(fan[i][10]===1?'rear/':'nose/')+(slope===0?'normal':'oblique')+'/'+posture(y)+'-'+posture(v);
  const g=groups[k]??={count:0,blocked:0,open:0,missing:0,offsets:{},affectedOpen:0};
  g.count++;
  if(stop<0){
    g.open++;
    if(hit)g.affectedOpen++;
  }else{
    g.blocked++;
    if(!hit){g.missing++;g.offsets[dz]=(g.offsets[dz]??0)+1;}
  }
}
console.log('Van unmarked stops',van.filter(row=>!row.clear&&!row.current).length,
            'open with contact',van.filter(row=>row.clear&&row.current).length);
console.table(Object.fromEntries(Object.entries(groups).map(([name,{offsets,...fields}])=>[name,fields])));
writeFileSync(dest+'/nose.json',JSON.stringify({count:index.count,groups,van,hits})+'\n');
