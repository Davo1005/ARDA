import {box,face,instance,mesh,strut} from "../../depot/geometry.js";
import layout from "../../maps/tokyo.json" with {type:"json"};
import {archiveWindows,printStreet,printStreetMaterials} from "./print-street-art.js";

// UX/UI 04. The eastern service yard and the northern row are scenery beyond
// the market rail. The coordinate origin of each elevation is its front sill.
const plaster=color=>({color,surface:{kind:"limestone",cell:0,metres:2.05,strength:.47,roughness:.87,specular:.08}});
const metal=color=>({color,surface:{kind:"brushed-metal",cell:2,metres:1.3,strength:.35,roughness:.55,specular:.20}});
const finishes={
  warm:plaster("#beab89"),clay:plaster("#a87764"),cool:plaster("#94a3a0"),
  coal:{color:"#39484a"}, reveal:{color:"#647473"},pane:{color:"#59777e"},
  glint:{color:"#96aeb0"}, paper:{color:"#dbcbaa"}, rail:metal("#6d8181"),
  zinc:metal("#889b99"), rim:metal("#b1b7a8"), oxide:metal("#995f4a"),
  slate:plaster("#797f78"),yard:plaster("#99998a"),curb:plaster("#b3afa0"),
  leaf:{color:"#687e68"},leafShade:{color:"#546d62"},leafSun:{color:"#82916e"},
  cloth:{color:"#7e98a1"}, bark:{color:"#695745"}, ...printStreetMaterials
};
const id=k=>"tokyo-distant-"+k;

function elevation(model,cx,cz,nx,nz) {
  const point=(u,y,d)=>[cx-nz*u+nx*d,y,cz+nx*u+nz*d];
  function board(material,u,y,d,width,height,depth) {
    const [x,,z]=point(u,y,d);
    box(model,id(material),x,y,z,nx?depth:width,height,nx?width:depth);
  }
  function beam(material,a,b,width,depth=width) {
    strut(model,id(material),point(...a),point(...b),width,depth);
  }
  function sheet(material,corners) {
    face(model,id(material),corners.map(p=>point(...p)));
  }
  return {board,beam,sheet};
}

// A clearstory workshop with a deep shaded loading edge. The folds form
// three different roof planes, legible through the east door at eye level.
function sawRoof(model) {
  const {board,beam,sheet}=elevation(model,68,8,-1,0);
  // Leave the centre clear through the full nine-metre building. Through
  // the print-shop door, the apron continues into daylight below the eave.
  for(const u of [-6.05,6.05]){
    board("clay",u,2.90,-4.85,6.43,5.8,8.0);
    board("coal",u,3.02,-.82,6.31,4.94,.10);
  }
  board("warm",0,4.98,-4.43,5.78,1.64,8.80);
  for(const u of [-2.93,2.93])board("reveal",u,2.05,-4.25,.17,4.10,8.49);
  for(const u of [-9.05,-3.12,2.98,9.05]) board("warm",u,2.91,-.12,.45,5.82,1.46);
  for(const [i,u] of [-6.1,0,6.05].entries()) {
    if(i!==1){
      board("warm",u,.43,-.10,5.52,.86,1.45);
      board("pane",u,3.06,-.70,5.32,3.92,.09);
      board("rail",u,3.52,-.56,5.35,.13,.15);
      for(const off of [-1.57,.21,1.74]) board("coal",u+off,3.05,-.56,.10,3.96,.17);
      board("rim",u,1.03,.12,5.70,.16,1.86);
    }
    const l=u-3.05,r=u+3.05;
    sheet("zinc",[[l,6.02,.6],[r,7.84,.6],[r,7.84,-9.0],[l,6.02,-9.0]]);
    sheet("warm",[[l,5.76,.40],[r,5.76,.40],[r,7.65,.40],[l,5.91,.40]]);
    board("pane",r-.13,6.81,-4.2,.12,1.67,8.82);
    beam("rim",[l,6.04,.64],[r,7.86,.64],.13);
  }
  for(const u of [-7.8,1.5,8.3]) {
    beam("coal",[u,3.91,.15],[u,4.63,1.78],.102);
    beam("rail",[u,4.61,1.76],[u,4.74,-.23],.09);
  }
  sheet("slate",[[-9.45,4.63,1.82],[9.45,4.63,1.82],[9.45,4.92,-.22],[-9.45,4.92,-.22]]);
  board("rim",0,4.61,1.82,18.90,.11,.16);
}

