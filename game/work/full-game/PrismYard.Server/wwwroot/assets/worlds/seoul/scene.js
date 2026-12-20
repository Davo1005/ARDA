import {kilnmark} from "./kilnmark.js";
import {seedVault,vaultEdge} from "./slipcase.js";
import {kilnPost,paperShuttle} from "./shuttle.js";
import {withSeedTrays} from "./seed-trays.js";
import {withCityStreetDetail} from "../city-street-details.js";
import {buildGlazeStudio, glazeMaterials, glazeVisit, glazeLighting} from "./glaze-studio.js";
import {buildPineHanok} from "./pine-hanok.js";
import layout from "../../maps/seoul.json" with {type:"json"};
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import {materials} from "./materials.js";
import {buildPaperCourt, courtMaterials} from "./paper-court.js";
import {buildRidgeQuarter, ridgeMaterials} from "./ridge-quarter.js";
import {eastScreens, finishPassage, gateColumn, passageMaterials} from "./hall-joinery.js";

const parts = [];
function section(id) {
  const result = mesh("seoul-" + id);
  parts.push(result);
  return result;
}
const market = section("market-lane");
const hall = section("paper-hall");
const gate = section("gate-court");
const terrace = section("upper-street");
const horizon = section("mountain-skyline");

// A lifted corner, concave tile courses and a short ridge distinguish each hipped roof.
function roof(model, x, y, z, width, depth, rise) {
  const halfW = width / 2, halfD = depth / 2;
  const ridgeHalf = Math.max(.25, halfW - halfD * .68);
  function row(side, u, v) {
    const eave = Math.abs(u) ** 4 * rise * .25;
    return [x + u * (halfW * (1-v) + ridgeHalf*v),
      y + eave*(1-v) + rise*(.35*v + .65*v*v), z + side*halfD*(1-v)];
  }
  for (const side of [-1,1]) {
    for (let i=0;i<8;i++) {
      const u = i/4-1, next = u+.25;
      for (const v of [0,.5]) {
        const points = [row(side,u,v),row(side,next,v),row(side,next,v+.5),row(side,u,v+.5)];
        face(model, i%3===0?"shadedTile":"tile",side===1?points:points.reverse());
      }
      const a = row(side,u,0), b = row(side,next,0);
      strut(model,"ridge",a,b,.12,.18);
    }
  }
  for (const u of [-1,1]) {
    if(model===hall || model===gate) {
      const lower=[row(-1,u,0),row(1,u,0),row(1,u,.5),row(-1,u,.5)];
      const upper=[row(-1,u,.5),row(1,u,.5),row(1,u,1)];
      for(const sheet of [lower,upper]) face(model,"tile",u===1?sheet.reverse():sheet);
    } else {
      const points = [row(-1,u,0),row(1,u,0),row(1,u,1)];
      face(model,"tile",u===1?points.reverse():points);
    }
    for (const side of [-1,1]) {
      if(model===hall || model===gate) {
        strut(model,"ridge",row(side,u,0),row(side,u,.5),.13);
        strut(model,"ridge",row(side,u,.5),row(side,u,1),.13);
      } else strut(model,"ridge",row(side,u,0),row(side,u,1),.13);
    }
  }
  box(model,"ridge",x,y+rise+.06,z,2*ridgeHalf+.4,.18,.25);
}
function vessel(model,x,y,z,r,height,material) {
  const profile = [[.56,0],[.93,.24],[1,.61],[.65,.91],[.74,1]];
  const point = ([radius,level],i) => [x+r*radius*Math.cos(i*Math.PI/4),y+level*height,z+r*radius*Math.sin(i*Math.PI/4)];
  for (let k=1;k<profile.length;k++) for(let i=0;i<8;i++) {
    face(model, k===4?"glaze":material,[point(profile[k-1],i),point(profile[k],i),point(profile[k],i+1),point(profile[k-1],i+1)]);
  }
  face(model,"bronze",Array.from({length:8},(_,i)=>point(profile.at(-1),7-i)));
}
function canopy(model, x, y, z, sign, length, cloth) {
  const inner=x, outer=x+sign*1.38, z0=z-length/2;
  for (let i=0;i<5;i++) {
    const a=z0+i*length/5, b=a+length/5, paint=i%2?cloth:"cotton";
    const points=[[inner,y,a],[inner,y,b],[outer,y-.42,b],[outer,y-.42,a]];
    face(model,paint,sign===1?points:points.reverse());
    box(model,paint,outer,y-.53,(a+b)/2,.06,.22,b-a);
  }
  for(const end of [-1,1]) strut(model,"bronze",[inner,y-.83,z+end*length*.46],[outer,y-.43,z+end*length*.46],.06);
}
function shop(block,index) {
  const {x,z,w,d,h}=block, side=x<0?1:-1, front=x+side*w/2;
  box(market,index%2?"plaster":"lime",x,h/2,z,w,h,d);
  box(market,"granite",x,.28,z,w+.06,.56,d+.06);
  roof(market,x,h+.08,z,w+.8,d+.8,1.05);
  const bays=Math.max(2,Math.floor(d/2.3));
  for(let i=0;i<bays;i++) {
    const center=z-d/2+(i+.5)*d/bays;
    box(market,"timber",front+side*.035,1.58,center,.08,2.22,d/bays-.23);
    box(market,"hanji",front+side*.09,1.63,center,.05,1.64,d/bays-.48);
    box(market,"timber",front+side*.13,1.58,center,.035,.1,d/bays-.4);
    box(market,"timber",front+side*.13,1.65,center,.035,1.75,.09);
  }
  canopy(market,front+side*.04,3,z,side,d*.78,index%2?"persimmon":"indigo");
}
for (const [index,b] of layout.blocks.entries()) {
  if (b.kind==="building") shop(b,index);
  else if (b.id==="hall-east") eastScreens(hall,b);
  else if (b.id.startsWith("hall-")) {
    box(hall,"hanji",b.x,b.h/2,b.z,b.w,b.h,b.d);
    box(hall,"timber",b.x,.44,b.z,b.w+.06,.88,b.d+.06);
    box(hall,"timber",b.x,2.86,b.z,b.w+.09,.13,b.d+.09);
    if(b.d>b.w) for(let z=b.z-b.d/2+.2;z<b.z+b.d/2;z+=1.2)
      box(hall,"timber",b.x,1.86,z,b.w+.11,3.6,.09);
    else for(let x=b.x-b.w/2+.14;x<b.x+b.w/2;x+=.75)
      box(hall,"timber",x,1.9,b.z,.08,3.5,b.d+.1);
  } else if(b.kind==="stand") {
    box(market,"timber",b.x,b.h/2,b.z,b.w,b.h,b.d);
    box(market,"boards",b.x,b.h,b.z,b.w+.06,.09,b.d+.08);
    for(let i=-1;i<=1;i++) vessel(market,b.x,b.h+.05,b.z+i*.85,i===0?.3:.23,i===0?.67:.46,"jar");
  } else if(b.kind==="pillar") {
    box(gate,"gateStone",b.x,.41,b.z,b.w,.82,b.d);
    for(const dz of [-.72,.72]) {
      gateColumn(gate,b.x,b.z+dz);
      box(gate,"bracket",b.x,4.18,b.z+dz,1.25,.27,.93);
      box(gate,"ochre",b.x,4.39,b.z+dz,1.56,.13,1.04);
    }
  } else if(b.id.startsWith("upper-parapet-")) {
    box(terrace,"granite",b.x,b.h/2,b.z,b.w,b.h,b.d);
    box(terrace,"coping",b.x,b.h,b.z,b.w+.06,.08,b.d);
  }
}
roof(hall,-3.5,3.75,1.5,10.45,12.7,1.48);
box(hall,"timber",-3.5,3.59,1.5,9.7,.24,11.9);
for(const z of [-4,1.5,7]) {
  box(hall,"lacquer",-3.5,3.2,z,9.5,.27,.3);
  box(hall,"celadon",-3.5,3.43,z,9.7,.13,.34);
}
box(hall,"boards",-3.5,.017,1.5,8.55,.034,11);
for(let x=-7.4;x<.8;x+=.65) box(hall,"timber",x,.037,1.5,.026,.008,10.9);
for(const dy of [0,1.84]) {
  const width=dy===0?12.2:8.6, depth=dy===0?5.3:3.7;
  box(gate,"bracket",0,4.55+dy,18,width-.6,.45,depth-.6);
  box(gate,"lacquer",0,4.9+dy,18,width-.55,.26,depth-.4);
  for(let x=-width/2+.6;x<width/2-.2;x+=.84)
    box(gate,"celadon",x,4.74+dy,18,.26,.24,depth);
  roof(gate,0,5.09+dy,18,width,depth,dy===0?1.48:1.63);
  if(dy===0) box(gate,"lacquer",0,6.17,18,7.15,.94,2.88);
}
// 솔문 ("Pine Gate") is the yard's original name. The strokes face the market.
box(gate,"ink",0,4.67,15.58,2.1,.82,.11);
const plaqueStrokes = [
  [[.45,0],[.1,.25]], [[.45,0],[.8,.25]], [[.45,.25],[.45,.38]], [[0,.38],[.9,.38]],
  [[.13,.52],[.77,.52],[.77,.67],[.13,.67],[.13,.82],[.77,.82]],
  [[1.14,.02],[1.73,.02],[1.73,.31],[1.14,.31],[1.14,.02]],
  [[1.03,.46],[1.86,.46]], [[1.45,.46],[1.45,.63]], [[1.17,.65],[1.17,.83],[1.75,.83]]
];
for(const line of plaqueStrokes) for(let i=1;i<line.length;i++) {
  const place=([u,v])=>[-.79+.86*u,4.99-.76*v,15.508];
  strut(gate,"ochre",place(line[i-1]),place(line[i]),.041);
}
function lantern(x,z,y) {
  strut(hall,"bronze",[x,y+.3,z],[x,3.43,z],.028);
  const rings=[[-.3,.16],[-.18,.31],[.14,.32],[.29,.17]];
  for(let j=1;j<rings.length;j++) for(let k=0;k<8;k++) {
    const ring=(index,side)=>[x+rings[index][1]*Math.cos(side*Math.PI/4),y+rings[index][0],z+rings[index][1]*Math.sin(side*Math.PI/4)];
    face(hall,(j===1?"persimmon":"hanji"),[ring(j-1,k),ring(j,k),ring(j,k+1),ring(j-1,k+1)]);
  }
  box(hall,"bronze",x,y+.29,z,.32,.08,.32);
  box(hall,"bronze",x,y-.31,z,.27,.08,.27);
}
for(const x of [-6,.1]) for(const z of [-3.75,1.5,6.75]) lantern(x,z,2.86);

