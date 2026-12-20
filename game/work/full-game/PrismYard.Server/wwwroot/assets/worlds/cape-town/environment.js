// Cape Town harbour market — original environment by UX/UI 05. Metres, +Y up.
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

const limestone=(color,cell=0,metres=1.85)=>({color,surface:{kind:"limestone",cell,metres,strength:.57,roughness:.90,specular:.05}});
const paintedIron=color=>({color,surface:{kind:"brushed-metal",cell:2,metres:1.38,strength:.35,roughness:.53,specular:.23}});
const timber=color=>({color,surface:{kind:"limestone",cell:3,metres:.92,strength:.57,roughness:.83,specular:.07}});
const detailSurface=(color,file,kind,metres,strength,roughness,specular)=>({
  color, surface:{kind,metres,strength,roughness,specular,tileUrl:new URL(file,import.meta.url).href}
});
const headlandSurface=color=>detailSurface(color,"./weathered-sandstone.png","limestone",26,.64,.91,.025);
const waterSurface=color=>detailSurface(color,"./harbour-chop.png","wet-tile",10.7,.99,.31,.30);
const zincSurface=color=>detailSurface(color,"./rolled-zinc.png","brushed-metal",3.76,.79,.65,.20);
const materials={
  ridgeFace:headlandSurface("#b3a89a"),headlandScrub:headlandSurface("#8a9386"),
  tidalWater:waterSurface("#407f85"),launchBlue:paintedIron("#386775"),coastalSlope:detailSurface("#9fa69b","./weathered-sandstone.png","limestone",39,.20,.93,.02),
  warmPaver:limestone("#ad826a",1,.85),wornPaver:limestone("#a67e68",1,.85),
  quayStone:limestone("#aaa49a"),setts:limestone("#8a8d84"),stoneLight:limestone("#b9b3a2"),
  mortar:limestone("#746f67"),stoneShade:limestone("#837f75"),street:limestone("#8b8477"),
  lime:limestone("#ecdcc0",1),apricot:limestone("#cf9071",1),harbourBlue:limestone("#849fa1",1),
  mint:limestone("#aab7a1",1),sunWall:limestone("#ddbb85",1),whitewash:limestone("#efe4c9",1),
  brick:limestone("#af7056",1),brickEnd:limestone("#c08969",1),shadowPlaster:limestone("#aa9b83",1),
  roof:paintedIron("#647779"),roofLight:paintedIron("#889495"),roofEdge:paintedIron("#414e51"),
  rail:paintedIron("#3b5858"),dustyIron:paintedIron("#688583"),oxblood:paintedIron("#914c40"),
  copper:paintedIron("#ba8254"),bolt:paintedIron("#a8a799"),tar:{color:"#44474a"},
  oak:timber("#a3835b"),cedar:timber("#805c42"),endGrain:timber("#ba9064"),
  deepWindow:{color:"#425b61"},skyWindow:{color:"#7b9c9c"},canvas:{color:"#d8b46c"},
  canvasShade:{color:"#aa814d"},sail:{color:"#e3d9be"},sea:{color:"#578786"},
  waterLight:{color:"#79a2a0"},waterDeep:{color:"#456e74"},citrus:{color:"#dca147"},
  leaf:{color:"#667958"},chalk:{color:"#dfd5b8"},inside:{color:"#867f72"},
  fynbos:{color:"#74847c"},talusShade:{color:"#727e83"},deepBed:{color:"#737982"},
  shale:{color:"#88868a"},warmBed:{color:"#b2a090"},paleBed:{color:"#a6a5a0"},
  sandstone:{color:"#aca297"},coolStone:{color:"#83878b"},rockFace:{color:"#999899"},
  inlet0:{color:"#326674"},inlet1:{color:"#3e727b"},inlet2:{color:"#4b7e85"},
  inlet3:{color:"#5b8d91"},inlet4:{color:"#729e9c"},inlet5:{color:"#83a8a3"},
  quayShade:{color:"#385e65"},waterSilver:{color:"#acc1b7"},wake:{color:"#8eaeaa"},
  wetStone:limestone("#697575"),saltPatina:limestone("#c3b8a3",1),oxide:paintedIron("#805b4d"),
  netGreen:paintedIron("#53736b"),ticketIvory:limestone("#e1cfaa",1),
  mountainDeep:{color:"#727d87"},mountainMid:{color:"#899397"},mountainSun:{color:"#a7a7a0"},
  cliff:{color:"#8f9192"},cliffDark:{color:"#79838a"},seam:{color:"#aaa6a0"},
  scrub:{color:"#889992"},foothill:{color:"#84968f"},skyHouses:{color:"#c7b9a4"}
};

const faceXZ=(m,mat,x0,z0,x1,z1,y)=>face(m,mat,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);

