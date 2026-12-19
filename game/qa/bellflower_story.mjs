// Compare every retained player route before checking the last station's call box.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFileSync,writeFileSync} from "node:fs";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";

const [oldBuild,newBuild,report,mode]=process.argv.slice(2);
assert(mode===undefined||mode==="--retained");
const at=(dir,name)=>resolve(dir,"wwwroot",name);
const load=(dir,file)=>import(pathToFileURL(at(dir,file)));
const layouts=dir=>JSON.parse(readFileSync(at(dir,"assets/frontlines.json")));
const hash=value=>createHash("sha256").update(JSON.stringify(value)).digest("hex");
const worlds=layouts(newBuild);
assert.deepEqual(layouts(oldBuild),worlds);
const [before,after]=await Promise.all([oldBuild,newBuild].map(dir=>load(dir,"frontline-tour.js")));
function visit(tour,world,reverse){
  const scene={frontline:worlds[world]};
  const crew=tour.crewView(world,scene),machine=tour.machineLog(world,scene);
  const cover=tour.coverView(world,scene);
  const panels=tour.platformViews(world,scene,cover,reverse);
  const story=tour.fieldStory(world,crew,cover,machine,panels);
  return {route:{crew,machine,cover,panels,district:tour.districtView(world),
    crossing:tour.returnCrossing(world,scene),stops:tour.frontlineStops(world,scene)},story};
}

let station;
const results=[];
for(const key of Object.keys(worlds)){
  for(const reverse of [false,true]){
    const a=visit(before,key,reverse),b=visit(after,key,reverse);
    assert.deepEqual(a.route,b.route,key);
    assert(b.story?.views.length>0,key);
    if(key==="yerevan"){
      if(mode==="--retained")assert.deepEqual(a.story,b.story);
      else assert.equal(a.story,null);
      if(station)assert.deepEqual(station,b.story);
      station=b.story;
    }else assert.deepEqual(a.story,b.story,key);
    results.push({key,reverse,route:hash(b.route),old:hash(a.story),
      current:hash(b.story),start:b.story.start,views:b.story.views.length});
  }
}
assert.equal(results.length,48);
assert.deepEqual(after.storyOptions(station,null),[{label:"Call train",step:0}]);
assert.deepEqual(after.storyOptions(station,{index:1}),[]);
const reached=new Set([0]),back=new Set([0]);
const call=station.views.map((view,storyStep)=>{
  const links=after.storyOptions(station,{storyStep});
  assert.equal(links.length,2);
  assert.notEqual(links[0].label,links[1].label);
  for(const l of links)assert(station.views[l.step] && l.step!==storyStep);
  return {name:view.name,text:view.arrivalClue,stage:view.bellflower,links};
});
for(const k of reached)for(const link of call[k].links)reached.add(link.step);
for(const k of back)call.forEach(({links},i)=>{
  if(links.some(l=>l.step===k))back.add(i);
});
assert.equal(reached.size,15);
assert.equal(back.size,15);

const {trainReply,withCallBox}=await load(newBuild,"assets/worlds/yerevan/bellflower.js");
const box=withCallBox({meshes:[],instances:[]}).meshes[0];
const inside=([x,y,z])=>x>=-3 && x<=-2.6 && y>=1.24 && y<=1.56 && z>=4.278 && z<4.30;
assert.equal(box.faces.length,58);
assert(box.vertices.every(inside));
const draw=(stage,elapsed,still=false,active=false,z=6.64)=>
  trainReply({z},{player:{bellflower:{stage,elapsed,still}},active});
assert.equal(trainReply({z:6.64},{}),undefined);
assert.equal(draw("send",30,false,true),undefined);
assert.equal(draw("send",30,false,false,4.29),undefined);
const reply=draw("hold",0),failed=draw("cut",2000);
assert.notDeepEqual(reply,failed);
assert.deepEqual(reply,draw("send",1800));
assert.deepEqual(reply,draw("send",0,true));
assert.deepEqual(failed,draw("cut",0,true));
const frames=[];
for(const stage of ["send","cut"]){
  for(let i=0;i<=120;i++){
    const ms=1000*i/60,faces=draw(stage,ms);
    const lamps=[];
    for(const {points,color} of faces){
      assert.equal(points.length,4);
      assert(points.every(inside));
      assert(color.every(x=>x>=0 && x<=255));
      const [[u,v],,[x,y]]=points;
      assert(x<u && y>v);
      if(y<1.31 && y-v<.04)lamps.push(color[1]>100);
    }
    const expected=[170,435,700,965].map((time,j)=>ms>=time&&(j!==3 || stage==="send"));
    assert.deepEqual(lamps,expected);
    if(stage==="cut" && ms>700)assert.deepEqual(faces,failed);
    if(stage==="send" && ms>=1800)assert.deepEqual(faces,reply);
    frames.push({stage,ms:+ms.toFixed(2),lamps,faces:faces.length,digest:hash(faces)});
  }
}
writeFileSync(report,JSON.stringify({results,call,frames},null,2)+"\n");
console.log("48 unchanged routes, 24 stories, 30 choices, 242 lamp and reel frames");