function rampPoint(s,side,t) {
  return [s.x+side*s.width/2,s.startY+(s.endY-s.startY)*t+.018,s.z+(t-.5)*s.depth];
}
for(const s of layout.walkSurfaces) {
  if(s.id?.startsWith("hanok-")) continue;
  face(terrace,"sandstone",[rampPoint(s,-1,0),rampPoint(s,-1,1),rampPoint(s,1,1),rampPoint(s,1,0)]);
  for(const side of [-1,1]) {
    const a=rampPoint(s,side,0), b=rampPoint(s,side,1);
    const points=[[a[0],0,a[2]],[b[0],0,b[2]],b,a];
    face(terrace,"granite",side===1?points.reverse():points);
  }
  const count=Math.round(s.depth/(s.startY===s.endY?1.2:.7));
  for(let i=1;i<=count;i++) {
    const t=(i-.5)/count, a=rampPoint(s,-1,t), b=rampPoint(s,1,t);
    strut(terrace,i%3?"coping":"joint",a,b,.035,.045);
  }
}
const path=section("lanes");
for(const [x,z,w,d] of [[-3.5,-13.6,7.9,18.5],[0,15.5,23,16],[4,-22,23.5,6]]) {
  box(path,"pavement",x,.004,z,w,.008,d);
  for(let offset=-d/2+.9;offset<d/2;offset+=1.75)
    box(path,"sandstone",x,.011,z+offset,w,.006,.035);
}
// Fictional mountain ridge and distant observation lantern, visible through the gate.
for(const [distance,height,mat] of [[43,11,"farHill"],[37,8,"hillside"]]) {
  for(let i=0;i<14;i++) {
    const hillY=k=>height+3.7*Math.sin(k*.76)+1.8*Math.cos(k*1.62+distance);
    const x=-56+i*8;
    face(horizon,mat,[[x,-.1,distance],[x,hillY(i),distance],[x+8,hillY(i+1),distance],[x+8,-.1,distance]]);
  }
}
box(horizon,"tower",5,10,38,1.1,20,1.1);
box(horizon,"ink",5,19.7,38,3.5,.56,3.5);
box(horizon,"celadon",5,20.5,38,2.9,1.15,2.9);
box(horizon,"tower",5,21.28,38,3.6,.38,3.6);
box(horizon,"lacquer",5,23.6,38,.24,4.35,.24);

buildPaperCourt(section("market-portico"), section("drying-room"), section("north-court"), roof);
buildRidgeQuarter(section("west-ridge-quarter"));
finishPassage(section("terrace-coping"),section("gate-joinery"),section("hall-thresholds"));

buildPineHanok(section("pine-hanok"), roof, layout);

buildGlazeStudio(section("moon-jar-studio"), layout, roof);

parts.push(...kilnmark());
const cityWithoutStreetDetail = {
  kilnPost, paperShuttle, seedVault, vaultEdge,
  explorePlace:glazeVisit, viewFaces:glazeLighting,
  surfaceAtlas:{url:new URL("./market-finishes.png",import.meta.url).href},
  materials:{...materials,...courtMaterials,...ridgeMaterials,...passageMaterials,...glazeMaterials}, meshes:parts, instances:parts.map(part=>instance(part.id,0,0,0)),
  lighting:{direction:[-.48,.8,.35],color:"#ffe2b6",ambient:"#cbd7de"}
};

export const worldScene = withCityStreetDetail(withSeedTrays(cityWithoutStreetDetail), "seoul");
