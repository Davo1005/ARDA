import {box,face,instance,mesh} from "../../depot/geometry.js";
import {letters} from "./mounting-house.js";
import {buildRushBench,buildRushWeft,rushMaterials} from "./rush-weaving.js";

const colors={matStone:"#a89b7b",matFlint:"#837b62",matLime:"#c2b18b",matCoppice:"#887960",
  matBark:"#666851",matRod:"#b9946b",matReed:"#9b956e",matFlag:"#bca984",matInk:"#384e42",matLip:"#ccc29d"};
const materials=Object.fromEntries(Object.entries(colors).map(([name,color])=>[name,{color}]));
function rectangle(m,k,at,x,y,w,h,depth){
  face(m,k,[[x-w/2,y-h/2],[x+w/2,y-h/2],[x+w/2,y+h/2],[x-w/2,y+h/2]].map(([u,v])=>at(u,v,depth)));
}
function emblem(m,at,scale,dx=0){
  // Three warp ends interrupt the alternating ochre picks of the workshop mark.
  const patch=(k,u,v,w,h,d)=>rectangle(m,k,at,dx+u*scale,v*scale,w*scale,h*scale,d);
  for(let col=0;col<3;col++)patch("rush-willow",(col-1)*.20,0,.143,.72,.008);
  for(let row=0;row<3;row++){
    const y=(row-1)*.19;
    patch("rush-straw",0,y,.72,.128,.009);
    for(let col=0;col<3;col++)if((row+col)%2)patch("rush-willow",(col-1)*.20,y,.143,.135,.010);
  }
}
function plaque(m,x,y,z,nx,nz,word){
  const at=(u,v,h)=>[x-u*nz+nx*h,y+v,z+u*nx+nz*h];
  rectangle(m,"matBark",at,0,0,1.435,.423,.000);
  rectangle(m,"matLip",at,0,0,1.414,.405,.002);
  rectangle(m,"matInk",at,0,0,1.385,.376,.004);
  emblem(m,at,.375,-.509);
  letters(m,word,word==="HIDE"?.042:.040,(u,v)=>at(u+.148,v,.012));
}
function groundArrow(m,x,z,dx,dz,y){
  const l=Math.hypot(dx,dz),a=dx/l,b=dz/l;
  const at=(u,v,h)=>[x+u*a-v*b,y+h,z+u*b+v*a];
  rectangle(m,"matBark",at,0,0,.94,.47,0);
  rectangle(m,"matFlag",at,0,0,.90,.43,.002);
  rectangle(m,"matInk",at,-.248,0,.345,.34,.004);
  emblem(m,at,.39,-.248);
  rectangle(m,"matInk",at,.095,0,.245,.064,.005);
  face(m,"matInk",[[.193,-.132],[.423,0],[.193,.132]].map(([u,v])=>at(u,v,.006)));
}
function hurdle(m,b){
  const alongX=b.w>b.d,L=alongX?b.w:b.d;
  const point=(u,y,v)=>[b.x+(alongX?u:v),y,b.z+(alongX?v:u)];
  const part=(k,u,y,v,w,h,d)=>box(m,k,...point(u,y,v),alongX?w:d,h,alongX?d:w);
  part("matFlint",0,.128,0,L,.256,.20);
  const stones=Math.ceil(L/.67);
  for(let i=0;i<stones;i++)part(i%4?"matStone":"matLime",((i+.5)/stones-.5)*L,.125,0,L/stones-.014,.204,.204);
  part("matBark",0,.296,0,L,.074,.133);
  const bays=Math.max(2,Math.ceil(L/.46)),step=(L-.086)/bays;
  for(let i=0;i<=bays;i++)part("matCoppice",-L/2+.043+i*step,.565,0,.054,.525,.076);
  // Willow rods physically cross the upright on opposite sides in successive courses.
  for(let j=0;j<5;j++){
    const y=.382+j*.083, k=j%2?"matReed":"matRod";
    for(let i=0;i<bays;i++){
      const a=-L/2+.043+i*step, c=a+step,off=((i+j)%2===0?1:-1)*.055;
      for(const side of [-1,1])face(m,k,[point(a,y-.026,off+side*.009),point(c,y-.026,-off+side*.009),point(c,y+.025,-off+side*.009),point(a,y+.025,off+side*.009)]);
    }
  }
  part("rush-worn",0,b.h-.033,0,L,.066,.183);
}
function buildYard(walls){
  const m=mesh("reedline-rush-shelter");
  for(const wall of walls)hurdle(m,wall);
  // A pegged split-timber apron reads as a dry work surface between the two open gates.
  face(m,"matStone",[[-18.79,-.032,25.72],[-18.79,-.032,31.09],[-11.41,-.032,31.09],[-11.41,-.032,25.72]]);
  for(let i=0;i<18;i++){
    const z=25.73+i*.297;
    face(m,i%4?"matFlag":"matLime",[[-18.78,-.030,z],[-18.78,-.030,z+.286],[-11.42,-.030,z+.286],[-11.42,-.030,z]]);
  }
  plaque(m,-11.183,.563,26.82,1,0,"WEAVE");plaque(m,-11.417,.563,26.82,-1,0,"HIDE");
  plaque(m,-14.82,.563,25.484,0,-1,"WEAVE");plaque(m,-14.82,.563,25.716,0,1,"SEDGE");
  plaque(m,4.633,1.54,37.00,-1,0,"WEAVE");plaque(m,-28.16,1.54,13.042,0,1,"WEAVE");
  groundArrow(m,2.06,37.53,0,-1,-.021);groundArrow(m,1.97,28.72,-1,0,-.025);
  groundArrow(m,-4.98,28.72,-1,0,-.032);groundArrow(m,-10.13,28.72,-1,0,-.031);
  groundArrow(m,-26.25,15.32,0,1,.002);groundArrow(m,-26.25,22.70,1,0,-.031);
  groundArrow(m,-20.63,22.70,1,.24,-.031);groundArrow(m,-16.70,24.35,0,1,-.031);
  return m;
}
export function withWeavingShelter(scene,plan){
  if(!plan.rooms.some(r=>r.id==="rush-weavers-shelter"))return scene;
  const b=plan.blocks.find(v=>v.id==="rush-weaving-bench"),walls=plan.blocks.filter(v=>v.kind==="rush-curb");
  if(!b||walls.length!==6||!["rush-garden-gate","rush-meadow-gate"].every(id=>plan.doors.some(d=>d.id===id)))return scene;
  const yard=buildYard(walls),bank=buildRushBench(b),tips=[buildRushWeft(b,false),buildRushWeft(b,true)];
  function decorate(base){
    const instances=[...base.instances,...[yard,bank,tips[0]].map(m=>instance(m.id,0,0,0))];
    const palette={...base.materials,...materials,...rushMaterials};
    const explorePlace={...base.explorePlace,arrivalClue:base.explorePlace.arrivalClue+" From the west garden door, follow the woven WEAVE signs to the shelter."};
    function weaveShelterScene(position){
      if(position!==1&&position!==2)throw new RangeError("Choose a loose or tucked strip.");
      return pair[position-1];
    }
    const pair=tips.map(t=>({...base,materials:palette,instances,explorePlace,weaveShelterScene,meshes:[...base.meshes,yard,bank,t]}));
    if(base.prepareBackground){
      let prepared;
      pair.forEach((s,i)=>s.prepareBackground=async()=>{
        prepared??=Promise.resolve(base.prepareBackground()).then(b=>b===base?pair:decorate(b));
        return (await prepared)[i];
      });
    }
    return pair;
  }
  return decorate(scene)[0];
}
