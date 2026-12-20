import arena from "../../maps/yerevan.json" with {type:"json"};
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

import {stampGlazes,stampWall} from "./larkstamp.js";
import {addKarasYard} from "./karas-yard.js";

const block = id => arena.blocks.find(item => item.id === id);
const frontWall = block("residential-west-wall-front");
const backWall = block("residential-west-wall-back");

// The archived studio model includes a single unbroken west-wall box.
// Identify its eight corners in the centimetre-quantized source so the live
// collision layout can supply the doorway even after a fresh art export.
export function studioWestWallCorners(points) {
  const x0 = frontWall.x-frontWall.w/2, x1 = frontWall.x+frontWall.w/2;
  const z0 = frontWall.z-frontWall.d/2, z1 = backWall.z+backWall.d/2;
  const near = (cm,metres) => Math.abs(cm-100*metres)<.75;
  const corners = new Set();
  points.forEach(([x,y,z], i) => {
    if ((near(x,x0) || near(x,x1)) && (near(y,0) || near(y,frontWall.h)) &&
        (near(z,z0) || near(z,z1))) corners.add(i);
  });
  return corners;
}

function wheelThrownPot(model, x, y, z, profile) {
  const sides = 14;
  const rings = profile.map(([height,radius]) => Array.from({length:sides}, (_,i) => {
    const angle = 2*Math.PI*i/sides;
    return [x+radius*Math.cos(angle), y+height, z+radius*Math.sin(angle)];
  }));
  for (let band=1; band<rings.length; band++) {
    for (let i=0; i<sides; i++) {
      const next = (i+1)%sides;
      face(model, profile[band][2], [rings[band-1][i],rings[band][i],rings[band][next],rings[band-1][next]]);
    }
  }
  face(model,profile.at(-1)[2],[...rings.at(-1)].reverse());
}

function workshopDisplay(model, shop, centerZ) {
  const put = (material,x,y,z,w,h,d) => box(model,material,x,y,z,w,h,d);
  const front=shop.x+shop.w/2, bottom=.97, top=2.48, span=3.16;
  const start=shop.z-shop.d/2, end=shop.z+shop.d/2;
  const near=centerZ-span/2, far=centerZ+span/2;
  const wood="houseStudio-walnut", chalk="houseStudio-lime", shadow="houseStudio-shadow";
  const clay="houseStudio-terracotta", glaze="houseStudio-glaze", ink="houseStudio-indigo";

  // The brickwork wraps around an actual recess, with the unbroken collider behind its sill.
  for (const [a,b] of [[start,near],[far,end]]) {
    if(shop.id==="potters-lane-workshop-north" && a===start)
      stampWall(model,{...shop,z:(a+b)/2,d:b-a},true);
    else put("districtRose",shop.x,shop.h/2,(a+b)/2,shop.w,shop.h,b-a);
  }
  put("districtRose",shop.x,bottom/2,centerZ,shop.w,bottom,span);
  put("districtRose",shop.x,(top+shop.h)/2,centerZ,shop.w,shop.h-top,span);
  put(chalk,front-.36,(top+bottom)/2,centerZ,.045,top-bottom,span);
  put(wood,front-.04,bottom-.017,centerZ,.77,.13,span+.19);
  put(wood,front-.035,top+.045,centerZ,.58,.12,span+.24);
  for (const z of [near,far]) {
    put(wood,front-.16,(top+bottom)/2,z,.43,top-bottom,.095);
    strut(model,wood,[front-.09,.60,z],[front+.29,bottom-.08,z],.075);
  }
  const shelfY=bottom+.048, x=front+.042;
  const jugZ=centerZ-.90;
  wheelThrownPot(model,x,shelfY,jugZ,[[0,.14],[.08,.19,clay],[.28,.295,clay],
    [.43,.30,clay],[.47,.287,chalk],[.53,.26,clay],[.66,.14,clay],[.78,.112,clay],
    [.815,.145,glaze],[.845,.146,glaze],[.845,.112,glaze],[.76,.10,shadow]]);
  const loop=[[.74,.108],[.78,.27],[.71,.386],[.56,.413],[.40,.33],[.35,.27]];
  for (let i=1; i<loop.length; i++) {
    const p=loop[i-1],q=loop[i];
    strut(model,clay,[x+.02,shelfY+p[0],jugZ+p[1]],[x+.02,shelfY+q[0],jugZ+q[1]],.072,.079);
  }
  wheelThrownPot(model,x+.01,shelfY,centerZ+.03,[[0,.13],[.055,.14,ink],[.11,.20,chalk],
    [.20,.30,chalk],[.237,.322,ink],[.263,.337,chalk],[.28,.341,glaze],[.28,.312,glaze],
    [.18,.235,chalk],[.094,.12,ink]]);
  wheelThrownPot(model,x,shelfY,centerZ+.94,[[0,.16],[.07,.176,clay],[.24,.241,glaze],
    [.43,.258,glaze],[.47,.246,chalk],[.51,.23,glaze],[.60,.119,glaze],[.67,.117,clay],
    [.70,.14,clay],[.725,.143,glaze],[.725,.114,glaze],[.65,.102,shadow]]);
}

