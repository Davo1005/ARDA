import {imprintFaces,imprintSites,imprintDuration} from "./imprint.js";
import {withRegister} from "./register.js";
import {quillBend} from "./quillbend.js";
import {gateReader,streetPress} from "./newsprint.js";
import {broadsheetPosters,clockBroadcast,fitPressEquipment,pressMaterials,radioStudio} from "./hand-press.js";
import {withCityStreetDetail} from "../city-street-details.js";
import layout from "../../maps/melbourne.json" with {type:"json"};
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import {materials} from "./materials.js";
import {glasswingArcade} from "./arcade.js";
import {arcadeFront, galleryShopWing, oppositeStreet} from "./frontages.js";
import {paintedLane, signalBeacon, tramCar} from "./street-art.js";
import {bookExchange, bookExchangeMaterials} from "./book-exchange.js";
import {bookbinderHouse, houseFinishes} from "./bookbinder-house.js";

import {featherLetterpress} from "./feather-letterpress.js";
import {buildColourWorks} from "./colour-works.js";
import {buildInkBench, inkMaterials} from "./ink-bench.js";
import {markInkDeliveryLane} from "./ink-delivery-lane.js";
import {withDestinationBlindWorkshop} from "./destination-workshop.js";

const paving = mesh("melbourne-bluestone-plaza");
const buildings = mesh("melbourne-workshops");
const gallery = mesh("melbourne-press-gallery");
const horizon = mesh("melbourne-distant-roofline");
const block = id => layout.blocks.find(item => item.id === id);

function pavement(material, x, z, width, depth, y) {
  const l=x-width/2, r=x+width/2, n=z-depth/2, f=z+depth/2;
  face(paving,material,[[l,y,n],[l,y,f],[r,y,f],[r,y,n]]);
}

pavement("basalt",0,0,64,64,-.06);
for(const z of [-19,19]) {
  pavement("paver",0,z,55,16,-.038);
  for(let x=-25;x<=25;x+=2.5) pavement("grout",x,z,.035,16,-.032);
  for(let dz=-6;dz<=6;dz+=2) pavement("grout",0,z+dz,55,.035,-.031);
}
pavement("bluestone",15.09,0,3.82,36,-.008);
pavement("basalt",-19.50,0,3.82,57,-.022);
for(const x of [-20.2,-18.8]) {
  pavement("ink",x,0,.17,57,-.012);
  pavement("steel",x,0,.076,57,-.005);
}
strut(paving,"frame",[-19.5,4.97,-29],[-19.5,4.97,29],.03);
for (const z of [-24,-12,0,12,24]) {
  // Contact wire is hung off facade brackets rather than freestanding obstacles.
  strut(paving,"frame",[-29,6.2,z],[-12,6.2,z],.035);
  strut(paving,"steel",[-19.5,6.2,z],[-19.5,4.97,z],.026);
}
pavement("shadedFloor",-9,0,6.05,20.22,.012);
for(const x of [-11.64,-6.36]) pavement("gold",x,0,.071,20.18,.026);
for(const z of [-9.95,9.95]) pavement("border",-9,z,6,.26,.027);

// The visible roof, reveals and window rhythm follow each solid footprint in the server plan.
function shopBuilding(b) {
  const {id,x,z,w,d,h}=b;
  const arcade=id.startsWith("arcade");
  const facade=id==="west-terrace-a" ? "umber" : arcade ? "shell" : "brick";
  if(id==="arcade-east") galleryShopWing(buildings,b);
  else box(buildings,facade,x,h/2,z,w,h,arcade ? d-.84 : d);
  box(buildings,"frame",x,h+.075,z,w+.15,.15,d+.15);
  for(const side of [-1,1]) {
    const end=z+side*d/2;
    if (arcade) arcadeFront(buildings,b,side);
    const bays=arcade ? 0 : Math.max(1,Math.floor(w/1.55));
    for(let bay=0;bay<bays;bay++) {
      const cx=x+(bay+.5)*w/bays-w/2, width=w/bays*.68;
      box(buildings,"ink",cx,2.05,end+side*.04,width,2.9,.08);
      box(buildings,"pane",cx,2.24,end+side*.092,width*.81,2.1,.028);
      box(buildings,"copper",cx,2.55,end+side*.114,width*.86,.075,.035);
      box(buildings,"ecru",cx,3.62,end+side*.074,width+.21,.20,.17);
    }
    if(id==="arcade-east") continue;
    const outside=x+side*w/2, strips=Math.max(2,Math.floor(d/2.8));
    for(let bay=0;bay<strips;bay++) {
      const cz=z-d/2+(bay+.5)*d/strips, windowWidth=d/strips*.72;
      if(arcade && ((id==="arcade-west" && side===1) || (id==="arcade-east" && side===-1))) continue;
      const upper=h-1.23;
      box(buildings,"ink",outside+side*.031,upper,cz,.06,1.43,windowWidth);
      box(buildings,"pane",outside+side*.07,upper,cz,.035,1.18,windowWidth-.19);
      box(buildings,"ecru",outside+side*.085,upper-.71,cz,.13,.10,windowWidth+.17);
    }
  }
}
for(const b of layout.blocks.filter(b=>b.kind==="building")) shopBuilding(b);

