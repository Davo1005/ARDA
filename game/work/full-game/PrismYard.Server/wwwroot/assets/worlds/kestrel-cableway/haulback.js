// The winch is an optional Explore exhibit. The ordinary relay mesh stays
// intact, including the occupant, its shutters and both suspension grips.
import {rescueLight} from "./rescue-light.js";
import {stationFaces,landingSegment} from "./haul-station.js";

const start=18/48,end=landingSegment/48,preload=850,rolling=5250;
const duration=preload+rolling;
const clamp=t=>Math.max(0,Math.min(1,t));
const smooth=t=>t*t*(3-2*t);
const cable=t=>[3+49*t,8.9+6.7*t-4.54*t*(1-t),-6.7-18*t];
const origin=cable(start);

export function carriageState(action){
  const {stage,elapsed,still}=action;
  const arrived=stage==="home" || (stage==="travel" && (still || elapsed>=duration));
  const clock=arrived ? duration : stage==="travel" ? Math.max(0,elapsed) : 0;
  const tension=smooth(clamp(clock/preload));
  // A quintic ease has zero velocity and acceleration at both stations.
  // The suspended body trails acceleration and leans back under braking.
  const u=clamp((clock-preload)/rolling),progress=u*u*u*(10+u*(-15+6*u));
  const acceleration=60*u*(1-u)*(1-2*u);
  const tilt=.007*acceleration;
  const t=start+(end-start)*progress;
  const [x,y,z]=cable(t);
  return {...action,stage:arrived?"home":stage,t,tension,progress,tilt,position:[x,y-4.29,z]};
}

function carriage(scene,relay){
  // Keep the original shared points and face winding. Animate one vertex
  // per index, including both sets of hand-painted window fittings.
  const indices=new Map(),vertices=[],positions=[];
  const channel=hex=>[1,3,5].map(k=>parseInt(hex.slice(k,k+2),16));
  const faces=relay.faces.slice(relay.carStart).map(({indices:ids,material})=>{
    const points=ids.map(id=>{
      if(!indices.has(id)){
        indices.set(id,positions.length);
        vertices.push(relay.vertices[id]);
        positions.push([0,0,0]);
      }
      return positions[indices.get(id)];
    });
    const [a,b,c]=points.map((_,i)=>relay.vertices[ids[i]]);
    const u=b.map((x,i)=>x-a[i]),v=c.map((x,i)=>x-a[i]);
    const n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];
    const cosine=n.reduce((sum,x,i)=>sum+x*scene.lighting.direction[i],0)/(Math.hypot(...n)||1);
    const color=channel(scene.materials[material].color).map(c=>Math.round(c*(.79+.21*Math.max(0,cosine))));
    return {points,color};
  });
  return {faces,vertices,positions};
}

function move(point,[x,y,z],state){
  const [px,foot,pz]=state.position;
  const dy=y-origin[1],dx=x-origin[0];
  // The two trolley shoes run on the changing slope above the hinge.
  // Below the hinge the cabin and hanger rotate together.
  const pivot=-.585;
  const angle=dy<pivot ? state.tilt : 0;
  const s=Math.sin(angle),c=Math.cos(angle);
  point[0]=px+c*dx-s*(dy-pivot);
  point[1]=foot+4.29+pivot+s*dx+c*(dy-pivot)+
    (dy>-.32 ? 9.08*(state.t-start)*dx/49 : 0);
  point[2]=pz+z-origin[2];
}

// A second, bronze return rope is loose until the drum takes its weight.
function haulRope(faces,state){
  const [x,y,z]=cable(state.t);
  const anchor=cable(0),sag=(1-state.tension)*1.27+.05;
  const at=u=>[anchor[0]+u*(x-anchor[0]),anchor[1]+u*(y-anchor[1])-.54-4*sag*u*(1-u),
    anchor[2]+u*(z-anchor[2])-.16];
  let a=at(0);
  for(let i=1;i<=16;i++){
    const b=at(i/16),up=([x,y,z])=>[x,y+.084,z];
    faces.push({color:[242,165,63],points:[a,b,up(b),up(a)]});
    a=b;
  }
}

export function haulbackView(){
  const relay=this.meshes.find(m=>m.id==="frontline-relay");
  if(!Number.isInteger(relay.carStart))throw Error("Missing Kestrel car fittings");
  const car=carriage(this,relay);
  const empty={...relay,faces:relay.faces.slice(0,relay.carStart)};
  function viewFaces(camera,eye,{active,player}){
    if(active || !player?.haulback)return;
    const state=carriageState(player.haulback);
    const faces=stationFaces(state);
    haulRope(faces,state);
    for(let i=0;i<car.vertices.length;i++)move(car.positions[i],car.vertices[i],state);
    faces.push(...car.faces);
    const looking=state.stage==="ready" && state.code==="sls";
    const lamp=rescueLight(camera,eye,{active:false,player:{rescueLamp:{
      ...state,code:"sls",stage:looking?"watch":state.stage==="alarm"?"miss":"safe"
    }}});
    for(const face of lamp){
      for(const p of face.points)move(p,p,state);
      faces.push(face);
    }
    return faces;
  }
  return {...this,haulbackDuration:duration,viewFaces,
    meshes:this.meshes.map(m=>m===relay?empty:m)};
}
