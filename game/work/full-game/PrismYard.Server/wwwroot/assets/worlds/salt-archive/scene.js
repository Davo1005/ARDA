import {withWellmark} from "./wellmark.js";
import {withBrinefold} from "./brinefold.js";
import {withLedger} from "./ledger.js";
import {buildCoreGallery,coreGalleryMaterials} from "./core-gallery.js";
import {buildCoreExhibits,coreExhibitMaterials} from "./core-exhibits.js";
import {withLandmark} from "./scenic-detail.js";
import {box,face,instance,mesh,strut} from "../../depot/geometry.js";
import layout from "../../maps/salt-archive.json" with {type:"json"};

const palette={
  salt:"#d6cfc1",crust:"#e1dace",fissure:"#b5a59a",cinder:"#796e68",rose:"#b99789",
  greyBed:"#a8a7a0",chalk:"#d9d6ca",paper:"#d5c9b7",silt:"#bcb4a5",basalt:"#635e5a",
  ochre:"#bf956a",graphite:"#535553",zinc:"#918e86",amberPane:"#c0aa82",shade:"#a69c90"
};
const materials=Object.fromEntries(Object.entries(palette).map(([id,color])=>[id,{color}]));
const playa=mesh("archive-salt-pan"),shell=mesh("archive-limestone-shell"),interior=mesh("archive-specimen-reliefs");
const portals=mesh("archive-entrance-profiles"),escarpment=mesh("archive-stratified-rim");

function plane(m,mat,x,z,w,d,y){
  face(m,mat,[[x-w/2,y,z-d/2],[x-w/2,y,z+d/2],[x+w/2,y,z+d/2],[x+w/2,y,z-d/2]]);
}
plane(playa,"fissure",0,0,120,120,-.080);
// Uneven six-sided salt plates, clipped to the edge by the surrounding flat.
for(let row=-6;row<=6;row++)for(let col=-8;col<=8;col++){
  const x=col*7.77+((row+6)%2)*3.885,z=row*6.75;
  if(Math.abs(x)>55||Math.abs(z)>54)continue;
  const points=Array.from({length:6},(_,i)=>{
    const a=(30-i*60)*Math.PI/180,r=4.42+.025*Math.sin(col+row*3+i);
    return [x+r*Math.cos(a),-.065,z+r*Math.sin(a)];
  });
  face(playa,(col+2*row)%7===0?"crust":"salt",points);
}
plane(playa,"silt",21,0,16,36,-.028);
for(let x=14;x<29;x+=3.2)plane(playa,"shade",x,0,.07,36,-.018);
// Polished sample stamps cross the short plaza loop. Parallel seams lead around the salt beds.
for(const [index,route] of layout.exteriorRoutes.entries()){
  const plaza=index===0,mat=plaza?"greyBed":"crust",width=plaza?2.6:3;
  for(let i=1;i<route.length;i++){
    const a=route[i-1],b=route[i],dx=b.x-a.x,dz=b.z-a.z;
    const length=Math.hypot(dx,dz),ux=dx/length,uz=dz/length;
    const x=(a.x+b.x)/2,z=(a.z+b.z)/2;
    plane(playa,mat,x,z,Math.abs(dx)||width,Math.abs(dz)||width,-.006);
    if(plaza){
      for(let t=length/2;t<length;t+=4){
        const px=a.x+ux*t,pz=a.z+uz*t,r=.42;
        face(playa,"chalk",[[px-r,.012,pz],[px,.012,pz+r],[px+r,.012,pz],[px,.012,pz-r]]);
      }
    }else{
      for(const seam of [-.72,.72]){
        plane(playa,"rose",x-uz*seam,z+ux*seam,Math.abs(dx)||.15,Math.abs(dz)||.15,.011);
      }
    }
  }
  for(const bend of route.slice(1,-1)){
    plane(playa,mat,bend.x,bend.z,width,width,.002);
    if(plaza){
      face(playa,"graphite",[[bend.x-.78,.024,bend.z],[bend.x,.024,bend.z+.78],
        [bend.x+.78,.024,bend.z],[bend.x,.024,bend.z-.78]]);
    }else{
      for(let tier=0;tier<3;tier++){
        plane(playa,"rose",bend.x,bend.z+(tier-1)*.43,1.9-tier*.42,.18,.023);
      }
    }
  }
}
const plazaSpine=layout.exteriorRoutes[0];
for(const [landing,id] of [[plazaSpine[0],"entry"],[plazaSpine.at(-1),"exit"]]){
  const door=layout.doors.find(d=>d.id===id);
  plane(playa,"silt",(landing.x+door.x)/2,door.z,Math.abs(landing.x-door.x),door.width,.005);
  const mid=(landing.x+door.x)/2;
  if(id==="entry"){
    for(let step=0;step<3;step++)plane(playa,"cinder",mid+(step-1)*.36,door.z,.14,1.95-step*.43,.026);
  }else{
    for(let i=0;i<11;i++){
      const a=i*Math.PI/10;
      plane(playa,"ochre",mid+Math.sin(a)*.85,door.z+Math.cos(a)*.85,.21,.21,.026);
    }
  }
}
for(const sign of [-1,1]){
  box(playa,"greyBed",sign*60.2,.18,0,.4,.36,120.8);
  box(playa,"greyBed",0,.18,sign*60.2,120,.36,.4);
}