function mountain() {
  const m=mesh("cape-table-ridge");
  // Split buttresses share their vertices with the crown and the talus below.
  // The long upper shelf remains recognisable between the two broken shoulders.
  const profile=[[-88,4],[-76,8],[-67,13],[-60,22],[-54,16],[-45,20],[-39,29],
    [-31,32],[-27,36],[-21,36.4],[-13,36.1],[-3,36.6],[6,36.1],[16,35.8],
    [23,34.9],[28,29.2],[35,27],[42,19],[49,20],[56,15],[64,14],[74,8],[89,3]];
  const spine=[];
  for(let i=1;i<profile.length;i++) {
    const [x0,h0]=profile[i-1],[x1,h1]=profile[i];
    const steps=Math.ceil((x1-x0)/3.2);
    for(let j=0;j<steps;j++) {
      const t=j/steps;
      spine.push([x0+(x1-x0)*t,h0+(h1-h0)*t+.23*Math.sin(i*6+j*4.1)]);
    }
  }
  spine.push(profile.at(-1));
  // Sample the talus and wind-cut buttresses on staggered slopes. The last
  // vertex of every column is the surveyed skyline of the accepted model.
  const levels = [0,.15,.29,.43,.56,.68,.78,.87,.94,1];
  const columns = spine.map(([x,h],i) => {
    const notch = Math.sin(i*2.23)*1.20 + Math.cos(i*.73)*2.12;
    const crown = 93 + notch + 2.2*Math.sin(x*.07) + .15;
    return levels.map((level,row) => {
      if (level === 1) return [x,h,crown];
      const f = level + .048*Math.sin(Math.PI*level)*Math.sin(x*.23 + row*1.76);
      const bend = Math.sin(Math.PI*f);
      const gully = Math.pow(.5+.5*Math.sin(x*.182+2.4*f+.65*Math.sin(x*.069-5*f)),3);
      const fan = 3.6*Math.sin(x*.075)+1.9*Math.cos(x*.186);
      const toe = 62+fan-3.1*Math.cos(x*.043);
      const upper = Math.max(0,(f-.42)/.58);
      const setback = (crown-toe)*(.82*(1-Math.pow(1-f,2.1))+.18*f);
      const fractured = Math.cos(x*.29+f*4.8)*Math.sin(x*.119-7.4*f);
      const xx = x + bend*(2.1*Math.sin(x*.091+3*f)+.9*Math.cos(x*.21-f));
      const yy = -3+(h+3)*f + bend*(1.35*Math.sin(x*.083+4.5*f)+.72*fractured);
      const zz = toe+setback+bend*(8.1*gully-2.7*fractured-1.4*upper);
      return [xx,yy,zz];
    });
  });
  for (let i=1;i<columns.length;i++) {
    const a=columns[i-1], b=columns[i], x=spine[i][0];
    for (let j=0;j<levels.length-1;j++) {
      const f=(levels[j]+levels[j+1])*.5;
      const drainage=.5+.5*Math.sin(x*.182+f*2.4+.65*Math.sin(x*.069-5*f));
      const vegetation=.22+.12*Math.cos(x*.112)+.074*Math.sin(x*.31)+.1*drainage;
      const material = f<vegetation ? "headlandScrub" : "ridgeFace";
      face(m,material,[a[j],a[j+1],b[j+1]]);
      face(m,material,[a[j],b[j+1],b[j]]);
    }
    const top=levels.length-1;
    const back=p=>[p[0],p[1]-.6,p[2]+4.85];
    face(m,"ridgeFace",[a[top],back(a[top]),back(b[top]),b[top]]);
  }
  // Neighbouring faces share source points. Transform each output slot from
  // the original coordinates so a shared cliff edge is transformed only once.
  m.vertices=m.vertices.map(([x,y,z])=>[x*1.04-37,y*1.14,z]);
  return m;
}

function gable(m,x,z,width,eaves,ridge,wall) {
  face(m,wall,[[x-width/2,eaves,z],[x,ridge,z],[x+width/2,eaves,z]]);
}

function roofs(m,x,z,width,depth,eaves,rise) {
  const near=z-depth/2,far=z+depth/2;
  for(const sign of [-1,1]) {
    const edge=x+sign*width/2, peak=eaves+rise;
    const sheet=[[edge,eaves,near],[edge,eaves,far],[x,peak,far],[x,peak,near]];
    face(m,sign<0?"roofLight":"roof",sign<0?sheet:sheet.reverse());
    strut(m,"roofEdge",[edge,eaves,near],[edge,eaves,far],.095);
    for(let zz=near+.36;zz<far;zz+=.96) strut(m,"roofLight",[edge,eaves+.018,zz],[x,peak+.018,zz],.028);
  }
  strut(m,"roofEdge",[x,eaves+rise,near],[x,eaves+rise,far],.085);
}

function crane(m,x,z,height,reach) {
  for(const dx of [-1.15,1.15]) for(const dz of [-1.05,1.05])
    strut(m,"roofEdge",[x+dx,0,z+dz],[x+dx*.70,height,z+dz*.70],.20);
  for(let y=1;y<height-1;y+=2.5) {
    for(const side of [-1,1]) {
      strut(m,"dustyIron",[x-1,y,z+side],[x+1,y+2.4,z+side],.09);
      strut(m,"dustyIron",[x+1,y,z+side],[x-1,y+2.4,z+side],.09);
    }
  }
  box(m,"oxblood",x-.8,height+.4,z,2.6,1.4,2.1);
  box(m,"deepWindow",x-1.0,height+.62,z-1.07,1.5,.55,.04);
  strut(m,"copper",[x-3.8,height+1.25,z],[x+reach,height+4.2,z],.19);
  strut(m,"roofEdge",[x-3.8,height+2.45,z],[x+reach,height+4.8,z],.14);
  for(let i=0;i<9;i++) {
    const t=i/9, u=(i+1)/9;
    strut(m,"dustyIron",[x-3.8+(reach+3.8)*t,height+1.25+2.95*t,z],
      [x-3.8+(reach+3.8)*u,height+2.45+2.35*u,z],.09);
  }
  strut(m,"roofEdge",[x+reach,height+4.20,z],[x+reach,height-1.2,z],.042);
  box(m,"copper",x+reach,height-1.3,z,.23,.32,.18);
}