// The apartment balconies are open at the front and both ends. Setbacks
// and projecting washing rails cast distinct silhouettes from the upper lane.
function apartments(model,x,z,nx,nz,width,levels) {
  const {board,beam}=elevation(model,x,z,nx,nz);
  const h=2.65*levels;
  board("cool",0,h/2,-3.7,width,h,5.9);
  board("warm",-width*.35,h*.5,-.23,width*.29,h,.98);
  board("zinc",0,h+.13,-3.40,width+.4,.26,6.95);
  board("slate",-width*.24,h+1.0,-3.12,width*.43,1.80,3.54);
  for(let i=0;i<levels;i++){
    const y=.23+i*2.65;
    board("slate",width*.12,y,-.02,width*.70,.17,2.44);
    board("pane",width*.11,y+1.18,-.70,width*.62,1.90,.12);
    board("coal",width*.11,y+1.18,-.58,.13,1.92,.13);
    board("zinc",width*.12,y+.94,1.12,width*.69,.09,.12);
    for(const p of [-.21,.03,.24,.45]) board("rail",width*p,y+.49,1.12,.08,.92,.09);
    beam("rail",[width*.455,y+.93,1.13],[width*.455,y+.93,-.75],.085);
    const clothX=(i%2?.19:-.03)*width;
    if(i%3!==0)board(i%2?"paper":"cloth",clothX,y+.58,1.21,1.33,.72,.062);
  }
}

function tank(model) {
  // The upper landing sees this stepped roof across the yard. Leave a slice
  // of open sky between the tank and the lower workshop eave.
  const {board,beam,sheet}=elevation(model,68,52,0,-1);
  board("clay",0,3.65,-2.48,9.4,7.3,6.8);
  board("rim",0,7.36,-2.44,9.58,.15,7.04);
  for(const y of [2.0,4.8]){
    board("reveal",-.47,y,1.02,6.10,1.52,.23);
    for(const u of [-2.69,-.46,1.75]){
      board("glint",u,y,1.17,1.66,1.15,.09);
      board("rail",u,y+.05,1.24,1.68,.09,.10);
    }
    board("warm",-.46,y-.78,1.20,6.25,.15,.43);
  }
  const y0=9.84, y1=13.37, center=-2.5, radius=1.98, count=14;
  const ring=(i,y,r)=>[Math.cos(i*2*Math.PI/count)*r,y,center+Math.sin(i*2*Math.PI/count)*r];
  for(const u of [-1.26,1.26])for(const d of [-3.8,-1.17])board("coal",u,8.63,d,.16,2.55,.16);
  for(const d of [-3.8,-1.17]){
    beam("oxide",[-1.26,7.49,d],[1.26,9.77,d],.105);
    beam("rail",[1.26,7.49,d],[-1.26,9.77,d],.095);
  }
  for(let i=0;i<count;i++){
    sheet("oxide",[ring(i,y0,radius),ring(i,y1,radius),ring(i+1,y1,radius),ring(i+1,y0,radius)]);
    sheet("zinc",[ring(i,y1,radius+.10),[0,14.02,center],ring(i+1,y1,radius+.10)]);
    for(const y of [y0+.17,y1-.19])beam("rim",ring(i,y,radius+.025),ring(i+1,y,radius+.025),.094);
  }
}

function northWarehouse(model) {
  const facade=elevation(model,53.7,34.4,0,-1);
  const {board,beam,sheet}=facade;
  archiveWindows(facade);
  sheet("zinc",[[-7.96,5.68,.64],[-7.96,7.65,-2.9],[7.96,7.65,-2.9],[7.96,5.68,.64]]);
  sheet("slate",[[-7.96,7.65,-2.9],[-7.96,5.65,-8.13],[7.96,5.65,-8.13],[7.96,7.65,-2.9]]);
  for(const u of [-7.5,-3.8,0,3.8,7.5])beam("rim",[u,5.69,.65],[u,7.67,-2.91],.075);
  board("bark",0,5.59,.62,16.0,.24,.24);
}

