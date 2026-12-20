// Trial vertical trim on the two long faces of Opal cover 27 in memory.
// Reuse the recorded torso probes. No geometry here ships in the game.
import assert from "node:assert/strict";
import {readFileSync,writeFileSync} from "node:fs";
import {join} from "node:path";
import {gunzipSync} from "node:zlib";
import {triangle,sub} from "./scene_segments.mjs";

const [folder,output]=process.argv.slice(2);
assert(folder,"Pass the native Kitewire report directory");
const data=name=>JSON.parse(readFileSync(join(folder,name+".json"),"utf8"));
const {tracks}=JSON.parse(gunzipSync(readFileSync(join(folder,"after-opal-tracks.json.gz"))));
const {contacts}=data("after-opal-openings"),edges=data("opal-edges");
const report=data("kitewire-navigation");
const map=JSON.parse(readFileSync(new URL("../../work/full-game/PrismYard.Server/wwwroot/assets/maps/opal-viaduct.json",import.meta.url)));
const lanes=JSON.parse(readFileSync(new URL("../../work/full-game/PrismYard.Server/wwwroot/assets/frontlines.json",import.meta.url)));
const {x,z,w,d}=lanes["opal-viaduct"].cover[27-map.blocks.length];
assert.deepEqual([x,z,w,d],[8,-10.5,2.4,.75]);
const positions=[[-1,1],[1,-1],[1,1]];

function trial(mm){
  const planes=positions.map(([sx,sz])=>{
    const corner=x+sx*w/2,plane=z+sz*d/2,inner=corner-sx*mm/1000;
    const a=[corner,1.14,plane],b=[corner,1.28,plane],c=[inner,1.28,plane],e=[inner,1.14,plane];
    return [triangle(a,b,c),triangle(a,c,e)];
  });
  function scan(held){
    const policy=held?"held":"moving";
    const reference=report.builds[1].geometry[policy];
    const misses=new Set(edges[policy].filter(([, ,spans])=>spans.some(([n])=>n===27))
      .map(([name,t])=>name+" "+t));
    const hits=[0,0,0],openings=[];
    let clear=0,blocked=0,extra=0,other=0;
    for(const r of contacts){
      const name="C"+r.cyan+"/A"+r.amber+" "+r.cyanMark+r.amberMark;
      const c=tracks["c"+r.cyan+"-"+r.cyanMark],a=tracks["a"+r.amber+"-"+r.amberMark];
      const windows=(held?r.stopped:r).cyanToAmber;
      const point=([u,,v,,y])=>[u,y,v];
      for(let t=0;t<=r.throughTick;t++){
        const origin=point(c[held?Math.min(r.cyanDeckTick,t):t]);
        const delta=sub(point(a[held?Math.min(r.amberDeckTick,t):t]),origin);
        const ix=planes.findIndex(pair=>pair.some(test=>test(origin,delta)!==false));
        const open=windows.some(([lo,hi])=>lo<=t&&t<=hi);
        if(open)clear++;
        else blocked++;
        if(name==="C6/A7 AB" && t>=388 && t<=390)openings.push([t,open,ix]);
        if(ix<0)continue;
        if(open)extra++;
        else if(misses.delete(name+" "+t))hits[ix]++;
        else other++;
      }
    }
    assert.equal(reference.clear,clear);
    assert.equal(reference.staticStops,blocked);
    assert.equal(extra,0);
    if(mm===20)assert.deepEqual(hits,[12,35,22]);
    if(!held)assert.deepEqual(openings,[[388,false,-1],[389,true,-1],[390,false,-1]]);
    return {clear,blocked,interceptedClear:extra,coveredByCorner:hits,unresolvedOn27:misses.size,
      unresolvedTotal:reference.emptyStops-hits.reduce((a,b)=>a+b,0),otherBlockedContacts:other,openings};
  }
  return {mm,moving:scan(false),held:scan(true)};
}
const result={revision:report.builds[1].revision,
  method:"Three vertical strips at y 1.14–1.28 m on existing Z faces. Grouped by X and Z signs. Offline intersections only. Actor masks and visual quality still require a rendered prototype.",
  positions,trials:[10,15,20].map(trial)};
const body=JSON.stringify(result,null,2)+"\n";
if(output)writeFileSync(output,body);
else process.stdout.write(body);
