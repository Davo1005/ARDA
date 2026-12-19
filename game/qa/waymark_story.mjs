// Compare every pose of the passenger's gesture with and without the stitched scarf.
import {strict as assert} from "node:assert";
import {createHash} from "node:crypto";
import {writeFileSync} from "node:fs";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";

const [before,after,report]=process.argv.slice(2);
const load=(dir,name)=>import(pathToFileURL(resolve(dir,"wwwroot",name)));
const [old,now]=await Promise.all([before,after].map(dir=>load(dir,"assets/worlds/yerevan/passenger.js")));
const digest=x=>createHash("sha256").update(JSON.stringify(x)).digest("hex");
const tour=await load(after,"frontline-tour.js");
const trail=tour.waymarkStory();
assert.deepEqual(tour.storyOptions(trail,null),[{label:"Follow thread",step:0}]);
const from=new Set([0]),back=new Set([0]);
const steps=trail.views.map((v,storyStep)=>{
  const links=tour.storyOptions(trail,{storyStep});
  assert.equal(links.length,2);
  assert.notEqual(links[0].label,links[1].label);
  for(const l of links)assert(trail.views[l.step] && l.step!==storyStep);
  return {name:v.name,text:v.arrivalClue,links,scarf:v.scarf};
});
for(const k of from)for(const l of steps[k].links)from.add(l.step);
for(const k of back)steps.forEach(({links},i)=>{if(links.some(x=>x.step===k))back.add(i);});
assert.equal(from.size,10);
assert.equal(back.size,10);

const poses=[];
for(let tick=0;tick<=37;tick++){
  const t=tick/12;
  const baseline=digest(old.passengerFaces(t));
  if(tick%2)now.passengerFaces(t,true);
  const regular=now.passengerFaces(t),marked=now.passengerFaces(t,true);
  assert.equal(baseline,digest(regular));
  assert.equal(digest(now.passengerFaces(t)),baseline);
  assert.notEqual(digest(marked),baseline);
  const normal=new Set(regular);
  const shared=marked.filter(f=>normal.has(f)).length;
  const changed=marked.length-shared;
  assert.equal(changed,130+49+10);
  assert.equal(regular.length-shared,130+13);
  const cloth=marked.filter(f=>!normal.has(f));
  for(const {color,points} of cloth){
    assert(color.length===3&&color.every(c=>Number.isFinite(c)&&c>=0&&c<=255));
    assert(points.length>=3&&points.every(([x,y,z])=>x>6.32&&x<6.92&&y>1&&y<2.4&&z>6.23&&z<7.07));
  }
  const stripes=cloth.filter(f=>f.color[1]>170);
  assert.equal(stripes.length,14);
  const heights=stripes.map(f=>f.points.reduce((s,p)=>s+p[1],0)/f.points.length).sort((a,b)=>a-b);
  assert(heights[7]-heights[6]>.011);
  poses.push({tick,shared,changed,stripes:stripes.length,baseline,marked:digest(marked)});
}
assert.equal(digest(now.passengerFaces(999,true)),poses.at(-1).marked);
writeFileSync(report,JSON.stringify({steps,poses},null,2)+"\n");
console.log("All 20 links, all 38 gesture poses and both woven bands checked.");
