// Proposed Sedge Mounting House. Build this mesh with the adjacent collision study.
import {box,face,mesh,strut} from "/assets/depot/geometry.js";

const pigments={lining:"#bdb79b",plinth:"#8c8970",floor:"#aaa086",rib:"#706a54",zinc:"#8e9d8c",
  glass:"#adc8b7",timber:"#9c845e"};
export const herbariumShellMaterials=Object.fromEntries(Object.entries(pigments).map(([id,color])=>[id,{color}]));

export function buildHerbariumShell(geometry){
  const m=mesh("reedline-sedge-herbarium-study");
  const {westWallX:west,eastWallX:east,southWallZ:south,northWallZ:north,eaveY:eave,barrelVaultCrownY:crown}=geometry.pavilion;
  for(const b of geometry.addedBlocks.filter(b=>b.kind==="wall")){
    box(m,"lining",b.x,b.h/2,b.z,b.w,b.h,b.d);
    box(m,"plinth",b.x,.15,b.z,b.w+.018,.30,b.d+.018);
    box(m,"rib",b.x,eave-.055,b.z,b.w+.024,.11,b.d+.024);
  }
  box(m,"floor",(east+west)/2,-.018,(south+north)/2,east-west,.044,north-south);
  for(let z=south+.48;z<north;z+=.69)box(m,"plinth",(east+west)/2,.005,z,east-west-.18,.004,.014);
  for(const d of geometry.addedDoors){
    const alongX=d.axis==="x",beam=(mat,u,y,v,w,h,t)=>box(m,mat,d.x+(alongX?u:v),y,d.z+(alongX?v:u),alongX?w:t,h,alongX?t:w);
    beam("timber",0,(d.height+eave)/2,0,d.width,eave-d.height,.20);
    for(const sign of [-1,1])beam("rib",sign*(d.width/2+.029),d.height/2,0,.058,d.height,.228);
    beam("rib",0,d.height+.033,0,d.width+.118,.066,.228);
  }

  const arc=(i,z,yOff=0)=>{
    const t=i*Math.PI/16;
    return [(west+east)/2-(east-west+.42)/2*Math.cos(t),eave+yOff+(crown-eave)*Math.sin(t),z];
  };
  for(let i=0;i<16;i++){
    const a=arc(i,south-.19),b=arc(i+1,south-.19),c=arc(i+1,north+.19),d=arc(i,north+.19);
    face(m,i>=5&&i<11?"glass":"zinc",[a,d,c,b]);
    face(m,i>=5&&i<11?"glass":"lining",[a,b,c,d].map(p=>[p[0],p[1]-.048,p[2]]));
    for(const z of [south,north]){
      const p=arc(i,z),q=arc(i+1,z),l=[p[0],eave,z],r=[q[0],eave,z];
      face(m,"lining",i===0?[p,q,r]:i===15?[l,p,q]:[l,p,q,r]);
    }
  }
  for(const z of [south+.04,south+1.84,south+3.74,south+5.64,north-.04])
    for(let i=0;i<16;i++)strut(m,"rib",arc(i,z,-.080),arc(i+1,z,-.080),.063);
  for(const i of [0,5,8,11,16])strut(m,"rib",arc(i,south-.20,.015),arc(i,north+.20,.015),.070);

  function path(a,b,w){
    const dx=b[0]-a[0],dz=b[1]-a[1],n=Math.ceil(Math.hypot(dx,dz)/.70),s=w/(2*Math.hypot(dx,dz));
    const at=(t,side)=>[a[0]+t*dx+side*dz*s,-.010,a[1]+t*dz-side*dx*s];
    for(let i=0;i<n;i++)face(m,i%3===0?"plinth":"floor",[at((i+.015)/n,-1),at((i+.985)/n,-1),at((i+.985)/n,1),at((i+.015)/n,1)]);
  }
  path([-17.50,16.7],[-26.25,16.7],1.5);path([-22.70,16.7],[-22.70,8],1.5);
  path([-22.70,8],[-23.88,8],1.63);path([-26.25,16.7],[-26.25,12.91],1.67);
  return m;
}
