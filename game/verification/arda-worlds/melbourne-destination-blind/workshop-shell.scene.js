// Isolated Melbourne workshop study. Serve beside route-study.json in the study overlay.
import {box,face,mesh,strut} from "/assets/depot/geometry.js";
import study from "./route-study.json" with {type:"json"};

const colors={
  blindBrick:"#a16d54", blindLime:"#c3af88", blindSill:"#95826a", blindRail:"#476b61",
  blindWindow:"#a9bfaf", blindFloor:"#b5ab90", blindOchre:"#cfaa65", blindRoof:"#83988d"
};
export const workshopShellMaterials=Object.fromEntries(Object.entries(colors).map(([key,color])=>[key,{color}]));

export function buildWorkshopShell() {
  const m=mesh("melbourne-destination-workshop-study");
  const walls=study.addedBlocks.filter(b=>b.kind==="wall");
  for(const b of walls) {
    const alongX=b.w>b.d;
    const outer=b.id==="blind-west"||b.id.startsWith("blind-south")?-1:1;
    const length=alongX?b.w:b.d;
    const part=(mat,u,y,v,w,h,d)=>box(m,mat,b.x+(alongX?u:v*outer),y,b.z+(alongX?v*outer:u),
      alongX?w:d,h,alongX?d:w);
    part("blindLime",0,b.h/2,0,length,b.h,.16);
    part("blindBrick",0,b.h/2,.073,length,b.h,.033);
    part("blindSill",0,.19,0,length+.012,.38,.193);
    part("blindRail",0,2.81,0,length,.14,.207);
    // Small clerestory sashes are set high on the tram and crosswalk exterior elevations.
    if(b.id==="blind-east-south"||b.id==="blind-south-east"){
      const count=Math.max(1,Math.floor(length/1.1));
      for(let i=0;i<count;i++) {
        const w=length/count-.18,u=-length/2+(i+.5)*length/count;
        part("blindRail",u,2.41,.10,w,.48,.035);
        part("blindWindow",u,2.41,.126,w-.09,.38,.018);
        part("blindRail",u,2.41,.139,.039,.39,.019);
      }
    }
  }
  for(const d of study.addedDoors) {
    const south=d.axis==="x";
    const at=(u,y,v)=>south?[d.x+u,y,d.z-v]:[d.x+v,y,d.z+u];
    const part=(mat,u,y,v,w,h,depth)=>box(m,mat,...at(u,y,v),south?w:depth,h,south?depth:w);
    for(const side of [-1,1])part("blindRail",side*(d.width/2+.037),d.height/2,0,.074,d.height,.213);
    part("blindRail",0,(d.height+3)/2,0,d.width,3-d.height,.20);
    for(const side of [-1,1]) {
      // Two cream tram route discs distinguish the public entrance at the stop from the workroom return.
      const cy=2.69;
      part("blindOchre",0,2.92,.111*side,d.width+.084,.038,.027);
      for(const shift of (south?[0]:[-.20,.20])) {
        const corners=Array.from({length:12},(_,i)=>at(shift+.149*Math.cos(i*Math.PI/6),
          cy+.149*Math.sin(i*Math.PI/6),side*.103));
        face(m,"blindLime",corners);
        part("blindRail",shift,cy,side*.109,.170,.042,.010);
      }
    }
  }
  const west=-27.70,east=-23.40,south=-25.75,north=-18.60,mid=(west+east)/2;
  box(m,"blindFloor",mid,-.023,(south+north)/2,east-west,.054,north-south);
  for(let x=west+.33;x<east;x+=.32){
    face(m,"blindSill",[[x,.007,south+.08],[x,.007,north-.08],[x+.012,.007,north-.08],[x+.012,.007,south+.08]]);
  }
  for(const side of [-1,1]) {
    const eave=side<0?west-.10:east+.12;
    const roof=(x,z,y)=>[x,y,z];
    face(m,side<0?"blindRoof":"blindWindow",[roof(eave,south-.12,3),roof(eave,north+.12,3),
      roof(mid,north+.12,3.58),roof(mid,south-.12,3.58)]);
    for(let i=0;i<=6;i++){
      const z=south+.02+i*(north-south-.04)/6;
      strut(m,"blindRail",[eave,2.978,z],[mid,3.56,z],.069);
    }
    for(const z of [south,north])face(m,"blindLime",[[mid,3.58,z],[eave,3.0,z],[mid,3.0,z]]);
  }
  strut(m,"blindRail",[mid,3.59,south-.14],[mid,3.59,north+.14],.086);
  return m;
}
