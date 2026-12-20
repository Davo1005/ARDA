// Probe production triangles plus strictly additive extensions at the existing ties.
// Run via fernspring_edges.py, including the signed finite segments from TracePulse.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {indexScene} from './ParallaxArrivals/scene_segments.mjs';

const [game,work,output]=process.argv.slice(2);
const root=pathToFileURL(game+'/wwwroot/assets/');
const {box,mesh,instance}=await import(new URL('depot/geometry.js',root));
const {dressSector}=await import(new URL('frontline-art.js',root));
const read=p=>JSON.parse(readFileSync(p,'utf8'));
const save=(path,data)=>writeFileSync(path,JSON.stringify(data,null,2)+'\n');
const front=read(new URL('frontlines.json',root));
const reference=read(new URL('../verification/arda-worlds/bookcloth/intervals.json',import.meta.url));

// Millimetres in a local frame. Across points into the old tie from the
// corner and depth goes into the case. The last 0.1 mm seats inside the tie.
const options={
  recessed:{inset:1,depth:2,height:null},
  continuous:{inset:0,depth:2,height:null},
  long:{inset:0,depth:2,height:2},
  fine:{inset:0,depth:.5,height:.6},
  foil:{inset:0,depth:.15,height:.3}
};
const corners={
  saffron:[
    {block:19,span:30.6,levels:[1165.14,1250],axis:'z',material:'tpCopper'},
    {block:20,span:23.6,levels:[1219,1250],axis:'x',material:'tpCopper'}
  ],
  cinder:[
    {block:19,span:3.1,levels:[870,905.035,1214.965,1250],axis:'x',material:'veGold'}
  ]
};

function extension(blocks,corner,spec){
  const {block,span,levels,axis,material}=corner;
  const {inset,depth,height}=spec;
  const b=blocks[block],placements=[];
  const start=levels[0],end=levels.at(-1);
  const h=height??(end-start+1);
  const mid=(span+inset)/2000;
  const inner=(inset+depth/2)/1000;
  const along=(span-inset)/1000;
  for(const y of (height?levels:[(start+end)/2])){
    const east=axis==='z', x=east?b.x+b.w/2-inner:b.x-b.w/2+mid;
    const z=east?b.z-b.d/2+mid:b.z+b.d/2-inner;
    placements.push([material,x,y/1000,z,east?depth/1000:along,h/1000,east?along:depth/1000]);
  }
  return placements;
}

function add(ranges,key,offset) {
  const row=ranges[key]??=[];
  if(row.length&&row.at(-1)[1]+1===offset)row.at(-1)[1]=offset;
  else row.push([offset,offset]);
}

function stationary(folder,baseline){
  const data=read(folder);
  const shots=data.trials.map(row=>{
    const [pair,stance]=row.id.split('/');
    const [shooter,target]=pair.split('>');
    const p=data.poses[shooter],q=data.poses[target],u=Math.sin(row.yaw),v=Math.cos(row.yaw);
    const dx=q.x-p.x,dz=q.z-p.z,along=dx*u+dz*v,side=dx*v-dz*u;
    const y=stance[0]==='S'?1.25:.87,ey=stance[1]==='S'?1.25:.87;
    const stop=along-Math.sqrt(.45**2-side**2);
    assert.ok(Number.isFinite(stop)&&stop>0);
    const a=[p.x,y,p.z], b=[p.x+u*stop,y+(ey-y)*stop/along,p.z+v*stop];
    const key=row.id+(row.fixture?'/'+row.model+'/'+row.fixture:'');
    return {key,a,b,recipient:row.actualRecipient,damage:row.damage,marked:baseline.cast(a,b).length>0};
  });
  return shots;
}