// The dining room opens west into a stone-paved service lane behind the pottery shop.
export function addPottersLane(scene) {
  const lane = mesh("yerevan-potters-lane");
  const put = (finish, x, y, z, width, height, depth) => box(lane, finish, x, y, z, width, height, depth);
  const door = arena.doors.find(item => item.id === "residential-potters-door");
  const wicket = arena.doors.find(item => item.id === "residential-market-wicket");
  const plaster = "houseStudio-lime", wood = "houseStudio-walnut", leaf = "houseStudio-teal";
  const stone = "districtShale", trim = "districtPale", iron = "districtIron";

  // The original studio mesh supplies the other three walls. These segments
  // replace its uninterrupted west wall and follow the two server colliders.
  for (const wall of [frontWall,backWall]) {
    put(plaster, wall.x, wall.h/2, wall.z, wall.w, wall.h, wall.d);
  }
  put(plaster, door.x, (frontWall.h+door.height)/2, door.z, frontWall.w, frontWall.h-door.height, door.width);
  for (const sign of [-1,1]) {
    put(trim, door.x, door.height/2, door.z+sign*door.width/2, frontWall.w+.16, door.height, .14);
  }
  put(trim, door.x, door.height+.12, door.z, frontWall.w+.22, .24, door.width+.44);
  put(stone, door.x, .018, door.z, frontWall.w+.32, .038, door.width);
  const hingeZ = door.z-door.width/2+.08, leafX = door.x+.74;
  put(leaf, leafX, 1.16, hingeZ, 1.04, 2.28, .079);
  for (const y of [.29,1.93]) put(wood, leafX, y, hingeZ+.05, .99, .075, .065);
  put(iron, leafX+.32, .97, hingeZ+.10, .13, .04, .055);

  // Old draft maps have one wall per frontage. On the open yard plan the shelf
  // remains in the northern wall segment, so its recess and the gate stay independent.
  const shops = [block("potters-lane-workshop-south"),block("potters-lane-workshop-north")].filter(Boolean);
  const ends = [block("potters-lane-end-west"),block("potters-lane-end-east")].filter(Boolean);
  if (!shops.length) shops.push(block("potters-lane-workshop"));
  if (!ends.length) ends.push(block("potters-lane-end"));
  const shop = shops[0], end = ends[0];
  for (const wall of [...shops,...ends]) {
    if (shops.includes(wall) && Math.abs(door.z-wall.z) < wall.d/2) workshopDisplay(lane,wall,door.z);
    else if(wall.id==="potters-lane-end-east")stampWall(lane,wall,false);
    else put("districtRose",wall.x,wall.h/2,wall.z,wall.w,wall.h,wall.d);
    // On split walls the courses return flush into the jambs. The old continuous
    // frontages retain their original overhangs on both axes.
    const splitShop = shops.length>1 && shops.includes(wall);
    const splitEnd = ends.length>1 && ends.includes(wall);
    put(stone,wall.x,.16,wall.z,wall.w+(splitEnd?0:.025),.32,wall.d+(splitShop?0:.025));
    put(trim,wall.x,wall.h+.055,wall.z,wall.w+(splitEnd?0:.1),.11,wall.d+(splitShop?0:.1));
  }
  // Recessed-looking wooden shutters and iron straps mark the workshop elevation.
  const facadeX = shop.x+shop.w/2;
  for (const z of [44.5,51.3]) {
    put(wood,facadeX+.04,1.8,z,.085,1.32,1.44);
    for (const offset of [-.32,.32]) {
      put(leaf,facadeX+.095,1.79,z+offset,.048,1.15,.58);
      for (const y of [1.43,2.10]) put(iron,facadeX+.126,y,z+offset,.023,.045,.49);
    }
    put(trim,facadeX+.10,1.12,z,.21,.11,1.66);
  }

  // Stone flags run between the two thresholds. Staggered joints lead around
  // the workshop corner; the district's market paving resumes at the wicket.
  const left = shop.x+shop.w/2, right = door.x-frontWall.w/2;
  const near = wicket.z-.22, far = end.z-end.d/2;
  put(stone,(left+right)/2,-.05,(near+far)/2,right-left,.10,far-near);
  const flags = ["districtStone","districtClay","districtRibbon","districtStone"];
  for (let row=0,z=near; z<far; row++,z+=1.16) {
    const high = Math.min(z+1.16,far);
    for (let col=0,x=left-(row%2)*.87; x<right; col++,x+=1.74) {
      const lo=Math.max(x,left)+.015, hi=Math.min(x+1.74,right)-.015;
      if (hi>lo) put(flags[(row+col*3)%4],(lo+hi)/2,.005,(z+high)/2,hi-lo,.01,high-z-.025);
    }
  }
  for (const sign of [-1,1]) {
    const x = wicket.x+sign*(wicket.width/2+.11);
    put("districtRusset",x,1.31,wicket.z,.26,2.62,.59);
    put(trim,x,2.64,wicket.z,.35,.12,.66);
    strut(lane,wood,[x,2.36,wicket.z+.02],[x-sign*.22,2.66,wicket.z+.02],.073);
  }
  put(wood,wicket.x,wicket.height+.08,wicket.z,wicket.width+.53,.16,.34);
  const street = {...scene, materials:{...scene.materials,...stampGlazes}, meshes:[...scene.meshes,lane], instances:[...scene.instances,instance(lane.id,0,0,0)]};
  return addKarasYard(street,arena);
}
