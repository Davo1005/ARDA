import {spliceFinishes,spliceMark} from "./splice.js";
import {mesh,instance} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import {winchFinishes,markCradle,hangCradle} from "./winch.js";
import lines from "../../frontlines.json" with {type:"json"};

const vermilion="opTrail",chalk="opChalk",black="opSlate",ice="opScan",pin="opPin",
  jade="opCar",saffron="opFlame",glass="opGlass",flag="opPennant";
const finishes={...spliceFinishes,...winchFinishes,
  [vermilion]:{color:"#f54524"},[chalk]:{color:"#fff1c3"},[black]:{color:"#142334"},
  [ice]:{color:"#4ee5fa"},[pin]:{color:"#ffbf52"},[jade]:{color:"#14746e"},
  [saffron]:{color:"#ffdc74"},[glass]:{color:"#234960"},[flag]:{color:"#d83722"}
};

// The survey pins, wheels and cable loop reuse four painted circle profiles.
const circles=new Map();
for(const n of [6,7,8,10]){
  const points=Array.from({length:n},(_,i)=>{
    const a=i*2*Math.PI/n;
    return [Math.cos(a),Math.sin(a)];
  });
  circles.set(n,points);
}
function disk(p,material,x,y,d,r,n=10){
  p.patch(material,circles.get(n).map(([u,v])=>[x+r*u,y+r*v,d]));
}

// Surveyors traced a lower crossing over the scaled section. The cyan
// centreline on the upper rail still leads straight across the break.
function chart(m){
  markCradle(m);
  const p=panel(m,([x,y,z])=>[4.602+x,1.481+y,-14.272-z],-1);
  const route=[[-1.115,-.071],[-.982,-.19],[-.78,-.187],[-.591,-.295],[-.169,-.282],
    [.037,-.193],[.227,-.193],[.407,-.315],[.762,-.317],[.936,-.169],[1.071,-.172]];
  for(let i=1;i<route.length;i++){
    const line=(mat,w,d)=>p.brace(mat,...route[i-1],...route[i],w,d);
    line(black,.103,.029);
    line(chalk,.077,.031);
    line(vermilion,.05,.033);
  }
  for(const i of [0,4,8]){
    const [x,y]=route[i];
    disk(p,black,x,y,.034,.08);
    disk(p,pin,x,y,.036,.063);
    disk(p,vermilion,x,y,.038,.033);
    disk(p,chalk,x-.016,y+.021,.04,.014,6);
  }
  p.patch(vermilion,[[.999,-.093,.036],[1.18,-.171,.036],[.999,-.253,.036]]);
  // White paint on a little railway carriage and five illuminated windows.
  p.rect(black,-.156,.392,.029,.696,.205);
  p.rect(chalk,-.156,.422,.031,.621,.113);
  p.rect(jade,-.156,.356,.032,.621,.044);
  for(let i=0;i<5;i++)p.rect(glass,-.391+i*.117,.423,.035,.085,.078);
  for(const x of [-.363,.045])disk(p,black,x,.319,.036,.043,8);
  for(let i=0;i<6;i++)p.rect(ice,.277+i*.136,.403,.034,.087,.039);
  p.patch(ice,[[1.045,.473,.035],[1.191,.403,.035],[1.045,.333,.035]]);
  for(const s of [-1,1])p.brace(vermilion,.326,.229+s*.074,.466,.229-s*.074,.042,.039);
}

function spliceFace(m,position,predicted){
  const p=panel(m,position,position([0,0])[2]<0?-1:1);
  spliceMark((mat,points)=>p.patch(mat,points),predicted);
}

// The checkers and their central diamonds retain their original faces.
// The green header on each leaf carries the actual or projected splice.
function splicePanels(m){
  const step=.893/4;
  for(const side of [-1,1])for(let j=0;j<4;j++){
    const x=(j-1.5)*step;
    spliceFace(m,([u,v])=>[x+side*u*step*.78,.788+v*.123,side*.45735],j>=2);
  }
}

// The survey crew pressed two pairs of washers into each torn plate.
// The shaded lower lip and worn upper flats leave the original hex holes open.
function vanPlate(m,position){
  spliceFace(m,position,false);
  const side=Math.sign(position([0,0])[2]);
  const ring=panel(m,point=>{
    const [x,y,z]=position(point);
    return [x,y,z+side*.0006];
  },side);
  for(const hand of [-1,1])for(const centre of [.2765,.385]){
    const x=hand*centre;
    const edge=(w,h,t)=>[[x-w,.165-t],[x,.165-h],[x+w,.165-t],
      [x+w,.165+t],[x,.165+h],[x-w,.165+t]];
    const bore=edge(.031,.054,.031),lip=edge(.045,.066,.038);
    const facets=[glass,black,glass,pin,chalk,"spBoot"];
    for(let i=0;i<6;i++){
      const next=(i+1)%6;
      ring.patch(facets[i],[lip[i],lip[next],bore[next],bore[i]]);
    }
  }
}

function crew(m){
  for(const side of [-1,1]){
    const p=panel(m,([u,y,d])=>[.182-side*u,y,side*d],side);
    // The top marking follows the actual rake of the survey van glazing.
    vanPlate(m,([u,v])=>{
      const y=.715+v*.206;
      return [.214-side*u*.184,y,side*(.424-.033*(y-.55)/.291+.00040)];
    });
    // The low copy remains visible when the guide crouches beside the door badge.
    vanPlate(m,([u,v])=>[.025-side*u*.174,.435+v*.115,side*.43385]);
    // Repeat the chart between the handle and the survey insignia.
    p.rect(black,0,.521,.446,.211,.087);
    for(const [x,y,u,v] of [[-.089,.538,-.063,.508],[-.063,.508,-.014,.508],
      [-.014,.508,.012,.535],[.012,.535,.07,.535]]){
      p.brace(vermilion,x,y,u,v,.021,.453);
    }
    p.patch(vermilion,[[.061,.56,.457],[.093,.535,.457],[.061,.51,.457]]);
    for(const [x,y] of [[-.089,.538],[-.063,.508],[.012,.535]])disk(p,pin,x,y,.459,.009,7);
  }
}

