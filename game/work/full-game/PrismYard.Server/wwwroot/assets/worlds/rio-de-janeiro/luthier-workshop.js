import {restBench} from "./rest-bench.js";
import {box, face, mesh, instance} from "../../depot/geometry.js";
import {buildInstruments,instrumentMaterials} from "./cavaquinhos.js";

const colors={
  plaster:"#e1d1ad",stone:"#b6aea0",grout:"#8c8b7c",pale:"#e9ddba",
  skirting:"#497474",band:"#7b9d8e",tile:"#395e66",ink:"#324b50",cream:"#ffe1a6",
  cedar:"#845e43",end:"#bd9866",iron:"#4b5d5c",roof:"#728986",glass:"#acccbe"
};
const finishes=Object.fromEntries(Object.entries(colors).map(([k,color])=>["luthier-"+k,{color}]));
const finish=k=>"luthier-"+k;
const glyphs={A:["010","101","111","101","101"],B:["110","101","110","101","110"],
  C:["011","100","100","100","011"],E:["111","100","110","100","111"],
  F:["111","100","110","100","100"],I:["1","1","1","1","1"],
  N:["1001","1101","1011","1001","1001"],O:["010","101","101","101","010"],
  R:["110","101","110","101","101"],U:["101","101","101","101","010"]};

function facade(m,x,z,nx,nz) {
  const at=(u,y,depth)=>[x-nz*u+nx*depth,y,z+nx*u+nz*depth];
  const part=(mat,u,y,depth,w,h,d)=>box(m,finish(mat),...at(u,y,depth),nx?d:w,h,nx?w:d);
  return {at,part};
}

function label(m,at,word,center,y,pitch,depth) {
  const width=[...word].reduce((n,ch)=>n+glyphs[ch][0].length+1,0)-1;
  let start=center-width*pitch/2;
  for(const ch of word) {
    const glyph=glyphs[ch];
    for(let row=0;row<glyph.length;row++)for(const run of glyph[row].matchAll(/1+/g)){
      const lo=start+run.index*pitch,hi=lo+run[0].length*pitch,top=y+(2.5-row)*pitch;
      face(m,finish("cream"),[at(lo,top,depth),at(hi,top,depth),at(hi,top-pitch,depth),at(lo,top-pitch,depth)]);
    }
    start+=(glyph[0].length+1)*pitch;
  }
}

function instrumentMark(m,at,center,y,scale,front){
  const p=(u,v,d=0)=>at(center+u*scale,y+v*scale,front+d);
  const outline=[[-.43,.045],[-.38,.15],[-.26,.175],[-.14,.12],[-.08,.105],
    [.01,.145],[.10,.135],[.17,.053]];
  for(let i=1;i<outline.length;i++){
    const [v0,r0]=outline[i-1],[v1,r1]=outline[i];
    face(m,finish("cream"),[p(-r0,v0),p(r0,v0),p(r1,v1),p(-r1,v1)]);
  }
  face(m,finish("cream"),[p(-.026,.07),p(.026,.07),p(.022,.358),p(-.022,.358)]);
  face(m,finish("cream"),[p(-.041,.34),p(.041,.34),p(.044,.45),p(-.044,.45)]);
  face(m,finish("tile"),Array.from({length:12},(_,i)=>p(.039*Math.cos(i*Math.PI/6),.030+.039*Math.sin(i*Math.PI/6),.002)));
}

function gate(m,door,nx,nz,exit) {
  const {at,part}=facade(m,door.x,door.z,nx,nz);
  const r=door.width/2,h=door.height;
  for(const s of [-1,1]){
    const u=s*(r+.057);
    part("cedar",u,h/2,0,.106,h,.231);
    part("iron",u,.145,0,.110,.29,.242);
    part("end",u,h-.105,0,.108,.095,.257);
  }
  part("cedar",0,h+.084,0,door.width+.238,.168,.235);
  part("plaster",0,(h+.168+2.94)/2,0,door.width,2.94-h-.168,.18);
  for(const side of [-1,1]){
    const {at:front,part:panel}=facade(m,door.x,door.z,side*nx,side*nz);
    const word=side>0?"OFICINA":exit,y=h+.158;
    panel("end",0,y,.136,1.83,.274,.049);
    panel("tile",0,y,.166,1.78,.243,.020);
    instrumentMark(m,front,-.64,y,.230,.180);
    label(m,front,word,.146,y,.034,.180);
    const u=side*(r+.48);
    panel("pale",u,1.59,.128,.69,.63,.060);
    panel("tile",u,1.59,.166,.64,.583,.020);
    instrumentMark(m,front,u,1.69,.327,.180);
    label(m,front,word,u,1.448,.021,.180);
  }
  // Thin brass threshold inlays sit below the first step without spanning the door above the floor.
  for(const u of [-.66,-.22,.22,.66])
    part("end",u,.028,0,.017,.006,.32);
}