function serviceYard(model) {
  const ground=(material,l,r,s,n,h)=>face(model,id(material),[[l,h,s],[l,h,n],[r,h,n],[r,h,s]]);
  ground("yard",59,107,-23,70,-.065);
  ground("yard",34,59,18,70,-.065);
  ground("slate",50.9,57.7,18.02,32.72,-.060);
  ground("slate",59.1,101,5.80,10.80,-.051);
  ground("curb",43.8,63.8,31.1,33.05,-.044);
  ground("reveal",46.1,61.5,33.05,34.42,-.042);
  // A drainage channel and loading apron visually join the shed to the
  // ground. The break in the kerb lines up with the open central bay.
  for(const [s,n] of [[-3.8,5.6],[10.9,18.3]]){
    ground("curb",65.76,67.54,s,n,-.042);
    ground("reveal",67.55,68.14,s,n,-.040);
  }
  const crown=(x,y,z,rx,ry,rz,offset)=>{
    const sides=9;
    const rim=i=>{
      const a=offset+i*2*Math.PI/sides;
      return [x+rx*Math.cos(a),y+.22*Math.sin(3*a),z+rz*Math.sin(a)];
    };
    for(let i=0;i<sides;i++){
      face(model,id(i%4===0?"leafSun":"leaf"),[rim(i),[x-.25,y+ry,z+.10],rim(i+1)]);
      face(model,id("leafShade"),[rim(i+1),[x+.13,y-ry*.68,z+.16],rim(i)]);
    }
  };
  for(const [x,z,scale] of [[65.3,36.8,1.0],[85.0,10.7,.82],[88.4,3.1,.70]]){
    const y=5.0*scale;
    box(model,id("curb"),x,.10,z,2.25,.20,1.90);
    box(model,id("bark"),x,.18,z,1.85,.14,1.52);
    strut(model,id("bark"),[x,.18,z],[x-.16,y,z+.05],.22,.23);
    strut(model,id("bark"),[x,y*.53,z],[x+1.08*scale,y*1.03,z+.23],.14);
    crown(x-.71*scale,y,z,1.60*scale,1.36*scale,1.5*scale,.2);
    crown(x+.96*scale,y*1.08,z+.30,1.40*scale,1.16*scale,1.38*scale,.53);
  }
}

// A tea-drying rack marks the closed outside wall opposite the print hall.
// All fixtures sit above the plinth and outside the six doorway openings.
function teaRack(model) {
  const {board,beam}=elevation(model,41.135,10,1,0);
  board("bark",0,1.77,.018,3.32,1.46,.06);
  board("coal",0,1.77,.064,3.14,1.27,.045);
  for(const u of [-1.06,0,1.06]){
    board("paper",u,1.71,.111,.84,.91,.05);
    for(let j=0;j<4;j++)board("bark",u,1.38+j*.217,.148,.85,.062,.046);
    board("warm",u-.27,1.73,.151,.053,.94,.05);
  }
  board("rail",0,2.63,.27,3.72,.10,.59);
  for(const u of [-1.49,1.49])beam("bark",[u,2.30,.08],[u,2.60,.47],.07);
}

export function applyMarketSkyline(scene) {
  const model=mesh("tokyo-market-workshop-roofs");
  serviceYard(model);
  sawRoof(model);
  tank(model);
  northWarehouse(model);
  apartments(model,72.6,-9,-1,0,10.8,4);
  apartments(model,33.2,44.7,0,-1,10.2,5);
  teaRack(model);
  const printShop=layout.district.shops.find(shop=>shop.id==="print-workshop");
  printStreet((x,z,nx,nz)=>elevation(model,x,z,nx,nz),printShop,layout.district.loadingDeck);
  const materials=Object.fromEntries(Object.entries(finishes).map(([k,v])=>[id(k),v]));
  return {...scene,materials:{...scene.materials,...materials},meshes:[...scene.meshes,model],
    instances:[...scene.instances,instance(model.id,0,0,0)]};
}
