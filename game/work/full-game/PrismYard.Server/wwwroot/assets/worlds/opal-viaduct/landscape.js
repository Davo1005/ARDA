import {box, face, instance, mesh} from "../../depot/geometry.js";

// Original meshes and palette by UX/UI 02 for EXP-WORLD-UX02.
export const colors = {
  limestone:"#b9c1b5", chalk:"#e0ddc9", stoneShade:"#728383", stoneBed:"#839496",
  pier:"#8b9d98", springer:"#c0c4ae", voussoir:"#d7cdb2", archShade:"#72827b",
  bronze:"#786455", patina:"#558e86", copper:"#b88360", iron:"#3e5657",
  nacre:"#dce8d0", opal:"#a0d4c3", rose:"#d4aba2", blueGlass:"#83adb4",
  archGlass:"#bed0bf", horizonStone:"#889f9e", distantStone:"#b5c1ba",
  walk:"#bab8a6", paleJoint:"#d0cbb5", slate:"#778c8b", shadow:"#979d8e"
};

// One masonry bay with an open intrados, a separately shaded soffit and individual arch stones.
function arcadeBay() {
  const m=mesh("opal-cutstone-arcade-bay");
  const span=11, depth=3.2, spring=2.8, rise=6.3, r=4.6, crown=10.4;
  box(m,"pier",-span/2+(span/2-r)/2,1.35,0,span/2-r,2.9,depth+.12);
  box(m,"pier",span/2-(span/2-r)/2,1.35,0,span/2-r,2.9,depth+.12);
  for(const side of [-1,1]){
    box(m,"pier",side*(span/2+r)/2,(spring+crown)/2,0,span/2-r,crown-spring,depth);
    box(m,"springer",side*(span/2+r)/2,spring,0,span/2-r+.22,.28,depth+.32);
  }
  const point=(a,radius,height,z)=>[radius*Math.cos(a),spring+height*Math.sin(a),z];
  for(let i=0;i<18;i++){
    const a=i*Math.PI/18,b=(i+1)*Math.PI/18, near=-depth/2,far=depth/2;
    const lowerA=point(a,r,rise,near),lowerB=point(b,r,rise,near);
    const outerA=point(a,r+.48,rise+.52,near),outerB=point(b,r+.48,rise+.52,near);
    const cap=v=>[v[0],crown,v[2]],back=v=>[v[0],v[1],far];
    const ring=i%4===0?"springer":"voussoir";
    face(m,ring,[lowerA,lowerB,outerB,outerA]);
    face(m,"limestone",[outerA,outerB,cap(outerB),cap(outerA)]);
    face(m,ring,[back(outerA),back(outerB),back(lowerB),back(lowerA)]);
    face(m,"stoneBed",[back(cap(outerA)),back(cap(outerB)),back(outerB),back(outerA)]);
    face(m,"archShade",[lowerA,back(lowerA),back(lowerB),lowerB]);
  }
  box(m,"bronze",0,crown+.16,0,span,.32,depth+.48);
  box(m,"chalk",0,crown+.47,0,span,.30,depth+.15);
  for(const x of [-4.4,-2.2,0,2.2,4.4]){
    for(const side of [-1,1])box(m,"iron",x,crown+1.08,side*1.42,.10,.98,.12);
  }
  for(const side of [-1,1])box(m,"patina",0,crown+1.59,side*1.42,span,.13,.17);
  return m;
}

function escarpment(halfSize) {
  const m=mesh("opal-estuary-escarpments");
  for(let i=0;i<96;i++){
    const point=(step,layer)=>{
      const a=step*Math.PI/48;
      const radius=(halfSize+13+layer*9)/Math.max(Math.abs(Math.cos(a)),Math.abs(Math.sin(a)));
      const shelf=4.8*Math.sin(3*a+.4)+2.3*Math.cos(7*a-1.4)+1.3*Math.sin(13*a);
      return [radius*Math.cos(a),-11+layer*(4.8+shelf*.34),radius*Math.sin(a)];
    };
    for(let layer=0;layer<4;layer++){
      const a=point(i,layer),b=point(i+1,layer),c=point(i+1,layer+1),d=point(i,layer+1);
      const lipA=[a[0],d[1]-.8,a[2]],lipB=[b[0],c[1]-.8,b[2]];
      face(m,layer<2?"stoneShade":"horizonStone",[a,b,lipB,lipA]);
      face(m,layer<2?"limestone":"distantStone",[lipA,lipB,c,d]);
    }
  }
  return m;
}

export function viaductLandscape(halfSize) {
  const bay=arcadeBay(),cliffs=escarpment(halfSize);
  const instances=[instance(cliffs.id,0,0,0)];
  // All heavy piers are beyond the walkable terrace, clear of the server's route and spawns.
  for(let i=-4;i<=4;i++){
    instances.push(instance(bay.id,i*11,-2.5,halfSize+12));
    instances.push(instance(bay.id,-halfSize-10,-3.3,i*11,Math.PI/2));
  }
  return {meshes:[bay,cliffs],instances};
}