// The texture carries the capillary ripples. This wider mesh supplies the slow
// crossing swells and their normals, using one uninterrupted water material.
function inlet(m) {
  const shore=-23.12, west=-72, south=-47, north=48;
  const columns=18, rows=32;
  const knot=(i,j)=>{
    const x=west+(shore-west)*i/columns+(i>0&&i<columns?.68*Math.sin(i*3.1+j*2.17):0);
    const z=south+(north-south)*j/rows+(j>0&&j<rows?.53*Math.sin(i*2.52+j*1.33):0);
    return [x,-.331+.022*Math.sin(.32*x+.27*z)+.014*Math.sin(.61*z-.12*x),z];
  };
  for(let j=0;j<rows;j++)for(let i=0;i<columns;i++){
    const a=knot(i,j),b=knot(i,j+1),c=knot(i+1,j+1),d=knot(i+1,j);
    face(m,"tidalWater",[a,b,c]);
    face(m,"tidalWater",[a,c,d]);
  }
}
const highlights=Array.from({length:26},(_,i)=>({
  x:-25-(i*7.31)%28,z:-35+(i*5.97)%73,phase:i*1.83,width:.7+(i%5)*.38
}));
function waterHighlights(camera,now) {
  if(!camera||camera.x>6)return [];
  const t=now*.0007, faces=[];
  for(const h of highlights){
    const d=Math.hypot(camera.x-h.x,camera.z-h.z);
    if(d>49)continue;
    const wave=Math.sin(t+h.phase),x=h.x+.28*wave,z=h.z+.12*Math.cos(t*.8+h.phase);
    const gaze=Math.atan2(h.x-camera.x,h.z-camera.z);
    const opacity=(.09+.18*(.5+.5*Math.sin(t*.67+h.phase+gaze*2.1)))*(1-d/62);
    faces.push({color:[192,211,201],opacity,points:[[x,-.264,z],[x+h.width*.42,-.264,z+.095],
      [x+h.width,-.264,z+.055],[x+h.width*.52,-.264,z-.032]]});
  }
  return faces;
}

// A small working basin beyond the south edge is framed by the hall door and
// again by the terrace rail. Its wharf, boat and hillside are real geometry.
function southBasin(m) {
  faceXZ(m,"tidalWater",-73,-94,61,-36.02,-.38);
  box(m,"wetStone",1,-.27,-36.20,65,.83,.62);
  for(const x of [-16.2,-6.2,6.6,17.5]){
    box(m,"rail",x,.40,-36.05,.19,.62,.21);
    box(m,"dustyIron",x,.73,-36.05,.40,.10,.29);
  }
  // A blue-hulled fishing launch alongside the timber jetty.
  const bx=-2.6,bz=-43.9;
  const stations=[[-5.9,.10,1.13],[-4.6,1.06,.88],[-2.4,1.48,.83],[2.6,1.54,.82],[4.6,1.18,.99],[5.45,.62,1.06]];
  const hullPoint=(s,side,y,span=1)=>[bx+s[0],y,bz+side*s[1]*span];
  for(let i=1;i<stations.length;i++) {
    const a=stations[i-1],b=stations[i];
    face(m,"oak",[hullPoint(a,1,a[2]),hullPoint(b,1,b[2]),hullPoint(b,-1,b[2]),hullPoint(a,-1,a[2])]);
    for(const side of [-1,1]){
      face(m,"launchBlue",[hullPoint(a,side,-.39,.70),hullPoint(b,side,-.39,.70),hullPoint(b,side,b[2]),hullPoint(a,side,a[2])]);
      face(m,"sail",[hullPoint(a,side,a[2]-.17,1.006),hullPoint(b,side,b[2]-.17,1.006),hullPoint(b,side,b[2]-.10,1.006),hullPoint(a,side,a[2]-.10,1.006)]);
      strut(m,"oak",hullPoint(a,side,a[2]),hullPoint(b,side,b[2]),.074);
    }
  }
  box(m,"saltPatina",bx+1.2,1.67,bz,2.87,1.72,1.90);
  box(m,"roof",bx+1.2,2.59,bz,3.21,.13,2.15);
  for(const x of [-.84,0,.84])box(m,"deepWindow",bx+1.2+x,2.04,bz+.963,.70,.63,.042);
  strut(m,"endGrain",[bx-1.3,.85,bz],[bx-1.44,5.71,bz],.095);
  strut(m,"rail",[bx-1.46,5.28,bz],[bx-4.78,.99,bz+.62],.033);
  strut(m,"rail",[bx-1.41,5.51,bz],[bx+4.88,1.15,bz-.82],.034);
  for(const x of [-4.3,-2.8,3.3])box(m,"oxide",bx+x,1.07,bz+.98,.58,.42,.50);
  box(m,"oak",-5.1,.33,-40.55,19,.28,1.45);
  for(let x=-13.9;x<4;x+=2.23)box(m,"cedar",x,-.10,-39.96,.21,1.34,.24);
  // Raised quay and tidal courses tie the far warehouses to the waterline.
  box(m,"wetStone",3,-.155,-70.5,81,1.29,18);
  box(m,"quayStone",3,.53,-70.5,81,.10,18.16);
  for(let x=-34;x<42;x+=5.2)box(m,"oxide",x,.13,-61.43,.14,.70,.15);
  for(const [x,z,w,h,wall] of [[-24,-64,12,3.9,"harbourBlue"],[15,-69,13,4.7,"saltPatina"],[30,-65,10,3.8,"apricot"]]){
    box(m,wall,x,h/2,z,w,h,6);
    roofs(m,x,z,w+.42,6.55,h,1.65);
    gable(m,x,z+3.015,w,h,h+1.55,wall);
    for(let dx=-w*.35;dx<w*.45;dx+=2.0)box(m,"deepWindow",x+dx,h*.57,z+3.04,1.13,1.17,.054);
  }
  // Muted far shore behind the boat and shed roofs.
  for(let i=0;i<45;i++){
    const edge=k=>{
      const x=-116+k*5.2;
      return [x,3.6+3.2*Math.sin(x*.074)+4.1*Math.cos(x*.041)+1.16*Math.cos(x*.275),-87+2.8*Math.sin(x*.091)];
    };
    const a=edge(i),b=edge(i+1);
    face(m,"coastalSlope",[a,b,[b[0],-.48,b[2]+3],[a[0],-.48,a[2]+3]]);
  }
}

function marketRoofPanels(m) {
  // Overlapping zinc sheets catch side light above the east door. The vents
  // follow the roof slope and are visible both from the ramp and the quay.
  for(const side of [-1,1]){
    for(let z=-8.22;z<8.28;z+=1.39){
      strut(m,"roofEdge",[0,6.823,z],[side*7.42,4.532,z],.049);
    }
    for(const z of [-3.60,3.15]){
      const x=side*3.66,y=5.70;
      box(m,"roofEdge",x,y+.12,z,.81,.29,1.24);
      box(m,"roof",x,y+.34,z,.99,.14,1.43);
      for(const off of [-.37,0,.37])box(m,"dustyIron",x,y+.19,z+off,.85,.049,.16);
    }
  }
}

