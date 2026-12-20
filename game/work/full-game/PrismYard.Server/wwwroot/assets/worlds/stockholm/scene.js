import {printer} from "./printer.js";
import {islandTurn} from "./island-turn.js";
import {markChannel,icewireMaterials} from "./icewire.js";
import {ferryBoom,boomMaterials} from "./boom.js";
import {lockMeshes} from "./waiting-ferry.js";
import {fitNursery,fitReceiver,signalMaterials} from "./ferry-signal.js";
import {withSeedwake} from "./seedwake.js";
import {nurseryLoad} from "./nursery-load.js";
import {addChartPrintRoom} from "./chart-print-room.js";
import {withCityStreetDetail} from "../city-street-details.js";
import layout from "../../maps/stockholm.json" with {type: "json"};
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import {exchangeMaterials, marketArchitecture} from "./exchange-architecture.js";
import {drawWaterfrontTerrain, waterfrontInstance, waterfrontMaterials, waterfrontMesh} from "./waterfront.js";
import {chartMaterials, makeChartPavilion} from "./chart-pavilion.js";
import {quayMarks,quayMarkMaterials} from "./quay-marks.js";
import {ferryMaterials, ferryOffice} from "./ferry-office.js";
import {makePilotHouse} from "./pilot-house.js";

const colors = {
  granite: "#958e87", graniteLight: "#c9bdb0", setts: "#b2a89b", cobble: "#827f7d",
  ochre: "#d89b55", rose: "#c87b68", butter: "#e2c48a", limewash: "#eddbc0",
  brick: "#965447", moss: "#507b72", copper: "#669a86", roof: "#684f49",
  iron: "#384e54", glass: "#62808a", glint: "#c5d9d4", sea: "#4b7883",
  wake: "#88abb0", timber: "#794d36", honey: "#bb8e59", linen: "#e5d6b7",
  berry: "#aa524b", spruce: "#425e54", brass: "#d7af61"
};
const materials = Object.fromEntries(Object.entries(colors).map(([name,color]) => [name,{color}]));
Object.assign(materials,icewireMaterials,boomMaterials,signalMaterials,exchangeMaterials,waterfrontMaterials,chartMaterials,quayMarkMaterials,ferryMaterials);
// Blue-grey cut stone is laid in long courses on the raised route. The quay
// retains its small warm setts, so the two levels read even beyond the railing.
for (const [name,color] of Object.entries({
  bridgeJoint:"#465457", bridgeSlate:"#647982", bridgeSlateCool:"#687e87", bridgeSlateDark:"#60757c"
})) materials[name]={color,surface:{kind:"limestone",metres:1.7,strength:.20}};
const finishes = [
  [["setts","cobble"],"limestone",0,1.9,.84],
  [["granite","graniteLight","brick"],"limestone",1,2.8,.75],
  [["timber","honey"],"limestone",2,1.9,.72],
  [["sea"],"wet-tile",3,3.8,.67],
  [["copper","moss","brass","iron"],"brushed-metal",null,.85,.30],
  [["glass"],"glass",null,1.2,.45],
  [["ochre","butter","rose","limewash"],"limestone",null,.78,.16]
];
for (const [names,kind,cell,metres,strength] of finishes) {
  for (const name of names) materials[name].surface={kind,cell,metres,strength};
}
const streets = mesh("stockholm-granite-quays");
const water = mesh("stockholm-canal-and-lock");
const bridges = mesh("stockholm-arched-bridge-and-terrace");
const houses = mesh("stockholm-painted-gables");
const market = mesh("stockholm-fish-exchange");
const clock = mesh("stockholm-copper-tide-clock");

