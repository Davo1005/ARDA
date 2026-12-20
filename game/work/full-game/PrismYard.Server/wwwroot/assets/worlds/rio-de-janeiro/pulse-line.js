import {restExit} from "./rest-exit.js";
import {restRight} from "./rest-right.js";
import {drumPaint,fitBarrel,fitComb,speakerComb} from "./downbeat.js";
import {box,mesh,instance,strut,face} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

import {fitBackbeat} from "./backbeat.js";
import {fitTapeDeck,tapeReader,tapeColors} from "./tuner.js";

const gold="beatBrass", ember="beatAmber", milk="beatIvory", blue="beatOcean",
  ink="flRubber", steel="flSteel", copper="flCopper", light="flGlow", dark="flIron";
const colors={...drumPaint,...tapeColors,beatBrass:"#e89936",beatAmber:"#ffcd50",beatIvory:"#fff1c1",beatOcean:"#0c3343",
  beatHull:"#c54830",beatTeal:"#2e8785",wakeShade:"#264e5a",wakeFoam:"#c3ebe1"};

// The musicians tap five keys in a low, high, middle, high, low pattern.
// Use the same unequal lengths on their field set and above the kiosk.
const notes=[.43,.81,.59,1,.47];
function rhythm({rect},x,y,z,w,h){
  notes.forEach((n,i)=>{
    const u=x+(i-2)*w/5;
    rect(ember,u,y,z,w*.104,h*n);
    rect(milk,u,y+h*n*.5,z+.004,w*.104,.016);
  });
}

function fitFieldRadio(m){
  fitTapeDeck(m);
  fitBarrel(m,notes);
  // Face distances and engraving dimensions are in metres. The existing case
  // and its aerial still define the outer limits of the cover.
  for(const s of [-1,1]){
    const p=panel(m,([x,y,z])=>[x/3,y/2.05,s*z/1.4],s);
    const {rect,disk,band,brace}=p;
    rect(copper,.46,1.54,.527,1.181,.501);
    rect(ink,.46,1.54,.531,1.133,.471);
    rect(blue,.46,1.586,.535,.797,.326);
    for(let i=-1;i<=1;i++)rect(steel,.46,1.586+i*.095,.54,.783,.007);
    rhythm(p,.46,1.582,.548,.764,.25);
    for(const d of [-1,1]){
      const u=.46+d*.492;
      rect(dark,u,1.58,.539,.127,.374);
      for(let j=-3;j<=3;j++)rect(ink,u,1.617+j*.034,.545,.102,.017);
      disk(gold,u,1.439,.55,.049,10);
      disk(ink,u,1.439,.555,.03,8);
      brace(milk,u-.011,1.421,u+.011,1.457,.009,.563);
    }
    rect(steel,.46,1.391,.543,.769,.009);
    for(let i=0;i<5;i++){
      const x=.46+(i-2)*.153;
      disk(ink,x,1.34,.546,.064,12);
      band(copper,x,1.34,.044,.059,.578,.549,12);
      disk(ember,x,1.34,.578,.044,12);
      rect(milk,x,1.354,.583,.04,.012);
    }
    // Voice grille and tensioning buckles on the trunk.
    rect(blue,-.853,1.53,.599,.541,.636);
    rect(gold,-.853,1.53,.605,.515,.603);
    rect(dark,-.853,1.53,.611,.458,.559);
    for(let j=-4;j<=4;j++){
      const w=.346-.009*j*j;
      rect(ink,-.853,1.53+j*.051,.616,w,.028);
    }
    for(const u of [-1.239,-.462]){
      rect(gold,u,1.72,.628,.141,.162);
      rect(dark,u,1.72,.633,.096,.122);
      rect(copper,u,1.75,.638,.038,.104);
    }
    for(const x of [-1.02,-.686]){
      disk(steel,x,1.277,.627,.023,6);
      disk(steel,x,1.78,.627,.023,6);
    }
    for(const v of [1.233,1.874])rect(copper,-.853,v,.616,.372,.014);
  }
}