function scanner(m){
  for(const s of [-1,1]){
    const p=panel(m,([x,y,z])=>[-s*x,y,s*z],s);
    for(const flank of [-1,1]){
      spliceFace(m,([u,v])=>[flank*.242-s*u*.139,.653+v*.149,s*.33035],true);
    }
    spliceFace(m,([u,v])=>[-s*(.192+u*.149),.310+v*.064,s*.46035],true);
    // Above the original split-track diagram, a new prediction crosses
    // the two damaged ends. Keep the white train marker below the line.
    for(let i=0;i<5;i++)p.rect(ice,-.046+i*.027,.267,.483,.017,.026);
    p.patch(ice,[[.077,.294,.485],[.104,.267,.485],[.077,.24,.485]]);
    for(let i=0;i<5;i++)p.rect(glass,-.137+i*.011,.306,.484,.006,.02);
  }
}

function railway(m){
  // Local coordinates of the original south arcade. The handrail is
  // suspended from the piers, well beyond the playable boundary.
  const p=panel(m,v=>v,1);
  p.rect(black,-6.9,3.24,-.43,36.5,.64);
  p.rect(jade,-6.9,3.57,-.39,36.5,.24);
  p.rect(vermilion,-6.9,3.32,-.36,36.5,.32);
  for(const y of [4.24,4.84])p.rect(black,-6.9,y,-.41,36.5,.105);
  for(let i=0;i<=18;i++)p.rect("flIron",-25+i*2,4.14,-.4,.13,1.41);
  for(const x of [-25,-7,11]){
    p.rect(black,x,4.98,-.27,.93,3.95);
    p.rect(pin,x,6.13,-.24,1.03,1.43);
    p.rect(black,x,6.13,-.21,.765,1.03);
    p.rect(saffron,x,6.13,-.18,.519,.785);
    p.rect(black,x,6.96,-.15,1.46,.25);
    p.patch(flag,[[x+.27,5.39,-.22],[x+2,5.05,-.22],[x+.27,4.37,-.22]]);
    p.brace("flIron",x-.68,1.87,x+1.55,3.06,.36,-.43);
    p.brace("flIron",x+.68,1.87,x-1.55,3.06,.36,-.43);
  }
  // A striped nose, jade skirt, five bright windows and cream roof.
  p.rect(jade,-15.4,13.81,-1.66,14.72,1.1);
  p.rect(chalk,-15.4,14.22,-1.6,14.72,.23);
  p.rect(chalk,-15.4,16.63,-1.68,14.72,.48);
  for(let i=0;i<5;i++){
    const x=-21.21+i*2.68;
    p.rect(saffron,x,15.3,-1.63,1.91,1.16);
    p.rect(glass,x+.29,15.3,-1.58,.123,1.18);
  }
  p.rect(pin,-8.63,14.92,-1.52,1,3.58);
  for(let i=0;i<3;i++)p.brace(black,-9.12,13.31+i*.93,-8.14,13.84+i*.93,.36,-1.45);
  for(let i=0;i<6;i++)p.rect(ice,-5.73+i*3.31,11.73,-.132,1.89,.414);
  p.patch(ice,[[12.23,12.38,.063],[13.99,11.73,.063],[12.23,11.08,.063]]);
  // Windings and a loop hang from the end of the original thin cable.
  p.rect(pin,15.61,4.78,.132,.49,.81);
  for(let i=0;i<3;i++)p.rect(black,15.61,4.54+i*.24,.15,.5,.085);
  disk(p,black,15.6,4.04,.129,.485);
  disk(p,pin,15.6,4.04,.145,.227);
  hangCradle(m);
  // Bound each static batch to a shorter section of the long arcade.
  const spans=m.faces.map(face=>{
    const sum=face.indices.reduce((total,i)=>total+m.vertices[i][0],0);
    return {face,x:sum/face.indices.length};
  });
  spans.sort((a,b)=>b.x-a.x);
  m.faces=spans.map(span=>span.face);
}

export function withTrestle(scene){
  const meshes=[...scene.meshes],instances=[...scene.instances];
  const [van,lens]=lines["opal-viaduct"].cover;
  const add=(id,draw,x=0,z=0,yaw=0,scale=[1,1,1])=>{
    const m=mesh("survey-"+id);
    draw(m);
    meshes.push(m);
    const placed=instance(m.id,x,0,z,yaw,scale);
    // Keep the scanner beside the pavilion optics in the static vertex buffer.
    const optics=id==="scanner" ? instances.findIndex(i=>i.mesh==="opal-camera-obscura-optics") : -1;
    if(optics>=0)instances.splice(optics+1,0,placed);
    else instances.push(placed);
  };
  add("chart",chart);
  const target=lines["opal-viaduct"].cover[2];
  add("splice-panels",splicePanels,target.x,target.z,0,[target.w,target.h,target.d]);
  add("scanner",scanner,lens.x,lens.z,Math.PI/2,[lens.d,lens.h,lens.w]);
  add("arcade",railway,14,-57,0,[1.18,1.18,1.18]);
  add("van",crew,van.x,van.z,0,[van.w,van.h,van.d]);
  return {...scene,meshes,instances,materials:{...scene.materials,...finishes}};
}
