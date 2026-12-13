// Original salt-weathered paving and fixed daylight detail for the measuring house.
import {box,face,mesh} from "../../depot/geometry.js";

export function tideFinishes(plan) {
  const m=mesh("saffron-apron-and-light");
  const surface=(material,points)=>face(m,material,points);
  function pave(mat,x,z,w,d,y) {
    surface(mat,[[x-w/2,y,z-d/2],[x-w/2,y,z+d/2],[x+w/2,y,z+d/2],[x+w/2,y,z-d/2]]);
  }
  const slabMats=["slabDry","slabGold","slabDry","slabSalt","slabShade"];
  // Broad, staggered limestone flags meet the narrow ceramic datum at the entrance.
  for(let row=0;row<9;row++) for(let col=0;col<12;col++) {
    const x=-17.1+col*3.22+(row%2)*1.61,z=-29.3+row*2.52;
    pave(slabMats[(3*row+col*7)%5],x,z,3.196,2.492,-.041);
    if((row+2*col)%7===0) {
      const y=-.036;
      surface("saltBloom",[[x-.99,y,z+.84],[x-.75,y,z+.78],[x+.09,y,z+.76],
        [x+.37,y,z+.81],[x-.05,y,z+.858]]);
    }
  }
  for(let z=-11;z<16;z+=2.6) {
    for(let x=11.8;x<32;x+=3.4) pave(slabMats[Math.abs(Math.round(z+x))%5],x,z,3.37,2.565,-.043);
  }
  // Grated channels and their cast lips lie flush with the walking surface.
  for(const x of [-11.4,9.95]){
    pave("shutterDark",x,1.2,.36,22.6,.003);
    for(let i=0;i<55;i++)pave("nickel",x,-9.9+i*.41,.33,.12,.012);
  }
  // Muted perimeter shade and wall-scaled shadow under the entrance visor. These
  // are tied to the static sun, while the sun-facing front of the tower stays bright.
  const front=plan.doors.find(d=>d.id==="south-entry"), z=front.z-.217;
  for (const wall of plan.blocks.filter(b=>b.id.startsWith("south-"))) {
    const a=wall.x-wall.w/2,b=wall.x+wall.w/2;
    const frontBand=(mat,y0,y1)=>surface(mat,[[a,y0,z],[b,y0,z],[b,y1,z],[a,y1,z]]);
    frontBand("fasciaShade",4.30,4.60);frontBand("dustLight",4.23,4.30);
    // Sparse formwork joints stay above the 0.9 m ceramic band.
    for(let x=a+1.05;x<b-.25;x+=2.45)box(m,"dustLight",x,2.40,z,.014,2.77,.008);
    box(m,"dustLight",wall.x,2.74,z,wall.w,.013,.009);
  }
  const jambOffset=front.width/2+.31;
  for(const s of [-1,1]){
    const x=front.x+s*jambOffset;
    box(m,"stoneCool",x,1.63,front.z-.03,.30,3.26,.78);
    for(let i=0;i<5;i++)box(m,"lime",x,.45+i*.62,front.z-.43,.29,.044,.027);
  }
  const ey=3.20, nearZ=front.z-.405, farZ=front.z+.37;
  surface("shutterDark",[[front.x-front.width/2,ey,nearZ],[front.x+front.width/2,ey,nearZ],
    [front.x+front.width/2,ey,farZ],[front.x-front.width/2,ey,farZ]]);
  // Shaded return face of the northern masonry and the light rake from the high well.
  const north=plan.blocks.find(w=>w.id==="north"), nz=north.z-north.d/2-.012;
  surface("plasterCool",[[-9.77,.99,nz],[-3.0,.99,nz],[-1.05,4.15,nz],[-9.77,4.15,nz]]);
  surface("dustLight",[[-3.0,.99,nz-.006],[-2.63,.99,nz-.006],[-.79,4.15,nz-.006],[-1.05,4.15,nz-.006]]);
  const gaugeNiche=(x,z)=>{
    box(m,"stoneCool",x,3.26,z,1.94,1.03,.14);
    box(m,"shutterDark",x,3.23,z-.092,1.66,.78,.07);
    for(const s of [-1,1])box(m,"copper",x+s*.73,3.23,z-.14,.056,.72,.055);
    for(let i=0;i<5;i++)box(m,"nickel",x-.46+i*.23,3.23,z-.15,.045,.53,.045);
    box(m,"lime",x,2.73,z-.086,2.0,.12,.31);
  };
  gaugeNiche(-6.42,nz-.03);
  return m;
}
