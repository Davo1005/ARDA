import {box, face, instance, mesh, solid, strut} from "../../depot/geometry.js";
import {engraved} from "./obscura-pavilion.js";
import {buildArchBench, tracingMaterials} from "./tracing-art.js";

const wallIds = ["tracing-passage-south","tracing-passage-north","tracing-camera-west",
  "tracing-camera-east","tracing-east-wall","tracing-south-wall"];
const roofMetal = "yardRoof", signInk = "yardEnamel";
const yardMaterials = {
  yardRoof:{color:"#669489"}, yardSeam:{color:"#90ada0"}, yardLintel:{color:"#cfc5ae"},
  yardSandstone:{color:"#bdab8b"}, yardJoint:{color:"#908c7f"}, yardEnamel:{color:"#37564f"}
};

function masonry(m, wall) {
  const alongX=wall.w>wall.d, length=alongX?wall.w:wall.d, depth=alongX?wall.d:wall.w;
  const rear=wall.id==="tracing-south-wall", base=rear?1.98:.77;
  const course=(material,u,y,w,h,d) => box(m,material,
    wall.x+(alongX?u:0),y,wall.z+(alongX?0:u),alongX?w:d,h,alongX?d:w);
  course("yardJoint",0,base/2,length,base,depth);
  const rows=rear?6:2, step=base/rows;
  for(let row=0;row<rows;row++){
    for(let start=-length/2+(row%2-1)*.46;start<length/2;start+=.92){
      const l=Math.max(-length/2,start)+.007,r=Math.min(length/2,start+.92)-.007;
      if(r-l<.035) continue;
      course(["limestone","springer","yardSandstone"][row%3],(l+r)/2,(row+.5)*step,r-l,step-.012,depth+.009);
    }
  }
  course("yardLintel",0,base+.023,length,.046,depth+.014);
  // The balusters rise from solid masonry. Spacing and an open upper rail admit daylight.
  const count=Math.max(2,Math.ceil(length/.42)), bottom=base+.048, top=wall.h-.065;
  for(let i=0;i<count;i++){
    const u=length*((i+.5)/count-.5);
    course(wall.id==="tracing-east-wall"?"bronze":"patina",u,(top+bottom)/2,.040,top-bottom,.073);
  }
  course("bronze",0,wall.h-.0325,length,.065,depth);
}

function gate(m, door, west, wallTop) {
  const span=door.width, h=door.height;
  const at=(u,y,out)=>west?[door.x-out,y,door.z+u]:[door.x+u,y,door.z+out];
  const beam=(material,u,y,out,w,height,d)=>box(m,material,...at(u,y,out),west?d:w,height,west?w:d);
  beam("yardLintel",0,(wallTop+h)/2,0,span,wallTop-h,.18);
  beam("bronze",0,h+.018,0,span,.036,.215);
  for(const side of [-1,1]){
    const u=side*(span/2+.043);
    beam("limestone",u,h/2,0,.086,h,.195);
    beam("bronze",u,h-.074,0,.084,.092,.208);
    beam("patina",u,.115,0,.084,.23,.202);
  }
  // Double-sided enamel signs face visitors at shoulder height on the longer masonry return.
  const u=west?-1.70:-1.75;
  beam("bronze",u,1.56,0,1.10,.64,.187);
  for(const front of [-1,1]){
    const outside=front===1, readRight=-front;
    beam(signInk,u,1.56,front*.104,1.052,.590,.024);
    const signPoint=(x,y,offset=0)=>at(u+readRight*x,1.56+y,front*(.118+offset));
    // Seven separate wedge tiles on the plaque identify the arch even from across the terrace.
    const point=(a,r)=>signPoint(r*Math.cos(a),.067+r*Math.sin(a),.003);
    for(let i=0;i<7;i++){
      const a=Math.PI*i/7+.014,b=Math.PI*(i+1)/7-.014;
      face(m,i===3?"copper":"nacre",[point(a,.125),point(b,.125),point(b,.205),point(a,.205)]);
    }
    engraved(m,outside?"ARCH":west?"ARCADE":"CAMERA",.032,(x,y)=>signPoint(x,y-.118,.004),"chalk");
    for(const x of [-.472,.472]) for(const v of [-.240,.240])
      beam("copper",u+x,1.56+v,front*.123,.021,.021,.012);
  }
}

