import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// Original Lisbon-inspired waterfront. Coordinates are server metres: +Z uphill, +Y up.
const colours = {
  limestone:"#ded6c0", paleStone:"#eee4cf", wornStone:"#c9bea9", joint:"#afa795",
  basalt:"#454852", basaltLight:"#5b5d61", shadow:"#b1ad9f", granite:"#988f80",
  amber:"#d7a353", ochre:"#dfb668", rose:"#c67f78", sage:"#87aaa1",
  ivory:"#eee0bb", cornice:"#ead8b5", coral:"#c77962", tileWhite:"#d3e2dc",
  cobalt:"#38628a", tileBlue:"#718faa", deepBlue:"#344f67", darkWood:"#684a3c",
  green:"#34665f", blueShutter:"#486c7b", glass:"#476273", glint:"#9eafb0",
  iron:"#39464b", brass:"#c3985f", roof:"#bf6944", clay:"#d48558", roofShade:"#9b563e",
  soot:"#786654", hallShadow:"#bba68a", lamp:"#ffd991", tram:"#dfa839",
  sea:"#79a6af", farSea:"#95b5ba", foam:"#c5d7cf", farHill:"#a2b4ad", sail:"#e7ddc5",
  olive:"#697f60", oliveLight:"#88966d", leaves:"#4e7059"
};
const materials = Object.fromEntries(Object.entries(colours).map(([id,color])=>[id,{color}]));
function finish(names, kind, metres, strength, roughness, specular) {
  for (const name of names) materials[name].surface={kind,cell:0,metres,strength,roughness,specular};
}
finish(["limestone","paleStone","wornStone","granite","basalt","basaltLight","shadow"],"limestone",1.2,.62,.89,.08);
finish(["ochre","rose","ivory","sage","coral","amber","hallShadow"],"limestone",1.9,.36,.85,.08);
finish(["tileWhite","tileBlue","cobalt"],"wet-tile",.72,.52,.38,.31);
finish(["iron","brass"],"brushed-metal",.8,.28,.58,.24);
finish(["glass","glint"],"glass",1.1,.24,.24,.36);
finish(["roof","clay","roofShade"],"limestone",.55,.48,.82,.09);

