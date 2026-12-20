// Convert pre-shot room poses to the same exact/presented browser controls as Sunshower.
import {readFileSync,writeFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {pathToFileURL} from "node:url";
import assert from "node:assert/strict";

const [publication,work]=process.argv.slice(2);
const {RivalMotion}=await import(pathToFileURL(publication+"/wwwroot/rival-motion.js"));
const digest=buf=>createHash("sha256").update(buf).digest("hex");
const read=name=>JSON.parse(readFileSync(work+"/"+name));
const native=read("native.json"), original=read("original/native.json");
const {tracks,home,crossX,crossZ,mapRevision,serverSha256}=native;
assert.equal(serverSha256,digest(readFileSync(publication+"/PrismYard.Server.dll")));
assert.equal(mapRevision,original.mapRevision);
const poses={},labels={},windows={};
const millimetres=(p,h)=>Number((1000*((p.x-h.x)*crossX+(p.z-h.z)*crossZ)).toFixed(6))||0;
for(const [id,frames] of Object.entries(tracks)){
  const [pair,model,stance,mode,step]=id.split("/");
  const [shooter,target]=pair.split(">");
  const motion=new RivalMotion();
  const seats=home[model], sign=step==="forward"?1:-1;
  for(const name of ["101","mirror"])windows[id+"/"+name]=[];
  for(const {tick,source,target:rival,shots} of frames){
    const timeMs=4500+(tick-11)*1000/60;
    if(tick%3===0)motion.observe(rival,timeMs);
    if(tick<0)continue;
    const presented=motion.sample(timeMs);
    const actors=Object.values(seats).filter(p=>p.id!==shooter)
      .map(p=>p.id===target?{...presented,...rival}:p);
    const offsetMm=millimetres(source,seats[shooter]);
    const rivalMm=millimetres(rival,seats[target]);
    const lagMm=millimetres(rival,presented);
    assert.equal(actors.length,15);
    assert.equal(offsetMm,sign*(tick-11)*50||0);
    assert.equal(rivalMm,(mode==="both"?offsetMm:mode==="solo"?0:-offsetMm)||0);
    const lag=step==="forward"?1:-1;
    const expected=(mode==="solo"?0:mode==="both"?lag:-lag)*Math.min(150,112.5+tick*12.5);
    assert.equal(lagMm,expected);
    assert.equal(source.crouching,stance[0]==="C");
    assert.equal(rival.crouching,stance[1]==="C");
    for(const [name,shot] of Object.entries(shots)){
      const {yaw,gapMm,pulse,victim}=shot;
      const key=id+"/"+name+"/"+tick;
      if(shooter==="a7"&&step==="forward"&&mode!=="opposed"&&name==="101"){
        const old=original.series[[model,stance,mode].join("/")].frames[tick+6].shots[101];
        assert.deepEqual({yaw,gapMm,pulse},{yaw:old.yaw,gapMm:old.gapMm,pulse:old.pulse});
      }
      if(pulse)windows[id+"/"+name].push(tick);
      poses[key]={camera:{...source,yaw},actors,target,presented,timeMs};
      labels[key]={model,stance,mode,step,aim:name==="101"?101:name,tick,offsetMm,rivalMm,lagMm,
                   gapMm,pulse,victim,shooter,target};
    }
  }
}
assert.equal(Object.keys(poses).length,4416);
const feed=JSON.stringify({revision:mapRevision,poses,labels})+"\n";
writeFileSync(work+"/poses.json",feed);
writeFileSync(work+"/windows.json",JSON.stringify(windows));
console.log(digest(feed),Object.keys(poses).length);
for (const [k,v] of Object.entries(windows))
  if(k.includes("/fitter/SC/both/"))console.log(k,v.length?[v[0],v.at(-1)]:"closed");
