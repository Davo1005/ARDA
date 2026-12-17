import {box, face, mesh} from "../../depot/geometry.js";

const colors = {
  karasDamp:"#9a6750", karasRidge:"#b88564", karasInner:"#6c493a", karasFired:"#b56948",
  karasLip:"#cf926b", karasBand:"#80442f", karasTuff:"#9b756b", karasLime:"#cec3a6"
};
export const karasMaterials = Object.fromEntries(Object.entries(colors).map(([key,color])=>[key,{color}]));

const turn=2*Math.PI, sides=48, foot=.16;
const lowerBody=[[0,.22],[.06,.25],[.19,.32],[.40,.42],[.65,.54],[.85,.61],[1.02,.65]];
const shoulders=[[1.16,.66],[1.34,.61],[1.48,.51],[1.60,.35],[1.69,.27],[1.78,.27]];

function point(plinth,radius,height,angle) {
  return [plinth.x+radius*Math.cos(angle),foot+height,plinth.z+radius*Math.sin(angle)];
}

function vesselWall(m,plinth,profile,outer) {
  // The inside returns along the same thrown form, 47 mm behind the outer wall.
  const path=[...profile,...profile.slice().reverse().map(([h,r])=>[Math.max(.04,h),r-.047])];
  for(let band=1;band<path.length;band++) {
    const [y0,r0]=path[band-1],[y1,r1]=path[band];
    const finish=band<profile.length ? outer : "karasInner";
    for(let i=0;i<sides;i++) {
      const a=turn*i/sides,b=turn*(i+1)/sides;
      face(m,finish,[point(plinth,r0,y0,a),point(plinth,r1,y1,a),point(plinth,r1,y1,b),point(plinth,r0,y0,b)]);
    }
  }
  const [bottom,r]=path.at(-1);
  face(m,"karasInner",Array.from({length:sides},(_,i)=>point(plinth,r,bottom,-turn*i/sides)));
}

function clayCord(m,plinth,finish,start,end,radius,height,thickness,segments,open=false) {
  const ring=(t,j)=>{
    const angle=start+(end-start)*t,cross=turn*j/8;
    return point(plinth,radius(t)+thickness(t)*Math.cos(cross),height(t)+thickness(t)*Math.sin(cross),angle);
  };
  for(let i=0;i<segments;i++)for(let j=0;j<8;j++)
    face(m,finish,[ring(i/segments,j),ring(i/segments,j+1),ring((i+1)/segments,j+1),ring((i+1)/segments,j)]);
  if(open) {
    face(m,finish,Array.from({length:8},(_,j)=>ring(0,7-j)));
    face(m,finish,Array.from({length:8},(_,j)=>ring(1,j)));
  }
}

export function buildKarasVessels(unfinished,fired) {
  const m=mesh("yerevan-karas-vessels");
  for(const p of [unfinished,fired]) {
    box(m,"karasTuff",p.x,.035,p.z,p.w,.07,p.d);
    box(m,"karasLime",p.x,.115,p.z,p.w-.18,.09,p.d-.19);
  }
  vesselWall(m,unfinished,lowerBody,"karasDamp");
  clayCord(m,unfinished,"karasRidge",-.24,2.70*turn-.24,
    t=>.638+.018*Math.sin(Math.PI*t),t=>1.005+.202*t,
    t=>.041*(1-.63*Math.max(0,(t-.94)/.06)),130,true);
  vesselWall(m,fired,[...lowerBody,...shoulders],"karasFired");
  clayCord(m,fired,"karasLip",0,turn,()=>.283,()=>1.786,()=>.036,sides);
  for(const h of [1.202,1.249])clayCord(m,fired,"karasBand",0,turn,()=>.651-(h-1.202)*.28,()=>h,()=>.010,sides);
  for(let i=0;i<36;i++) {
    const a=turn*i/36,r=.653,h=1.224;
    face(m,"karasLip",[point(fired,r,h-.014,a-.016),point(fired,r+.006,h,a-.023),
      point(fired,r+.006,h+.014,a+.016),point(fired,r,h,a+.023)]);
  }
  return m;
}

