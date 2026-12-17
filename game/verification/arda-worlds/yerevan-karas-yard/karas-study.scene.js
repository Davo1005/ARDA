// Overlay this study at the Yerevan scene URL. The query loads the unmodified city.
import {worldScene as city} from "/assets/worlds/yerevan/scene.js?karas-base";
import {box, face, mesh, instance} from "/assets/depot/geometry.js";

const model = mesh("karas-yard-study");
const colors = {
  clayDamp: "#9a6750", clayRidge: "#b88564", clayInner: "#6c493a",
  clayFired: "#b56948", clayLip: "#cf926b", clayBand: "#80442f",
  clayFoot: "#98553c", lime: "#cec3a6", tuff: "#9b756b", stone: "#887a6c"
};
const materials = Object.fromEntries(Object.entries(colors).map(([key, color]) => [key, {color}]));
const tau = 2 * Math.PI;
const sides = 48;
const centreX = -45.75;
const floorY = .16;
const lower = [[0,.22],[.06,.25],[.19,.32],[.40,.42],[.65,.54],[.85,.61],[1.02,.65]];
const upper = [[1.16,.66],[1.34,.61],[1.48,.51],[1.60,.35],[1.69,.27],[1.78,.27]];

function point(z, radius, height, angle) {
  return [centreX + radius*Math.cos(angle), floorY + height, z + radius*Math.sin(angle)];
}

function wall(z, profile, outer, inner) {
  // The return profile forms the open inner wall and the narrow top edge.
  const path = [...profile, ...profile.slice().reverse().map(([h,r]) => [Math.max(.04,h),r-.047])];
  for (let b=1; b<path.length; b++) {
    const [y0,r0]=path[b-1], [y1,r1]=path[b];
    const material=b < profile.length ? outer : inner;
    for (let i=0; i<sides; i++) {
      const a=tau*i/sides, next=tau*(i+1)/sides;
      face(model,material,[point(z,r0,y0,a),point(z,r1,y1,a),point(z,r1,y1,next),point(z,r0,y0,next)]);
    }
  }
  const [bottom, r]=path.at(-1);
  face(model, inner, Array.from({length:sides}, (_,i)=>point(z,r,bottom,-tau*i/sides)));
}

function cord(z, material, start, end, radius, height, section, segments) {
  const ring=(t,j)=>{
    const angle=start+(end-start)*t, cross=tau*j/8;
    return point(z,radius(t)+section(t)*Math.cos(cross),height(t)+section(t)*Math.sin(cross),angle);
  };
  for(let i=0;i<segments;i++) {
    for(let j=0;j<8;j++) {
      face(model,material,[ring(i/segments,j),ring(i/segments,j+1),
        ring((i+1)/segments,j+1),ring((i+1)/segments,j)]);
    }
  }
  if (end-start !== tau) {
    face(model,material,Array.from({length:8},(_,j)=>ring(0,7-j)));
    face(model,material,Array.from({length:8},(_,j)=>ring(1,j)));
  }
}

const unfinishedZ=55.0, firedZ=57.68;
for (const z of [unfinishedZ,firedZ]) {
  box(model,"tuff",centreX,.035,z,1.70,.07,1.66);
  box(model,"lime",centreX,.115,z,1.52,.09,1.47);
}
wall(unfinishedZ,lower,"clayDamp","clayInner");
cord(unfinishedZ,"clayRidge",-.24,2.70*tau-.24,
  t=>.638+.018*Math.sin(Math.PI*t),t=>1.005+.202*t,
  t=>.041*(1-.63*Math.max(0,(t-.94)/.06)),130);
wall(firedZ,[...lower,...upper],"clayFired","clayInner");
cord(firedZ,"clayLip",0,tau,()=>.283,()=>1.786,()=>.036,sides);
for(const h of [1.202,1.249]) {
  cord(firedZ,"clayBand",0,tau,()=>.651-(h-1.202)*.28,()=>h,()=>.010,sides);
}
for(let i=0;i<36;i++) {
  const a=tau*i/36, r=.653, h=1.224;
  face(model,"clayLip",[point(firedZ,r,h-.014,a-.016),point(firedZ,r+.006,h,a-.023),
    point(firedZ,r+.006,h+.014,a+.016),point(firedZ,r,h,a+.023)]);
}

box(model,"stone",-46.68,.20,56.34,.19,.40,5.8);
export const studyPositions = {
  pair:{x:-41.15,z:56.34,yaw:-Math.PI/2},
  coils:{x:-43.48,z:55.0,yaw:-Math.PI/2},
  fired:{x:-43.48,z:57.68,yaw:-Math.PI/2}
};
function decorate(base) {
  return {...base,materials:{...base.materials,...materials},meshes:[...base.meshes,model],
    instances:[...base.instances,instance(model.id,0,0,0)]};
}
export const worldScene=decorate(city);
if(city.prepareBackground)worldScene.prepareBackground=async()=>decorate(await city.prepareBackground());