function harbourHorizon() {
  const m=mesh("cape-working-harbour");
  inlet(m);
  southBasin(m);
  faceXZ(m,"tidalWater",-88,48,89,74,-.75);
  for(let i=0;i<52;i++) {
    const x=-80+(i*31.7)%159,z=50+(i*3.97)%19;
    faceXZ(m,i%3===0?"waterDeep":"waterLight",x,z,x+1.3+(i%4),z+.06,-.73);
  }
  for(const [x,z,w,h,wall] of [[-40,55,11,4,"harbourBlue"],[-26,58,9,3.5,"sunWall"],[35,59,13,4.5,"lime"],[48,60,8,3.6,"apricot"]]) {
    box(m,wall,x,h/2,z,w,h,6);
    gable(m,x,z-3.01,w,h,h+1.75,wall);
    roofs(m,x,z,w+.45,6.5,h,1.75);
    for(let xx=x-w*.34;xx<x+w*.45;xx+=1.8)
      box(m,"deepWindow",xx,h*.64,z-3.025,1.02,1.2,.035);
  }
  crane(m,-33,48,10.4,8);
  crane(m,28,52,8.8,-7.6);
  // A curved hull with a raised stem and stern reads against the pale quay.
  const x=-12,z=53;
  for(const sign of [-1,1]) {
    const sheer=[[-7,.80,0],[-5,.31,1.15],[-2.1,.16,1.62],[3.8,.21,1.49],[6,.52,.98],[6.95,.71,0]];
    for(let i=1;i<sheer.length;i++){
      const [a,ay,aw]=sheer[i-1],[b,by,bw]=sheer[i];
      const point=(along,y,wide)=>[x+along,y,z+sign*wide];
      face(m,"harbourBlue",[point(a,ay,aw),point(b,by,bw),point(b,-.62,bw*.76),point(a,-.62,aw*.76)]);
      strut(m,"oak",point(a,ay,aw),point(b,by,bw),.095);
    }
  }
  box(m,"lime",x+2.3,.77,z,2.15,1.14,1.9);
  box(m,"deepWindow",x+2.3,.98,z-.963,1.69,.43,.03);
  strut(m,"cedar",[x-.9,-.1,z],[x-.9,7.4,z],.14);
  for(const xx of [-6.2,5.55]) strut(m,"roofEdge",[x+xx,.56,z],[x-.9,7.12,z],.037);
  return m;
}

function marketSign(m) {
  const letters={
    M:[[[0,0],[0,1],[.5,.4],[1,1],[1,0]]], A:[[[0,0],[.5,1],[1,0]],[[.2,.41],[.8,.41]]],
    R:[[[0,0],[0,1],[.73,1],[1,.80],[.77,.52],[0,.52]],[[.52,.52],[1,0]]],
    K:[[[0,0],[0,1]],[[1,1],[0,.43],[1,0]]], E:[[[1,1],[0,1],[0,0],[1,0]],[[0,.51],[.84,.51]]],
    T:[[[0,1],[1,1]],[[.5,1],[.5,0]]]
  };
  box(m,"rail",0,3.99,-8.33,4.80,.67,.16);
  for(const y of [3.69,4.29]) box(m,"copper",0,y,-8.419,4.65,.028,.025);
  [..."MARKET"].forEach((letter,i)=>{
    const at=([u,v])=>[-1.99+i*.69+u*.41,3.785+v*.41,-8.435];
    for(const stroke of letters[letter])for(let j=1;j<stroke.length;j++)
      strut(m,"chalk",at(stroke[j-1]),at(stroke[j]),.045,.032);
  });
}

function endWindow(m,z) {
  const front=Math.sign(z), y=4.43, eave=4.50, rise=2.22;
  const roofY=x=>eave+rise*(1-Math.abs(x)/7.24);
  for (const sign of [-1,1]) {
    const x0=sign*4.5,x1=sign*7.23;
    face(m,"whitewash",[[x0,y,z],[x0,roofY(x0),z],[x1,eave,z],[x1,y,z]]);
    face(m,"lime",[[0,5.40,z],[0,roofY(0),z],[x0,roofY(x0),z],[x0,5.40,z]]);
    strut(m,"rail",[x1,eave,z+front*.025],[0,roofY(0),z+front*.025],.103);
  }
  for(const h of [4.46,4.94,5.39]) box(m,"rail",0,h,z,9,.055,.085);
  for(let x=-4.48;x<=4.48;x+=.745) box(m,"dustyIron",x,4.93,z,.047,.93,.074);
}

