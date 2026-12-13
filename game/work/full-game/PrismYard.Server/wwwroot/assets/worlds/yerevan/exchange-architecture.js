import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// Door pieces use local +Z towards the street and metres above the existing sill.
function marketPortal(door) {
  const model = mesh("yerevan-exchange-market-portal");
  const spring = door.height + .12;
  const span = door.width / 2 + .02;
  const stone = ["districtPale","districtApricot","districtRose","districtApricot"];
  for (const side of [-1, 1]) {
    for (let course = 0; course < 7; course++) {
      const width = course === 0 || course === 6 ? .55 : .43;
      const height = spring / 7;
      box(model, stone[(course + (side + 1)) % stone.length],
        side * (span + width / 2), (course + .5) * height, .33,
        width, height - .017, course === 0 || course === 6 ? .67 : .57);
    }
  }

  // A relieving arch above the square lintel leaves the surveyed opening clear.
  const point = (angle, outer, depth) => [
    (span + (outer ? .50 : 0)) * Math.cos(angle),
    spring + (outer ? 1.32 : .90) * Math.sin(angle), depth
  ];
  for (let i = 0; i < 15; i++) {
    const start = (i + .012) * Math.PI / 15, end = (i + .988) * Math.PI / 15;
    const depth = i === 7 ? .79 : .70;
    const front = [point(start,false,depth),point(start,true,depth),point(end,true,depth),point(end,false,depth)];
    face(model, stone[i % stone.length], front);
    for (let edge = 0; edge < 4; edge++) {
      const a = front[edge], b = front[(edge + 1) % 4];
      face(model, "districtRusset", [[a[0],a[1],.24],[b[0],b[1],.24],b,a]);
    }
  }
  const head = [[-span,spring,.30],[span,spring,.30]];
  for (let i = 1; i <= 15; i++) head.push(point(i*Math.PI/15,false,.30));
  face(model, "exchangePatina", head.slice(0,-1));
  const balanceY = spring + .49;
  strut(model,"districtBrass",[0,spring+.09,.36],[0,balanceY+.13,.36],.055);
  strut(model,"districtBrass",[-.62,balanceY,.36],[.62,balanceY,.36],.047);
  for (const side of [-1,1]) {
    const centre = .48 * side;
    for (const lip of [-.17,.17]) {
      strut(model,"districtBrass",[centre,balanceY,.36],[centre+lip,balanceY-.23,.36],.027);
    }
    face(model,"districtBrass",[[centre-.20,balanceY-.23,.38],
      [centre+.20,balanceY-.23,.38],[centre+.10,balanceY-.30,.38],[centre-.10,balanceY-.30,.38]]);
  }
  return model;
}

function receivingHood(door) {
  const model = mesh("yerevan-exchange-yard-hood");
  const half = door.width / 2 + .70, height = door.height;
  const back = height + 1.29, lip = height + .76;
  for (const side of [-1,1]) {
    const x = (half - .28) * side;
    box(model,"exchangeTimber",x,height+.48,.32,.19,1.42,.21);
    strut(model,"exchangeTimber",[x,height+.04,.41],[x,lip-.10,1.49],.12);
    strut(model,"districtWood",[x,back-.12,.24],[x,lip-.12,1.62],.15);
  }
  face(model,"districtCopper",[[-half,back,.18],[-half,lip,1.72],[half,lip,1.72],[half,back,.18]]);
  face(model,"exchangeTimber",[[-half,back-.07,.18],[half,back-.07,.18],[half,lip-.07,1.72],[-half,lip-.07,1.72]]);
  box(model,"districtCopper",0,lip-.055,1.72,half*2,.12,.08);
  for (let x=-half+.48; x<half; x+=.63) {
    strut(model,"districtCopper",[x,back+.012,.18],[x,lip+.012,1.72],.037);
  }

  // The loading doors are parked against the inside face of the yard wall.
  const panel = door.width / 2;
  box(model,"districtIron",0,height+.30,-.44,door.width+2*panel+.15,.13,.13);
  for (const side of [-1,1]) {
    const centre = side * (panel * 1.5 + .05);
    for (let board=0;board<9;board++) {
      box(model,board%4===1?"exchangeOakLight":"exchangeOak",
        centre+panel*((board+.5)/9-.5),height/2,-.35,panel/9-.012,height-.09,.13);
    }
    for (const y of [.56,height-.56]) box(model,"exchangeTimber",centre,y,-.46,panel,.15,.10);
    strut(model,"exchangeOakLight",[centre-side*(panel/2-.09),.63,-.45],
      [centre+side*(panel/2-.09),height-.63,-.45],.12,.10);
    for (const offset of [-.59,.59]) {
      box(model,"districtIron",centre+offset,height-.07,-.48,.09,.50,.06);
      box(model,"districtIron",centre+offset,height+.21,-.47,.24,.12,.12);
    }
  }
  return model;
}

