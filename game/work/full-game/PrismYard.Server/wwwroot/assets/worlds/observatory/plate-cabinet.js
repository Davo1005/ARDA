import {box,face,mesh} from "../../depot/geometry.js";

const colors={
  cabinetEnamel:"#425765", cabinetRim:"#9ca9ac", cabinetCopper:"#ad8b61", cabinetPanel:"#69808a",
  cabinetSeal:"#374b56", cabinetIvory:"#e3d8b6", cabinetSnow:"#e4edef", cabinetStone:"#96a6ac",
  cabinetPaver:"#b6bcb6", cabinetWorn:"#b1aaa0"
};
export const cabinetMaterials=Object.fromEntries(Object.entries(colors).map(([key,color])=>[key,{color}]));

const alphabet={
  P:["110","101","110","100","100"], L:["100","100","100","100","111"],
  A:["010","101","111","101","101"], T:["111","010","010","010","010"],
  E:["111","100","110","100","111"], S:["011","100","010","001","110"]
};
function plateLegend(m,point,pitch) {
  const text="PLATES";
  let offset=-(4*text.length-1)*pitch/2;
  for (const ch of text) {
    for(const [i,row] of alphabet[ch].entries())for(const run of row.matchAll(/1+/g)){
      const l=offset+run.index*pitch,r=l+run[0].length*pitch,t=(2.5-i)*pitch;
      face(m,"cabinetIvory",[[l,t],[r,t],[r,t-pitch],[l,t-pitch]].map(([u,v])=>point(u,v)));
    }
    offset+=4*pitch;
  }
}

// A silver four-point star inside the paired corners of a glass-plate carrier.
function exposureMark(m,point,scale) {
  const patch=(mat,p)=>face(m,mat,p.map(([u,v])=>point(u*scale,v*scale)));
  for(const side of [-1,1])for(const up of [-1,1]){
    patch("cabinetCopper",[[side*.73,up*.37],[side*.81,up*.37],[side*.81,up*.69],[side*.73,up*.69]]);
    patch("cabinetCopper",[[side*.48,up*.61],[side*.73,up*.61],[side*.73,up*.69],[side*.48,up*.69]]);
    patch("cabinetIvory",[[0,0],[side*.12,up*.105],[0,up*.53]]);
    patch("cabinetIvory",[[0,0],[side*.39,0],[side*.12,up*.105]]);
  }
}

function packedAisle(m,b) {
  const left=b.x-b.w/2-.95,right=b.x+b.w/2+.95,north=b.z-b.d/2,south=2.55;
  function patch(material,l,r,n,f,y){
    face(m,material,[[l,y,n],[l,y,f],[r,y,f],[r,y,n]]);
  }
  // The pad runs between the old service porch and the cabinet footing; both ends remain open.
  patch("cabinetStone",left,right,south,north,-.012);
  const rows=5, cols=8,d=(north-south)/rows,w=(right-left)/cols;
  for(let row=0;row<rows;row++) for(let col=0;col<cols+row%2;col++) {
    const l=Math.max(left,left+(col-.5*(row%2))*w),r=Math.min(right,left+(col+1-.5*(row%2))*w);
    const mat=(col*2+row*3)%7===1?"cabinetWorn":"cabinetPaver";
    patch(mat,l+.012,r-.012,south+row*d+.012,south+(row+1)*d-.012,-.006);
  }
  for(const x of [b.x-1.02,b.x+1.02]){
    for(let i=0;i<6;i++){
      const z=3.13+i*.40;
      patch("cabinetCopper",x-.016,x+.016,z,z+.094,.001);
    }
  }
  for(const side of [-1,1]){
    const x=side<0?left+.45:right-.45, z=3.94;
    patch("cabinetEnamel",x-.265,x+.265,z-.29,z+.29,.001);
    exposureMark(m,(u,v)=>[x+u,.003,z+v],.26);
  }
}