// The infilled arches sit in the outer bays. Their sills continue as glazed
// dado tiles inside the front wall; both sides of the door stay clear.
function marketFrontBays(m) {
  for (const sign of [-1, 1]) {
    const centre = sign * 5.59;
    const spring = 2.13;
    const radius = .77;
    const archPoint = (r, angle, z) => [centre + r * Math.cos(angle), spring + r * Math.sin(angle), z];
    box(m, "deepWindow", centre, 1.71, -8.31, 1.53, .86, .10);
    for (let panel = 0; panel < 3; panel++) {
      box(m, panel === 0 ? "harbourBlue" : "skyWindow", centre - .49 + panel * .49, 1.76, -8.372, .43, .64, .035);
    }
    for (let segment = 0; segment < 11; segment++) {
      const a = segment * Math.PI / 11;
      const b = (segment + 1) * Math.PI / 11;
      face(m, "deepWindow", [[centre, spring, -8.362], archPoint(radius, a, -8.362), archPoint(radius, b, -8.362)]);
      face(m, segment % 3 === 1 ? "brickEnd" : "brick", [
        archPoint(radius + .015, a + .008, -8.401), archPoint(radius + .20, a + .008, -8.401),
        archPoint(radius + .20, b - .008, -8.401), archPoint(radius + .015, b - .008, -8.401)
      ]);
      if (segment % 2 === 1) strut(m, "dustyIron", [centre, spring, -8.383], archPoint(radius, a, -8.383), .029);
    }
    for (const dx of [-.865, .865]) box(m, "brickEnd", centre + dx, 1.70, -8.35, .17, .86, .11);
    box(m, "stoneLight", centre, 1.23, -8.37, 2.03, .13, .24);
    for (let row = 0; row < 3; row++) {
      for (let col = 0; col < 4; col++) {
        const x = centre + (col - 1.5) * .52;
        box(m, (row + col) % 3 ? "quayStone" : "wetStone", x, .12 + row * .212, -8.31, .503, .195, .105);
      }
    }
    const innerCentre = sign * 4.51;
    box(m, "stoneShade", innerCentre, .56, -7.735, 4.56, 1.09, .09);
    for (let tile = 0; tile < 13; tile++) {
      const x = innerCentre + (tile - 6) * .335;
      box(m, tile % 4 === 0 ? "netGreen" : "ticketIvory", x, .91, -7.677, .321, .22, .043);
    }
    box(m, "oak", innerCentre, 1.105, -7.651, 4.53, .088, .14);
  }
}

function shedDoor(m) {
  marketSign(m);
  marketFrontBays(m);
  for(const sign of [-1,1]) {
    const x=sign*3.03;
    box(m,"dustyIron",x,1.76,-8.291,1.99,3.46,.073);
    for(const dx of [-.91,.91])box(m,"rail",x+dx,1.75,-8.341,.08,3.4,.05);
    for(const y of [.14,1.65,2.88,3.36])box(m,"rail",x,y,-8.344,1.90,.081,.054);
    for(let i=0;i<6;i++)box(m,"roofLight",x-.81+i*.32,1.26,-8.336,.022,2.39,.018);
    box(m,"deepWindow",x,2.77,-8.342,1.64,.67,.03);
    for(const dx of [-.42,0,.42])box(m,"dustyIron",x+dx,2.77,-8.369,.034,.67,.02);
    strut(m,"rail",[x-.84,.23,-8.353],[x+.84,1.57,-8.353],.072,.040);
    box(m,"copper",x-sign*.77,1.04,-8.391,.042,.27,.055);
    // The oblique lane passes close to both shutters. Set the oak, rails
    // and brace in separate rebates so the grain remains visible.
    const north=sign>0, zz=3+sign*3.03;
    const plank=north?7.2525:7.2582, rail=north?7.255:7.2682, brace=north?7.256:7.2702;
    box(m,"oak",plank,1.75,zz,north?.003:.0146,3.44,1.98);
    for(const dz of [-.88,.88])box(m,"cedar",rail,1.74,zz+dz,north?.004:.009,3.41,.095);
    for(const y of [.20,1.84,3.30])box(m,"cedar",rail,y,zz,north?.004:.01,.095,1.89);
    strut(m,"cedar",[brace,.30,zz-.84],[brace,1.76,zz+.84],north?.006:.014,.07);
  }
  box(m,"rail",0,3.55,-8.335,8.45,.087,.09);
  box(m,"rail",7.336,3.56,3,.09,.088,8.46);
  for(const x of [-6.55,-4.60,4.60,6.55]) {
    const zz=-8.275;
    box(m,"shadowPlaster",x,.36,zz,.29,.68,.055);
    box(m,"stoneLight",x,2.30,zz,.245,3.26,.055);
    box(m,"whitewash",x,4.18,zz,.42,.28,.09);
  }
}

function produce(m,x,z) {
  for(let i=0;i<3;i++) {
    const zz=z+(i-1)*1.49;
    box(m,"endGrain",x,1.055,zz,1.59,.105,1.30);
    for(const side of [-1,1]) {
      box(m,"oak",x+side*.78,1.17,zz,.06,.17,1.31);
      box(m,"oak",x,1.17,zz+side*.64,1.56,.17,.06);
    }
    for(let u=0;u<5;u++)for(let v=0;v<4;v++) {
      const xx=x+(u-2)*.27+.032*Math.sin(u+4*v), pz=zz+(v-1.5)*.265;
      const p=[xx,1.37,pz], sy=1.22,r=.132;
      const equator=Array.from({length:6},(_,k)=>[xx+r*Math.cos(k*Math.PI/3),sy,pz+r*Math.sin(k*Math.PI/3)]);
      for(let k=0;k<6;k++) face(m,i===1?"leaf":"citrus",[equator[k],p,equator[(k+1)%6]]);
    }
  }
}

