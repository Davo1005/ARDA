import {box,face,instance} from "../../depot/geometry.js";
import {buildDispatchBench,buildDispatchCarrier,dispatchBoardMaterials} from "./dispatch-board.js";
import {buildDispatchShell,dispatchShellMaterials,enamelSign} from "./dispatch-shell.js";

function arrow(m,at){
  const paint=points=>face(m,"dispatchLetter",points.map(([u,v])=>at(u,v,.009)));
  paint([[-.345,-.060],[.045,-.060],[.045,.060],[-.345,.060]]);
  paint([[.045,-.181],[.365,0],[.045,.181]]);
}
function groundMark(m,x,z,dx,dz){
  const d=Math.hypot(dx,dz),c=dx/d,s=dz/d;
  const at=(u,v,h)=>[x+u*c-v*s,-.021+h,z+u*s+v*c];
  const patch=(k,w,h,t)=>face(m,k,[at(-w,-h,t),at(-w,h,t),at(w,h,t),at(w,-h,t)]);
  patch("dispatchIron",.535,.282,0);patch("dispatchLip",.517,.264,.002);
  patch("dispatchEnamel",.489,.238,.004);
  arrow(m,at);
  // Two brass roller marks distinguish this path from the inspection carrier's cream ramp arrows.
  for(const t of [-.125,.125])
    face(m,"dispatch-brass",Array.from({length:10},(_,i)=>{
      const a=i*Math.PI/5;return at(-.420+.037*Math.cos(a),t+.037*Math.sin(a),.011);
    }));
}
function approachSigns(m,plan,door){
  const hallExit=plan.doors.find(d=>d.id==="east-exit");
  if(hallExit){
    const x=hallExit.x+.472,z=hallExit.z+3.38;
    for(const offset of [-.53,.53])box(m,"dispatchIron",x-.14,1.48,z+offset,.28,.048,.045);
    enamelSign(m,(u,v,h)=>[x+h,1.48+v,z+u],"DISPATCH");
    const end=z+.855;
    box(m,"dispatchIron",x+.002,1.48,end,.015,.32,.337);
    const at=(u,v,h)=>[x+.01+h,1.48+v*.64,end+u*.40];
    arrow(m,at);
    groundMark(m,hallExit.x+4,hallExit.z+2.94,0,1);
    groundMark(m,hallExit.x+4,17.30,5,7.2);
    groundMark(m,18.12,24.50,1,0);
  }
  groundMark(m,door.x,door.z-2.40,0,1);
}
export function withDispatchOffice(scene,plan){
  if(!plan.rooms.some(r=>r.id==="cableway-dispatch-office"))return scene;
  const counter=plan.blocks.find(b=>b.id==="dispatch-route-counter");
  const walls=plan.blocks.filter(b=>b.kind==="dispatch-wall");
  const south=plan.doors.find(d=>d.id==="dispatch-carrier-door"),west=plan.doors.find(d=>d.id==="dispatch-winch-door");
  if(!counter||walls.length!==6||!south||!west)return scene;
  const shell=buildDispatchShell(walls,[south,west]),board=buildDispatchBench(counter);
  approachSigns(shell,plan,south);
  const markers=[buildDispatchCarrier(counter,0),buildDispatchCarrier(counter,1)];
  function decorate(base){
    const materials={...base.materials,...dispatchBoardMaterials,...dispatchShellMaterials};
    const instances=[...base.instances,...[shell,board,markers[0]].map(m=>instance(m.id,0,0,0))];
    const explorePlace={...base.explorePlace,arrivalClue:base.explorePlace.arrivalClue+" Continue down the north boarding ramp to DISPATCH."};
    function dispatchOfficeScene(position){
      if(position!==1&&position!==2)throw new RangeError("Choose the valley or summit stop.");
      return states[position-1];
    }
    const states=markers.map(m=>({...base,materials,instances,explorePlace,dispatchOfficeScene,
      meshes:[...base.meshes,shell,board,m]}));
    if(base.prepareBackground){
      let prepared;
      states.forEach((state,i)=>state.prepareBackground=async()=>{
        prepared??=Promise.resolve(base.prepareBackground()).then(next=>next===base?states:decorate(next));
        return (await prepared)[i];
      });
    }
    return states;
  }
  return decorate(scene)[0];
}

