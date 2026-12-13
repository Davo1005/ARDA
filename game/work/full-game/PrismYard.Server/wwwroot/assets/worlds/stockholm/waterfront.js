import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// The far bank faces back across the harbour. Local -Z is the sunlit frontage.
const model = mesh("stockholm-pilots-quay");
export const waterfrontMaterials = {
  farBrick: {color:"#ba897b"}, farPlaster: {color:"#dab492"}, farOchre: {color:"#d8bc8b"},
  farStone: {color:"#baa99b"}, farLime: {color:"#e0c9ad"}, farSlate: {color:"#978681"},
  farCopper: {color:"#86a59b"}, farPane: {color:"#85949a"}, farShadow: {color:"#797b7a"},
  lampGlass: {color:"#f2d5a0"}, lampIron: {color:"#666f71"}
};

function gable(x,z,w,d,eave,rise,wall,roof) {
  const l=x-w/2, r=x+w/2, n=z-d/2, f=z+d/2;
  box(model,wall,x,(eave+1)/2,z,w,eave-1,d);
  for (const end of [n,f]) {
    const gable=[[l,eave,end],[x,eave+rise,end],[r,eave,end]];
    face(model,wall,end===n?gable:gable.reverse());
  }
  face(model,roof,[[l-.16,eave,n-.24],[l-.16,eave,f+.24],[x,eave+rise,f+.24],[x,eave+rise,n-.24]]);
  face(model,roof,[[x,eave+rise,n-.24],[x,eave+rise,f+.24],[r+.16,eave,f+.24],[r+.16,eave,n-.24]]);
  box(model,"farStone",x,1.55,n,w,1.1,.20);
  box(model,"farLime",x,eave-.12,n,w+.12,.22,.29);
  const bays=Math.max(2,Math.floor(w/2.8));
  for(let col=0;col<bays;col++){
    const px=l+(col+.5)*w/bays;
    for(let y=eave-1.30;y>2.25;y-=2.55){
      box(model,"farPane",px,y,n-.047,.85,1.38,.09);
      face(model,"farLime",[[px-.53,y-.74,n-.14],[px-.53,y-.58,n-.14],[px+.53,y-.58,n-.14],[px+.53,y-.74,n-.14]]);
    }
  }
  box(model,"farShadow",x,eave+.58,n-.05,.74,.77,.12);
}

function copperLantern(x,z) {
  // Section changes leave a shadow beneath the cap. Four mullions are visible
  // through the pale lantern, so it reads against a hillside as well as the sky.
  const corners=(y,r)=>Array.from({length:8},(_,i)=>{
    const a=(i+.5)*Math.PI/4;
    return [x+r*Math.cos(a),y,z+r*Math.sin(a)];
  });
  const rings=[
    [1.0,2.05,"farBrick"],[7.1,1.93,"farStone"],[7.45,1.87,"farBrick"],
    [12.10,1.40,"farLime"],[12.39,1.82,"farSlate"],[12.73,1.62,"farCopper"],
    [13.42,1.16,"lampGlass"],[15.48,1.16,"lampIron"],[15.69,1.62,"farCopper"],
    [16.52,1.22,"farCopper"],[17.93,.15,"farCopper"]
  ];
  for(let k=0;k<rings.length-1;k++){
    const [y,r,material]=rings[k], next=rings[k+1];
    const lower=corners(y,r),upper=corners(next[0],next[1]);
    for(let i=0;i<8;i++){
      const j=(i+1)%8;
      face(model,material,[lower[i],upper[i],upper[j],lower[j]]);
      if(material==="lampGlass") strut(model,"lampIron",lower[i],upper[i],.13);
    }
  }
  const rail=corners(12.75,1.91), feet=corners(12.22,1.91);
  for(let i=0;i<rail.length;i++){
    strut(model,"lampIron",rail[i],rail[(i+1)%rail.length],.085);
    strut(model,"lampIron",feet[i],rail[i],.09);
  }
  for (const y of [6.0,9.2,10.8]) box(model,"farShadow",x,y,z-(y<7?1.83:1.48),.35,.82,.22);
  box(model,"lampIron",x,18.18,z,.11,.57,.11);
}