const meshes=[], instances=[];
function part(name) {
  const m=mesh("lisbon-"+name);
  meshes.push(m);
  return m;
}
function place(m,x=0,y=0,z=0,rotation=0) {
  instances.push(instance(m.id,x,y,z,rotation));
}
function ground(m,material,x0,z0,x1,z1,y) {
  face(m,material,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}
// Looking from the street towards +Z, the front of the facade is the near face.
function panel(m,material,x0,y0,x1,y1,z) {
  face(m,material,[[x0,y0,z],[x0,y1,z],[x1,y1,z],[x1,y0,z]]);
}
function diamond(m,material,x,y,z,r) {
  face(m,material,[[x-r,y,z],[x,y+r,z],[x+r,y,z],[x,y-r,z]]);
}
function hippedRoof(m,x,z,y,w,d,rise) {
  const l=x-w/2,r=x+w/2,n=z-d/2,f=z+d/2;
  const inset=Math.min(d*.44,w*.36);
  const a=[l+inset,y+rise,z],b=[r-inset,y+rise,z];
  face(m,"roof",[[l,y,n],a,b,[r,y,n]]);
  face(m,"clay",[[r,y,n],b,[r,y,f]]);
  face(m,"roofShade",[[r,y,f],b,a,[l,y,f]]);
  face(m,"roof",[[l,y,f],a,[l,y,n]]);
  strut(m,"clay",a,b,.15);
  for (let i=1;i<9;i++) {
    const t=i/9,edge=[l+t*w,y+.025,n],ridge=[a[0]+t*(b[0]-a[0]),y+rise+.025,z];
    strut(m,"clay",edge,ridge,.055);
  }
}
function windowBay(m,x,y,z,shutter,balcony) {
  panel(m,"cornice",x-.69,y-.05,x+.69,y+1.66,z-.012);
  panel(m,"darkWood",x-.54,y,x+.54,y+1.53,z-.022);
  panel(m,"glass",x-.45,y+.10,x+.45,y+1.42,z-.032);
  face(m,"glint",[[x-.43,y+1.39,z-.038],[x+.35,y+1.39,z-.038],[x-.43,y+.92,z-.038]]);
  panel(m,"cornice",x-.035,y+.08,x+.035,y+1.48,z-.047);
  panel(m,"cornice",x-.48,y+.96,x+.48,y+1.02,z-.047);
  for (const side of [-1,1]) {
    const sx=x+side*.89;
    panel(m,shutter,sx-.20,y,sx+.20,y+1.50,z-.04);
    for (const dy of [.26,.57,.88,1.19]) panel(m,"darkWood",sx-.16,y+dy,sx+.16,y+dy+.034,z-.046);
  }
  const sill=balcony ? .78 : .20;
  box(m,"paleStone",x,y-.08,z-sill/2,1.80,.15,sill);
  if (!balcony) return;
  box(m,"iron",x,y+.63,z-.71,1.66,.075,.075);
  for (let i=0;i<7;i++) {
    const bx=x-.78+i*.26;
    box(m,"iron",bx,y+.27,z-.71,.034,.66,.034);
  }
  for (const side of [-1,1]) box(m,"iron",x+.80*side,y+.63,z-.38,.055,.06,.68);
}
function house(name,w,d,floors,plaster,shutter,tiled) {
  const m=part(name),height=3.25+floors*2.72,z=-d/2;
  box(m,plaster,0,height/2,0,w,height,d);
  box(m,"wornStone",0,.26,0,w+.08,.52,d+.10);
  box(m,"cornice",0,height-.12,0,w+.36,.26,d+.38);
  if (tiled) {
    panel(m,"tileWhite",-w/2+.15,.53,w/2-.15,2.85,z-.035);
    for (let x=-w/2+.43;x<w/2-.2;x+=.60) {
      for(const y of [.88,1.54,2.20]) diamond(m,"tileBlue",x,y,z-.046,.27);
      diamond(m,"cobalt",x,1.54,z-.053,.125);
    }
  }
  panel(m,"cornice",-.91,.08,.91,2.83,z-.065);
  panel(m,shutter,-.73,.10,.73,2.59,z-.075);
  panel(m,"glass",-.56,1.84,.56,2.40,z-.082);
  panel(m,"brass",.43,1.12,.57,1.20,z-.09);
  const bays=Math.max(2,Math.floor(w/2.8));
  for(let i=0;i<bays;i++) {
    const x=w*((i+.5)/bays-.5);
    if(Math.abs(x)>1.75) windowBay(m,x,.67,z-.06,shutter,false);
    for(let level=0;level<floors;level++) windowBay(m,x,3.37+level*2.72,z,shutter,level===0&&i%2===0);
  }
  // Side windows keep oblique cross-street views inhabited too.
  for(const side of [-1,1]) for(let level=0;level<floors;level++) {
    const y=4.14+level*2.72;
    for(const f of [-.24,.24]) {
      box(m,"cornice",side*w/2,y,f*d,.065,1.48,1.08);
      box(m,"glass",side*(w/2+.045),y,f*d,.045,1.24,.85);
    }
  }
  hippedRoof(m,0,0,height,w+.59,d+.60,1.35);
  box(m,"ivory",w*.26,height+1.32,d*.17,.62,1.60,.64);
  box(m,"roofShade",w*.26,height+2.12,d*.17,.84,.19,.86);
  return m;
}

const streets=part("calcada-and-tramway"), hall=part("mercado-da-encosta");
const hill=part("escadinhas-and-miradouro"), river=part("tejo-horizon");
for(const m of [streets,hall,hill,river]) place(m);

// Calçada Portuguesa: a ribbon is a vertex strip with a shared tangent at each stone.
function waveBand(x0,x1,zCenter,width,phase) {
  const steps=Math.ceil((x1-x0)/.64);
  function point(i,side) {
    const x=x0+(x1-x0)*i/steps;
    return [x,.041,zCenter+1.04*Math.sin(x*.38+phase)+side*width/2];
  }
  for(let i=0;i<steps;i++) face(streets,"basalt",[point(i,-1),point(i,1),point(i+1,1),point(i+1,-1)]);
}
ground(streets,"wornStone",-38,-38,38,38,.013);
ground(streets,"limestone",-24,-37,24,-20,.021);
for(const z of [-34,-30.9,-27.8,-24.7]) waveBand(-23.6,23.6,z,.52,.45);
for(const x of [-24,24]) ground(streets,"paleStone",x-.28,-37,x+.28,-20,.044);
// The dark joints break up the highlights without drawing thousands of isolated blocks.
for(let row=0;row<20;row++) {
  for(let column=0;column<33;column++) {
    const seamX=-23+(column+.5*(row%2))*1.41,seamZ=-36.1+row*.77;
    if((column*13+row*19)%7!==0)continue;
    ground(streets,"joint",seamX,seamZ,seamX+.26,seamZ+.025,.052);
  }
}
function tramTrack(x,z0,z1) {
  for(const offset of [-.72,.72]) {
    ground(streets,"basalt",x+offset-.11,z0,x+offset+.11,z1,.046);
    ground(streets,"iron",x+offset-.038,z0,x+offset+.038,z1,.051);
  }
}
tramTrack(-17.9,-36,-1);

// Each arch has a constant-depth soffit. The void below the spring line is open.
function arch(m,point,width,base,spring,rise,thickness,depth) {
  const half=width/2;
  for(const side of [-1,1]) {
    const center=point(side*(half+thickness/2),(base+spring)/2,0);
    const xAxis=point(1,0,0)[0]!==point(0,0,0)[0];
    box(m,"paleStone",...center,xAxis?thickness:depth,spring-base,xAxis?depth:thickness);
  }
  function arc(t,out,back) {
    return point((half+out*thickness)*Math.cos(t),spring+(rise+out*thickness)*Math.sin(t),back);
  }
  for(let i=0;i<13;i++) {
    const a=Math.PI*i/13,b=Math.PI*(i+1)/13,mat=i===6?"cornice":i%3===1?"wornStone":"paleStone";
    const front=-depth/2,rear=depth/2;
    face(m,mat,[arc(a,0,front),arc(b,0,front),arc(b,1,front),arc(a,1,front)]);
    face(m,"limestone",[arc(a,0,rear),arc(b,0,rear),arc(b,0,front),arc(a,0,front)]);
    face(m,"wornStone",[arc(a,1,front),arc(b,1,front),arc(b,1,rear),arc(a,1,rear)]);
  }
}
const letters={
  M:["10001","11011","10101","10001","10001","10001","10001"],
  E:["1111","1000","1000","1110","1000","1000","1111"],
  R:["1110","1001","1001","1110","1010","1001","1001"],
  C:["0111","1000","1000","1000","1000","1000","0111"],
  A:["0110","1001","1001","1111","1001","1001","1001"],
  D:["1110","1001","1001","1001","1001","1001","1110"],
  O:["0110","1001","1001","1001","1001","1001","0110"]
};
function enamelSign(word,cx,cy,z) {
  const p=.10,w=[...word].reduce((sum,ch)=>sum+letters[ch][0].length+1,-1)*p;
  box(hall,"cobalt",cx,cy,z,w+.65,1.12,.13);
  panel(hall,"tileWhite",cx-w/2-.23,cy-.47,cx+w/2+.23,cy+.47,z-.071);
  let left=cx-w/2;
  for(const ch of word) {
    letters[ch].forEach((row,j)=>{
      for(const run of row.matchAll(/1+/g)) {
        const x=left+run.index*p,top=cy+.35-j*p;
        panel(hall,"deepBlue",x,top-p,x+run[0].length*p,top,z-.078);
      }
    });
    left+=(letters[ch][0].length+1)*p;
  }
}

const hallPlan={west:-12,east:6,south:-20,north:-4,southDoorX:-3,eastDoorZ:-12};
function buildMarket() {
  const {west,east,south,north,southDoorX,eastDoorZ}=hallPlan;
  const eave=5.7,gate=2.45;
  function wallX(lo,hi,z) {box(hall,"ivory",(lo+hi)/2,eave/2,z,hi-lo,eave,.42);}
  function wallZ(lo,hi,x) {box(hall,"ochre",x,eave/2,(lo+hi)/2,.42,eave,hi-lo);}
  wallX(west,southDoorX-gate,south);wallX(southDoorX+gate,east,south);
  wallZ(south,eastDoorZ-gate,east);wallZ(eastDoorZ+gate,north,east);
  wallX(west,east,north);wallZ(south,north,west);
  box(hall,"ivory",southDoorX,5.24,south,2*gate,.92,.42);
  box(hall,"ochre",east,5.24,eastDoorZ,.42,.92,2*gate);
  arch(hall,(u,y,t)=>[southDoorX+u,y,south+t-.08],4.90,0,2.65,1.70,.35,.65);
  arch(hall,(u,y,t)=>[east-t+.08,y,eastDoorZ+u],4.90,0,2.65,1.70,.35,.65);
  enamelSign("MERCADO",southDoorX,5.19,south-.35);
  for(const x of [west+2.1,west+4.9,east-4.9,east-2.1]) {
    panel(hall,"cobalt",x-.94,.36,x+.94,2.22,south-.221);
    panel(hall,"tileWhite",x-.82,.49,x+.82,2.09,south-.23);
    for(const dx of [-.52,0,.52]) for(const y of [.85,1.41,1.85]) diamond(hall,"tileBlue",x+dx,y,south-.242,.19);
    panel(hall,"deepBlue",x-.76,3.02,x+.76,4.36,south-.224);
    panel(hall,"glint",x-.64,3.72,x+.64,4.23,south-.235);
    panel(hall,"cornice",x-.036,3.05,x+.036,4.31,south-.248);
  }
  ground(hall,"hallShadow",west+.20,south+.20,east-.20,north-.20,.062);
  // The two pale inlaid strips pick out the L-shaped through route from either door.
  ground(hall,"limestone",southDoorX-1.80,south-.18,southDoorX+1.80,eastDoorZ+1.80,.073);
  ground(hall,"limestone",southDoorX-1.80,eastDoorZ-1.80,east+.18,eastDoorZ+1.80,.074);
  for(const x of [-4.61,-1.39])ground(hall,"cobalt",x-.036,south-.15,x+.036,eastDoorZ-1.80,.079);
  for(const z of [-13.61,-10.39])ground(hall,"cobalt",southDoorX+1.80,z-.036,east+.15,z+.036,.079);
  // Counters sit against the closed walls, with both exit axes kept clear.
  for(const z of [-16.5,-11.2,-6.8]) {
    box(hall,"green",west+1.02,.52,z,1.36,1.04,2.8);
    box(hall,"limestone",west+1.02,1.08,z,1.50,.12,2.9);
    for(let i=0;i<4;i++)box(hall,i%2?"amber":"coral",west+1.04,1.26,z-.95+i*.60,.52,.23,.40);
  }
  for(const x of [-7.7,-2.5,2.55]){
    box(hall,"darkWood",x,1.13,north-.52,3.45,.17,.70);
    box(hall,"tileBlue",x,1.59,north-.46,3.10,.66,.16);
  }
  const ridge=-3;
  for(const side of [-1,1]) {
    const roofX=side<0?west-.38:east+.38;
    const pts=[[roofX,eave,south-.38],[roofX,eave,north+.38],[ridge,7.7,north+.38],[ridge,7.7,south-.38]];
    face(hall,"roof",pts);face(hall,"darkWood",pts.map(([x,y,z])=>[x,y-.12,z]).reverse());
  }
  for(const z of [-19.6,-15.7,-11.8,-7.9,-4.45]){
    strut(hall,"green",[west+.15,5.25,z],[east-.15,5.25,z],.16);
    for(const x of [west+.15,east-.15])strut(hall,"green",[x,5.25,z],[ridge,7.49,z],.15);
    strut(hall,"iron",[ridge,5.26,z],[ridge,7.45,z],.075);
    box(hall,"brass",ridge,4.98,z,.04,.55,.04);
    box(hall,"lamp",ridge,4.63,z,.60,.16,.36);
  }
  for(const x of [west-.16,east+.16])box(hall,"cornice",x,eave,(south+north)/2,.40,.30,north-south+.80);
  box(hall,"cornice",ridge,eave,south-.21,east-west+.75,.30,.35);
}
buildMarket();

const stair={x:13,start:-1,end:17,rise:3.6,width:7.0};
// The clinic porters mark three landings on a cobalt runner. The
// inlays follow the original tread heights and leave the stone edges bare.
function porterStep(i,y,z){
  const x=stair.x,stage=Math.floor(i/8),parcel=i%8===2;
  const paint=(mat,l,b,r,t,h)=>ground(hill,mat,x+l,z+b,x+r,z+t,y+h);
  const riser=(mat,l,r,b,t,d)=>panel(hill,mat,x+l,y-b,x+r,y-t,z-d);
  paint("relayLapis",-1.21,.098,1.21,.74,.006);
  for(const side of [-1,1]){
    const u=side*1.046;
    paint("hoistBone",u-.114,.102,u+.114,.733,.009);
    const d=(a,b)=>[x+u+a,y+.012,z+b];
    face(hill,"relayPool",[d(-.103,.423),d(0,.65),d(.103,.423),d(0,.196)]);
    paint("hoistBrass",u-.042,.368,u+.042,.475,.015);
  }
  if(parcel){
    // Tied bandage roll with the same label as the porter's shoulder bag.
    paint("hoistBrass",-.912,.106,.912,.732,.01);
    paint("relayInk",-.544,.144,.544,.692,.014);
    paint("hoistBone",-.496,.177,.496,.657,.017);
    for(const u of [-.304,.304])paint("relayLapis",u-.044,.178,u+.044,.657,.02);
    paint("hoistRed",-.051,.247,.051,.591,.02);
    paint("hoistRed",-.171,.37,.171,.472,.022);
  }else{
    for(const side of [-1,1]){
      const point=(u,v)=>[x+side*u,y+.011,z+v];
      const stripe=[point(0,.492),point(0,.633),point(.481,.366),point(.481,.225)];
      face(hill,i%2?"tileBlue":"hoistBone",side>0?stripe:stripe.reverse());
    }
  }
  if(i===0)return;
  riser(parcel?"hoistBrass":"relayLapis",-1.21,1.21,.148,.003,.006);
  for(const side of [-1,1]){
    const u=side*1.046;
    riser("hoistBone",u-.112,u+.112,.146,.006,.009);
    diamond(hill,"relayLapis",x+u,y-.076,z-.013,.063);
  }
  if(parcel){
    for(let j=0;j<=stage;j++){
      const u=(j-stage*.5)*.304;
      riser("relayInk",u-.101,u+.101,.118,.031,.01);
    }
  }else{
    for(let j=0;j<3;j++){
      const u=(j-1)*.164;
      riser("hoistBrass",u-.067,u+.067,.135,.096-j*.039,.01);
    }
  }
}

function buildStairs() {
  const count=24,run=(stair.end-stair.start)/count,riser=stair.rise/count;
  for(let i=0;i<count;i++) {
    const y=(i+.5)*riser,z=stair.start+i*run;
    ground(hill,i%6===0?"paleStone":"limestone",stair.x-stair.width/2,z,stair.x+stair.width/2,z+run,y);
    panel(hill,"granite",stair.x-stair.width/2,Math.max(.006,y-riser),stair.x+stair.width/2,y,z);
    ground(hill,"wornStone",stair.x-stair.width/2,z+.015,stair.x+stair.width/2,z+.09,y+.006);
    porterStep(i,y,z);
    for(const side of [-1,1]) {
      const edge=stair.x+side*(stair.width/2+.18);
      box(hill,"wornStone",edge,(y+.23)/2,z+run/2,.35,y+.23,run);
      if(i%4===0)box(hill,"iron",edge,y+.62,z+run/2,.075,1.10,.075);
    }
  }
  for(const edge of [stair.x-stair.width/2-.18,stair.x+stair.width/2+.18]) {
    strut(hill,"iron",[edge,1.18,stair.start],[edge,stair.rise+1.18,stair.end],.085);
  }
}
buildStairs();

function terrace(x0,z0,x1,z1,y) {
  box(hill,"granite",(x0+x1)/2,y/2,(z0+z1)/2,x1-x0,y,z1-z0);
  ground(hill,"limestone",x0,z0,x1,z1,y+.015);
  for(let z=z0+.35;z<z1-.3;z+=2.15)ground(hill,"wornStone",x0,z,x1,z+.038,y+.023);
}
terrace(-21.5,17,16.5,30,3.6);
function stoneRosette(m,x,z,y,r) {
  for(let i=0;i<16;i++){
    const a=i*Math.PI/8,b=(i+1)*Math.PI/8,t=(a+b)/2;
    const pt=(angle,rad)=>[x+rad*Math.cos(angle),y,z+rad*Math.sin(angle)];
    face(m,"basalt",[pt(a,r),pt(b,r),pt(b,r-.16),pt(a,r-.16)].reverse());
    if(i%2===0)face(m,"basaltLight",[[x,y,z],pt(b,r*.26),pt(t,r*.85),pt(a,r*.26)]);
  }
}
stoneRosette(hill,13,22,3.63,2.65);
// Gently rising western street. The retaining wall makes its height legible from the lower lane.
function slopedStreet(x0,x1,z0,z1,base,top) {
  face(hill,"wornStone",[[x0,base+.018,z0],[x0,top+.018,z1],[x1,top+.018,z1],[x1,base+.018,z0]]);
  for(const x of [x0,x1]){
    face(hill,"granite",[[x,0,z0],[x,top,z1],[x,0,z1]]);
    face(hill,"paleStone",[[x,base+.03,z0],[x,top+.03,z1],[x+.13,top+.03,z1],[x+.13,base+.03,z0]]);
  }
}
slopedStreet(-21.5,-14.5,-1,17,0,3.6);
for(const x of [-18.72,-17.28]) {
  face(hill,"iron",[[x-.05,.042,-1],[x-.05,3.642,17],[x+.05,3.642,17],[x+.05,.042,-1]]);
}
// Retaining stone is visible from the lower connecting lane beneath the miradouro.
for(let i=0;i<5;i++) {
  const x=-11.8+i*4.24;
  box(hill,"wornStone",x,1.72,16.93,.39,3.44,.20);
  box(hill,"cornice",x,3.38,16.90,.54,.19,.28);
}

const lantern=part("street-lantern");
box(lantern,"granite",0,.16,0,.44,.32,.44);
box(lantern,"green",0,1.72,0,.105,3.05,.105);
box(lantern,"brass",0,3.19,0,.34,.12,.34);
box(lantern,"lamp",0,3.48,0,.31,.48,.31);
for(const x of [-.168,.168])for(const z of [-.168,.168])box(lantern,"iron",x,3.49,z,.035,.54,.035);
hippedRoof(lantern,0,0,3.76,.57,.53,.25);
const lanternSites=[[-12.55,0,-20.1],[6.55,0,-20.1],[9.18,0,-1],[15.9,3.6,18.1],[-20.5,3.6,28.8]];
for(const [x,y,z] of lanternSites)place(lantern,x,y,z);

// The lookout is a belvedere, open at eye level, with an octagonal copper crown.
const belvedere=part("miradouro-lantern");
function ringPoint(x,y,z,r,i,n){const a=2*Math.PI*i/n+Math.PI/8;return[x+r*Math.cos(a),y,z+r*Math.sin(a)];}
for(let i=0;i<8;i++) {
  const p=ringPoint(0,0,0,1.29,i,8);
  box(belvedere,"cornice",p[0],1.6,p[2],.22,3.20,.22);
  box(belvedere,"paleStone",p[0],3.12,p[2],.37,.20,.37);
  const next=ringPoint(0,3.25,0,1.46,i+1,8),cur=ringPoint(0,3.25,0,1.46,i,8);
  strut(belvedere,"cornice",cur,next,.22);
  face(belvedere,i%2===0?"green":"sage",[ringPoint(0,3.33,0,1.73,i,8),ringPoint(0,3.33,0,1.73,i+1,8),ringPoint(0,4.25,0,.58,i+1,8),ringPoint(0,4.25,0,.58,i,8)]);
  face(belvedere,"green",[ringPoint(0,4.25,0,.58,i,8),ringPoint(0,4.25,0,.58,i+1,8),[0,4.78,0]]);
}
box(belvedere,"brass",0,5.03,0,.055,.56,.055);
place(belvedere,0,3.6,27.6);

// Rooflines terrace back from the squares. More distant houses use the same
// architectural language at a lower level of detail.
const lots=[
  ["rua-rosa",8.0,6.2,2,"rose","green",false],
  ["casa-do-azulejo",8.6,6.2,2,"ivory","blueShutter",true],
  ["pensao-amarela",7.4,6.3,3,"ochre","green",false],
  ["oficina-verde",7.4,5.8,1,"sage","green",true],
  ["casa-do-sol",7.8,6.0,2,"coral","blueShutter",false]
];
const houses=lots.map(lot=>house(...lot));
const frontages=[
  [0,-27,0,-26,-Math.PI/2],[2,-27,0,-17.8,-Math.PI/2],
  [1,-27,0,-9.2,-Math.PI/2],[3,-27,0,-1.1,-Math.PI/2],
  [4,27,0,-24.6,Math.PI/2],[3,27,0,-16.4,Math.PI/2],[1,27,0,-8.1,Math.PI/2],
  [2,27,0,.5,Math.PI/2],[0,27,3.6,20.1,Math.PI/2],[4,27,3.6,28.5,Math.PI/2],
  [3,-8,0,1.2,0],[0,1.1,0,1.2,0],
  [0,-9,3.6,34.7,0],[2,.1,3.6,34.7,0],[1,9,3.6,34.7,0],[4,18.2,3.6,34.7,0],
  [3,-27,0,8.0,-Math.PI/2],[0,-27,0,16.8,-Math.PI/2],[4,-27,0,25.3,-Math.PI/2]
];
export const sceneryBlocks=[];
for(const [index,[model,x,y,z,angle]] of frontages.entries()){
  place(houses[model],x,y,z,angle);
  const [,width,depth,levels]=lots[model];
  const w=angle===0?width:depth,d=angle===0?depth:width;
  if(y>0)box(hill,"granite",x,y/2,z,w,y,d);
  sceneryBlocks.push({id:"lisbon-frontage-"+(index+1),kind:"building",x,z,w,d,h:y+3.25+levels*2.72+1.35});
}
for(const [i,[x,y,z]] of lanternSites.entries())sceneryBlocks.push({id:"lisbon-lamp-"+(i+1),kind:"post",x,z,w:.44,d:.44,h:y+3.96});
for(let i=0;i<8;i++){
  const [x,,z]=ringPoint(0,0,27.6,1.29,i,8);
  sceneryBlocks.push({id:"lisbon-belvedere-post-"+(i+1),kind:"post",x,z,w:.22,d:.22,h:6.8});
}

// Stationary single-car elétrico. Paired axles, clerestory, varnished window
// division and trolley pole give the car its silhouette from across the square.
const car=part("electrico");
box(car,"iron",0,.43,0,1.92,.38,6.64);
box(car,"tram",0,1.09,0,2.16,.95,7.05);
box(car,"ivory",0,2.02,0,2.12,1.04,6.94);
for(const side of [-1,1]) {
  for(let i=0;i<6;i++){
    const z=-2.63+i*1.05;
    box(car,"darkWood",side*1.067,2.06,z,.042,.88,.94);
    box(car,"glass",side*1.096,2.07,z,.023,.69,.76);
    box(car,"glint",side*1.11,2.34,z,.015,.08,.71);
  }
  box(car,"darkWood",side*1.09,1.52,0,.07,.09,7.00);
  for(const z of [-2.13,2.13])box(car,"soot",side*.89,.36,z,.35,.65,.70);
}
for(const end of [-1,1]){
  const z=end*3.49;
  for(const x of [-.64,0,.64])box(car,"glass",x,2.07,z,.52,.72,.035);
  box(car,"brass",0,1.14,end*3.55,.39,.39,.14);
  box(car,"lamp",0,1.14,end*3.63,.25,.25,.025);
  box(car,"darkWood",0,2.63,end*3.32,1.16,.27,.14);
}
box(car,"ivory",0,2.61,0,2.38,.17,7.35);
box(car,"roofShade",0,2.82,0,1.50,.28,5.66);
strut(car,"iron",[0,2.98,-1.3],[0,4.47,2.45],.069);
place(car,-21.9,0,-25.7);
tramTrack(-21.9,-36,-21.4);
sceneryBlocks.push({id:"lisbon-parked-electrico",kind:"tram",x:-21.9,z:-25.7,w:2.38,d:7.35,h:2.96});

function skylineHouse(x,z,y,w,d,h,mat) {
  box(river,mat,x,y+h/2,z,w,h,d);
  hippedRoof(river,x,z,y+h,w+.25,d+.26,1.24);
  for(const offset of [-.26,.26])panel(river,"blueShutter",x+w*offset-.45,y+h-2.05,x+w*offset+.45,y+h-.82,z-d/2-.012);
}
for(let i=0;i<11;i++){
  const z=40+(i%3)*5.6,x=-44+i*8.7,y=2.1+Math.sin(i*.48)*2;
  skylineHouse(x,z,y,7.3,5.8,5.8+(i%4)*1.6,["ochre","ivory","rose","sage"][i%4]);
  if(i%2===0)skylineHouse(x-2,z+13,y+3.7,8.8,6.4,6.2,"ivory");
}
// A distant hill chapel is visible above the upper street's roofs.
box(river,"ivory",12,13.0,52,4.8,18.4,4.5);
box(river,"cornice",12,21.6,52,5.6,.60,5.10);
for(const x of [10.25,13.75])for(const z of [50.4,53.6])box(river,"ivory",x,23.2,z,.73,3.08,.73);
hippedRoof(river,12,52,24.88,5.6,5.30,2.75);
box(river,"brass",12,27.91,52,.12,.85,.12);

ground(river,"sea",-137,-148,137,-38.4,-.51);
for(let i=0;i<30;i++) {
  const x=-89+(i*31%175),z=-48-(i*13%77);
  ground(river,i%3===0?"foam":"farSea",x,z,x+2.1+i%4,z+.09,-.47);
}
for(let i=0;i<3;i++){
  const x=[-23,17,49][i],z=[-69,-81,-65][i],h=[6.8,5.9,7.9][i];
  box(river,"deepBlue",x,-.28,z,3.5,.48,.97);
  box(river,"darkWood",x,.48*h,z,.065,h,.065);
  face(river,"sail",[[x-.10,.63,z],[x-.10,h-.1,z],[x-2.84,.63,z]]);
  face(river,"ivory",[[x+.10,.75,z],[x+1.98,.75,z],[x+.10,h*.74,z]]);
}
for(let i=0;i<14;i++){
  const x=-143+i*22,z=-126,peak=4.3+2.9*Math.sin(i*1.42)+1.9*Math.cos(i*.73);
  face(river,"farHill",[[x,-.55,z],[x+22,-.55,z],[x+22,4.3+2.9*Math.sin((i+1)*1.42)+1.9*Math.cos((i+1)*.73),z],[x,peak,z]]);
}

export const worldScene={
  materials,meshes,instances,
  lighting:{direction:[-.46,.82,-.34],color:"#ffe5ba",ambient:"#ccd9e2"}
};