function auctionWall(m) {
  // Timber bump rails, clerestory panels and rope hooks are shallow wall fittings.
  // Shelving is behind the two fixed counters and clear of both door openings.
  box(m,"cedar",0,.64,7.72,13.52,1.25,.076);
  box(m,"oak",0,1.30,7.68,13.52,.102,.12);
  for(let x=-6.47;x<6.7;x+=.56)box(m,"endGrain",x,.67,7.667,.025,1.17,.018);
  for(const range of [[-7.74,1.0],[5.0,7.74]]) {
    const centre=(range[0]+range[1])/2,depth=range[1]-range[0];
    box(m,"cedar",6.728,.62,centre,.056,1.19,depth);
    box(m,"oak",6.681,1.26,centre,.102,.10,depth);
  }
  for(const xx of [-4.6,-1.2,2.3,5.3]) {
    box(m,"oak",xx,3.13,7.655,2.23,1.55,.10);
    box(m,"deepWindow",xx,3.13,7.587,2.05,1.37,.052);
    for(const dx of [-.68,0,.68]) {
      box(m,"skyWindow",xx+dx,3.48,7.551,.57,.55,.020);
      box(m,"dustyIron",xx+dx,3.13,7.540,.038,1.36,.038);
    }
    box(m,"rail",xx,3.12,7.536,2.08,.048,.041);
    box(m,"whitewash",xx,2.32,7.59,2.34,.12,.22);
  }
  for(const zz of [-5.66,-2.22,6.42]) {
    box(m,"rail",6.696,2.91,zz,.082,1.80,2.37);
    box(m,"skyWindow",6.642,2.93,zz,.034,1.61,2.17);
    for(const offset of [-.72,0,.72])box(m,"rail",6.611,2.93,zz+offset,.05,1.65,.042);
    box(m,"rail",6.605,2.97,zz,.05,.052,2.23);
    box(m,"stoneLight",6.604,2.00,zz,.25,.13,2.46);
  }
  for(const xx of [-5.4,-4.25]) {
    let previous;
    for(let j=0;j<=70;j++) {
      const angle=j*Math.PI/7, radius=.26+j*.0020;
      const point=[xx+radius*Math.sin(angle),1.82+radius*Math.cos(angle)*1.34,7.58-j*.00042];
      if(previous)strut(m,"endGrain",previous,point,.042);
      previous=point;
    }
    strut(m,"cedar",previous,[xx-.27,1.15,7.55],.040);
  }
  for(let i=0;i<5;i++) {
    const xx=1.18+i*.89;
    box(m,"oak",xx,1.78,7.52,.79,.51,.32);
    box(m,"cedar",xx,1.59,7.344,.81,.065,.039);
    box(m,"cedar",xx,1.96,7.344,.81,.065,.039);
  }
  box(m,"rail",3.02,1.487,7.5,5.07,.080,.47);
}

function auctionHall() {
  const m=mesh("cape-auction-hall-fittings");
  endWindow(m,-8.24); endWindow(m,8.24); shedDoor(m);
  auctionWall(m);
  marketRoofPanels(m);
  for(const x of [-6.76,6.76]) {
    for(const z of [-6.35,-2.05,6.45]) {
      if(x>0&&z>0)continue;
      box(m,"oak",x,2.15,z,.14,4.27,.16);
      strut(m,"cedar",[x,3.28,z],[x*.83,4.40,z],.13);
    }
  }
  for(const z of [-5.2,.2,5.65]) {
    strut(m,"rail",[0,4.58,z],[0,3.68,z],.034);
    const top=[0,3.77,z],r=.35;
    for(let i=0;i<12;i++) {
      const pt=k=>[r*Math.cos(k*Math.PI/6),3.52,z+r*Math.sin(k*Math.PI/6)];
      face(m,"rail",[top,pt(i),pt(i+1)]);
      face(m,"chalk",[[0,3.533,z],pt(i+1),pt(i)]);
    }
    for(const sign of [-1,1])
      strut(m,"roofEdge",[0,4.43,z],[sign*3.46,5.43,z],.069);
  }
  // Basalt thresholds receive the same side light as the yard and step down in
  // tile size towards the auction floor. Both open doors remain ground level.
  for (let row=0;row<8;row++) {
    const z=-9.48+row*.51;
    const inside=z>-8;
    for (let col=0;col<6;col++) {
      const x=-1.965+col*.655;
      const dye=(row*7+col*5)%11;
      const material=inside ? (dye<3?"warmPaver":"wornPaver") : (dye<4?"quayStone":"stoneLight");
      faceXZ(m,material,x,z,x+.642,z+.497,inside?.018:.007);
    }
  }
  for (const sign of [-1,1]) {
    const x=sign*2.09;
    box(m,"wetStone",x,.195,-8.015,.17,.39,.50);
    box(m,"saltPatina",x,.410,-8.015,.18,.047,.51);
  }
  // Blue-and-cream auction tiles tie the hall counter back to the dock hatch.
  for(let i=0;i<11;i++){
    const z=-4.26+i*.32;
    box(m,i%2?"netGreen":"ticketIvory",3.235,.82,z,.055,.24,.302);
    if(i%3===1)box(m,"copper",3.202,.825,z,.018,.203,.068);
  }
  box(m,"oxide",4.15,1.22,-2.20,.12,.32,.13);
  const dial=Array.from({length:18},(_,k)=>[4.14+.221*Math.cos(k*Math.PI/9),1.64+.221*Math.sin(k*Math.PI/9),-2.09]);
  face(m,"ticketIvory",dial);
  strut(m,"oxide",[4.14,1.64,-2.103],[4.23,1.78,-2.103],.022);
  produce(m,-4,0);
  box(m,"endGrain",4,1.083,-2.5,1.55,.066,4.02);
  box(m,"rail",4.19,1.26,-2.02,.51,.30,.48);
  box(m,"copper",4.19,1.452,-2.02,.59,.075,.53);
  return m;
}