function sailLoft(x,z) {
  // A broadside mansard and hoist porch break the rhythm of the end-on gables.
  const w=12,d=8.9,h=8.8,front=z-d/2;
  box(model,"farBrick",x,(h+1)/2,z,w,h-1,d);
  for(const side of [-1,1]){
    const lip=z+side*(d/2+.17), knee=z+side*2.52;
    const points=[[x-w/2-.16,h,lip],[x+w/2+.16,h,lip],[x+w/2,11.46,knee],[x-w/2,11.46,knee]];
    face(model,"farSlate",side<0?points.reverse():points);
    const top=[[x-w/2,11.46,knee],[x+w/2,11.46,knee],[x+w/2,12.32,z],[x-w/2,12.32,z]];
    face(model,"farCopper",side<0?top.reverse():top);
  }
  for(const side of [-1,1]){
    const end=x+side*w/2;
    const points=[[end,h,front],[end,11.46,z-2.52],[end,12.32,z],[end,11.46,z+2.52],[end,h,z+d/2]];
    face(model,"farBrick",side>0?points:points.reverse());
  }
  box(model,"farLime",x,h-.12,front,w,.24,.30);
  for(const delta of [-4.5,-2,2,4.5]){
    box(model,"farPane",x+delta,6.6,front-.07,.98,1.46,.14);
    box(model,"farStone",x+delta,5.82,front-.10,1.2,.15,.23);
  }
  box(model,"farOchre",x,9.65,front-.1,2.95,2.3,1.12);
  face(model,"farOchre",[[x-1.5,10.8,front-.67],[x,12,front-.67],[x+1.5,10.8,front-.67]]);
  for(const side of [-1,1]){
    const edge=x+side*1.63;
    const roof=[[edge,10.8,front-.84],[edge,10.8,front+2],[x,12.12,front+2],[x,12.12,front-.84]];
    face(model,"farSlate",side<0?roof:roof.reverse());
  }
  box(model,"farShadow",x,9.90,front-.69,1.15,1.88,.10);
  strut(model,"lampIron",[x,10.83,front-.70],[x,10.83,front-1.78],.16);
}

function landing(x,w,z) {
  box(model,"farStone",x,.28,z,w,1.44,9.1);
  box(model,"farLime",x,.98,z-4.42,w,.24,.44);
}

for(const [x,width,z] of [[-56,37,2],[-25,25,5],[.5,26,3],[25,20,8]]) landing(x,width,z);
for(const house of [
  [-69,6,8.0,9.0,10.4,3.2,"farPlaster","farSlate"],
  [-59,5,9.0,8.5,11.5,3.3,"farBrick","farCopper"],
  [-38,9,7.8,9.0,9.8,3.0,"farBrick","farSlate"],
  [-18,8,10.4,10.0,10.0,3.3,"farPlaster","farCopper"],
  [-5,6,11,8.5,10.7,3.4,"farBrick","farSlate"],
  [7,5,8.8,9.8,9.8,2.9,"farOchre","farSlate"],
  [19,8,8,10,9.2,3.1,"farBrick","farCopper"],
  [29,10,7.8,10,8.8,3.0,"farPlaster","farSlate"]
]) gable(...house);
sailLoft(-48,7);
copperLantern(-28,5);

export const waterfrontMesh = model;
export const waterfrontInstance = instance(model.id,-48,0,-43.4,-2.24);

// The frozen arena paints its untextured buildings into the sky tile itself.
// Restore only that lower band, with the original terrain and projection. The
// harbour meshes then render in world space with normal perspective and depth.
const skyWidth=950,skyHeight=280,bandTop=194;
const farRidge=[[0,209],[61,185],[99,201],[162,174],[217,203],[291,178],[372,209],[448,184],[526,203],[580,181],[651,198],[727,167],[800,195],[881,173],[950,209]];
const nearRidge=[[0,237],[86,211],[137,229],[217,197],[272,219],[324,194],[430,230],[483,209],[553,227],[622,200],[699,223],[769,192],[864,220],[950,237]];
let terrainBand;

function makeTerrainBand() {
  const tile=document.createElement("canvas");
  tile.width=skyWidth; tile.height=skyHeight;
  const ctx=tile.getContext("2d");
  const wash=ctx.createLinearGradient(0,0,0,skyHeight);
  wash.addColorStop(0,"#738da5"); wash.addColorStop(.47,"#a5ada9"); wash.addColorStop(1,"#cebba1");
  ctx.fillStyle=wash; ctx.fillRect(0,bandTop,skyWidth,skyHeight-bandTop);
  for(const [ridge,color] of [[farRidge,"#a8a397"],[nearRidge,"#848a7a"]]){
    ctx.beginPath(); ctx.moveTo(0,skyHeight);
    for(const [x,y] of ridge) ctx.lineTo(x,y);
    ctx.lineTo(skyWidth,skyHeight); ctx.closePath(); ctx.fillStyle=color; ctx.fill();
  }
  return tile;
}

export function drawWaterfrontTerrain(ctx,width,horizon,focal,yaw) {
  terrainBand??=makeTerrainBand();
  const period=Math.round(width*1.25);
  const scroll=yaw/(2*Math.PI)*period*4;
  const offset=((scroll%period)+period)%period;
  const top=Math.floor((horizon+1)*bandTop/skyHeight);
  ctx.save(); ctx.beginPath(); ctx.rect(0,top,width,horizon-top); ctx.clip();
  for(let x=-offset;x<width;x+=period)ctx.drawImage(terrainBand,x,0,period+1,horizon+1);
  ctx.restore();
}
