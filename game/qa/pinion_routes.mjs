// Inspect the actual Explore display geometry against the south face of the bench.
import assert from "node:assert/strict";
import {readFileSync,writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
import {createHash} from "node:crypto";

const [game,work]=process.argv.slice(2);
const assets=game+"/wwwroot/assets/";
const script=assets+"worlds/yerevan/pinion.js";
const {pinionFaces}=await import(pathToFileURL(script));
const read=path=>JSON.parse(readFileSync(path));
const layout=read(assets+"maps/yerevan.json"), bench=layout.blocks[82];
const {tracks,mapRevision}=read(work+"/walk.json");
const probes=read(work+"/probes.json");
assert.equal(bench.id,"clockmaker-dial-bench");
const radius=.45, surface=bench.z-bench.d/2, limit=surface-radius;
const pressed=probes.casework.filter(p=>p.block===82);
assert(pressed.length===4&&pressed.every(p=>Math.abs(p.at.z-limit)<1e-7));
const inspection=probes.views.find(p=>p.name==="Clockwork bird").point;
const canvas={};
const frames=[];
const round=v=>+v.toFixed(7);
const relevant=tracks.flatMap(r=>r.frames.filter(p=>Math.abs(p.x-bench.x)<bench.w/2+radius));
const routeZ=Math.max(...relevant.map(p=>p.z));
// The bench and north wall are too close together to stand on the far side.
assert(layout.blocks[79].z-layout.blocks[79].d/2-(bench.z+bench.d/2)<2*radius);
function add(stage,level,ms){
  const pinion={stage,level,elapsed:ms,from:stage==="wind"?Math.max(0,level-1):level};
  const faces=pinionFaces({canvas,player:{pinion}});
  const lo=[Infinity,Infinity,Infinity],hi=lo.map(()=>-Infinity);
  let tip,left=Infinity,right=-Infinity,low=Infinity,high=-Infinity,dug=Infinity,hit=Infinity;
  const cut=p=>{
    if(p[2]<=surface){
      left=Math.min(left,p[0]);right=Math.max(right,p[0]);
      low=Math.min(low,p[1]);high=Math.max(high,p[1]);
    }
    if(p[1]===1.21)hit=Math.min(hit,p[2]);
    if(p[0]>=-15.65&&p[0]<=-14.75)dug=Math.min(dug,p[2]);
  };
  for(const {points} of faces){
    for(let i=0;i<points.length;i++){
      const p=points[i],q=points[(i+1)%points.length];
      if(p[2]<lo[2])tip=p;
      for(let j=0;j<3;j++){
        lo[j]=Math.min(lo[j],p[j]);
        hi[j]=Math.max(hi[j],p[j]);
      }
      cut(p);
      // Include the edges of polygons straddling the bench and contact planes.
      for(const [axis,value] of [[2,surface],[0,-15.65],[0,-14.75],[1,1.21]]){
        if((p[axis]-value)*(q[axis]-value)>=0)continue;
        const t=(value-p[axis])/(q[axis]-p[axis]);
        const v=p.map((x,k)=>x+t*(q[k]-x));
        v[axis]=value;cut(v);
      }
    }
  }
  assert(lo[0]>bench.x-bench.w/2&&hi[0]<bench.x+bench.w/2);
  assert(lo[2]>limit&&lo[2]>routeZ+radius);
  frames.push({stage,level,ms,faces:faces.length,bounds:[lo.map(round),hi.map(round)],southmost:tip.map(round),
    centreGap:round(lo[2]-limit),signedGap:round(lo[2]-routeZ-radius),
    // At z=limit this bounds the x positions that could overlap a 0.9 m player square.
    projectedX:left===Infinity?null:[round(left-radius),round(right+radius)],
    projectedY:low===Infinity?null:[round(low),round(high)],
    benchTestOverlap:round(Math.max(0,surface-dug)),
    overlapAtStandingTorso:round(Math.max(0,surface-hit))});
}
for(let level=0;level<=3;level++)for(let ms=0;ms<=480;ms+=40)add("wind",level,ms);
for(let ms=0;ms<=4720;ms+=40)add("flight",3,ms);
const extent=field=>frames.map(f=>f.bounds[field]);
const south=frames.reduce((a,b)=>a.centreGap<=b.centreGap?a:b);
const contact=frames.filter(f=>f.projectedX);
const report={mapRevision,sourceSha256:createHash("sha256").update(readFileSync(script)).digest("hex"),
  surface:round(surface),limit:round(limit),routeZ:round(routeZ),inspection,
  frames:frames.length,projectedOverlap:contact.length,standingTorsoOverlap:frames.filter(f=>f.overlapAtStandingTorso>0).length,
  closest:south,nearestCameraZGap:round(south.southmost[2]-inspection.z),
  minPlayerCentreZToOverlap:round(south.southmost[2]-radius),
  globalPlayerBoundsX:contact.length?[Math.min(...contact.map(f=>f.projectedX[0])),Math.max(...contact.map(f=>f.projectedX[1]))]:null,
  globalProjectionY:contact.length?[Math.min(...contact.map(f=>f.projectedY[0])),Math.max(...contact.map(f=>f.projectedY[1]))]:null,
  maxBenchTestOverlap:Math.max(...frames.map(f=>f.benchTestOverlap)),
  minY:Math.min(...extent(0).map(p=>p[1])),maxY:Math.max(...extent(1).map(p=>p[1]))};
console.log(JSON.stringify(report));
writeFileSync(work+"/flight.json",JSON.stringify({report,frames})+"\n");