// Both dock stores retain their south-facing serving hatch.
function bookingHatch(m,z) {
  const x=-17;
  const panel=(mat,xx,y,depth,w,h,thick)=>box(m,mat,x+xx,y,z-depth,w,h,thick);
  panel("wetStone",0,.22,.04,6.02,.43,.11);
  for(let course=0;course<3;course++)for(let i=0;i<6;i++){
    const xx=-2.51+i*.94+(course%2)*.18;
    panel(i%3===0?"stoneShade":"quayStone",xx,.095+course*.163,.108,.90,.142,.055);
  }
  panel("shadowPlaster",-.21,1.9,.056,3.70,2.66,.10);
  panel("cedar",-.21,1.93,.124,3.49,2.50,.092);
  panel("deepWindow",-.21,2.03,.185,3.08,1.85,.064);
  for(let j=0;j<6;j++){
    const xx=-1.51+j*.523;
    panel(j%3===1?"skyWindow":"harbourBlue",xx,2.68,.228,.44,.43,.036);
    panel("netGreen",xx+.232,2.05,.25,.052,1.83,.039);
    panel("oak",xx,1.19,.251,.46,.27,.057);
  }
  panel("dustyIron",-.21,2.42,.265,3.21,.07,.045);
  panel("cedar",-.21,1.50,.27,3.22,.065,.055);
  panel("oak",-.21,1.01,.28,3.83,.12,.39);
  panel("copper",-.21,.94,.441,3.84,.053,.045);
  // Open concertina shutters reveal a darker sash and throw a slim side shadow.
  for(const [xx,direction] of [[-2.13,-1],[1.70,1]]){
    panel("netGreen",xx,1.99,.16,.48,2.12,.17);
    for(let j=0;j<9;j++)panel("dustyIron",xx,1.10+j*.208,.259,.39,.082,.048);
    for(const y of [1.15,2.79])panel("oxide",xx-direction*.17,y,.27,.13,.062,.057);
  }
  const width=3.97;
  for(let i=0;i<11;i++){
    const left=x-.21-width/2+width*i/11,right=left+width/11;
    const stripe=i%3===0?"sail":"canvasShade";
    face(m,stripe,[[left,3.31,z-.17],[right,3.31,z-.17],[right,3.15,z-.76],[left,3.15,z-.76]]);
    face(m,stripe,[[left,3.15,z-.76],[right,3.15,z-.76],[right,3.04,z-.76],[left,3.04,z-.76]]);
  }
  for(const xx of [-1.97,1.54])strut(m,"rail",[x+xx,2.77,z-.20],[x+xx,3.14,z-.72],.055);
  // An original enamel fish plaque doubles as a recognizable market landmark.
  panel("rail",-.21,3.87,.095,2.37,.67,.12);
  panel("ticketIvory",-.21,3.87,.175,2.20,.53,.045);
  const mark=points=>points.map(([u,v])=>[x-.21+u,3.87+v,z-.207]);
  face(m,"netGreen",mark([[-.68,0],[-.42,.16],[.13,.19],[.49,.03],[.23,-.13],[-.31,-.16]]));
  face(m,"oxide",mark([[.36,.015],[.78,.19],[.73,-.18]]));
  panel("chalk",-.61,3.91,.216,.06,.06,.017);
  panel("stoneLight",2.42,1.47,.054,.55,1.03,.084);
  panel("deepWindow",2.42,1.48,.117,.44,.78,.061);
  for(let j=0;j<5;j++)panel("rail",2.42,1.18+j*.139,.167,.43,.042,.062);
  strut(m,"oxide",[x-2.67,.28,z-.18],[x-2.67,4.42,z-.18],.10);
  for(const y of [.59,2.10,3.55])panel("bolt",-2.67,y,.186,.19,.055,.12);
}

function dockShop(m,z,depth,h,wall,windowBays) {
  const x=-14;
  bookingHatch(m,z-depth/2);
  roofs(m,-17,z,6.38,depth+.41,h+.03,1.02);
  gable(m,-17,z-depth/2-.013,6.13,h,h+1.01,wall);
  for(const zz of [z-depth/2+.32,z+depth/2-.32]) {
    box(m,"whitewash",x+.043,h/2,zz,.091,h,.32);
    box(m,"quayStone",x+.059,.34,zz,.122,.68,.37);
  }
  box(m,"whitewash",x+.042,3.66,z,.097,.15,depth-.30);
  for(const sign of windowBays) {
    const zz=z+sign*depth*.244;
    box(m,"cedar",x+.049,1.75,zz,.10,2.58,depth*.36);
    box(m,"deepWindow",x+.112,1.96,zz,.039,1.51,depth*.31);
    box(m,"skyWindow",x+.135,2.50,zz,.02,.31,depth*.30);
    for(const dz of [-.39,0,.39])box(m,"oak",x+.149,1.96,zz+dz,.036,1.53,.047);
    box(m,"oak",x+.152,1.82,zz,.04,.057,depth*.31);
    box(m,"whitewash",x+.17,1.13,zz,.30,.12,depth*.37);
  }
  const width=depth-.65;
  for(let i=0;i<13;i++) {
    const z0=z-width/2+width*i/13,z1=z-width/2+width*(i+1)/13;
    const rows=[[x+.04,3.54],[x+.92,3.32],[x+1.65,3.11],[x+1.94,3.02],[x+1.94,2.84]];
    for(let k=1;k<rows.length;k++) {
      const [xx,yy]=rows[k-1],[nx,ny]=rows[k];
      face(m,i%3===0?"sail":k===4?"canvasShade":"canvas",[[xx,yy,z0],[xx,yy,z1],[nx,ny,z1],[nx,ny,z0]]);
    }
  }
  for(const side of [-1,1])strut(m,"rail",[x+.09,2.58,z+side*width*.46],[x+1.92,3,z+side*width*.46],.056);
}

function harbourYard() {
  const m=mesh("cape-market-square");
  // Granite bands turn at the threshold. The larger joints are laid to the
  // actual route, while the exposed grain comes from the original stone tile.
  for(let row=0;row<26;row++) {
    const z=-30.6+row*.82;
    for(let col=0;col<15;col++) {
      const x=-13.52+col*1.61+(row%2)*.71;
      if(x+1.58>10)continue;
      const id=(row*11+col*7)%13;
      faceXZ(m,id===0?"stoneShade":id<5?"stoneLight":"quayStone",x,z,x+1.590,z+.80,-.009);
    }
  }
  for(const x of [-6.39,6.39]) {
    faceXZ(m,"mortar",x-.07,-27.1,x+.07,-8.31,-.005);
    for(const z of [-23,-14,-9.22]) {
      faceXZ(m,"rail",x-.25,z-.46,x+.25,z+.46,-.001);
      for(let k=0;k<7;k++)faceXZ(m,"bolt",x-.19,z-.36+k*.11,x+.19,z-.325+k*.11,.0005);
    }
  }
  // Quayside buildings sit on the same 6 m wide masses as the two store colliders.
  dockShop(m,-2,10,4.5,"apricot",[-1,1]);
  dockShop(m,15,8,4.3,"harbourBlue",[-1]); // The northern bay opens onto the delivery lane.
  for(let z=-29;z<=30;z+=8.3) {
    box(m,"stoneLight",-23,1.055,z,.78,.11,1.06);
    box(m,"rail",-23,1.21,z,.20,.29,.20);
    box(m,"rail",-23,1.39,z,.30,.11,.28);
  }
  for(let x=-11.5;x<-8.25;x+=.53)box(m,"endGrain",x,.826,-19,.46,.046,.62);
  return m;
}