const result={units:'metres, except variant settings and lane offsets in mm',options,worlds:{}};
for(const [level,world,part] of [
  ['saffron','saffron-tideworks','tideprint-cues'],['cinder','cinder-library','vellum-cues']
]){
  const {worldScene}=await import(new URL('worlds/'+world+'/scene.js',root));
  const map=read(new URL('maps/'+world+'.json',root));
  const blocks=[...map.blocks,...front[world].cover];
  const scene=dressSector(worldScene,{...map,world,blocks,
    walkSurfaces:[...(map.walkSurfaces??[]),...front[world].walkSurfaces]});
  const baseline=indexScene(scene);
  const original=scene.meshes.find(m=>m.id===part);
  assert.ok(original.decoration);
  const rows=read(work+'/'+level+'-input.json');
  const signed=read(work+'/'+level+'/sealed/before-'+level+'-readability-summary.json');
  const record=result.worlds[level]={world,revision:signed.mapRevision,server:signed.serverSha256,
    feed:signed.feedSha256,part,faces:original.faces.length,probes:rows.length,open:0,native:0,damage:0,
    gaps:0,corners:corners[level],variants:{}};
  for(const p of rows){
    p.hit=baseline.cast(p.from,p.to)[0]?.[3]??null;
    assert.ok(p.stop!==null||p.hit===null);
    if(p.stop===null)record.open++;
    if(p.stop!==null&&p.hit===null)record.gaps++;
    if(p.offset%50===0){
      record.native++;
      if(p.stop===null)record.damage++;
      else assert.ok(p.hit!==null);
    }
  }
  const target=reference.worlds[world].totals;
  assert.equal(record.open,target.open);
  assert.equal(record.gaps,target.remaining);
  assert.equal(record.native,signed.accepted);
  assert.equal(record.damage,signed.totals.c5);
  const fixed=stationary(work+'/'+level+'/sealed/before-'+level+'-static.json',baseline);
  const scored=fixed.filter(v=>v.recipient);
  record.fixed={controls:fixed.length,hits:scored.length,damage:scored.reduce((n,v)=>n+v.damage,0),
    markedLive:scored.filter(v=>v.marked).map(v=>v.key),c8ToA7:scored.filter(v=>v.key.startsWith('c8>a7/')).length};
  console.log(level,'fixed',fixed.length,scored.length,record.fixed.c8ToA7,'existing metal',record.fixed.markedLive.length);
  assert.equal(scored.length,level==='saffron'?69:540);
  assert.equal(record.fixed.c8ToA7,level==='saffron'?34:0);
  assert.deepEqual(record.fixed.markedLive,[]);
  for(const [variant,spec] of Object.entries(options)){
    const patch=mesh(part);
    const boxes=[];
    for(const corner of corners[level]){
      for(const shape of extension(blocks,corner,spec)){
        boxes.push(shape);
        box(patch,...shape);
      }
    }
    const extra=indexScene({meshes:[patch],instances:[instance(part,0,0,0)]});
    const report=record.variants[variant]={boxes,filled:0,filledByBlock:{},remaining:0,openCovered:0,
      changedNativeFirst:0,earlierBlocked:0,ranges:{}};
    for(const {lane,offset,from,to,stop,hit} of rows){
      const edge=extra.cast(from,to)[0];
      if(edge){
        if(stop===null)report.openCovered++;
        else if(hit===null){
          report.filled++;
          const block=level==='cinder'||edge[5]>6?19:20;
          report.filledByBlock[block]=(report.filledByBlock[block]??0)+1;
        }else if(edge[3]<hit-1e-8){
          report.earlierBlocked++;
          if(offset%50===0)report.changedNativeFirst++;
        }
      }else if(hit===null&&stop!==null){
        report.remaining++;
        add(report.ranges,lane,offset);
      }
    }
    report.fixedHitsCrossing=scored.filter(v=>extra.cast(v.a,v.b).length).map(v=>v.key);
    console.log('static crossings',report.fixedHitsCrossing.length);
    assert.equal(report.fixedHitsCrossing.length,0);
    assert.equal(report.changedNativeFirst,0);
    assert.equal(report.filled+report.remaining,record.gaps);
    assert.equal(report.openCovered,0);
    console.log(level,variant,'filled',report.filled,report.filledByBlock,'earlier',report.earlierBlocked,
      'native earlier',report.changedNativeFirst);
  }
}
save(output+'/geometry.json',result);
