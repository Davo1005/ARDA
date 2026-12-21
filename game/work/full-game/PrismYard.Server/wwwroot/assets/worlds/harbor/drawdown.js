import {fitWatchglass,watchFinishes} from "./watchglass.js";
import {fitCouplings, repairPaint} from "./patch.js";
import {box, strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const gold="ddGold",red="ddPump",pipe="ddHose",lamp="flLamp",needle="ddNeedle",cord="ddCord";
const iron="flIron",ink="foInk",ivory="foIvory",brass="foBrass",steel="flSteel";
const pigments={
  [gold]:{color:"#ffbf24"},[red]:{color:"#ff4020"},[pipe]:{color:"#ee522b"},
  [needle]:{color:"#ed331a"},[cord]:{color:"#ffe09a"}
};

// A box and a strut each append six faces. Remove only faces seated inside a solid joint.
function omitJoint(m,first,count=1){
  m.faces.splice(m.faces.length-6+first,count);
}

// The coping follows the entire western edge of the stone apron, outside the
// walkable quay. Leave open water visible between the cast mooring bitts.
export function westQuay(m){
  box(m,"iron",-18,.012,0,1.39,.29,35.96);
  omitJoint(m,4); // Bottom of the beam sits inside the granite apron.
  for(let i=0;i<15;i++)
    box(m,i%3?"graniteCold":"graniteWarm",-18,.236,i*2.4-16.8,1.55,.204,2.37);
  for(let i=0;i<=6;i++){
    const z=5.6*i-16.8;
    box(m,"iron",-18,.413,z,.73,.15,.68);
    box(m,"iron",-18,.767,z,.344,.574,.326);
    box(m,"zinc",-18,1.081,z,.586,.131,.48);
    if(i===6)break;
    const at=t=>[-18,.946-1.63*t*(1-t),z+5.6*t];
    for(let j=0;j<4;j++)strut(m,"rope",at(j/4),at((j+1)/4),.063);
  }
}

// Sweep one continuous jacket with shared rings. The ferrules stand proud
// of the hose, with ivory wraps just inside the red runs.
function transfer(m,line){
  const span=Math.hypot(15.55,4.34),n=8;
  let last;
  function ring(t,r,material){
    const [x,y,z]=line(t),base=m.vertices.length;
    for(let i=0;i<n;i++){
      const u=r*Math.cos(i*2*Math.PI/n),v=r*Math.sin(i*2*Math.PI/n);
      m.vertices.push([x+u*15.55/span,y+v,z-u*4.34/span]);
    }
    if(last!==undefined)for(let i=0;i<n;i++){
      const j=(i+1)%n;
      m.faces.push({material,indices:[last+i,last+j,base+j,base+i]});
    }
    last=base;
  }
  ring(0,.159);
  for(let i=0;i<4;i++){
    const t=i/4;
    ring(t+.016,.211,brass);
    ring(t+.032,.211,ink);
    ring(t+.038,.159,brass);
    ring(t+.125,.159,pipe);
    ring(t+.174,.159,ivory);
    ring(t+.25,.159,pipe);
  }
  const [x,y,z]=line(0);
  box(m,brass,x,y-.088,z,.456,.597,.445);
  omitJoint(m,4); // The collar encloses the inlet foot.
  box(m,ink,x,y-.379,z,.51,.109,.49);
  const [a,b,c]=line(.963);
  box(m,brass,a,b,c,.61,.56,.51);
  strut(m,iron,[a,b,c],[a,b,-1.48],.426);
  omitJoint(m,0,2); // The coupling and tank enclose both ends of the square arm.
}

function pump(m){
  const x=-14.64,y=1.387,z=-17.109;
  box(m,iron,x,.743,z,1.13,.886,.805);
  omitJoint(m,5);
  box(m,"foPine",x,y,z,1.316,1.219,.91);
  omitJoint(m,5); // Top of the housing sits inside the brass lid.
  box(m,brass,x,y+.608,z,1.435,.13,1.038);
  const p=panel(m,([u,v,d])=>[x+u,y+v,z+d],1);
  p.disk(ink,0,0,.462,.559,16);
  p.disk(steel,0,0,.468,.384,12);
  for(let i=0;i<3;i++){
    const u=.42*Math.cos(i*Math.PI/3),v=.42*Math.sin(i*Math.PI/3);
    p.brace(red,u,v,-u,-v,.086,.493);
  }
  p.band("foWine",0,0,.51,.491,.465,.523,16);
  p.band(red,0,0,.491,.373,.523,.523,16);
  p.disk(brass,0,0,.526,.174);
  p.disk(ink,0,0,.53,.077,6);
  for(const s of [-1,1]){
    strut(m,brass,[x+s*.456,y+.62,z],[x+s*.456,y+.957,z],.115);
    omitJoint(m,0);
    strut(m,brass,[x+s*.456,y+.957,z],[x,y+1.207,z],.115);
    omitJoint(m,1); // Both handle tips meet inside the mast.
    p.disk(ivory,s*.521,.477,.467,.048,6);
  }
}

// A single lit segment on the tank and the requisition panel, even while
// the five columns of charged cells behind it remain bright.
function level(p,x,y,z,size){
  p.rect(ink,x,y,z,.32*size,1.15*size);
  for(let i=0;i<4;i++)
    p.rect(i?steel:lamp,x,y+(.263*i-.395)*size,z+.003,.226*size,.183*size);
}

function covers(models,side){
  const plate=(id,w,h,d)=>panel(models.find(m=>m.id===id),([x,y,z])=>[x/w,y/h,side*z/d],side);
  const p=plate("frontline-salvage",2.1,1.65,.95);
  const x=-.267*2.1,y=.763*1.65;
  p.disk(ink,x,y,.454,.241,16);
  p.disk(ivory,x,y,.457,.203,16);
  for(let i=-2;i<=2;i++){
    const u=Math.sin(i*.91),v=Math.cos(i*.91);
    p.brace(ink,x+u*.147,y+v*.147,x+u*.199,y+v*.199,.019,.459);
  }
  // A salvaged enamel drop echoes the clean-water hose below the dial.
  // The two blue arcs stop short of the hub and the five original graduations.
  for(const sign of [-1,1]){
    const at=(a,r)=>[x+sign*Math.sin(a)*r,y+Math.cos(a)*r];
    for(let i=0;i<6;i++){
      const a=.13+i*.244,b=a+.214;
      p.patch(ink,[[a,.101],[a,.134],[b,.134],[b,.101]].map(([u,r])=>[...at(u,r),.458]));
      p.patch("dockWater",[[a+.018,.108],[a+.018,.127],[b-.018,.127],[b-.018,.108]].map(([u,r])=>[...at(u,r),.459]));
    }
  }
  const drop=[[0,.062],[.03,.014],[.039,-.009],[.031,-.034],[.017,-.046],
    [0,-.049],[-.017,-.046],[-.031,-.034],[-.039,-.009],[-.03,.014]];
  for(const [colour,s,z] of [[ink,1,.458],["dockWater",.75,.459]])
    p.patch(colour,drop.map(([u,v])=>[x+u*s,y-.116+v*s,z]));
  p.brace(ivory,x-.014,y-.125,x-.011,y-.138,.007,.460);
  p.brace(needle,x-.166,y-.045,x+.045,y+.009,.041,.462);
  p.disk(ink,x,y,.464,.039,8);
  for(const u of [.056,.228,.394])level(p,2.1*u,1.222,.369,.344);
  const bank=plate("frontline-foundry",2.45,2,.95);
  for(const s of [-1,1])level(bank,s*.897,1.379,.431,.76);
  const locker=plate("frontline-screen-1",3.4,1.85,.72);
  for(const s of [-1,1]){
    locker.brace(cord,s*.157,1.258,s*.461,1.448,.032,.356);
    locker.brace(cord,s*.461,1.448,s*.523,.938,.032,.356);
    locker.brace(cord,s*.523,.938,s*.181,.759,.032,.356);
    locker.disk(ink,s*.461,1.448,.357,.053,8);
    locker.disk(brass,s*.461,1.448,.358,.032,8);
  }
}

function fitDrawdown(m,line,models){
  pump(m);
  transfer(m,line);
  fitCouplings(models);
  fitWatchglass(m,models);
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z])=>[-10.05+x,6.063+y,side*z],side);
    p.rect(brass,.808,0,1.836,.37,1.215);
    level(p,.808,0,1.84,1);
    covers(models,side);
  }
}

export function withDrawdown(city){
  return {...city,fitDrawdown,materials:{...city.materials,...pigments,...repairPaint,...watchFinishes}};
}