function directionTile(m,wall,side) {
  const {at,part}=facade(m,wall.x+side*(wall.w/2+.093),wall.z,side,0);
  part("cedar",0,1.51,0,1.06,.531,.041);
  part("tile",0,1.51,.030,1.02,.491,.025);
  instrumentMark(m,at,-.20,1.51,.429,.049);
  // Outside the courtyard follow Beco north. Inside the courtyard point back to the Beco opening.
  const arrow=(points)=>face(m,finish("cream"),points.map(([u,v])=>at(u,1.51+v,.049)));
  arrow([[.15,-.037],[.37,-.037],[.37,.037],[.15,.037]]);
  arrow([[.15,-.114],[.15,.114],[.00,0]]);
}

function buildWorkshop(walls,becoDoor,streetDoor,courtWall) {
  const m=mesh("rio-luthier-workshop");
  const solid=(mat,x,y,z,w,h,d)=>box(m,finish(mat),x,y,z,w,h,d);
  const west=becoDoor.x,east=walls.find(w=>w.id==="luthier-east").x;
  const north=streetDoor.z,south=courtWall.z+courtWall.d/2;
  const cx=(west+east)/2,cz=(south+north)/2,w=east-west,d=north-south;
  solid("grout",cx,.007,cz,w,.014,d);
  const floor=["pale","stone","pale","plaster"];
  for(let j=0;j<6;j++)for(let i=0;i<7;i++){
    const x=west+(i+.5)*w/7,z=south+(j+.5)*d/6;
    const edge=i===0||i===6||j===0||j===5;
    solid(edge?"band":floor[(j+3*i)%4],x,.019,z,w/7-.01,.009,d/6-.01);
  }
  for(const wall of walls){
    const side=wall.w<wall.d,span=side?wall.d:wall.w;
    const course=(mat,y,h,depth)=>solid(mat,wall.x,y,wall.z,side?depth:span,h,side?span:depth);
    course("plaster",wall.h/2,wall.h,.18);
    course("skirting",.31,.62,.201);
    course("band",.646,.053,.211);
    course("cedar",wall.h-.067,.12,.222);
  }
  // A pair of high louvres catches the light from the old cross street, above the tool board.
  const eastFace=facade(m,east-.10,cz,-1,0);
  for(const u of [-1.18,1.05]){
    eastFace.part("cedar",u,1.91,.016,1.38,1.055,.041);
    eastFace.part("glass",u,1.91,.044,1.25,.946,.020);
    for(let j=0;j<6;j++)eastFace.part("skirting",u,1.55+j*.145,.059,1.23,.048,.024);
  }
  // Narrow clerestory along the roof ridge lights the length of the workbench.
  for(const s of [-1,1]) {
    const width=(w+.32)/2-.24;
    solid("roof",cx+s*(width/2+.24),3.077,cz,width,.086,d+.29);
    solid("cedar",cx+s*.24,3.105,cz,.064,.160,d+.17);
  }
  solid("glass",cx,3.191,cz,.528,.025,d+.10);
  for(let j=0;j<5;j++)solid("cedar",cx,2.998,south+j*d/4,w+.17,.091,.081);
  gate(m,becoDoor,-1,0,"BECO");
  gate(m,streetDoor,0,1,"RUA");
  return m;
}

export function furnishLuthierWorkshop(scene,map) {
  const bench=map.blocks.find(b=>b.id==="cavaquinho-makers-bench");
  if(!bench)return scene;
  const room=map.rooms.find(r=>r.id==="instrument-makers-bench");
  const walls=["beco-south","beco-north","east","north-west","north-east"]
    .map(name=>map.blocks.find(b=>b.id==="luthier-"+name));
  const beco=map.doors.find(d=>d.id==="luthier-beco-gate"),street=map.doors.find(d=>d.id==="luthier-cross-street");
  const party=map.blocks.find(b=>b.id==="choro-back"),laneWall=map.blocks.find(b=>b.id==="choro-lane-north");
  if(!room||!beco||!street||!party||!laneWall||walls.some(wall=>!wall))return scene;
  const shell=buildWorkshop(walls,beco,street,party),instruments=buildInstruments(bench),pickup=restBench(bench);
  for(const side of [-1,1])directionTile(shell,laneWall,side);
  return {...scene,materials:{...scene.materials,...finishes,...instrumentMaterials},
    meshes:[...scene.meshes,shell,instruments,pickup],instances:[...scene.instances,instance(shell.id,0,0,0),instance(instruments.id,0,0,0),instance(pickup.id,0,0,0)]};
}
