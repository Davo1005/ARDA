import {goldspoke} from "./goldspoke.js";
import {ferrule} from "./ferrule.js";
import {apron} from "./apron.js";
import {courierYard} from "./courier-yard.js";
import {withSpokeline} from "./spokeline.js";
import {withCityStreetDetail} from "../city-street-details.js";
import layout from "../../maps/montreal.json" with {type: "json"};
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import {greenDoorHome} from "./residence.js";
import {repairStand,winterCycleWorkshop} from "./winter-cycle-workshop.js";
import {materials} from "./materials.js";
import {bayFour, fitPressRecovery, recoveryMaterials, winterMarket} from "./press-recovery.js";
import {streetscape} from "./streetscape.js";
import {marketHall} from "./market-hall.js";
import {findTransomStudio, withTransomStudio} from "./transom-studio.js";
import {drawMontrealHorizon} from "./horizon.js";

const streets = mesh("montreal-streets");
const houses = mesh("montreal-duplexes");
const market = mesh("montreal-market");
const stairs = mesh("montreal-stairs");
const tower = mesh("montreal-clock");
const garden = mesh("montreal-courtyard");
const iron = "darkIron";
function floor(model, material, x0, x1, z0, z1, y) {
    face(model, material, [[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}
floor(streets,"road",-26,26,-26,26,.007);
floor(streets,"sidewalk",-14,-8.5,-26,26,.032);
floor(streets,"granite",-.4,14.4,-7.4,7.4,.038);
floor(streets,"sidewalk",14.4,22,-7.4,7.4,.025);
for(let z=-25;z<26;z+=2.4) {
    box(streets,"curb",-8.54,.045,z,.19,.09,2.32);
    floor(streets,"granite",-13.95,-8.63,z,z+.027,.036);
}
function sash(x,y,z,width=1.12,height=1.55) {
    box(houses,"cream",x,y,z,.13,height+.2,width+.19);
    box(houses,"windowDark",x+.083,y,z,.08,height,width);
    box(houses,"pane",x+.132,y+.12,z,.025,height*.61,width*.83);
    box(houses,"timber",x+.151,y+.09,z,.034,.07,width);
    box(houses,"cream",x+.14,y-height/2-.04,z,.31,.12,width+.25);
}
for (const b of [...layout.blocks.filter(b=>b.id.startsWith("duplex")),layout.residence]) {
    const i=Number(b.id.slice(7))-1;
    const x=b.x+b.w/2, tone=["brick","wine","buff","brick"][i%4];
    const isHome=b.id===layout.residence.id;
    const base=isHome?4.55:0;
    box(houses,tone,b.x,(b.h+base)/2,b.z,b.w,b.h-base,b.d);
    if(!isHome) box(houses,"granite",x+.035,.54,b.z,.16,1.08,b.d);
    box(houses,"cream",b.x,b.h-.1,b.z,b.w+.3,.3,b.d+.08);
    box(houses,"slate",b.x,b.h+.14,b.z,b.w+.46,.19,b.d+.14);
    box(houses,"brick",b.x-2,b.h+.7,b.z-1.45,.7,1.3,.7);
    for(const z of [b.z-1.75,b.z+.03,b.z+1.8]) sash(x,5.65,z);
    if(!isHome) {
        sash(x,2.05,b.z+1.72,1.4,1.8);
        box(houses,"cream",x+.1,1.75,b.z-.64,.22,3.44,1.46);
        box(houses,i%2?"enamel":"wine",x+.24,1.64,b.z-.64,.12,3.03,1.16);
        box(houses,"warm",x+.31,2.3,b.z-.64,.025,.95,.73);
    }
    box(houses,iron,x+.82,3.52,b.z,1.58,.15,3.7);
    strut(houses,iron,[x+1.56,4.42,b.z-1.85],[x+1.56,4.42,b.z+1.85],.058);
    for(let k=0;k<=7;k++) box(houses,iron,x+1.56,3.99,b.z-1.8+k*.51,.045,.91,.045);
}
for(const b of layout.blocks.filter(b=>b.id.startsWith("market-"))) {
    box(market,"buff",b.x,b.h/2,b.z,b.w,b.h,b.d);
    box(market,"granite",b.x,.4,b.z,b.w+.025,.8,b.d+.025);
}
for(const [x,z] of [[0,-2],[14,3]]) box(market,"buff",x,4.07,z,.49,1.46,3.66);
for(const z of [-7,7]) {
    for(let x=1.3;x<14;x+=2.3) {
        box(market,"windowDark",x,3.2,z,.98,1.65,.58);
        box(market,"pane",x,3.25,z,.8,1.32,.603);
        box(market,"copper",x,3.18,z,.98,.09,.632);
    }
    for(let x=0;x<=14;x+=3.5) {
        strut(market,"iron",[x,4.83,z],[x,7.05,0],.14);
        strut(market,"iron",[x,4.75,z],[x,4.75,0],.11);
    }
    const y=4.96;
    const roof=[[ -.55,y,z*1.06],[-.55,7.2,0],[14.55,7.2,0],[14.55,y,z*1.06]];
    face(market,"copper",z>0?roof.slice().reverse():roof);
    const soffit=roof.map(([x,h,depth])=>[x,h-.095,depth]);
    face(market,"timber",z>0?soffit:soffit.slice().reverse());
}
function height(s,x,z) {
    const width=s.axis==="x"?s.width:s.depth, center=s.axis==="x"?s.x:s.z;
    const value=s.axis==="x"?x:z;
    return s.startY+(s.endY-s.startY)*((value-center)/width+.5);
}
for(const s of layout.walkSurfaces) {
    if(s.id.startsWith("home-")) continue;
    const x0=s.x-s.width/2,x1=s.x+s.width/2,z0=s.z-s.depth/2,z1=s.z+s.depth/2;
    if(s.startY===s.endY) {
        box(stairs,"granite",s.x,s.startY/2,s.z,s.width,s.startY,s.depth);
    } else {
        const n=Math.round(Math.abs(s.endY-s.startY)/.16);
        for(let i=0;i<n;i++) {
            const x=x0+(i+.5)*s.width/n, h=height(s,x,s.z);
            box(stairs,"slate",x,h/2,s.z,s.width/n,h,s.depth);
            box(stairs,"curb",x,h+.014,s.z,s.width/n,.028,s.depth);
        }
        for(const z of [z0+.08,z1-.08]) {
            strut(stairs,"iron",[x0,s.startY+1,z],[x1,s.endY+1,z],.07);
            for(let i=0;i<=n;i+=2) {
                const x=x0+i*s.width/n;
                box(stairs,"iron",x,height(s,x,z)+.51,z,.055,1.02,.055);
            }
        }
    }
}
function ring(model,material,x,y,z,radius,height,sides) {
    for(let i=0;i<sides;i++){
        const a=i*2*Math.PI/sides,b=(i+1)*2*Math.PI/sides;
        const p=[x+radius*Math.cos(a),y,z+radius*Math.sin(a)],q=[x+radius*Math.cos(b),y,z+radius*Math.sin(b)];
        face(model,material,[p,[p[0],y+height,p[2]],[q[0],y+height,q[2]],q]);
    }
}
box(tower,"buff",7,7.35,0,2.55,2.85,2.55);
box(tower,"cream",7,8.89,0,2.92,.27,2.92);
ring(tower,"copper",7,9,0,1.46,1.05,8);
for(let i=0;i<8;i++){
    const a=i*Math.PI/4,b=(i+1)*Math.PI/4;
    face(tower,i%2?"copperLight":"copper",[[7+1.61*Math.cos(b),10,1.61*Math.sin(b)],[7,12,0],[7+1.61*Math.cos(a),10,1.61*Math.sin(a)]]);
}
box(tower,"iron",7,12.38,0,.065,1.2,.065);
for(const sign of [-1,1]){
    const x=7+sign*1.29;
    const dial=Array.from({length:16},(_,i)=>[x,7.83+.78*Math.sin(i*Math.PI/8),.78*Math.cos(i*Math.PI/8)]);
    face(tower,"white",sign<0?dial:dial.reverse());
    strut(tower,iron,[x+sign*.04,7.83,0],[x+sign*.04,8.40,-.16],.07);
    strut(tower,iron,[x+sign*.04,7.83,0],[x+sign*.04,7.7,.39],.08);
}
const studio = findTransomStudio(layout);
const outbuildings = layout.blocks.filter(b=>b.id==="boulangerie" || b.id==="north-workshop");
if (layout.northWorkshop && !outbuildings.some(b=>b.id==="north-workshop")) outbuildings.push(layout.northWorkshop);
for(const b of outbuildings) {
    if (b!==studio?.envelope) box(garden,"brick",b.x,b.h/2,b.z,b.w,b.h,b.d);
    box(garden,"slate",b.x,b.h+.12,b.z,b.w+.34,.28,b.d+.34);
    for(const offset of [-.29,0,.29]) box(garden,"pane",b.x-b.w/2-.05,b.h*.62,b.z+offset*b.d,.12,1.8,1.2);
}
for(const b of layout.blocks.filter(b=>b.id.includes("maple"))) {
    box(garden,"timber",b.x,1.64,b.z,.49,3.28,.49);
    for(let i=0;i<7;i++){
        const a=i*2.4,r=i===0?0:1.04,h=3.2+Math.sin(i)*.47;
        const x=b.x+r*Math.cos(a),z=b.z+r*Math.sin(a);
        strut(garden,"timber",[b.x,2.20,b.z],[x,h,z],.16);
        const corners=Array.from({length:7},(_,k)=>[x+1.08*Math.cos(k*.8976),h+.7,z+1.08*Math.sin(k*.8976)]);
        for(let k=0;k<7;k++){
            const p=corners[k],q=corners[(k+1)%7];
            face(garden,k%2?"maple":"leaf",[q,[x,h+1.63,z],p]);
            face(garden,"leaf",[p,[x,h+.03,z],q]);
        }
    }
}
const parts=[streets,houses,market,winterMarket(),bayFour(),stairs,tower,garden,...streetscape(layout),marketHall(layout),greenDoorHome(layout),winterCycleWorkshop(layout),goldspoke(),courierYard(),apron(),ferrule()];
// Turn the commuter across the street sightline and place it on its collision footprint.
const mountedBike=repairStand();
const stand=layout.blocks.find(block=>block.id==="velo-repair-stand");
const cityWithoutStreetDetail ={fitPressRecovery,materials:{...materials,...recoveryMaterials},meshes:[...parts,mountedBike],
    instances:[...parts.map(p=>instance(p.id,0,0,0)),instance(mountedBike.id,stand.x,0,stand.z,Math.PI/2)],
    explorePlace:{name:"Atelier du Vélo",x:23.1,z:-.65,yaw:Math.atan2(-.95,8.15)},
    drawBackground:drawMontrealHorizon,
    surfaceAtlas:{url:new URL("./triplex-surfaces.png",import.meta.url).href},
    lighting:{direction:[-.52,.74,-.33],color:"#ffe1ba",ambient:"#c6d0d7"}};

export const worldScene = withSpokeline(withCityStreetDetail(withTransomStudio(cityWithoutStreetDetail, studio), "montreal"),layout);