// The plinth is solid on both sides. Only the ends lead onto its raised deck.
// Each nosing follows the server incline to within half a riser (6.25 cm).
for(const surface of layout.walkSurfaces.filter(surface=>surface.x===10)) {
  const {x,z,width,depth,startY,endY}=surface;
  const south=z-depth/2,north=z+depth/2,left=x-width/2,right=x+width/2;
  const levelAt=cz=>startY+(endY-startY)*(cz-south)/depth;
  if (north <= -6) {
    const stepDepth=.50;
    for(let n=0;n<depth/stepDepth;n++) {
      const cz=south+(n+.5)*stepDepth, h=levelAt(cz);
      box(gallery,"bluestone",x,h/2,cz,width-.036,h,stepDepth);
      box(gallery,"border",x,h+.004,cz-stepDepth/2+.036,width-.04,.008,.072);
    }
  } else {
    face(gallery,"bluestone",[[left,startY,south],[left,endY,north],[right,endY,north],[right,startY,south]]);
    for(let cz=south+.4;cz<north;cz+=1.2) {
      const height=levelAt(cz)+.008;
      strut(gallery,"steel",[left+.12,height,cz],[right-.12,height,cz],.028);
    }
  }
  for(const side of [-1,1]) {
    const edge=x+side*width/2;
    // Trapezoid ends at ground on the inclines; triangles avoid repeated edge vertices.
    const cheek=[[edge,0,south],[edge,0,north]];
    if(endY>0) cheek.push([edge,endY,north]);
    if(startY>0) cheek.push([edge,startY,south]);
    face(gallery,"brick",cheek);
    strut(gallery,"green",[edge,startY+.07,south],[edge,endY+.07,north],.22,.14);
    strut(gallery,"gold",[edge,startY+1.0,south],[edge,endY+1.0,north],.10,.10);
    strut(gallery,"green",[edge,startY+.53,south],[edge,endY+.53,north],.065);
    for(let cz=south;cz<north;cz+=1.5) {
      const h=levelAt(cz);box(gallery,"green",edge,h+.51,cz,.11,1.02,.11);
    }
  }
}
for(const side of [-1,1]) box(gallery,"green",10+side*2.15,.51,18,.11,1.02,.11);

// Angular clerestories, distant booking halls and a staggered skyline frame the freestanding dial.
for (let i=0;i<32;i++) {
  const side=Math.floor(i/8), offset=(i%8-3.5)*9.25, setback=33+(i%3)*2.6;
  const x=side<2 ? offset : (side===2 ? -setback : setback);
  const z=side>=2 ? offset : (side===0 ? -setback : setback+10);
  const height=5+(i*7%12), width=5+(i*3%4);
  if(side===1 && x>=-15 && x<0) continue; // Leave sky behind the press roof monitors.
  const cx=side>=2 ? x-Math.sign(x)*(width/2+.028) : x;
  const cz=side<2 ? z-Math.sign(z)*2.628 : z;
  box(horizon,i%3===0?"far":"skyline",x,height/2,z,width,height,5.2);
  box(horizon,"skyline",x,height+.38,z,width*.64,.76,3.8);
  for(let level=2.4;level<height-1;level+=2.55) {
    box(horizon,"frame",cx,level,cz,side<2?width*.78:.1,.55,side<2?.10:3.9);
  }
}
const meshes=[paving,buildings,glasswingArcade(),oppositeStreet(),bookbinderHouse(layout),bookExchange(layout),gallery,paintedLane(),featherLetterpress(layout),
  buildColourWorks(layout),buildInkBench(),tramCar(block("south-tram")),signalBeacon(block("signal-house")),
  clockBroadcast(block("signal-house")),broadsheetPosters(),radioStudio(),horizon,quillBend()];

const cityWithoutStreetDetail = {
  explorePlace:{name:"Feather Press",x:20.9,z:20.05,yaw:Math.atan2(19.45-20.9,12-20.05)},
  surfaceAtlas:{url:new URL("./finishes.png",import.meta.url).href},
  fitPressEquipment, gateReader, streetPress,
  viewFaces:imprintFaces, imprintSites, imprintDuration,
  materials:{...materials,...pressMaterials,...houseFinishes,...bookExchangeMaterials,...inkMaterials}, meshes, instances: meshes.map(part=>instance(part.id,0,0,0)),
  lighting:{direction:[-.48,.80,.36],color:"#ffe8c9",ambient:"#c8d8e3"}
};

const city = withCityStreetDetail(markInkDeliveryLane(cityWithoutStreetDetail), "melbourne");
export const worldScene = withRegister(withDestinationBlindWorkshop(city,layout));
export const destinationBlindScene = worldScene.destinationBlindScene;
