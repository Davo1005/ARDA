import {box, face, mesh, strut} from "../../depot/geometry.js";
import {riadPortal} from "./architecture.js";

const dye = (color) => ({color, surface:{kind:"glass", metres:2, strength:.17, roughness:.23, specular:.39}});
export const dyeMaterials = {
  indigoBath:dye("#243f78"), madderBath:dye("#983f49"), turmericBath:dye("#dc9633"),
  indigoFoam:{color:"#6886a0"}, madderFoam:{color:"#d78573"}, turmericFoam:{color:"#ebc47a"},
  wetBrick:{color:"#815847",surface:{kind:"limestone",cell:1,metres:.9,strength:.41,roughness:.54}},
  cobaltWeave:{color:"#3b5491",surface:{kind:"limestone",tileUrl:new URL("./woven-cloth.png",import.meta.url).href,metres:.31,strength:.33,roughness:.96}},
};

function paving(model, material, x0,z0,x1,z1,y) {
  face(model, material, [[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}

function walls(model, plan) {
  for (const wall of plan.blocks.filter(b => b.kind === "dye-court-wall")) {
    const {x,z,w,d,h} = wall;
    box(model,"ochre",x,h/2,z,w,h,d);
    box(model,"ink",x,.34,z,w+.045,.27,d+.045);
    box(model,"ivory",x,.51,z,w+.055,.065,d+.055);
    box(model,"clay",x,h+.05,z,w+.12,.12,d+.12);
  }
  for (const door of plan.doors.filter(d => d.id.startsWith("indigo-"))) {
    riadPortal(model,door,3.28);
    box(model,"cedar",door.x,3.32,door.z,3.30,.17,1.02);
    for (let bay=-3;bay<=3;bay++) {
      box(model,"jade",door.x+bay*.43,3.47,door.z,.31,.20,.56);
      box(model,"ivory",door.x+bay*.43,3.56,door.z,.29,.045,.62);
    }
  }
}

// Cloth is supported at its corners. The centre sags and the free hem ripples
// on both sides, with woven border stripes and a short unknotted fringe.
function hangingLength(model, a,b, drop,groundColor,edgeColor,phase) {
  const panelPoint=(s,t)=>{
    const fold=.065*Math.sin(s*Math.PI*7+phase+t*.65)*(.2+.8*t);
    const l=Math.hypot(b[0]-a[0],b[2]-a[2]);
    return [a[0]+(b[0]-a[0])*s+(b[2]-a[2])/l*fold,
      a[1]-.10*Math.sin(s*Math.PI)-drop*t+.047*t*Math.sin(s*Math.PI*3+phase),
      a[2]+(b[2]-a[2])*s-(b[0]-a[0])/l*fold];
  };
  const rows=[[0,groundColor],[.68,groundColor],[.72,edgeColor],[.82,groundColor],[.88,edgeColor],[1,groundColor]];
  for (let col=0;col<12;col++) {
    const left=col/12, right=(col+1)/12;
    for (let row=1;row<rows.length;row++) {
      const pts=[panelPoint(left,rows[row-1][0]),panelPoint(left,rows[row][0]),
        panelPoint(right,rows[row][0]),panelPoint(right,rows[row-1][0])];
      face(model,rows[row][1],pts);
      face(model,rows[row][1],pts.slice().reverse());
    }
    const hem=panelPoint((col+.5)/12,1);
    strut(model,edgeColor,hem,[hem[0]+.015,hem[1]-.09,hem[2]+.012],.020);
  }
  for (const p of [a,b]) box(model,"cedar",p[0],p[1]+.045,p[2],.045,.12,.05);
}

function spiceStall(model, pottery) {
  // The shallow bins sit against the saffron store; only the shade projects over the lane.
  box(model,"cedar",19.07,1.01,3.2,.15,.13,3.36);
  for (let i=0;i<5;i++) {
    const z=2+i*.60;
    pottery(model,19.14,1.075,z,[[.09,0],[.14,.09,"copper"],[.15,.13,"brass"]]);
    const spice=["saffron","madder","apricot","plum","honeyGlaze"][i];
    for (let j=0;j<12;j++) {
      const edge=angle=>[19.14+.145*Math.cos(angle),1.205,z+.145*Math.sin(angle)];
      face(model,spice,[edge((j+1)*Math.PI/6),edge(j*Math.PI/6),[19.15,1.46,z+.015]]);
    }
  }
  for (let i=0;i<8;i++) {
    const z0=1.54+i*.415,z1=z0+.415, color=i%2?"linen":"madder";
    const top=[[19.02,2.82,z0],[19.02,2.82,z1],[19.9,2.45,z1],[19.9,2.45,z0]];
    face(model,color,top); face(model,color,top.slice().reverse());
    box(model,color,19.9,2.38,(z0+z1)/2,.045,.16,z1-z0);
  }
  for (const z of [1.56,4.83]) {
    strut(model,"cedar",[19.02,2.16,z],[19.88,2.45,z],.060);
  }
}

function serviceSun(model) {
  // An ochre sunburst on a dark glazed field marks the lane-facing gate from inside.
  const x=22.5,y=2.99,z=-11.76;
  box(model,"deepGlaze",x,y,z,.92,.56,.065);
  const tile=(a,r)=>[x+Math.cos(a)*r,y+Math.sin(a)*r,z+.04];
  for(let i=0;i<16;i++) {
    const a=i*Math.PI/8;
    face(model,"saffron",[[x,y,z+.04],tile(a,.125),tile(a+Math.PI/8,.125)]);
    if (i%2===0) face(model,"brass",[tile(a-.20,.15),tile(a,.255),tile(a+.20,.15)]);
  }
}

function dyeVat(model, pottery, block, bath, foam) {
  const {x,z,w,d,h} = block;
  const r = w*.47;
  box(model,"wetBrick",x,.085,z,w,.17,d);
  pottery(model,x,.13,z,[[r*.82,0],[r*.94,.12,"brick"],[r,h-.24,"clay"],
    [r*1.025,h-.20,"ivory"],[r*1.025,h-.135,"clay"],[r*.86,h-.135,"chalk"],
    [r*.80,h-.265,"wetBrick"]]);
  const liquidY=h-.094, radius=r*.82;
  const circle=(angle,rad,height)=>[x+Math.cos(angle)*rad,height,z+Math.sin(angle)*rad];
  for (let i=0;i<24;i++) {
    const t=i*Math.PI/12;
    face(model,bath,[[x,liquidY,z],circle(t+Math.PI/12,radius,liquidY),circle(t,radius,liquidY)]);
  }
  for (const start of [.25,2.3,4.8]) for (let i=0;i<4;i++) {
    const t=start+.14*i;
    face(model,foam,[circle(t,radius*.72,liquidY+.007),circle(t+.14,radius*.72,liquidY+.007),
      circle(t+.14,radius*.75,liquidY+.007),circle(t,radius*.75,liquidY+.007)]);
  }
  strut(model,"cedar",[x-.34,liquidY-.08,z-.12],[x+.51,h+1.01,z+.2],.058);
  strut(model,"wetBrick",[x-.34,liquidY-.06,z-.12],[x-.17,liquidY+.18,z-.06],.15,.047);
}

function textileRacks(model) {
  for (const z of [-11,-7.4,-4.1]) {
    box(model,"cedar",22.76,3.26,z,7.27,.17,.16);
    for (const x of [19.46,26.0]) {
      box(model,"cedar",x,2.95,z,.16,.6,.21);
      strut(model,"cedar",[x,2.58,z],[x+(x<22?.57:-.57),3.19,z],.095);
    }
  }
  // Two indigo lengths meet over the aisle. The gap and raised hems clear the walking route.
  const beamZ=-5.96;
  strut(model,"cedar",[19.46,3.14,beamZ],[26.0,3.14,beamZ],.08);
  hangingLength(model,[20.22,3.09,beamZ],[22.33,3.09,beamZ],.96,"cobaltWeave","ivory",.55);
  hangingLength(model,[23.62,3.09,beamZ],[25.73,3.09,beamZ],.96,"cobaltWeave","ivory",1.7);
  // Reed roofing over the wet work leaves an open slot above the walking aisle.
  for(let n=0;n<14;n++) {
    const z=-11.5+n*.63;
    box(model,"cedar",20.58,3.37,z,2.89,.075,.096);
    box(model,"cedar",25.18,3.37,z,2.36,.075,.096);
  }
  for(const x of [19.60,21.82,24.04,25.95]) box(model,"cedar",x,3.43,-7.57,.08,.084,8.7);
  // Each pole runs from one wall past a pair of drying cloths, ending short of the aisle.
  const lengths=[
    [19.53,-10.36,21.54,-10.19,1.07,"cobaltWeave","linen"],
    [24.06,-10.63,25.83,-10.89,.92,"saffron","madder"],
    [19.63,-7.55,21.62,-7.1,1.45,"madder","linen"],
    [23.94,-7.72,25.92,-7.37,1.22,"cobaltWeave","saffron"],
    [19.57,-4.55,21.93,-4.3,1.39,"saffron","ink"],
    [24.48,-4.85,25.86,-4.68,1.48,"madder","ivory"]
  ];
  for (let i=0;i<lengths.length;i++) {
    const [x,z,xx,zz,drop,color,trim]=lengths[i];
    const outside=x<22?19.18:26.32;
    const tip=x<22?xx+.12:x-.12;
    const outsideZ=x<22?z:zz, tipZ=x<22?zz:z;
    strut(model,"cedar",[outside,2.79,outsideZ],[tip,2.79,tipZ],.078);
    hangingLength(model,[x,2.76,z],[xx,2.76,zz],drop,color,trim,i*.68);
  }
}

function tiledAisle(model) {
  paving(model,"paving",19.25,-12.2,26.27,-2.8,.002);
  const sections=[[-13.35,22.5],[-10.5,22.5],[-8,22.5],[-5,23.5],[-1.95,23.5]];
  for (let i=1;i<sections.length;i++) {
    const [z0,x0]=sections[i-1], [z1,x1]=sections[i];
    const strip=(left,right,y,mat)=>face(model,mat,[[x0+left,y,z0],[x1+left,y,z1],[x1+right,y,z1],[x0+right,y,z0]]);
    strip(-.90,.90,.012,"courtStone");
    for (const e of [-.86,.73]) {
      strip(e,e+.13,.022,"deepGlaze");
      const n=Math.ceil((z1-z0)/.43);
      for(let k=0;k<n;k++) {
        const t=(k+.5)/n, x=x0+(x1-x0)*t+e+.065, z=z0+(z1-z0)*t;
        face(model,"warmWhite",[[x,.025,z-.09],[x-.052,.025,z],[x,.025,z+.09],[x+.052,.025,z]]);
      }
    }
  }
  // A glazed runnel carries overflow from the blue vat through a grate.
  paving(model,"wetBrick",19.65,-9.74,21.48,-9.51,.023);
  paving(model,"indigoBath",19.65,-9.69,21.48,-9.56,.028);
  for(let i=0;i<5;i++) box(model,"copper",21.03+i*.084,.041,-9.625,.034,.019,.21);
}


// Three looped hanks hang on pegs outside the shop. The upper loop gathers
// at the peg and widens under its own weight, leaving a hole between strands.
function sampleHanks(model) {
  box(model,"cedar",25.04,1.91,-12.46,1.91,.15,.14);
  box(model,"ivory",25.04,2.10,-12.42,2.02,.095,.11);
  const dyes=[["cobaltWeave","ink"],["madder","plum"],["saffron","honeyGlaze"]];
  dyes.forEach(([color,edge],i)=>{
    const x=24.48+i*.55, length=[.92,.82,.98][i];
    strut(model,"brass",[x,1.88,-12.5],[x,1.92,-12.73],.069);
    const path=(a,r)=>[x+r*Math.sin(a)*(.68+.22*(1-Math.cos(a))),
      1.98-length*(1-Math.cos(a))*.5,-12.71+.028*Math.cos(2*a+i)];
    for(const [r,mat] of [[.130,edge],[.171,color],[.205,color]]) {
      for(let j=0;j<14;j++) strut(model,mat,path(j*Math.PI/7,r),path((j+1)*Math.PI/7,r),.041);
    }
    box(model,"linen",x,1.78,-12.75,.26,.046,.058);
  });
}


export function makeDyeCourt(plan, pottery) {
  const model=mesh("marrakesh-indigo-dye-court");
  walls(model,plan);
  tiledAisle(model);
  sampleHanks(model);
  spiceStall(model, pottery);
  serviceSun(model);
  textileRacks(model);
  for (const [id,bath,foam] of [["indigo-vat","indigoBath","indigoFoam"],["madder-vat","madderBath","madderFoam"],["turmeric-vat","turmericBath","turmericFoam"]]) {
    dyeVat(model,pottery,plan.blocks.find(b=>b.id===id),bath,foam);
  }
  const trough=plan.blocks.find(b=>b.id==="dye-rinse-trough");
  const {x,z,w,d,h}=trough;
  box(model,"brick",x,.17,z,w,.34,d);
  for (const dx of [-1,1]) box(model,"jade",x+dx*(w/2-.075),h/2,z,.15,h,d);
  for (const dz of [-1,1]) box(model,"jade",x,h/2,z+dz*(d/2-.075),w-.30,h,.15);
  paving(model,"water",x-w/2+.15,z-d/2+.15,x+w/2-.15,z+d/2-.15,h-.10);
  for(const dx of [-.57,-.48,-.39]) box(model,"cedar",x+dx,h+.022,z,.07,.04,d-.04);
  return model;
}
