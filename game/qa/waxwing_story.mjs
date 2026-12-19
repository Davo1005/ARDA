// Compare the complete authored tour on both approaches to every crossing.
// The printed receipt intentionally shares a scene with an older paper stub.
import assert from "node:assert/strict";
import {readFileSync,writeFileSync} from "node:fs";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";
import {createHash} from "node:crypto";

const [oldBuild,newBuild,report,mode]=process.argv.slice(2);
assert(mode===undefined || mode==="--retained");
const src=(dir,asset)=>resolve(dir,"wwwroot",asset);
const moduleAt=(dir,asset)=>import(pathToFileURL(src(dir,asset)));
const read=dir=>JSON.parse(readFileSync(src(dir,"assets/frontlines.json")));
const digest=value=>createHash("sha256").update(JSON.stringify(value)).digest("hex");
const [before,after]=await Promise.all([oldBuild,newBuild].map(dir=>moduleAt(dir,"frontline-tour.js")));
const worlds=read(newBuild);
assert.deepEqual(worlds,read(oldBuild));

function trace(tour,key,reverse){
  const scene={frontline:worlds[key]};
  const crew=tour.crewView(key,scene), machine=tour.machineLog(key,scene);
  const cover=tour.coverView(key,scene);
  const panels=tour.platformViews(key,scene,cover,reverse);
  const story=tour.fieldStory(key,crew,cover,machine,panels);
  return {route:{crew,machine,cover,panels,district:tour.districtView(key),
    crossing:tour.returnCrossing(key,scene),stops:tour.frontlineStops(key,scene)},story};
}

function inspect(story){
  const [start]=after.storyOptions(story,null);
  assert.deepEqual(start,{label:"Carry mail",step:0});
  assert.deepEqual(after.storyOptions(story,{index:0}),[]);
  const visited=new Set([0]),back=new Set([0]);
  const graph=story.views.map((view,storyStep)=>{
    const links=after.storyOptions(story,{storyStep});
    assert.equal(links.length,2);
    assert.notEqual(links[0].label,links[1].label);
    for(const link of links)assert(story.views[link.step]);
    return {name:view.name,text:view.arrivalClue,stage:view.waxwing,links};
  });
  for(const i of visited)for(const {step} of graph[i].links)visited.add(step);
  for(const dest of back)graph.forEach(({links},i)=>{
    if(links.some(({step})=>step===dest))back.add(i);
  });
  assert.equal(visited.size,13);
  assert.equal(back.size,graph.length);
  return graph;
}

const results=[];
let letter;
for(const key of Object.keys(worlds)){
  for(const reverse of [false,true]){
    const prior=trace(before,key,reverse),current=trace(after,key,reverse);
    assert.deepEqual(prior.route,current.route,key);
    if(key==="tokyo"){
      if(mode==="--retained")assert.deepEqual(current.story,prior.story,key);
      else assert.equal(prior.story,null);
      const story=inspect(current.story);
      if(letter)assert.deepEqual(letter,story);
      letter=story;
    }else assert.deepEqual(current.story,prior.story,key);
    results.push({key,reverse,route:digest(current.route),old:digest(prior.story),
      current:digest(current.story),views:current.story?.views.length??0});
  }
}
assert.equal(results.length,48);
assert.equal(results.filter(r=>r.views).length,46);

const {handDelivery}=await moduleAt(newBuild,"assets/worlds/tokyo/waxwing.js");
const draw=(stage,elapsed,still=false,active=false,z=-18.5)=>
  handDelivery({z},1.12,{player:{waxwing:{stage,elapsed,still}},active})??[];
const offer=draw("offer",0),receipt=draw("receipt",0);
assert.notDeepEqual(offer,receipt);
assert.deepEqual(draw("send",0),offer);
assert.deepEqual(draw("send",2020),receipt);
assert.deepEqual(draw("send",0,true),receipt);
assert.deepEqual(draw("offer",3000,true),offer);
const frames=[];
for(let i=0;i<=132;i++){
  const elapsed=i*1000/60,faces=draw("send",elapsed);
  for(const stage of ["offer","send","receipt"]){
    assert.equal(draw(stage,elapsed,false,true).length,0);
    assert.equal(draw(stage,elapsed,false,false,-24.5).length,0);
  }
  let area=0;
  for(const {points} of faces){
    assert(points.length>=3);
    // Project onto XY to check the printable area and the lip of the slot.
    let a=points.at(-1),signed=0;
    for(const b of points){
      assert(b.every(Number.isFinite));
      assert(Math.abs(b[0]-.125)<=.261 && b[1]>=.75 && b[1]<=1.13 && b[2]>=-21.172 && b[2]<-20.83);
      signed+=a[0]*b[1]-b[0]*a[1];
      a=b;
    }
    area+=Math.abs(signed)/2;
  }
  frames.push({ms:+elapsed.toFixed(2),faces:faces.length,area:+area.toFixed(6)});
}
// A clipped rim can collapse to a line along the slot. Its projected area is zero.
assert.equal(frames[65].area,0);
assert(frames[132].area>0);
writeFileSync(report,JSON.stringify({results,letter,frames},null,2)+"\n");
console.log("48 routes, 22 retained stories, 26 Coil Market choices, 133 paper frames.");