// The machine reproduces the same square pulse four times. The high and low
// segments meet across each boundary, unlike the musicians' five separate notes.
function fitReceiver(m){
  fitComb(m);
  for(const s of [-1,1]){
    const {rect,brace,disk}=panel(m,([x,y,z])=>[x/3.35,y/1.55,s*z/1.4],s);
    rect(ink,0,1.133,.515,2.156,.55);
    rect(blue,0,1.133,.521,2.101,.503);
    for(let j=-2;j<=2;j++)rect(dark,0,1.133+j*.086,.526,2.068,.007);
    for(let i=-5;i<=5;i++)rect(dark,.185*i,1.133,.526,.008,.48);
    for(let j=0;j<4;j++){
      const x=(j-1.5)*.454;
      rect(light,x,1.245,.54,.248,.039);
      for(const d of [-1,1]){
        rect(light,x+d*.106,1.133,.54,.036,.215);
        rect(light,x+d*.164,1.021,.54,.126,.039);
      }
      rect(steel,x,.948,.538,.114,.017);
    }
    for(const d of [-1,1]){
      rect(steel,d*1.002,1.133,.536,.052,.396);
      for(let j=-1;j<=1;j++)brace(ink,d*.972,1.08+j*.113,d*1.032,1.148+j*.113,.028,.541);
      for(const y of [.903,1.357])disk(copper,d*1.001,y,.543,.023,6);
    }
  }
}

function mast(){
  const m=mesh("cadence-mast"),x=-3.62,z=7.39;
  // Copper rim on the existing header, raised above the mouths of the horns.
  for(const s of [-1,1]){
    const p=panel(m,([u,v,d])=>[u,v,z+s*d],s);
    p.rect(copper,x,8.926,.502,2.705,.497);
    p.rect(ink,x,8.926,.515,2.626,.436);
    rhythm(p,x,8.92,.522,2.325,.354);
    for(const u of [x-1.197,x+1.197])p.disk(milk,u,8.921,.525,.051,8);
  }
  // A fan of brass stays carries the crew colours over the kiosk roof.
  for(const d of [-1,1]){
    const root=[x+d*2.23,5.72,z];
    for(let i=0;i<3;i++){
      const top=[x+d*(1.34+.077*i),9.736+.34*i,z];
      strut(m,i===1?copper:gold,root,top,.037);
    }
    box(m,copper,x+d*2.23,5.73,z,.211,.245,.97);
  }
  return m;
}

