import {box,face,instance,mesh,strut} from "../../depot/geometry.js";
import {buildGradingLine,gradingMaterials,lettering} from "./salt-grading-line.js";

const finishes={plaster:"#d3c4a1",stone:"#ac9b79",cap:"#e1d4ac",metal:"#778c83",seam:"#56716d",
  roof:"#8fa49b",glass:"#a1c6ba",rafter:"#425c55",enamel:"#30554f",gold:"#e5af52",floor:"#bcad8a"};
const shedMaterials=Object.fromEntries(Object.entries(finishes).map(([k,color])=>["shed-"+k,{color}]));

function wall(m,b){
  const alongX=b.w>b.d;
  const band=(finish,y,h,extra)=>box(m,"shed-"+finish,b.x,y,b.z,b.w+(alongX?0:extra),h,b.d+(alongX?extra:0));
  band("plaster",b.h/2,b.h,0);
  band("stone",.235,.47,.019);
  band("cap",.471,.042,.038);
  band("seam",2.40,.05,.023);
  band("metal",2.75,.64,.012);
  const span=alongX?b.w:b.d,n=Math.floor(span/.31);
  for(let i=0;i<n;i++){
    const u=(i+.5-n/2)*.31;
    box(m,"shed-seam",b.x+(alongX?u:0),2.75,b.z+(alongX?0:u),alongX?.014:b.w+.020,.62,alongX?b.d+.020:.014);
  }
}

// The north light is vertical, above the tie beams, behind the platform and out of both gateways.
function roof(m,west,east,south,north){
  const mid=(west+east)/2,w=east-west,light=south+(north-south)*.62;
  const sections=[[south-.16,3.16,light,3.92],[light,3.44,north+.16,3.16]];
  for(const [za,ya,zb,yb] of sections){
    const panel=(a,b,offset,coat)=>face(m,coat,[[a,ya+offset,za],[a,yb+offset,zb],[b,yb+offset,zb],[b,ya+offset,za]]);
    panel(west-.14,east+.14,0,"shed-roof");
    panel(west-.14,east+.14,-.052,"shed-metal");
    for(let x=west+.13;x<east;x+=.71)strut(m,"shed-seam",[x,ya+.012,za],[x,yb+.012,zb],.027);
    for(const x of [west,east]){
      face(m,"shed-metal",[[x,3.08,za],[x,ya,za],[x,yb,zb],[x,3.08,zb]]);
      strut(m,"shed-seam",[x,ya,za],[x,yb,zb],.085);
    }
  }
  box(m,"shed-glass",mid,3.68,light,w,.48,.034);
  for(const y of [3.46,3.90])box(m,"shed-seam",mid,y,light,w+.18,.065,.078);
  for(let i=0;i<=6;i++){
    const x=west+i*w/6;
    box(m,"shed-rafter",x,3.68,light,.061,.49,.071);
    if(i%2)continue;
    box(m,"shed-rafter",x,3.105,(south+north)/2,.09,.11,north-south);
    for(const [za,ya,zb,yb] of sections)strut(m,"shed-rafter",[x,ya-.09,za],[x,yb-.09,zb],.072);
    strut(m,"shed-rafter",[x,3.16,light-.91],[x,3.80,light],.068);
  }
  for(const z of [south,north])box(m,"shed-rafter",mid,3.13,z,w+.29,.15,.12);
}

function gate(m,d,outX,outZ,returnWord){
  const at=(u,y,v)=>[d.x-outZ*u+outX*v,y,d.z+outX*u+outZ*v];
  const beam=(finish,u,y,v,w,h,depth)=>{
    const [x,,z]=at(u,y,v);
    box(m,finish,x,y,z,outZ?w:depth,h,outZ?depth:w);
  };
  const radius=d.width/2;
  beam("shed-metal",0,(3.12+d.height)/2,0,d.width,3.12-d.height,.20);
  beam("shed-rafter",0,d.height+.072,0,d.width+.22,.144,.246);
  for(const end of [-1,1])beam("shed-rafter",end*(radius+.061),d.height/2,0,.12,d.height,.236);
  // The enamel plaques are reversible. Both sides are read at eye height while crossing the yard.
  for(const side of [-1,1]){
    const u=radius+.58;
    beam("shed-rafter",u,1.55,side*.122,1.03,.46,.042);
    beam("shed-enamel",u,1.55,side*.148,1.0,.426,.019);
    beam("shed-gold",u,1.729,side*.164,.91,.022,.01);
    const board=(a,b,v)=>at(u+side*a,1.55+b,side*v);
    lettering(m,side===1?"SALT":returnWord,.097,-.015,.165,.039,board);
    for(const [h,r] of [[.087,.070],[-.034,.045],[-.115,.026]]){
      face(m,"shed-gold",[[0,r],[r,0],[0,-r],[-r,0]].map(([a,b])=>board(-.36+a,b+h,.168)));
    }
  }
}

function landingArrow(m,landing){
  const x=landing.x+landing.width/2-.74,z=landing.z+.41;
  // Paint follows the first ramp planks so the complete arrow is visible from the flat landing.
  const height=px=>landing.startY+(landing.endY-landing.startY)*(px-landing.x+landing.width/2)/landing.width;
  const stamp=(finish,y,points)=>face(m,finish,points.map(([u,v])=>[x+u,height(x+u)+y+.008,z+v]));
  stamp("shed-enamel",.02,[[-.52,-.49],[-.54,.40],[-.43,.52],[.53,.52],[.53,-.49]]);
  stamp("shed-gold",.022,[[-.06,-.28],[-.06,.09],[-.25,.09],[0,.39],[.25,.09],[.065,.09],[.065,-.28]]);
  for(const [u,v,r] of [[-.34,-.20,.105],[.26,-.15,.072],[.37,-.29,.043]])
    stamp("grade-paper",.023,[[u,v+r],[u+r,v],[u,v-r],[u-r,v]]);
}

export function addSaltGradingShed(scene,plan){
  const bench=plan.blocks.find(b=>b.id==="salt-grading-line"),walls=plan.blocks.filter(b=>b.kind==="grading-shed");
  const south=plan.doors.find(d=>d.id==="grading-landing-door"),east=plan.doors.find(d=>d.id==="grading-hall-door");
  const landing=plan.walkSurfaces?.find(s=>s.id==="pan-east-ramp");
  if(!bench||walls.length!==6||!south||!east||!landing||!plan.rooms.some(r=>r.id==="salt-grading-shed"))return scene;
  const m=mesh("saffron-salt-grading-shed"),west=walls.find(b=>b.id==="grading-pan-wall").x;
  const north=walls.find(b=>b.id==="grading-bank-wall").z;
  for(const w of walls)wall(m,w);
  const w=east.x-west,d=north-south.z;
  box(m,"shed-floor",west+w/2,-.05,south.z+d/2,w,.10,d);
  for(let i=1;i<6;i++)box(m,"shed-stone",west+i*w/6,.00065,south.z+d/2,.014,.001,d);
  roof(m,west,east.x,south.z,north);
  gate(m,south,0,-1,"PANS");
  gate(m,east,1,0,"HALL");
  landingArrow(m,landing);
  const models=[m,buildGradingLine(bench)];
  return {...scene,materials:{...scene.materials,...gradingMaterials,...shedMaterials},
    meshes:[...scene.meshes,...models],instances:[...scene.instances,...models.map(m=>instance(m.id,0,0,0))],
    explorePlace:{...scene.explorePlace,arrivalClue:scene.explorePlace.arrivalClue+" At the east landing, follow the three-grain arrow to the SALT door."}};
}

