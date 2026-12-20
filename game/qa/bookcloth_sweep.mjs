// The native replay supplies the endpoints and the physical stop distance.
// A probe between frames checks the static mesh, not damage in a live room.
import assert from "node:assert/strict";
import {readFileSync,writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
import {indexScene} from "./ParallaxArrivals/scene_segments.mjs";

const [first,last,source,destination]=process.argv.slice(2);
const read=path=>JSON.parse(readFileSync(path,"utf8"));

async function scene(folder,world){
  const root=pathToFileURL(folder+"/wwwroot/assets/");
  const {dressSector}=await import(new URL("frontline-art.js",root));
  const {worldScene}=await import(new URL("worlds/"+world+"/scene.js",root));
  const map=read(new URL("maps/"+world+".json",root));
  const front=read(new URL("frontlines.json",root))[world];
  const layout={...map,world,blocks:[...map.blocks,...front.cover],
    walkSurfaces:[...(map.walkSurfaces??[]),...front.walkSurfaces]};
  return {layout,...indexScene(dressSector(worldScene,layout))};
}

function include(ranges,offset){
  if(ranges.length && ranges.at(-1)[1]+1===offset) ranges.at(-1)[1]=offset;
  else ranges.push([offset,offset]);
}

const report={method:"Finite torso to cylinder segments, 1 mm linear spacing from -550 to +550. " +
  "World.TracePulse checks the original server. Each original 50 mm sample must agree with the native run. " +
  "Intervals are inclusive. Intermediate samples are geometric probes, without character rendering or damage.",worlds:{}};
for(const [name,world] of [["cinder","cinder-library"],["saffron","saffron-tideworks"]]){
  const old=await scene(first,world),next=await scene(last,world);
  assert.deepEqual(old.layout,next.layout);
  const poses=read(source+"/"+name+"-input.json");
  const lanes={},totals={probes:0,open:0,blocked:0,newlyHidden:0,oldGaps:0,filled:0,remaining:0,earlier:0,controlGaps:0};
  for(const {lane,offset,from,to,stop} of poses){
    const ranges=lanes[lane]??={open:[],filled:[],remaining:[],newlyHidden:[]};
    const a=old.cast(from,to)[0],b=next.cast(from,to)[0];
    totals.probes++;
    if(stop===null){
      totals.open++;
      include(ranges.open,offset);
      if(b&&!a){
        include(ranges.newlyHidden,offset);
        totals.newlyHidden++;
      }
    }else{
      totals.blocked++;
      if(a){
        assert.ok(b,"Removed a previously marked edge");
        if(b[3]<a[3]-1e-8)totals.earlier++;
      }else{
        totals.oldGaps++;
        if(offset%50===0)totals.controlGaps++;
        const state=b?"filled":"remaining";
        totals[state]++;
        include(ranges[state],offset);
      }
    }
  }
  assert.equal(totals.controlGaps,name==="cinder"?16:6);
  console.log(world,totals);
  report.worlds[world]={totals,lanes};
}
writeFileSync(destination,JSON.stringify(report,null,2)+"\n");
for(const record of Object.values(report.worlds))assert.equal(record.totals.newlyHidden,0);