// A decommissioned trawler relays the musicians' call from beyond the quay.
// The water plane is at -1.52 m. All geometry stays outside the arena bounds.
function broadcastBoat(){
  const m=mesh("cadence-trawler"),x=53.8,z=-25;
  const point=(u,y,v)=>[x+v,y,z+u];
  const block=(mat,u,y,v,w,h,d)=>box(m,mat,...point(u,y,v),d,h,w);
  const stay=(mat,a,b,w)=>strut(m,mat,point(...a),point(...b),w);
  const red="beatHull", green="beatTeal";
  // Stations from the transom to the prow. Raise the top strake toward the bow.
  const sections=[[-12,2.64,1.73],[-7,3.49,1.7],[5,3.56,1.75],[10.5,2.61,2.49],[14,.065,3.28]];
  for(const s of [-1,1]){
    const rows=sections.map(([u,v,h])=>[
      point(u*.89,-1.61,s*.71*v),point(u*.96,-.64,s*.9*v),point(u,h-.52,s*v),
      point(u,h-.25,s*v),point(u,h,s*v)]);
    for(let i=0;i+1<rows.length;i++){
      const a=rows[i],b=rows[i+1];
      for(const [j,mat] of [red,blue,milk,green].entries()){
        const vs=[a[j],b[j],b[j+1],a[j+1]];
        face(m,mat,s<0?vs:vs.reverse());
      }
      const deck=[a[4],b[4],point(sections[i+1][0],sections[i+1][2],0),point(sections[i][0],sections[i][2],0)];
      face(m,dark,s<0?deck:deck.reverse());
    }
    const end=rows[s<0?0:rows.length-1];
    const other=end.map(([u,y,v])=>[2*x-u,y,v]);
    for(const [j,mat] of [red,blue,milk,green].entries())
      face(m,mat,[end[j],end[j+1],other[j+1],other[j]]);
    for(let i=0;i<11;i++){
      const u=-7+i*1.14;
      block(milk,u,2.147,3.45*s,.06,.894,.06);
    }
    for(const y of [2.08,2.6])block(milk,-1.3,y,3.45*s,11.56,.052,.073);
    for(const u of [-6.1,-2,2.1]){
      stay(ink,[u,2.56,3.42*s],[u+.24,.71,3.69*s],.083);
      block(ink,u+.24,.48,3.71*s,.53,1.21,.35);
      block(copper,u+.24,.76,3.72*s,.54,.145,.38);
    }
    stay(ink,[-9,2,s*2.39],[-4,13.72,0],.081);
    stay(ink,[12.12,2.96,s*.75],[-4,13.72,0],.07);
  }
  block(green,-1.1,2.95,0,10.34,2.54,5.43);
  block(milk,-2.12,5.136,0,7.65,2.047,4.78);
  block(red,-2.12,6.192,0,8.543,.257,5.62);
  block(milk,-2.12,4.19,0,8.68,.17,5.742);
  for(const s of [-1,1]){
    for(let j=0;j<5;j++){
      const u=-5.01+j*1.427;
      block(blue,u,5.347,s*2.411,1.185,1.13,.127);
      block(steel,u-.131,5.538,s*2.489,.842,.568,.036);
    }
    block(ink,-1.1,3.003,s*2.754,6.52,1.798,.148);
    const p=panel(m,([u,y,v])=>point(u,y,s*v),-s);
    rhythm(p,-1.1,3.013,2.842,6.05,1.483);
    for(let i=0;i<4;i++)block(ink,1.716,5.279,s*(.33+i*.485),.069,.814,.382);
  }
  // The mast carries a shortwave antenna and a run of signal pennants.
  block(ink,-4,10.28,0,.21,8.102,.21);
  for(const y of [11.7,13.67])block(milk,-4,y,0,4.28,.093,.117);
  for(let j=-2;j<=2;j++)block(steel,-4+j*.884,12.57,0,.081,2.226,.078);
  block("flLamp",-4,14.382,0,.23,.261,.23);
  block(red,.024,7.441,0,1.681,2.198,1.598);
  block(ink,.024,8.49,0,1.776,.364,1.736);
  block(milk,.024,7.91,0,1.711,.332,1.62);
  for(let i=1;i<=7;i++){
    const t=i/9,u=-4+16.12*t,y=13.72-10.76*t,v=-.75*t;
    const a=point(u,y,v),b=point(u+1.19,y-.795,v-.056),c=point(u+.968,y-1.91,v-.17);
    face(m,i%2?ember:red,[a,b,c]);
    face(m,i%2?ember:red,[b,a,c]);
  }
  // Thin broken reflections follow the hull. Leave the water visible between
  // them instead of covering the bay with a second, nearly coplanar water plane.
  const ripple=(mat,u,v,len,width,h)=>{
    face(m,mat,[point(u-len,h,v),point(u-len*.12,h,v-width),
      point(u+len,h,v+.036),point(u+len*.23,h,v+width)]);
  };
  ripple("wakeShade",-.4,-1.925,11.77,1.445,-1.484);
  for(let i=0;i<11;i++){
    const u=-10.43+2.085*i,v=-2.77+Math.max(0,Math.abs(u)-6)*.159;
    ripple("wakeFoam",u,v,1.26+.363*Math.sin(i*5),.184,-1.444);
    ripple(i%3===1?red:"wakeShade",u+.56,v-.77-.31*Math.sin(i*3.11),.964,.168,-1.452);
    ripple(i%2?"wakeFoam":green,u-.33,v-1.18+.273*Math.cos(i),.513,.112,-1.45);
  }
  return m;
}

export function withPulseLine(city){
  // Keep the shore fixtures together before the distant trawler.
  const reader=tapeReader();
  const fixtures=[mast(),reader,speakerComb(),...fitBackbeat(reader,notes),broadcastBoat(),restRight(),restExit()];
  const pigments=Object.fromEntries(Object.entries(colors).map(([name,color])=>[name,{color}]));
  return {...city,fitFieldRadio,fitReceiver,materials:{...city.materials,...pigments},
    meshes:[...city.meshes,...fixtures],instances:[...city.instances,...fixtures.map(f=>instance(f.id,0,0,0))]};
}