function upperStreet() {
  const m=mesh("cape-colour-street");
  for(const [z,d,h,y,wall] of [[5,5,5.2,.267,"sunWall"],[11,5.8,6.6,1.867,"apricot"],
      [23,5.8,8.4,3.2,"harbourBlue"]]) {
    const x=18;
    box(m,"whitewash",x-.059,h-.40,z,.13,.097,d+.12);
    for(const side of [-1,1]) {
      const edge=z+side*(d/2-.14);
      box(m,"shadowPlaster",x-.047,h*.49,edge,.10,h-.42,.20);
      box(m,wall,x-.12,y+.37,edge,.14,.73,.30);
      const zz=z+side*1.55;
      box(m,"whitewash",x-.14,y+1.32,zz,.24,.12,1.19);
      for(const off of [-.63,.63]) {
        box(m,"dustyIron",x-.085,y+2.13,zz+off,.080,1.48,.17);
        for(let k=0;k<6;k++)box(m,"rail",x-.133,y+1.56+k*.215,zz+off,.032,.033,.17);
      }
    }
    box(m,"rail",x-.094,y+1.16,z,.036,1.53,.72);
    box(m,"oak",x-.119,y+.48,z,.025,.60,.64);
    box(m,"copper",x-.148,y+1.07,z-.27,.052,.11,.033);
    for(const zz of [z-.72,z+.72])
      strut(m,"rail",[x-.075,y+2.29,zz],[x-.70,y+2.58,zz],.053);
    face(m,"roof",[[x-.72,y+2.56,z-.87],[x-.72,y+2.56,z+.87],[x-.06,y+2.76,z+.87],[x-.06,y+2.76,z-.87]]);
  }
  // The arcade below the viewing terrace follows the outside of the existing
  // retaining wall. No pillar crosses the lower street or either ramp.
  for(const z of [17.35,20,22.65]) {
    const point=(r,a)=>[4.986,1.47+r*Math.sin(a),z+r*Math.cos(a)];
    const centre=[4.988,1.47,z];
    face(m,"stoneShade",[[4.988,.11,z-1.03],[4.988,1.47,z-1.03],[4.988,1.47,z+1.03],[4.988,.11,z+1.03]]);
    for(let i=0;i<12;i++){
      const a=Math.PI*i/12,b=Math.PI*(i+1)/12;
      face(m,"stoneShade",[centre,point(1.03,a),point(1.03,b)]);
      face(m,i%4===0?"quayStone":"stoneLight",[point(1.04,a),point(1.04,b),point(1.24,b),point(1.24,a)]);
    }
    for(const side of [-1,1])for(let j=0;j<4;j++)
      box(m,j%2?"quayStone":"stoneLight",4.979,.20+j*.37,z+side*1.15,.042,.357,.205);
  }
  return m;
}

const meshes=[mountain(),harbourHorizon(),auctionHall(),harbourYard(),upperStreet()];
// Keep the geometry owner's palette keys independent from those of the market fittings.
for(const model of meshes)for(const polygon of model.faces)polygon.material="capeArt-"+polygon.material;
const artMaterials=Object.fromEntries(Object.entries(materials).map(([id,material])=>["capeArt-"+id,material]));

function castShadow(x0,z0,x1,z1,height,floor,opacity) {
  const dx=.56/.69*height,dz=.46/.69*height;
  return {color:[43,54,62],opacity,points:[[x0,floor,z0],[x1,floor,z0],[x1+dx,floor,z0+dz],
    [x1+dx,floor,z1+dz],[x0+dx,floor,z1+dz],[x0,floor,z1]]};
}
const shadows=[
  castShadow(-7.24,-8.25,7.24,8.25,4.46,-.003,.24),
  castShadow(-20,-7,-14,3,4.48,-.003,.22),castShadow(-20,11,-14,19,4.3,-.003,.22),
  castShadow(-10.7,20.3,-7.3,23.7,12,-.003,.20),
  castShadow(-5,-2.5,-3,2.5,.90,.014,.19),castShadow(3.25,-4.5,4.75,-.5,.94,.014,.19),
  castShadow(-11.7,-19.325,-8.3,-18.675,.82,-.004,.24)
];
export const capeTownEnvironment={
  materials:artMaterials,meshes,instances:meshes.map(m=>instance(m.id,0,0,0)),viewFaces:()=>shadows,
  surfaceAtlas:{url:new URL("./harbour-surfaces.webp",import.meta.url).href},
  lighting:{direction:[-.56,.69,-.46],color:"#ffdda8",ambient:"#c5d6de"}
};

// F03 supplies the collision-aligned street, solid walls and walkable terrace.
// This combines that geometry with the one detailed mountain, fittings and finishes.
export function applyCapeTownEnvironment(city) {
  const finishes={
    granite:limestone("#ada69b"), paving:limestone("#c5b398"), brick:limestone("#ac7962"),
    salt:limestone("#e9ddc3",1), mortar:limestone("#817c70"),
    cornice:limestone("#dfd2ba",1), ochre:limestone("#d6a859",1),
    rose:limestone("#c98776",1), mint:limestone("#9eb19d",1), cobalt:limestone("#87a2aa",1),
    zinc:zincSurface("#738c8b"), timber:timber("#926c4d"), brass:paintedIron("#c39b65")
  };
  return {...city,...capeTownEnvironment,
    materials:{...city.materials,...finishes,...artMaterials},
    meshes:[...city.meshes.filter(m=>m.id!=="cape-table-horizon"),...meshes],
    instances:[...city.instances.filter(i=>i.mesh!=="cape-table-horizon"),...capeTownEnvironment.instances],
    viewFaces:(camera,eye,context)=>shadows.concat(waterHighlights(camera,context?.now??0),city.viewFaces?.(camera,eye,context)??[])
  };
}