function roofLantern(hall) {
  const model = mesh("yerevan-exchange-roof-lantern");
  const cx = (hall.minX+hall.maxX)/2, cz = (hall.minZ+hall.maxZ)/2;
  const length = hall.maxZ-hall.minZ-.6;
  const sill = hall.height+.99, head = sill+.84;
  for (let i=0;i<=8;i++) {
    box(model,"districtPine",cx,sill,cz+length*(i/8-.5),2.20,.09,.13);
  }
  for (const side of [-1,1]) {
    const x = cx+side*1.10;
    box(model,"districtGlass",x,(sill+head)/2,cz,.07,head-sill,length);
    box(model,"exchangeTimber",x,sill,cz,.16,.12,length+.12);
    for (let i=0;i<=8;i++) {
      box(model,"districtPine",x+side*.05,(sill+head)/2,cz+length*(i/8-.5),.14,head-sill,.09);
    }
    const start = cz-length/2-.22, end = cz+length/2+.22;
    face(model,"districtCopper",[[x+side*.17,head,start],[cx,head+.36,start],
      [cx,head+.36,end],[x+side*.17,head,end]]);
  }
  for (const z of [cz-length/2,cz+length/2]) {
    face(model,"exchangeTimber",[[cx-1.10,sill,z],[cx+1.10,sill,z],[cx+1.10,head,z],
      [cx,head+.36,z],[cx-1.10,head,z]]);
  }
  // Close the wedges between the two pitched roof planes and the end walls.
  // These gables are at the perimeter, above the walkable door heads.
  for (const z of [hall.minZ,hall.maxZ]) {
    for (const side of [-1,1]) {
      const eave = cx + side * (hall.maxX-hall.minX)/2;
      face(model,"districtRose",[[eave,hall.height,z],[eave,hall.height+.08,z],
        [cx+side*1.1,sill-.03,z],[cx,sill-.03,z],[cx,hall.height,z]]);
    }
  }
  return model;
}

function toned(material, gain) {
  const rgb = [1,3,5].map((offset,i) => {
    const channel = parseInt(material.color.slice(offset,offset+2),16);
    return Math.min(255,Math.round(channel*gain[i])).toString(16).padStart(2,"0");
  });
  return {...material,color:"#"+rgb.join("")};
}

