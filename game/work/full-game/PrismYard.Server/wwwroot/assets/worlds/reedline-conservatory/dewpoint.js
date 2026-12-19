import {box,face,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="dewInk",lake="dewPool",wash="dewMist",jade="dewJade",light="dewMint";
const paper="dewIvory",rose="dewRose",tangerine="dewPollen",glow="dewGlow";
const colours={
  [ink]:"#102c37",[lake]:"#185568",[wash]:"#378687",[jade]:"#42ae82",
  [light]:"#adedd1",[paper]:"#fff4d2",[rose]:"#f5685b",[tangerine]:"#ffb434",
  [glow]:"#8bffff",dewSun:"#ffcb61",dewBud:"#fff6d0",dewBand:"#df9238",
  dewArc:"#87f5fd",dewPin:"#ff743a",dewLit:"#8ff9ec",dewDrop:"#69ddef"
};
export const dewMaterials=Object.fromEntries(Object.entries(colours).map(([id,color])=>[id,{color}]));

// A paper-cut lily. Keep each leaf convex so the two renderers triangulate
// the folded edges the same way.
function lily(p,x,y,scale,d){
  function petal(angle,length,width,mat,z){
    const c=Math.cos(angle),s=Math.sin(angle);
    const at=(u,v,h)=>[x+scale*(c*u+s*v),y+scale*(c*v-s*u),h];
    const tip=at(0,length,z),root=at(0,-.055,z);
    p.patch(mat,[root,at(-width,length*.46,z),tip,at(width,length*.46,z)]);
    p.patch(rose,[at(0,-.045,z+.001),at(0,length*.75,z+.001),at(width*.62,length*.38,z+.001)]);
  }
  for(const k of [-1,1]){
    petal(k*.58,.84,.166,paper,d);
    petal(k*1.07,.86,.162,paper,d+.003);
    petal(k*1.46,.668,.118,tangerine,d+.006);
  }
  petal(0,.98,.165,"dewBud",d+.009);
  p.disk(tangerine,x,y+.025*scale,d+.012,.125*scale,12);
}

function marsh(p){
  p.rect(ink,0,1.62,.003,4.48,2.6);
  p.rect(tangerine,0,1.62,.005,4.39,2.51);
  p.rect(lake,0,1.62,.007,4.35,2.47);
  p.rect(wash,0,1.476,.009,4.35,1.308);
  p.rect(light,0,1.438,.011,4.35,.596);
  p.disk("dewSun",-.85,1.923,.013,.616,32);
  for(const [x,y,w] of [[-1.63,2.33,.79],[-1.52,2.235,1.22],[-.49,1.81,.74],
                        [.28,2.472,.91],[1.445,2.569,.857],[1.176,2.475,1.13]])
    p.rect(paper,x,y,.015,w,.031);
  // Low hills on the far bank, with a strip of sun between the ridges.
  for(const [x,y,w] of [[-1.82,1.56,.34],[-1.47,1.62,.49],[-.16,1.44,.7],
                        [.813,1.895,.931],[1.69,1.661,.48]])
    p.patch(wash,[[x-w,1.17,.017],[x,y,.017],[x+w,1.17,.017]]);
  p.rect(ink,0,.832,.019,4.35,.882);
  for(let i=0;i<7;i++)p.rect(i%2?rose:tangerine,-.85+.101*Math.sin(i*5),1.224-i*.108,.021,
                            .954-i*.102,.039);
  for(const [x,y,w] of [[-1.62,.82,.49],[-.083,1.02,.754],[.55,1.21,1.56],
                        [.62,.76,1.657],[1.44,.94,.928],[.34,.54,.791]])
    p.rect(wash,x,y,.023,w,.031);
  for(const k of [-1,1]){
    for(let i=0;i<4;i++){
      const x=k*(1.515+i*.169),y=[1.93,2.359,1.773,2.183][i];
      p.brace(jade,x,.498,x+.112*k,y,.029,.025);
      p.brace(ink,x+.108*k,y-.047,x+.149*k,y+.27,.089,.026);
      p.brace(tangerine,x+.124*k,y+.039,x+.148*k,y+.231,.045,.027);
      p.patch(jade,[[x,.53,.028],[x-.205*k,1.15,.028],[x-.26*k,1.64,.028]]);
    }
    p.patch(jade,[[.428,.878,.03],[.42+k*.537,1.085,.03],[.42+k*.942,.92,.03],[.42+k*.362,.794,.03]]);
  }
  lily(p,.431,1.043,1.259,.033);
  for(const k of [-1,1])for(const y of [.48,2.76])p.disk(paper,2.084*k,y,.047,.035,8);
}

export function paintGallery(scene){
  const shell=scene.meshes.find(m=>m.id==="reedline-conservatory-walls-and-openings");
  const points=f=>f.indices.map(i=>shell.vertices[i]);
  const wall=shell.faces.find(f=>points(f).every(([x])=>Math.abs(x+10.2)<1e-6) &&
    Math.max(...points(f).map(v=>v[2]))>=15);
  const vs=points(wall),edge=Math.max(...vs.map(v=>v[2])),start=Math.min(...vs.map(v=>v[2]));
  // Inset the painting in the original plaster. The solid raised perimeter
  // and the four reveals preserve the wall silhouette at grazing angles.
  shell.faces.splice(shell.faces.indexOf(wall),1);
  const p=panel(shell,([u,y,d])=>[-10.2+.051-d,y,12.5-u],-1);
  for(const [l,r,b,t] of [[12.5-edge,-2.24,0,4.8],[2.24,12.5-start,0,4.8],
                           [-2.24,2.24,0,.32],[-2.24,2.24,2.92,4.8]])
    p.rect(wall.material,(l+r)/2,(b+t)/2,.051,r-l,t-b);
  const rim=[[10.26,.32],[14.74,.32],[14.74,2.92],[10.26,2.92]];
  for(let i=0;i<4;i++){
    const [z,y]=rim[i],[u,v]=rim[(i+1)%4];
    face(shell,ink,[[-10.2,y,z],[-10.2,v,u],[-10.152,v,u],[-10.152,y,z]]);
  }
  marsh(p);
}

function condensate(p){
  p.rect(ink,0,1.01,.351,.965,1.204);
  p.rect(tangerine,0,1.01,.354,.89,1.126);
  p.rect(lake,0,1.01,.357,.853,1.089);
  p.disk(wash,0,1.114,.359,.374,24);
  // Fold the broad leaf around the centre vein. A single droplet is left
  // near the tip, under the same amber sun the crew painted on the wall.
  p.disk("dewSun",.183,1.304,.36,.132,16);
  p.patch(jade,[[-.34,.938,.361],[-.243,1.225,.361],[-.011,1.358,.361],[.24,1.067,.361],[.282,.791,.361]]);
  p.patch(light,[[-.34,.938,.362],[-.05,.786,.362],[.282,.791,.362],[-.048,.958,.362]]);
  p.brace(paper,-.364,1.193,.281,.79,.026,.364);
  for(let i=0;i<3;i++)p.brace(light,-.23+i*.135,1.126-i*.084,-.202+i*.15,1.209-i*.087,.017,.365);
  p.patch("dewDrop",[[.28,.765,.366],[.222,.665,.366],[.34,.665,.366]]);
  p.disk("dewDrop",.281,.66,.367,.06,12);
  p.disk(paper,.264,.65,.369,.015,8);
  for(let i=0;i<3;i++)p.rect(light,-.093,.695-i*.069,.365,.448-.079*i,.023);
}

function sensor(p){
  p.rect(ink,0,1.013,.352,.953,1.205);
  p.rect(wash,0,1.013,.355,.877,1.134);
  p.rect(ink,0,1.017,.357,.844,1.092);
  const point=(i,r,z)=>[Math.cos(i)*r,1.105+Math.sin(i)*r,z];
  for(let i=0;i<12;i++){
    const a=(i-1.95)*Math.PI/10,b=a+.243;
    p.patch(i<3?"dewPin":"dewArc",[point(a,.244,.361),point(a,.365,.361),point(b,.365,.361),point(b,.244,.361)]);
  }
  p.disk(lake,0,1.105,.36,.203,20);
  p.brace("dewPin",-.091,1.067,.305,1.242,.037,.364);
  p.disk(paper,0,1.105,.367,.066,12);
  p.disk(ink,0,1.105,.37,.036,8);
  for(let i=0;i<5;i++){
    const x=(2-i)*.141;
    p.rect(lake,x,.681,.36,.107,.206);
    if(i<4)p.rect("dewLit",x,.68,.365,.06,.147);
    else p.brace("dewPin",x-.036,.607,x+.036,.743,.031,.365);
  }
}

export function nurseryScreen(m,{w,h,d}){
  const ratio=1.75/w;
  for(const v of m.vertices)v[0]=.5+(v[0]-.5)*ratio;
  // The handle on the east end stays put. Only the western binding is new.
  box(m,"dewBand",-ratio/2,.5,0,1-ratio,1,1);
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z])=>[.5+(x-1.75/2)/w,y/h,side*z/d],side);
    (side<0?condensate:sensor)(p);
    for(const x of [-.415,.415])for(const y of [.488,1.534])p.disk(paper,x,y,.371,.016,8);
  }
  return m;
}

// A square downpipe from the roof to the irrigation channel. The sections
// have flush collars and share exact endpoints with the north gallery wall.
export function withDewpoint(scene,plan){
  paintGallery(scene);
  const {x,z,w,d,h}=plan.blocks.find(b=>b.id==="gallery-end-cap");
  const pipe=mesh("dew-downpipe");
  let y=0;
  for(const [top,mat] of [[.26,ink],[.35,"dewBand"],[1.06,lake],[1.16,"dewBand"],
                         [1.21,ink],[1.3,"dewBand"],[2.93,lake],[3.03,"dewBand"],
                         [4.35,lake],[4.45,"dewBand"],[h,ink]]){
    box(pipe,mat,0,(y+top)/2,0,w,top-y,d);
    y=top;
  }
  return {...scene,nurseryScreen,materials:{...scene.materials,...dewMaterials},
    meshes:[...scene.meshes,pipe],instances:[...scene.instances,instance(pipe.id,x,0,z)]};
}