function paving(model, material, x0, x1, z0, z1, y) {
  face(model,material,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}

function heightOn(surface, x, z) {
  const alongX = surface.axis === "x";
  const span = alongX ? surface.width : surface.depth;
  const offset = alongX ? x - surface.x : z - surface.z;
  return surface.startY + (surface.endY - surface.startY) * (.5 + offset / span);
}

function deckHeight(x,z) {
  const surface = layout.walkSurfaces.find(s =>
    Math.abs(x-s.x) <= s.width/2+.14 && Math.abs(z-s.z) <= s.depth/2+.14);
  return surface ? heightOn(surface,x,z) : 0;
}

for (const [left,right] of [[-35,-4.5],[4.5,35]]) {
  paving(streets,"setts",left,right,-34,34,-.018);
  const bank = left < 0 ? right : left;
  const sign = left < 0 ? -1 : 1;
  for (let z=-32; z<32; z+=2) {
    box(streets,z%6===0 ? "graniteLight" : "granite",bank+sign*.12,-.64,z+1,.24,1.3,1.96);
  }
  // A cut-stone margin follows the contour of each quay.
  for (let z=-32; z<32; z+=3.2) {
    paving(streets,"graniteLight",Math.min(bank,bank+sign*.85),Math.max(bank,bank+sign*.85),z,z+3.12,.022);
  }
}
paving(water,"sea",-4.5,4.5,-110,110,-.79);
for (let i=0; i<130; i++) {
  const x=3.9*Math.sin(i*4.41), z=-42+i*.66, length=.25+.7*Math.abs(Math.cos(i*2.6));
  face(water,"wake",[[x-length,-.78,z],[x-.14,-.78,z+.065],[x+length,-.78,z+.02]]);
}
// A clinker-built delivery skiff is tied below the west quay, entirely inside the water block.
const keelX=-3.05, keelZ=-5.3;
const hullSections=[[-2.45,.045,-.30],[-1.55,.61,-.49],[-.45,.82,-.53],[.75,.76,-.53],[1.75,.49,-.43],[2.35,.04,-.24]];
for (let i=1;i<hullSections.length;i++) {
  const [za,wa,ya]=hullSections[i-1], [zb,wb,yb]=hullSections[i];
  for (const side of [-1,1]) {
    const rimA=[keelX+side*wa,ya,keelZ+za], rimB=[keelX+side*wb,yb,keelZ+zb];
    const chineA=[keelX+side*wa*.70,-.76,keelZ+za], chineB=[keelX+side*wb*.70,-.76,keelZ+zb];
    face(water,"berry",[rimA,rimB,chineB,chineA]);
    strut(water,"linen",rimA,rimB,.059);
  }
  face(water,"timber",[[keelX-wa*.73,-.70,keelZ+za],[keelX-wb*.73,-.70,keelZ+zb],
    [keelX+wb*.73,-.70,keelZ+zb],[keelX+wa*.73,-.70,keelZ+za]]);
}
for(const [z,width] of [[-1.05,1.26],[.25,1.41],[1.10,1.15]]) box(water,"honey",keelX,-.50,keelZ+z,width,.085,.24);
strut(water,"timber",[keelX+.51,-.37,keelZ-1.7],[keelX-.42,-.32,keelZ+1.66],.065);
strut(water,"brass",[keelX,-.27,keelZ+2.35],[-4.48,.09,keelZ+3.42],.032);
for (let x=-4.5; x<4.5; x+=.75) {
  box(water,"timber",x+.375,-.1,-22.25,.72,.2,4.5);
}
for (const z of [-24.55,-19.95]) {
  strut(water,"iron",[-4.5,.68,z],[4.5,.68,z],.075);
  for (const x of [-4.3,-2,0,2,4.3]) box(water,"iron",x,.33,z,.08,.7,.08);
}

// The painted boundary must never supply a floor height or footstep material.
const channelMarks=mesh("icewire-channel");
channelMarks.decoration=true;
markChannel(channelMarks,layout.blocks.find(block=>block.id==="central-canal"));

function layBridgePaving(surface) {
  const alongX=surface.axis==="x";
  const length=alongX ? surface.width : surface.depth;
  const breadth=alongX ? surface.depth : surface.width;
  const edge=.25;
  const point=(u,v)=>{
    const x=surface.x-surface.width/2+(alongX?u:v), z=surface.z-surface.depth/2+(alongX?v:u);
    return [x,heightOn(surface,x,z)+.012,z];
  };
  const slab=(material,u0,u1,v0,v1)=>{
    const corners=[point(u0,v0),point(u0,v1),point(u1,v1),point(u1,v0)];
    face(bridges,material,alongX?corners:corners.reverse());
  };
  const courses=Math.round((breadth-2*edge)/.77);
  const width=(breadth-2*edge)/courses;
  const tones=["bridgeSlate","bridgeSlateCool","bridgeSlate","bridgeSlateDark"];
  for(let row=0;row<courses;row++){
    const v=edge+row*width;
    for(let i=0,u=row%2 ? -1.1 : 0;u<length;i++,u+=2.20){
      const start=Math.max(0,u)+.012, end=Math.min(length,u+2.20)-.012;
      if(end>start)slab(tones[(row+i)%tones.length],start,end,v+.013,v+width-.013);
    }
  }
  const terrace=layout.walkSurfaces.find(s=>s.id==="copper-terrace");
  const opening=surface.id==="bridge-gallery" && terrace
    ? (terrace.x-terrace.width/2)-(surface.x-surface.width/2) : length;
  for(const v of [0,breadth-edge]) {
    for(let u=0;u<length;u+=1.84) {
      // The north coping stops where the upper bridge opens onto the terrace.
      const end=Math.min(u+1.84,length);
      const flangeEnd=v>0 ? Math.min(end,opening) : end;
      if(flangeEnd>u+.02) slab("dressedStone",u+.01,flangeEnd-.01,v,v+edge);
      if(end>flangeEnd) slab("bridgeSlate",Math.max(u,flangeEnd),end,v,v+edge);
    }
  }
}

for (const surface of layout.walkSurfaces.filter(s=>!s.id.startsWith("pilot-"))) {
  const l=surface.x-surface.width/2, r=l+surface.width;
  const n=surface.z-surface.depth/2, f=n+surface.depth;
  const corners=[[l,n],[l,f],[r,f],[r,n]].map(([x,z])=>[x,heightOn(surface,x,z),z]);
  face(bridges,"bridgeJoint",corners);
  layBridgePaving(surface);
  for (let i=0; i<4; i++) {
    const a=corners[i], b=corners[(i+1)%4];
    face(bridges,"granite",[a,b,[b[0],b[1]-.27,b[2]],[a[0],a[1]-.27,a[2]]]);
  }
  if (surface.id!=="bridge-gallery") {
    // Embankment stone continues down to grade on the two exterior flanks.
    for (const i of surface.axis==="x" ? [1,3] : [0,2]) {
      const a=corners[i], b=corners[(i+1)%4];
      face(bridges,"granite",[a,b,[b[0],-.12,b[2]],[a[0],-.12,a[2]]]);
    }
  }
}
for(const [left,right] of [[-6,-4.52],[4.52,11]]) {
  box(bridges,"granite",(left+right)/2,1.33,8,right-left,3.18,5.96);
}
for (const b of layout.blocks.filter(b=>b.kind==="rail")) {
  const alongX=b.w>b.d, length=alongX ? b.w : b.d;
  const bays=Math.ceil(length/2.6);
  const point=(i,dy)=>{
    const offset=(i/bays-.5)*length;
    const x=b.x+(alongX ? offset : 0), z=b.z+(alongX ? 0 : offset);
    return [x,deckHeight(x,z)+dy,z];
  };
  for (let i=0;i<bays;i++) {
    strut(bridges,"iron",point(i,.84),point(i+1,.84),.09);
    strut(bridges,"moss",point(i,.39),point(i+1,.39),.055);
    strut(bridges,"iron",point(i,0),point(i,.9),.115);
  }
  strut(bridges,"iron",point(bays,0),point(bays,.9),.115);
}
// Radial granite voussoirs frame the water opening on both faces of the bridge.
for (const z of [5.02,10.98]) {
  const arch=(i,r)=>[r*Math.cos(i*Math.PI/14),-.82+r*.77*Math.sin(i*Math.PI/14),z];
  for(let i=0;i<14;i++) {
    const a=arch(i,4.56), b=arch(i+1,4.56);
    face(bridges,i%3===0?"graniteLight":"granite",[arch(i,4.12),arch(i+1,4.12),b,a]);
    face(bridges,"granite",[a,b,[b[0],2.94,z],[a[0],2.94,z]]);
    const inner=arch(i,4.12), next=arch(i+1,4.12);
    if(z<8) face(bridges,"cobble",[inner,next,[next[0],next[1],10.98],[inner[0],inner[1],10.98]]);
  }
}
function gabledRoof(model,x,z,w,d,h,rise,roof,plaster) {
  const l=x-w/2, r=x+w/2, n=z-d/2, f=z+d/2;
  for(const end of [n,f]) face(model,plaster,[[l,h,end],[r,h,end],[x,h+rise,end]]);
  face(model,roof,[[l,h,n],[l,h,f],[x,h+rise,f],[x,h+rise,n]]);
  face(model,roof,[[x,h+rise,n],[x,h+rise,f],[r,h,f],[r,h,n]]);
}
function townhouse(b,i) {
  const {x,z,w,d,h}=b, plaster=["ochre","butter","rose","brick"][i%4];
  box(houses,plaster,x,h/2,z,w,h,d);
  box(houses,"granite",x,.31,z,w+.04,.62,d+.04);
  box(houses,"limewash",x,h-.14,z,w+.17,.22,d+.17);
  gabledRoof(houses,x,z,w+.22,d+.22,h,1.8+i%3*.4,i%3===0?"moss":"roof",plaster);
  box(houses,"brick",x-w*.21,h+1.9,z+d*.24,.55,1.6,.64);
  // Tall sash openings face the intersecting streets as well as the canal.
  for (const sign of [-1,1]) {
    const wall=z+sign*(d/2+.026);
    for (const px of [x-w*.255,x+w*.255]) {
      for (let y=1.65;y<h-.65;y+=2.14) {
        for(const [mat,dy,w,hh,offset] of [["limewash",0,.98,1.44,0],["glass",0,.74,1.17,.025],["limewash",.12,.74,.054,.035]]) {
          const plane=wall+sign*offset, bottom=y+dy-hh/2, top=bottom+hh;
          face(houses,mat,[[px-w/2,bottom,plane],[px+w/2,bottom,plane],[px+w/2,top,plane],[px-w/2,top,plane]]);
        }
      }
    }
    const atticZ=wall+sign*.12;
    face(houses,"iron",[[x-.38,h+.18,atticZ],[x+.38,h+.18,atticZ],[x+.28,h+.67,atticZ],[x,h+.90,atticZ],[x-.28,h+.67,atticZ]]);
  }
  for(const side of [-1,1]) {
    const front=x+side*(w/2+.025);
    const count=Math.max(2,Math.floor(d/1.98));
    for(let col=0;col<count;col++) for(let y=1.55;y<h-.7;y+=2.13) {
      const p=z+d*((col+.5)/count-.5);
      face(houses,"limewash",[[front,y-.71,p-.48],[front,y-.71,p+.48],[front,y+.71,p+.48],[front,y+.71,p-.48]]);
      const pane=front+side*.014;
      face(houses,"glass",[[pane,y-.53,p-.32],[pane,y-.53,p+.32],[pane,y+.55,p+.32],[pane,y+.55,p-.32]]);
      face(houses,"glint",[[pane+side*.008,y+.11,p-.32],[pane+side*.008,y+.17,p-.32],[pane+side*.008,y+.17,p+.32],[pane+side*.008,y+.11,p+.32]]);
    }
  }
}
layout.blocks.filter(b=>b.kind==="gable" || b.id==="ochre-gable").forEach((b,i)=>{
  if(b.id!=="ochre-gable") townhouse(b,i);
});
// The opposite banks continue beyond the play boundary as a roofline.
for(let i=0;i<12;i++) {
  const side=i%2 ? -1 : 1, z=i<6 ? -38 : 39;
  townhouse({x:side*(8+Math.floor((i%6)/2)*8),z,w:6.4,d:7,h:5.3+(i*7%5)},i);
}

for(const b of layout.blocks.filter(b=>b.kind==="hall")) {
  box(market,"brick",b.x,b.h/2,b.z,b.w,b.h,b.d);
  box(market,"granite",b.x,.35,b.z,b.w+.04,.7,b.d+.04);
}
for(const z of [-12,-8,-4,-.45]) {
  strut(market,"honey",[-26.15,4.48,z],[-16.35,4.48,z],.12);
  for(const x of [-26.15,-16.35]) strut(market,"honey",[x,4.46,z],[-21.25,6.27,z],.12);
  strut(market,"iron",[-21.25,4.48,z],[-21.25,3.99,z],.038);
  box(market,"brass",-21.25,3.94,z,.32,.29,.32);
  box(market,"linen",-21.25,3.82,z,.22,.16,.22);
}
paving(market,"honey",-26.26,-16.24,-13.75,-.24,.018);
// The quay entrance has a hanging herring; red-and-linen cloth marks the other exit.
strut(market,"iron",[-16.04,3.68,-9.67],[-14.63,3.68,-9.67],.08);
for (const x of [-15.65,-15.0]) strut(market,"brass",[x,3.68,-9.67],[x,3.34,-9.67],.035);
face(market,"moss",[[-15.96,3.18,-9.67],[-15.50,3.45,-9.67],[-15.00,3.38,-9.67],[-14.73,3.17,-9.67],[-15.00,2.99,-9.67],[-15.54,2.97,-9.67]]);
face(market,"brass",[[-15.83,3.18,-9.67],[-16.13,3.44,-9.67],[-16.13,2.94,-9.67]]);
for (let i=0;i<8;i++) {
  const x=-22.65+i*.48;
  face(market,i%2?"linen":"berry",[[x,3.04,1.36],[x+.48,3.04,1.36],[x+.48,3.69,.21],[x,3.69,.21]]);
  face(market,i%2?"linen":"berry",[[x,3.04,1.36],[x+.48,3.04,1.36],[x+.24,2.85,1.36]]);
}
const counter=layout.blocks.find(b=>b.kind==="counter");
box(market,"timber",counter.x,.5,counter.z,counter.w,1,counter.d);
box(market,"graniteLight",counter.x,1.025,counter.z,counter.w+.12,.11,counter.d+.08);
for(const z of [-9.90,-6.10]) {
  const x=counter.x-.04;
  for(let row=0;row<2;row++) {
    box(market,"timber",x,1.23+row*.30,z,.70,.29,.54);
    box(market,"honey",x+.37,1.23+row*.30,z,.045,.054,.54);
  }
}
for (const z of [-10.4,-7.8,-5.25]) {
  // High arched panes light the working wall above the fish counter.
  const x=-26.255, w=.87, y=2.28;
  const outline=[[x,y,z-w],[x,y,z+w],[x,3.45,z+w]];
  for(let i=1;i<=8;i++) outline.push([x,3.45+.66*Math.sin(i*Math.PI/8),z+w*Math.cos(i*Math.PI/8)]);
  face(market,"glass",outline);
  strut(market,"honey",[x+.035,y,z],[x+.035,4.04,z],.064);
  strut(market,"honey",[x+.035,3.23,z-w],[x+.035,3.23,z+w],.065);
}
const tower=layout.blocks.find(b=>b.kind==="tower");
box(clock,"ochre",tower.x,4,tower.z,tower.w,8,tower.d);
for(const [y,w,h,mat] of [[7.85,4.45,.28,"limewash"],[8.5,3.45,1.1,"brick"],[9.22,4,.3,"copper"]]) {
  box(clock,mat,tower.x,y,tower.z,w,h,w);
}
// The silhouette narrows through a polygonal copper lantern into a needle.
const rings=[[9.35,2.6],[10.55,1.45],[10.86,1.36],[11.28,.76],[12.6,.76],[13.25,1.04],[14.25,.18],[15.65,.02]];
const point=(i,y,r)=>[tower.x+r*Math.cos(i*Math.PI/4),y,tower.z+r*Math.sin(i*Math.PI/4)];
for(let k=1;k<rings.length;k++) for(let i=0;i<8;i++) {
  const [y0,r0]=rings[k-1], [y1,r1]=rings[k];
  face(clock,k===4?"iron":i%3?"copper":"moss",[point(i,y0,r0),point(i+1,y0,r0),point(i+1,y1,r1),point(i,y1,r1)]);
}
const dialZ=tower.z-tower.d/2-.025;
const dial=Array.from({length:16},(_,i)=>[tower.x+.78*Math.cos(i*Math.PI/8),6.78+.78*Math.sin(i*Math.PI/8),dialZ]);
face(clock,"linen",dial);
strut(clock,"iron",[tower.x,6.78,dialZ-.04],[tower.x-.38,7.04,dialZ-.04],.072);
strut(clock,"iron",[tower.x,6.78,dialZ-.04],[tower.x+.16,7.36,dialZ-.04],.055);

const marketLayout={...layout,doors:layout.doors.filter(d=>d.id==="quay-door" || d.id==="stone-lane-door")};
const meshes=[streets,water,channelMarks,bridges,houses,market,clock,...lockMeshes,marketArchitecture(marketLayout),makePilotHouse(layout),makeChartPavilion(layout),quayMarks,ferryOffice(layout),ferryBoom(),...islandTurn(),...printer()];
const cityWithoutStreetDetail ={
  fitNursery,fitReceiver,
  viewFaces:nurseryLoad,
  explorePlace:{name:"Chartmaker’s Pavilion", x:-10, z:-17, yaw:Math.atan2(3.15,9.4)},
  drawBackground:drawWaterfrontTerrain,
  materials, meshes:[...meshes,waterfrontMesh], instances:[...meshes.map(m=>instance(m.id,0,0,0)),waterfrontInstance],
  surfaceAtlas:{url:new URL("./canal-surfaces.svg",import.meta.url).href},
  lighting:{direction:[-.52,.77,-.36],color:"#ffedce",ambient:"#dce7ee"}
};

export const worldScene = withCityStreetDetail(addChartPrintRoom(withSeedwake(cityWithoutStreetDetail),layout), "stockholm");
