import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// World metres on the north side of the square, in the same axes as the 55339 map.
const street = 3.60, upstairs = 6.97, front = 31.60;
const facadeCentre = [9, street, 34.70];
const room = "lisbon-casa-do-azulejo-interior";
const facade = "lisbon-casa-do-azulejo";
const colours = {
  casaLime:"#f0dbb7", casaGlaze:"#e9e8d8", casaIndigo:"#315d82", casaCornflower:"#799eb2",
  casaTurquoise:"#42766f", casaOil:"#355853", casaCream:"#ffe6a9", casaAmber:"#d69855",
  casaWalnut:"#79533c", casaHoney:"#b78350", casaPine:"#d7ac79", casaTerra:"#bb785d",
  casaRed:"#974f42", casaHemp:"#ddd0af", casaSea:"#66999a", casaCopper:"#b5744b",
  casaTin:"#9daaa0", casaEnamel:"#353e3c", casaTread:"#aa8057", casaShade:"#98785d"
};

function slab(m, mat, x0, x1, y0, y1, z0, z1) {
  box(m,mat,(x0+x1)/2,(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0);
}

function frontPanel(m,mat,x0,x1,y0,y1,z) {
  face(m,mat,[[x0,y0,z],[x0,y1,z],[x1,y1,z],[x1,y0,z]]);
}

function floorPanel(m,mat,points,y) {
  face(m,mat,points.map(([x,z])=>[x,y,z]));
}

function diamond(m,mat,cx,cy,rx,ry,z) {
  face(m,mat,[[cx-rx,cy,z],[cx,cy+ry,z],[cx+rx,cy,z],[cx,cy-ry,z]]);
}

// Each rectangular opening has an actual reveal from the street to the room.
function frontWall(m,y0,y1,openings) {
  let left=4.70;
  for(const [x0,x1,sill,head] of openings) {
    slab(m,"casaLime",left,x0,y0,y1,front,front+.29);
    if(sill>y0) slab(m,"casaLime",x0,x1,y0,sill,front,front+.29);
    slab(m,"casaLime",x0,x1,head,y1,front,front+.29);
    for(const x of [x0-.060,x1+.060]) {
      box(m,"cornice",x,(sill+head)/2,front+.08,.12,head-sill,.49);
    }
    box(m,"paleStone",(x0+x1)/2,head+.072,front+.05,x1-x0+.28,.144,.53);
    if(sill>y0)box(m,"paleStone",(x0+x1)/2,sill-.048,front+.06,x1-x0+.24,.096,.53);
    left=x1;
  }
  slab(m,"casaLime",left,13.30,y0,y1,front,front+.29);
}

function azulejos(m,x0,x1,y0,y1,z) {
  const cols=Math.max(1,Math.round((x1-x0)/.43)), rows=Math.max(1,Math.round((y1-y0)/.43));
  const w=(x1-x0)/cols,h=(y1-y0)/rows;
  frontPanel(m,"casaCornflower",x0,x1,y0,y1,z);
  for(let j=0;j<rows;j++) for(let i=0;i<cols;i++){
    const x=x0+(i+.5)*w,y=y0+(j+.5)*h;
    frontPanel(m,"casaGlaze",x-w*.485,x+w*.485,y-h*.485,y+h*.485,z-.005);
    diamond(m,"casaCornflower",x,y,w*.39,h*.39,z-.009);
    diamond(m,"casaIndigo",x,y,w*.20,h*.20,z-.012);
    if((i+j)%2===0)diamond(m,"casaGlaze",x,y,w*.075,h*.075,z-.015);
  }
}

function shutter(m,x,sill,height,w) {
  box(m,"casaOil",x,sill+height/2,front-.083,w,height,.10);
  for(let i=0;i<9;i++)
    box(m,"casaTurquoise",x,sill+height*(i+.5)/9,front-.147,w-.055,.073,.040);
}

function shell(m,oldHouse) {
  // The attic, existing tiled roof and chimney identify this particular house.
  for(const f of oldHouse.faces) {
    const pts=f.indices.map(i=>oldHouse.vertices[i]);
    if(pts.every(p=>p[1]>5.94))face(m,f.material,pts.map(p=>p.map((v,i)=>v+facadeCentre[i])));
  }
  slab(m,"ivory",4.70,13.30,9.57,12.28,31.60,37.80);
  slab(m,"casaLime",4.70,4.91,street,9.57,31.60,37.80);
  slab(m,"casaLime",13.09,13.30,street,9.57,31.60,37.80);
  slab(m,"casaLime",4.91,13.09,street,9.57,37.55,37.80);
  const windows=[[5.62,6.73,4.61,6.09],[7.90,10.10,street,6.29],[11.25,12.39,4.61,6.09]];
  frontWall(m,street,upstairs,windows);
  for(const [x0,x1] of [[4.77,5.54],[6.81,7.82],[10.18,11.17],[12.47,13.22]])
    azulejos(m,x0,x1,3.91,6.24,front-.012);
  for(const [x0,x1] of [[5.60,6.75],[11.23,12.41]])
    azulejos(m,x0,x1,3.91,4.49,front-.012);
  for(const [x0,x1,sill,head] of [windows[0],windows[2]]) {
    box(m,"casaOil",(x0+x1)/2,(sill+head)/2,front+.09,.062,head-sill,.068);
    box(m,"casaOil",(x0+x1)/2,sill+1.12,front+.09,x1-x0,.058,.068);
  }
  frontWall(m,upstairs,9.57,[[5.56,6.69,7.39,9.01],[8.34,9.71,7.63,9.07],
    [10.97,12.77,upstairs,9.17]]);
  for(const x of [5.33,6.92,8.12,9.93,10.82,12.92])shutter(m,x,7.39,1.68,.27);
  // The open leaf is hinged inside the west jamb. Its shadow gives the threshold depth.
  slab(m,"casaTurquoise",7.92,8.015,3.64,6.24,31.88,32.92);
  for(const y of [4.08,4.88,5.70])box(m,"casaOil",8.022,y,32.40,.04,.055,.80);
  box(m,"brass",8.066,4.67,32.78,.084,.086,.12);
  slab(m,"paleStone",7.90,10.10,3.39,street,29.99,31.91);
  for(const z of [30.45,30.94,31.46])
    box(m,"wornStone",9,street+.004,z,2.19,.008,.024);
}

function floorboards(m,x0,x1,z0,z1,y) {
  slab(m,"casaWalnut",x0,x1,y-.15,y,z0,z1);
  const rows=Math.ceil((z1-z0)/.26), width=(z1-z0)/rows;
  for(let j=0;j<rows;j++) {
    const z=z0+(j+.5)*width;
    box(m,j%4===0?"casaPine":"casaHoney",(x0+x1)/2,y+.003,z,x1-x0-.008,.006,width-.012);
    const joint=x0+(x1-x0)*(.19+(j*3%7)*.10);
    box(m,"casaTread",joint,y+.007,z,.012,.002,width-.015);
  }
}

function ironBalcony(m,x0,x1,z0,z1,y,opensToStair=false) {
  slab(m,"limestone",x0,x1,y-.19,y,z0,z1);
  for(const x of [x0+.05,x1-.05]){
    strut(m,"iron",[x,y-.77,z1-.04],[x,y-.19,z0+.13],.075);
    if(opensToStair && x>x0+.05)continue;
    box(m,"iron",x,y+.48,(z0+z1)/2,.045,.045,z1-z0);
    box(m,"iron",x,y+.92,(z0+z1)/2,.072,.07,z1-z0);
    for(const z of [z0+.30,z1-.40]) box(m,"iron",x,y+.46,z,.037,.92,.037);
  }
  for(let i=0;i<=12;i++){
    const x=x0+.065+(x1-x0-.13)*i/12;
    box(m,"iron",x,y+.48,z0+.05,.038,.94,.038);
    if(i%3===0)box(m,"brass",x,y+.71,z0+.05,.067,.075,.067);
  }
  for(const offset of [.13,.62,.94])box(m,"iron",(x0+x1)/2,y+offset,z0+.05,x1-x0,.059,.067);
}

// The sewing-room balcony opens onto a tiled public stair. Its foot turns
// into a calçada lane which joins the eastern edge of the miradouro.
function escadaDosAzulejos(m) {
  const topX=13.125, bottomX=19.50, south=30.125, north=31.625;
  const count=20, run=(bottomX-topX)/count, rise=(upstairs-street)/count;
  for(let i=0;i<count;i++) {
    const x0=topX+i*run, x1=x0+run, y=upstairs-(i+.5)*rise;
    slab(m,"limestone",x0,x1,0,y,south,north);
    slab(m,"paleStone",x1-.052,x1,y,y+.009,south,north);
    const edge=x1+.003, low=y-rise+.012, high=y-.015;
    face(m,"casaGlaze",[[edge,low,south],[edge,high,south],[edge,high,north],[edge,low,north]]);
    for(let tile=0;tile<5;tile++) {
      const z=south+(.5+tile)*(north-south)/5, mid=(low+high)/2;
      face(m,i%4===0?"casaIndigo":"casaCornflower",[[edge+.003,mid,z-.105],
        [edge+.003,high-.014,z],[edge+.003,mid,z+.105],[edge+.003,low+.014,z]]);
    }
  }
  for(const z of [south+.045,north-.045]) {
    for(const height of [.36,.94])
      strut(m,"iron",[topX,upstairs+height,z],[bottomX,street+height,z],height>.5?.062:.038);
    for(let i=0;i<=10;i++) {
      const x=topX+(bottomX-topX)*i/10, y=upstairs-(upstairs-street)*i/10;
      box(m,"iron",x,y+.47,z,.050,.94,.050);
      if(i%2===0)box(m,"brass",x,y+.76,z,.072,.065,.072);
    }
  }
  slab(m,"granite",bottomX,21.125,0,street,27.25,north);
  slab(m,"granite",16.50,bottomX,0,street,27.25,south);
  slab(m,"limestone",bottomX,21.125,street-.025,street+.012,27.25,north);
  slab(m,"limestone",16.50,bottomX,street-.025,street+.012,27.25,south);
  // Inlaid black stone repeats the wave motif on the lower tram street.
  for(let i=0;i<24;i++) {
    const x=16.5+i*.175, next=x+.175;
    const z=28.48+.15*Math.sin(i*Math.PI/6), nextZ=28.48+.15*Math.sin((i+1)*Math.PI/6);
    floorPanel(m,"basalt",[[x,z-.042],[x,z+.042],[next,nextZ+.042],[next,nextZ-.042]],street+.018);
  }
  for(const [x0,z0,x1,z1] of [[16.5,27.30,21.05,27.30],[21.05,27.30,21.05,31.56],
    [21.05,31.56,bottomX,31.56]]) {
    const posts=Math.ceil(Math.hypot(x1-x0,z1-z0)/1.3);
    for(const y of [.35,.93])strut(m,"iron",[x0,street+y,z0],[x1,street+y,z1],.052);
    for(let i=0;i<posts;i++)box(m,"iron",x0+(x1-x0)*i/posts,street+.46,z0+(z1-z0)*i/posts,.052,.92,.052);
  }
}

function levels(m) {
  slab(m,"wornStone",4.90,13.10,street-.11,street+.008,31.89,37.56);
  for(let j=0;j<9;j++) for(let i=0;i<13;i++) {
    const x=4.92+(i+.5)*.624,z=31.91+(j+.5)*.625;
    box(m,(i+j)%5===0?"casaAmber":"casaTerra",x,street+.012,z,.610,.008,.611);
  }
  floorboards(m,4.91,13.09,31.88,35.55,upstairs);
  floorboards(m,10.90,13.09,35.55,37.56,upstairs);
  const n=20, run=4.40/n, rise=(upstairs-street)/n;
  for(let i=0;i<n;i++) {
    const x=6.5+(i+.5)*run, y=street+(i+.5)*rise;
    box(m,"casaTread",x,(street+y)/2,36.55,run+.002,y-street,2.00);
    box(m,"casaPine",x-run*.40,y+.003,36.55,.043,.006,2.00);
  }
  strut(m,"casaWalnut",[6.51,street+.90,37.41],[10.90,upstairs+.90,37.41],.068);
  for(let i=0;i<=4;i++){
    const t=i/4;box(m,"casaWalnut",6.53+4.31*t,street+.45+(upstairs-street)*t,37.41,.063,.90,.063);
  }
  // Keep the landing open on its +X end; the guard protects the kitchen-side drop.
  box(m,"casaWalnut",7.88,upstairs+.87,35.53,5.94,.083,.085);
  for(let i=0;i<17;i++)box(m,"casaOil",5.01+i*.353,upstairs+.43,35.53,.041,.86,.041);
  // The sewing table sits in the alcove beside the walkable gallery. The rail
  // follows its west edge and meets the stair guard at the rear landing.
  const westEdge=10.90, near=31.90, far=35.50, length=far-near;
  box(m,"casaWalnut",westEdge,upstairs+.84,(near+far)/2,.074,.075,length);
  box(m,"iron",westEdge,upstairs+.16,(near+far)/2,.038,.043,length);
  for(let i=0;i<=12;i++){
    const z=near+length*i/12, width=i%4===0?.052:.029;
    box(m,"iron",westEdge,upstairs+.42,z,width,.84,width);
  }
  ironBalcony(m,10.625,13.125,30.125,31.625,upstairs,true);
  ironBalcony(m,5.23,7.02,30.85,31.61,7.23);
}

function legs(m,mat,x,y,z,w,h,d,size) {
  for(const dx of [-1,1])for(const dz of [-1,1])
    box(m,mat,x+dx*(w/2-size),y+h/2,z+dz*(d/2-size),size,h,size);
}

function cylinder(m,mat,x,y,z,r,h,steps=12) {
  const p=(i,dy)=>[x+r*Math.cos(i*2*Math.PI/steps),y+dy,z+r*Math.sin(i*2*Math.PI/steps)];
  for(let i=0;i<steps;i++)face(m,mat,[p(i,0),p(i,h),p(i+1,h),p(i+1,0)]);
  face(m,mat,Array.from({length:steps},(_,i)=>p(steps-1-i,h)));
}

function chair(m,x,z,direction) {
  legs(m,"casaOil",x,street+.023,z,.43,.43,.45,.050);
  box(m,"casaHoney",x,street+.48,z,.45,.072,.47);
  for(const dx of [-.17,.17]) box(m,"casaOil",x+dx,street+.70,z+.20*direction,.048,.52,.048);
  for(const h of [.78,.95]) box(m,"casaTurquoise",x,street+h,z+.20*direction,.39,.089,.045);
}

function kitchen(m) {
  // The west counter leaves the door axis free from the square to the stair.
  slab(m,"casaTurquoise",4.94,5.67,street+.03,4.49,32.13,33.86);
  slab(m,"paleStone",4.92,5.74,4.49,4.58,32.06,33.92);
  for(const z of [32.45,33.00,33.55]){
    box(m,"casaOil",5.748,4.06,z,.033,.67,.49);
    box(m,"brass",5.776,4.28,z,.046,.057,.14);
  }
  box(m,"casaTin",5.41,4.59,32.76,.57,.049,.76);
  box(m,"casaOil",5.41,4.62,32.76,.44,.014,.62);
  strut(m,"brass",[5.07,4.56,32.60],[5.07,4.89,32.60],.045);
  strut(m,"brass",[5.07,4.89,32.60],[5.35,4.89,32.60],.045);
  cylinder(m,"casaEnamel",5.35,4.58,33.54,.29,.045);
  cylinder(m,"casaCopper",5.35,4.63,33.54,.24,.27);
  cylinder(m,"casaTin",5.35,4.90,33.54,.25,.035);
  cylinder(m,"casaEnamel",5.35,4.94,33.54,.045,.052);
  for(const z of [33.24,33.84])box(m,"casaEnamel",5.35,4.85,z,.12,.057,.16);
  box(m,"casaWalnut",5.10,5.52,33.10,.35,.10,1.78);
  for(const z of [32.65,33.11,33.57]) {
    cylinder(m,"ivory",5.12,5.57,z,.105,.20);
    cylinder(m,"cobalt",5.12,5.72,z,.107,.035);
  }
  const tx=7.14,tz=32.77;
  legs(m,"casaWalnut",tx,street+.02,tz,1.42,.78,.88,.087);
  box(m,"casaHoney",tx,4.43,tz,1.55,.11,.98);
  box(m,"casaHemp",tx+.19,4.49,tz,.37,.014,.98);
  cylinder(m,"casaGlaze",tx-.31,4.49,tz,.20,.05);
  cylinder(m,"casaIndigo",tx-.31,4.54,tz,.15,.014);
  chair(m,tx,32.14,-1); chair(m,tx-.27,33.43,1);
  floorPanel(m,"casaShade",[[6.54,32.41],[7.82,32.41],[7.99,33.34],[6.72,33.38]],street+.018);
}

function sewingRoom(m) {
  const x=9.70,z=32.70,top=upstairs+.81;
  legs(m,"casaEnamel",x,upstairs+.01,z,1.28,.76,.57,.060);
  box(m,"casaWalnut",x,top,z,1.50,.115,.69);
  box(m,"casaHemp",x-.42,top+.067,z+.08,.47,.024,.52);
  box(m,"casaSea",x-.42,top-.07,z+.35,.47,.29,.026);
  // A hand wheel and treadle distinguish a sewing machine from a writing desk.
  box(m,"casaEnamel",x+.12,top+.108,z,.70,.075,.28);
  box(m,"casaEnamel",x+.34,top+.28,z,.14,.32,.19);
  box(m,"casaEnamel",x+.095,top+.46,z,.60,.14,.18);
  box(m,"casaEnamel",x-.16,top+.37,z,.105,.17,.145);
  strut(m,"casaTin",[x-.17,top+.31,z],[x-.17,top+.16,z],.018);
  const centre=[x+.48,top+.375,z], radius=.186;
  const rim=i=>[centre[0],centre[1]+radius*Math.cos(i*Math.PI/6),centre[2]+radius*Math.sin(i*Math.PI/6)];
  for(let i=0;i<12;i++){
    strut(m,"casaEnamel",rim(i),rim(i+1),.032);
    if(i%3===0)strut(m,"brass",centre,rim(i),.022);
  }
  box(m,"casaEnamel",x,upstairs+.22,z,.56,.043,.28);
  strut(m,"casaWalnut",[x+.21,upstairs+.23,z],[x+.49,top+.35,z-.14],.026);
  cylinder(m,"casaRed",x+.31,top+.53,z,.039,.12);
  cylinder(m,"casaPine",x+.31,top+.65,z,.054,.017);
  legs(m,"casaOil",x,upstairs+.015,33.36,.41,.43,.41,.046);
  box(m,"casaHoney",x,upstairs+.48,33.36,.47,.073,.43);
  box(m,"casaWalnut",8.74,upstairs+.29,34.55,1.15,.55,.64);
  box(m,"casaHoney",8.74,upstairs+.59,34.55,1.20,.09,.67);
  for(const dx of [-.35,.35]) box(m,"brass",8.74+dx,upstairs+.32,34.89,.080,.46,.026);
  for(const [i,mat] of ["casaSea","casaHemp","casaRed"].entries())
    box(m,mat,8.64+i*.025,upstairs+.67+i*.069,34.54,.67-i*.03,.066,.45);
  floorPanel(m,"casaShade",[[9.03,32.51],[10.42,32.55],[10.56,33.17],[9.24,33.21]],upstairs+.010);
}

function furnishedHouse(oldHouse) {
  const building=mesh(room);
  shell(building,oldHouse);
  levels(building);
  escadaDosAzulejos(building);
  kitchen(building);
  sewingRoom(building);
  return building;
}

// One distant roof crosses the rear stairwell in the old exterior-only scene.
// Move only this north skyline cottage behind the rear wall.
function clearRearWall(m) {
  const faces=m.faces.filter(f=>f.indices.every(i=>{
    const [x,,z]=m.vertices[i];return x>=4.32 && x<=12.08 && z>=36.86 && z<=43.14;
  }));
  const points=new Set(faces.flatMap(f=>f.indices));
  return {...m,vertices:m.vertices.map((p,i)=>points.has(i)?[p[0],p[1],p[2]+2]:p)};
}

export function casaDoAzulejo(scene) {
  const oldHouse=scene.meshes.find(m=>m.id===facade);
  const original=scene.instances.find(p=>p.mesh===facade && p.position.every((v,i)=>Math.abs(v-facadeCentre[i])<.001));
  if(!oldHouse || !original)throw Error("Casa do Azulejo requires the north Lisbon house at (9, 3.6, 34.7)");
  const materials={...scene.materials};
  for(const [key,color] of Object.entries(colours))materials[key]={color};
  const finishes={
    ivory:["casaLime"],tileWhite:["casaGlaze","casaIndigo","casaCornflower"],
    clay:["casaTerra"],iron:["casaEnamel","casaTin"],brass:["casaCopper"]
  };
  for(const [sample,names] of Object.entries(finishes)){
    for(const name of names) materials[name].surface={...scene.materials[sample].surface};
  }
  const model=furnishedHouse(oldHouse);
  return {...scene,materials,
    meshes:[...scene.meshes.map(m=>m.id==="lisbon-tejo-horizon"?clearRearWall(m):m),model],
    instances:scene.instances.map(p=>p===original?instance(room,0,0,0):p)
  };
}