function interior(original, hall, sun, materials) {
  const result = {...original,vertices:[...original.vertices],faces:[]};
  const gains = {shade:[.65,.69,.70], edge:[.84,.84,.79], light:[1.14,1.06,.93]};
  function finish(name, exposure) {
    const key = name+"-exchange-"+exposure;
    if (!materials[key]) {
      materials[key] = toned(materials[name],gains[exposure]);
    }
    return key;
  }
  // Project the existing 2.2 m clerestory onto the weighing floor using the scene's sun.
  // Splitting each existing slab keeps its joints and world-space material coordinates.
  const windowHeight = hall.height+.99;
  const litX = (hall.minX+hall.maxX)/2-windowHeight*sun[0]/sun[1];
  const beamStart = hall.minZ+.3-windowHeight*sun[2]/sun[1];
  const beamLength = hall.maxZ-hall.minZ-.6;
  const ribs = Array.from({length:9},(_,i)=>beamStart+beamLength*i/8);
  const breaksX = [litX-1.10,litX-.92,litX+.92,litX+1.10];
  const breaksZ = ribs.flatMap(z=>[z-.08,z+.08]);
  const wall = hall.wallThickness/2;
  const horizontal = new Set(["districtCream","districtStone","districtClay"]);
  const minX=hall.minX+wall, maxX=hall.maxX-wall;
  const minZ=hall.minZ+wall, maxZ=hall.maxZ-wall;
  face(result,"exchangeMortar",[[minX,.014,minZ],[minX,.014,maxZ],[maxX,.014,maxZ],[maxX,.014,minZ]]);
  const cuts = (min,max,values) => [min,...values.filter(x=>x>min && x<max),max];
  for (const f of original.faces) {
    const points = f.indices.map(i=>original.vertices[i]);
    if (horizontal.has(f.material) && points.every(p=>Math.abs(p[1]-.020)<.0001)) {
      const xs=points.map(p=>p[0]), zs=points.map(p=>p[2]);
      const xCuts=cuts(Math.min(...xs),Math.max(...xs),breaksX);
      const zCuts=cuts(Math.min(...zs),Math.max(...zs),breaksZ);
      for(let i=1;i<xCuts.length;i++) for(let j=1;j<zCuts.length;j++) {
        const x0=xCuts[i-1],x1=xCuts[i],z0=zCuts[j-1],z1=zCuts[j];
        const dx=Math.abs((x0+x1)/2-litX),z=(z0+z1)/2;
        const lit=dx<1.10 && z>beamStart && z<beamStart+beamLength && ribs.every(rib=>Math.abs(z-rib)>.08);
        const exposure=lit ? (dx<.92 ? "light" : "edge") : "shade";
        face(result,finish(f.material,exposure),[[x0,.020,z0],[x0,.020,z1],[x1,.020,z1],[x1,.020,z0]]);
      }
      continue;
    }
    const onPlane=(axis,coord)=>points.every(p=>Math.abs(p[axis]-coord)<.055);
    const innerWall = onPlane(0,hall.minX+wall) || onPlane(0,hall.maxX-wall) ||
      onPlane(2,hall.minZ+wall) || onPlane(2,hall.maxZ-wall);
    result.faces.push(innerWall ? {...f,material:finish(f.material,"shade")} : f);
  }
  return result;
}

export function finishExchange(scene, layout) {
  const materials = {...scene.materials,
    exchangePatina:toned(scene.materials.districtCopper,[.50,.65,.68]),
    exchangeTimber:toned(scene.materials.districtWood,[.75,.78,.82]),
    exchangeOak:toned(scene.materials.districtPine,[.69,.70,.73]),
    exchangeOakLight:toned(scene.materials.districtPine,[.82,.81,.81]),
    exchangeMortar:toned(scene.materials.districtRoad,[.57,.58,.59])};
  const market = layout.doors.find(d=>d.id==="exchange-north");
  const yard = layout.doors.find(d=>d.id==="exchange-west");
  const portal = marketPortal(market), hood = receivingHood(yard), lantern = roofLantern(layout.hall);
  const doorwayInstance=(model,door)=>instance(model.id,door.x,0,door.z,Math.atan2(door.normal[0],door.normal[1]));
  const meshes = scene.meshes.map(m => m.id==="yerevan-produce-exchange"
    ? interior(m,layout.hall,scene.lighting.direction,materials) : m);
  return {...scene,materials,meshes:[...meshes,portal,hood,lantern],instances:[
    ...scene.instances,doorwayInstance(portal,market),doorwayInstance(hood,yard),instance(lantern.id,0,0,0)]};
}