function canopy(m, west,east,south) {
  const back=south, eave=south+2.32, high=3.109, low=2.82, skin=.071;
  const roofY=z=>high+(low-high)*(z-back)/(eave-back);
  const plate=(l,r,near,far,bottom,top,material)=>solid(m,material,[
    [l,roofY(near)+bottom,near],[r,roofY(near)+bottom,near],
    [r,roofY(near)+top,near],[l,roofY(near)+top,near],
    [l,roofY(far)+bottom,far],[r,roofY(far)+bottom,far],
    [r,roofY(far)+top,far],[l,roofY(far)+top,far]
  ]);
  plate(west,east,back,eave,0,.048,"bronze");
  const bays=8,step=(east-west)/bays;
  for(let i=0;i<bays;i++){
    const l=west+i*step,r=west+(i+1)*step;
    plate(l,r,back,eave,.048,skin,roofMetal);
    if(i>0) plate(l-.018,l+.018,back+.16,eave-.022,skin,skin+.016,"yardSeam");
  }
  box(m,"yardSeam",(east+west)/2,low+.027,eave-.023,east-west,.054,.048);
  // Three triangular brackets take the lean-to load back to the solid rear wall.
  for(const t of [.07,.50,.93]){
    const x=west+t*(east-west);
    box(m,"bronze",x,2.34,back+.064,.111,1.49,.082);
    strut(m,"bronze",[x,2.39,back+.081],[x,roofY(back+1.1)-.047,back+1.10],.057);
  }
}

function buildTracingYard(walls, westGate, northGate) {
  const m=mesh("opal-arch-tracing-yard");
  const west=westGate.x, north=northGate.z, east=walls.find(w=>w.id==="tracing-east-wall").x;
  const southWall=walls.find(w=>w.id==="tracing-south-wall"), south=southWall.z;
  const width=east-west, depth=north-south, center=(west+east)/2;
  box(m,"slate",center,-.002,(north+south)/2,width,.018,depth);
  for(let row=0;row<5;row++)for(let col=0;col<7;col++){
    const x=west+(col+.5)*width/7, z=south+(row+.5)*depth/5;
    box(m,(col+row)%5===0?"limestone":"walk",x,.012,z,width/7-.025,.014,depth/5-.024);
  }
  for(const wall of walls)masonry(m,wall);
  gate(m,westGate,true,southWall.h);
  gate(m,northGate,false,southWall.h);
  canopy(m,west,east,south);
  return m;
}

export function withTracingYard(base, plan) {
  if(!plan.rooms?.some(r=>r.id==="arch-tracing-yard"))return base;
  const bench=plan.blocks.find(b=>b.id==="tracing-setting-bench");
  const west=plan.doors.find(d=>d.id==="tracing-passage-gate");
  const north=plan.doors.find(d=>d.id==="tracing-camera-gate");
  const walls=wallIds.map(id=>plan.blocks.find(b=>b.id===id));
  if(!bench || !west || !north || walls.some(w=>!w))return base;
  const shell=buildTracingYard(walls,west,north), exhibit=buildArchBench(bench);
  const furnish=scene=>({...scene, materials:{...scene.materials,...yardMaterials,...tracingMaterials},
    meshes:[...scene.meshes,shell,exhibit],instances:[...scene.instances,instance(shell.id,0,0,0),instance(exhibit.id,0,0,0)],
    exploreSidePlace:{name:"Arch Tracing Yard",room:"arch-tracing-yard",x:west.x-1.25,z:west.z,yaw:Math.PI/2,
      arrivalClue:"Enter the yard and turn right. Compare the seven arch stones with the full-size drawing. The plumb bob hangs over their shared center."}
  });
  const scene=furnish(base);
  if(base.prepareBackground)scene.prepareBackground=async()=>furnish(await base.prepareBackground());
  return scene;
}