function hardware(m,b){
  const x=b.x,z=b.z,w=b.w,front=z-b.d/2,back=z+b.d/2;
  const bodyFront=6.275;
  box(m,"cabinetStone",x,.095,z,w,.19,b.d);
  box(m,"cabinetRim",x,.191,z,w-.026,.045,b.d-.035);
  for(const side of [-1,1]) {
    const px=x+side*(w/2-.145);
    box(m,"cabinetSeal",px,.95,z,.15,1.50,.37);
    box(m,"cabinetCopper",px,.37,z,.212,.25,.404);
    box(m,"cabinetPanel",px,1.44,z,.173,2.03,.396);
    for(const y of [.48,2.36]) box(m,"cabinetCopper",px,y,z,.205,.05,.41);
  }
  // The stepped back and weather seal lie behind the two independent plate carriers.
  box(m,"cabinetEnamel",x,1.395,(bodyFront+back)/2,w-.125,2.16,back-bodyFront);
  box(m,"cabinetCopper",x,.34,6.23,w-.16,.092,.37);
  for(const side of [-1,1]) {
    const px=x+side*(w/2-.107);
    box(m,"cabinetSeal",px,1.48,z-.070,.091,1.96,.285);
  }
  // The smaller rear cabinet doors open toward the northern service apron.
  for(const side of [-1,1]) {
    const cx=x+side*.99;
    box(m,"cabinetSeal",cx,1.43,back-.016,1.90,1.88,.036);
    box(m,"cabinetPanel",cx,1.43,back-.009,1.85,1.82,.056);
    for(const y of [.79,2.08]) {
      box(m,"cabinetRim",cx+side*.69,y,back+.022,.252,.066,.024);
      box(m,"cabinetSeal",cx+side*.72,y,back+.038,.055,.104,.018);
    }
    box(m,"cabinetRim",cx-side*.69,1.40,back+.021,.096,.25,.027);
    box(m,"cabinetCopper",cx-side*.69,1.40,back+.040,.04,.17,.016);
  }

  const capY=b.h-.082;
  box(m,"cabinetEnamel",x,capY,z,w,.13,b.d-.012);
  box(m,"cabinetRim",x,b.h-.033,z,w-.018,.040,b.d-.018);
  box(m,"cabinetSnow",x,b.h-.012,z,w-.039,.024,b.d-.045);
  // A slim front fascia and a readable reverse legend guide both snow-route approaches.
  box(m,"cabinetSeal",x,2.56,front+.018,1.58,.157,.041);
  plateLegend(m,(u,v)=>[x+u,2.56+v,front-.004],.021);
  box(m,"cabinetSeal",x,2.158,back+.03,1.61,.406,.047);
  plateLegend(m,(u,v)=>[x-u,2.158+v,back+.055],.044);
  for(const side of [-1,1]){
    const px=x+side*1.75;
    exposureMark(m,(u,v)=>[px+u,2.555+v,front+.001],.093);
  }
}

function porchSigns(m,b) {
  // Small enamel stars on the old porch sidings direct both side walks to the north apron.
  for(const side of [-1,1]) {
    const x=b.x+side*(b.w/2+.015),z=1.86;
    box(m,"cabinetCopper",x,1.59,z,.042,.56,.53);
    box(m,"cabinetEnamel",x+side*.024,1.59,z,.014,.51,.48);
    const point=(u,v)=>[x+side*.034,1.63+v,z+u];
    exposureMark(m,point,.21);
    const line=points=>face(m,"cabinetIvory",points.map(([u,v])=>point(u,v)));
    line([[-.148,-.157],[.095,-.157],[.095,-.180],[-.148,-.180]]);
    line([[.065,-.108],[.163,-.17],[.065,-.231]]);
  }
}

export function buildPlateCabinet(collider) {
  const model=mesh("observatory-plate-cabinet");
  packedAisle(model,collider);
  hardware(model,collider);
  porchSigns(model,collider);
  return model;
}