for(const b of layout.blocks){
  if(b.kind!=="wall" && b.kind!=="partition")continue;
  box(shell,b.z>0?"chalk":"paper",b.x,b.h/2,b.z,b.w,b.h,b.d);
  for(const [y,height,mat] of [[.15,.30,"silt"],[2.86,.11,"rose"],[3.64,.22,"greyBed"],[4.1,.14,"chalk"]]){
    box(shell,mat,b.x,y,b.z,b.w+.034,height,b.d+.034);
  }
}
for(const d of layout.doors){
  box(shell,"greyBed",d.x,(4.2+d.height)/2,d.z,d.axis==="x"?d.width:.6,4.2-d.height,d.axis==="z"?d.width:.6);
}
for(const z of [-5,5]){
  plane(shell,z<0?"silt":"chalk",0,z,23.55,9.6,.004);
  for(let x=-10;x<=10;x+=4)box(interior,"zinc",x,3.96,z,.11,.14,9.7);
}
for(let x=-12;x<12;x+=4){
  face(shell,"zinc",[[x,4.17,-10.2],[x,4.17,10.2],[x+3.4,4.76,10.2],[x+3.4,4.76,-10.2]]);
  face(shell,"amberPane",[[x+3.4,4.76,-10.2],[x+3.4,4.76,10.2],[x+4,4.17,10.2],[x+4,4.17,-10.2]]);
}
// Specimen silhouettes run horizontally above eye height. The second room uses upright relief casts.
for(let i=0;i<9;i++){
  const x=-10+i*2.45,h=.28+.10*(i%3);
  face(interior,i%2?"ochre":"basalt",[[x-.64,3.05,-9.68],[x-.43,3.05+h,-9.68],[x+.28,3.15+h,-9.68],[x+.63,3.11,-9.68],[x+.42,2.99,-9.68]]);
  box(interior,"greyBed",x,3.06,9.66,.65,.83,.10);
  strut(interior,"chalk",[x-.24,2.79,9.59],[x+.22,3.29,9.59],.085);
}
for(let i=0;i<3;i++){
  const span=3.6+i*.48,top=3.32+i*.3;
  box(portals,i%2?"rose":"cinder",12.32,top,-5,.17,.21,span);
}
// The north portal describes an arc ABOVE the rectangular 3.2 × 2.9 m opening.
for(let i=0;i<14;i++){
  const arch=n=>[12.36,2.98+1.48*Math.sin(n*Math.PI/14),5+1.86*Math.cos(n*Math.PI/14)];
  strut(portals,i%2?"ochre":"cinder",arch(i),arch(i+1),.19,.24);
}
for(const z of [-5,5])for(const side of [-1,1]){
  box(portals,"cinder",12.31,1.45,z+side*1.73,.15,2.9,.16);
  plane(playa,"graphite",14.6,z+side*1.55,3.4,.10,.002);
}
// Three specimen courses rise above the west wall, like the terrace faces beyond it.
// This is the silhouette at the far turn; the arch is the landmark on returning east.
for(let tier=0;tier<3;tier++){
  const material=["greyBed","rose","chalk"][tier];
  box(portals,material,-11.48,4.32+tier*.31,7.2,1.56-tier*.27,.31,4.2-tier*.82);
}

// Distant strata rise beyond the walkable rim, preserving the flat in-bounds collision surface.
const segments=56;
for(let i=0;i<segments;i++){
  const point=(step,band)=>{
    const a=step*2*Math.PI/segments;
    const edge=63/Math.max(Math.abs(Math.sin(a)),Math.abs(Math.cos(a)));
    const r=edge+band*2.8+1.2*Math.cos(3*a);
    const h=(3.8+1.9*Math.sin(3*a)+1.1*Math.cos(5*a))*(.42+.58*Math.max(0,-Math.cos(a)));
    return [r*Math.cos(a),band*h*.49-.1,r*Math.sin(a)];
  };
  for(const [band,mat] of [[0,"greyBed"],[1,"rose"],[2,"chalk"],[3,"silt"],[4,"crust"]]){
    const a=point(i,band),b=point(i+1,band),c=point(i+1,band+1),d=point(i,band+1);
    const topA=[a[0],d[1],a[2]],topB=[b[0],c[1],b[2]];
    face(escarpment,mat,[a,b,topB,topA]);face(escarpment,band%2?"salt":"chalk",[topA,topB,c,d]);
  }
}
const meshes=[playa,shell,interior,portals,escarpment];
const originalScene={materials,meshes,instances:meshes.map(m=>instance(m.id,0,0,0)),
  lighting:{direction:[.50,.72,-.48],color:"#ffebce",ambient:"#dcdce5"}};

const archive=withLandmark(originalScene);
const gallery=[buildCoreGallery(),buildCoreExhibits()];
const registered=withLedger({
  ...archive,
  materials:{...archive.materials,...coreGalleryMaterials,...coreExhibitMaterials},
  meshes:[...archive.meshes,...gallery],
  instances:[...archive.instances,...gallery.map(part=>instance(part.id,0,0,0))],
  explorePlace:{
    name:"Core Gallery",x:12,z:19.5,yaw:Math.atan2(-5.4,3.4),
    arrivalClue:"Find the rust-red band on each salt core, then follow its numbered mark to the same layer on the section drawing."
  }
});
export const worldScene=withWellmark(withBrinefold(registered,layout));
